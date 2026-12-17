/**
 * Any ModelGateway, served as an OpenAI-compatible endpoint (lesson 0030).
 *
 * The SDK's CLI speaks HTTP, not lab 07's port. To run the real CLI with
 * no GPU, this server answers its POST /v1/chat/completions from a gateway:
 * lab 16's seeded fake, in the offline benchmark. The reply goes out as
 * llama-server's stream shape, so the CLI cannot tell the difference.
 *
 * The request's messages are not translated back into a transcript: the
 * fake replays its script in order and ignores them.
 */
import { createServer } from "node:http";
import type { GatewayResult, ModelGateway } from "../../07-tool-loop/src/gateway.js";
import type { JobResult } from "../../12-workflow-graph/src/handlers.js";
import type { NamedLoop } from "../../16-benchmark/src/loop.js";
import { LOOP_NAME } from "./sdk-loop.js";
import { mcpName } from "./sdk-settings.js";

const FINISH = { completed: "stop", wants_tool: "tool_calls", hit_length_cap: "length", hit_stop_sequence: "stop" } as const;

/** One reply as llama-server's SSE frames. Tool names get the CLI's MCP prefix. */
export function toStream(result: Extract<GatewayResult, { ok: true }>, id: string): string {
  const { reply } = result;
  const chunk = (choices: unknown[], extra: object = {}) => ({ id, object: "chat.completion.chunk", created: 0, model: "fake", choices, ...extra });
  const frames: unknown[] = [];
  if (reply.text) frames.push(chunk([{ index: 0, delta: { role: "assistant", content: reply.text }, finish_reason: null }]));
  if (reply.calls.length) {
    frames.push(chunk([{ index: 0, finish_reason: null, delta: {
      role: "assistant",
      tool_calls: reply.calls.map((c, index) => ({ index, id: c.id, type: "function", function: { name: mcpName(c.name), arguments: JSON.stringify(c.input) } })),
    } }]));
  }
  frames.push(chunk([{ index: 0, delta: {}, finish_reason: FINISH[reply.stop] }]));
  const { inputTokens, outputTokens } = reply.usage;
  frames.push(chunk([], { usage: { prompt_tokens: inputTokens, completion_tokens: outputTokens, total_tokens: inputTokens + outputTokens } }));
  return `${frames.map((f) => `data: ${JSON.stringify(f)}\n\n`).join("")}data: [DONE]\n\n`;
}

export async function startGatewayServer(gateway: ModelGateway): Promise<{ origin: string; close(): Promise<void> }> {
  let served = 0;
  const server = createServer((req, res) => {
    req.resume();
    req.on("end", () => {
      if (req.method !== "POST" || !(req.url ?? "").endsWith("/chat/completions")) {
        res.writeHead(404);
        res.end();
        return;
      }
      void gateway.complete({ transcript: [], maxTokens: 1, tools: [] }).then((result) => {
        if (!result.ok) {
          res.writeHead(500, { "content-type": "application/json" });
          res.end(JSON.stringify(result.failure));
          return;
        }
        res.writeHead(200, { "content-type": "text/event-stream" });
        res.end(toStream(result, result.reply.requestId ?? `fake-${++served}`));
      }, (error: unknown) => {
        res.writeHead(500, { "content-type": "text/plain" });
        res.end(String(error));
      });
    });
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  return {
    origin: `http://127.0.0.1:${(server.address() as { port: number }).port}`,
    close: () => new Promise((resolve) => { server.closeAllConnections(); server.close(() => resolve()); }),
  };
}

/**
 * A NamedLoop that serves the runner's gateway over HTTP for one job, and
 * lets `wrap` build the SDK loop that points at it. This is how lab 16's
 * runner, which hands every loop a gateway, drives a loop that calls the
 * model over the network.
 */
export function gatewayServedLoop(
  wrap: (upstream: string, run: (loop: NamedLoop) => Promise<JobResult>) => Promise<JobResult>,
): NamedLoop {
  return {
    name: LOOP_NAME,
    run: async (spec, gateway, options) => {
      const server = await startGatewayServer(gateway);
      try {
        return await wrap(server.origin, (loop) => loop.run(spec, gateway, options));
      } finally {
        await server.close();
      }
    },
  };
}
