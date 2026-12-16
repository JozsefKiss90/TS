import { z } from "zod";
import type {
  CallProgress, GatewayResult, ModelCall, ModelGateway, ToolCall, Turn,
} from "../../07-tool-loop/src/gateway.js";
import { ModelProfileSchema, type ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import { localEndpoint } from "./profile.js";

const Count = z.number().int().nonnegative();
const Usage = z.object({ prompt_tokens: Count, completion_tokens: Count });
const Stop = z.enum(["stop", "tool_calls", "length"]);
const FunctionCall = z.object({
  id: z.string().min(1),
  type: z.literal("function"),
  function: z.object({ name: z.string().min(1), arguments: z.string() }),
});
const Reply = z.object({
  id: z.string().min(1),
  choices: z.array(z.object({
    index: z.literal(0),
    finish_reason: Stop,
    message: z.object({
      role: z.literal("assistant"),
      content: z.string().nullable(),
      tool_calls: z.array(FunctionCall).optional(),
    }),
  })).length(1),
  usage: Usage,
});
const Chunk = z.object({
  id: z.string().min(1),
  choices: z.array(z.object({
    index: z.literal(0),
    finish_reason: Stop.nullable(),
    delta: z.object({
      role: z.literal("assistant").optional(),
      content: z.string().nullable().optional(),
      reasoning_content: z.string().nullable().optional(),
      tool_calls: z.array(z.object({
        index: Count,
        id: z.string().optional(),
        type: z.literal("function").optional(),
        function: z.object({ name: z.string().optional(), arguments: z.string().optional() }).optional(),
      })).optional(),
    }),
  })).max(1),
  usage: Usage.nullable().optional(),
});

/** Failed results have one stable, tested prefix; OpenAI has no is_error field. */
export function toMessages(transcript: Turn[]): Record<string, unknown>[] {
  return transcript.flatMap((turn): Record<string, unknown>[] => {
    if (turn.from === "operator") return [{ role: "user", content: turn.text }];
    if (turn.from === "tools") return turn.results.map((r) => ({
      role: "tool", tool_call_id: r.id, content: r.failed ? `[tool_error] ${r.output}` : r.output,
    }));
    return [{
      role: "assistant", content: turn.text || null,
      ...(turn.calls.length ? { tool_calls: turn.calls.map((c) => ({
        id: c.id, type: "function", function: { name: c.name, arguments: JSON.stringify(c.input) },
      })) } : {}),
    }];
  });
}

export function parseReply(raw: unknown, call: ModelCall): GatewayResult {
  try {
    const wire = Reply.parse(raw);
    const choice = wire.choices[0]!;
    const calls: ToolCall[] = (choice.message.tool_calls ?? []).map((c) => ({
      id: c.id, name: c.function.name,
      input: z.record(z.string(), z.unknown()).parse(JSON.parse(c.function.arguments)),
    }));
    if (new Set(calls.map((c) => c.id)).size !== calls.length) throw new Error("duplicate tool-call id");
    if (calls.some((c) => !call.tools.some((t) => t.name === c.name))) throw new Error("unknown tool name");
    if ((choice.finish_reason === "tool_calls") !== (calls.length > 0)) throw new Error("finish_reason/tool_calls mismatch");
    return { ok: true, reply: {
      text: choice.message.content ?? "", calls,
      stop: { stop: "completed", tool_calls: "wants_tool", length: "hit_length_cap" }[choice.finish_reason] as
        "completed" | "wants_tool" | "hit_length_cap",
      usage: { inputTokens: wire.usage.prompt_tokens, outputTokens: wire.usage.completion_tokens },
      requestId: wire.id,
    } };
  } catch (error) {
    return { ok: false, failure: { kind: "malformed_reply", issues: [String(error)] } };
  }
}

/** Native fetch, no SDK retry policy, no network until complete() is called. */
export class OpenAICompatGateway implements ModelGateway {
  readonly profile: ModelProfile;
  private readonly endpoint: URL;
  constructor(
    config: { baseUrl: string; apiKey: string; profile: ModelProfile },
    private readonly http: typeof fetch = fetch,
  ) {
    this.endpoint = localEndpoint(config.baseUrl);
    this.profile = ModelProfileSchema.parse(config.profile);
    this.apiKey = config.apiKey;
  }
  private readonly apiKey: string;

  async complete(
    call: ModelCall,
    options?: { signal?: AbortSignal; onProgress?: (progress: CallProgress) => void },
  ): Promise<GatewayResult> {
    let text = "";
    let response: Response | undefined;
    let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
    try {
      options?.signal?.throwIfAborted();
      response = await this.http(this.endpoint, {
        method: "POST", redirect: "error",
        headers: { "content-type": "application/json", authorization: `Bearer ${this.apiKey}` },
        ...(options?.signal ? { signal: options.signal } : {}),
        body: JSON.stringify({
          model: this.profile.id, messages: toMessages(call.transcript), max_tokens: call.maxTokens,
          temperature: this.profile.sampling.temperature, top_p: this.profile.sampling.topP,
          top_k: this.profile.sampling.topK, min_p: this.profile.sampling.minP, seed: this.profile.seed,
          stream: true, stream_options: { include_usage: true },
          ...(call.tools.length ? { tools: call.tools.map((t) => ({
            type: "function", function: { name: t.name, description: t.description, parameters: t.inputSchema },
          })) } : {}),
        }),
      });
      if (!response.ok) {
        if (response.status === 429) {
          const retry = response.headers.get("retry-after");
          const seconds = retry === null ? NaN : Number(retry);
          return { ok: false, failure: { kind: "throttled",
            retryAfterMs: Number.isFinite(seconds) && seconds >= 0 ? seconds * 1000 : null } };
        }
        return { ok: false, failure: { kind: "rejected", status: response.status, detail: await response.text() } };
      }
      if (!response.headers.get("content-type")?.includes("text/event-stream")) {
        return { ok: false, failure: { kind: "malformed_reply", issues: ["expected text/event-stream"] } };
      }
      if (!response.body) throw new Error("missing stream body");
      reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "", id: string | undefined, finish: z.infer<typeof Stop> | undefined;
      let usage: z.infer<typeof Usage> | undefined, done = false;
      const tools = new Map<number, { id: string; type: "function"; function: { name: string; arguments: string } }>();
      const frame = (value: string): void => {
        const data = value.split("\n").filter((line) => line.startsWith("data:"))
          .map((line) => line.slice(5).trimStart()).join("\n");
        if (!data) return;
        if (data === "[DONE]") { done = true; return; }
        const chunk = Chunk.parse(JSON.parse(data));
        if (id !== undefined && id !== chunk.id) throw new Error("stream id changed");
        id = chunk.id;
        if (chunk.usage) usage = chunk.usage;
        const choice = chunk.choices[0];
        if (!choice) return;
        if (choice.finish_reason) finish = choice.finish_reason;
        const delta = choice.delta;
        if (delta.content) {
          text += delta.content;
          options?.onProgress?.({ kind: "text", chars: delta.content.length });
        }
        if (delta.reasoning_content) {
          options?.onProgress?.({ kind: "text", chars: delta.reasoning_content.length });
        }
        for (const part of delta.tool_calls ?? []) {
          const tool = tools.get(part.index) ?? { id: "", type: "function" as const, function: { name: "", arguments: "" } };
          tool.id += part.id ?? "";
          tool.function.name += part.function?.name ?? "";
          tool.function.arguments += part.function?.arguments ?? "";
          tools.set(part.index, tool);
          const chars = (part.function?.arguments?.length ?? 0) + (part.function?.name?.length ?? 0);
          if (chars) options?.onProgress?.({ kind: "text", chars });
        }
      };
      while (!done) {
        options?.signal?.throwIfAborted();
        const next = await reader.read();
        if (next.done) break;
        buffer += decoder.decode(next.value, { stream: true });
        buffer = buffer.replaceAll("\r\n", "\n");
        let boundary: number;
        while ((boundary = buffer.indexOf("\n\n")) !== -1) {
          const value = buffer.slice(0, boundary);
          buffer = buffer.slice(boundary + 2);
          frame(value);
          if (done) break;
        }
      }
      options?.signal?.throwIfAborted();
      if (!done || !finish || !usage || !id) throw new Error("truncated stream: missing finish, usage or DONE");
      // Unlike Anthropic, prompt usage arrives at the END. Never invent an upfront count.
      options?.onProgress?.({ kind: "call_started", inputTokens: usage.prompt_tokens });
      return parseReply({
        id, usage, choices: [{ index: 0, finish_reason: finish,
          message: { role: "assistant", content: text, tool_calls: [...tools.entries()]
            .sort(([a], [b]) => a - b).map(([, tool]) => tool) } }],
      }, call);
    } catch (error) {
      if (options?.signal?.aborted) return { ok: false, failure: { kind: "aborted", partialText: text } };
      if (!response) return { ok: false, failure: { kind: "transport", detail: String(error) } };
      return { ok: false, failure: { kind: "malformed_reply", issues: [String(error)] } };
    } finally {
      await reader?.cancel().catch(() => {});
      reader?.releaseLock();
      if (!reader) await response?.body?.cancel().catch(() => {});
    }
  }
}
