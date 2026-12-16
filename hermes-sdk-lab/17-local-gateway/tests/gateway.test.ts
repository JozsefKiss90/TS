import { describe, expect, it, vi } from "vitest";
import type { ModelCall } from "../../07-tool-loop/src/gateway.js";
import type { ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import { parseTrace, rebuildResumePoint, type TraceEvent } from "../../07-tool-loop/src/trace.js";
import { walk } from "../../12-workflow-graph/src/walker.js";
import { costReport } from "../../14-reliability/src/cost-report.js";
import { PRICES } from "../../14-reliability/src/prices.js";
import { OpenAICompatGateway, parseReply, toMessages } from "../src/openai-compat-gateway.js";
import { localEndpoint, profileHash } from "../src/profile.js";
import { RecordingGateway, ReplayGateway } from "../src/recording-gateway.js";

const hash = `sha256:${"a".repeat(64)}`;
const profile: ModelProfile = {
  id: "synthetic-test", model: "synthetic", ggufSha256: hash, quant: "test",
  runtimeBuild: "test", chatTemplateSha256: hash, contextTokens: 4096,
  sampling: { temperature: 0, topP: 1, topK: 0, minP: 0 }, seed: 42,
};
const call: ModelCall = {
  transcript: [{ from: "operator", text: "hello" }], maxTokens: 64,
  tools: [{ name: "graph_health", description: "check graph",
    inputSchema: { type: "object", properties: {}, required: [] } }],
};
const tool = { id: "t1", type: "function", function: { name: "graph_health", arguments: "{}" } };
const reply = (finish = "stop", calls?: unknown[]) => ({
  id: "req_test", choices: [{ index: 0, finish_reason: finish,
    message: { role: "assistant", content: "ok", ...(calls ? { tool_calls: calls } : {}) } }],
  usage: { prompt_tokens: 10, completion_tokens: 2 },
});
const chunk = (delta: unknown, finish: string | null = null) => ({
  id: "req_test", choices: [{ index: 0, delta, finish_reason: finish }],
});
const usage = { id: "req_test", choices: [], usage: { prompt_tokens: 10, completion_tokens: 2 } };
const sse = (...items: unknown[]) => items.map((item) => `data: ${JSON.stringify(item)}\r\n\r\n`).join("") + "data: [DONE]\r\n\r\n";

function httpFor(text: string, bytewise = false) {
  const bytes = new TextEncoder().encode(text);
  return vi.fn<typeof fetch>(async () => new Response(new ReadableStream({
    start(controller) {
      if (bytewise) for (const byte of bytes) controller.enqueue(new Uint8Array([byte]));
      else controller.enqueue(bytes);
      controller.close();
    },
  }), { headers: { "content-type": "text/event-stream" } }));
}
const gateway = (http: typeof fetch) => new OpenAICompatGateway({
  baseUrl: "http://127.0.0.1:8081/v1", apiKey: "test-secret", profile,
}, http);

describe("synthetic OpenAI-compatible boundary (not live recordings)", () => {
  it.each([
    ["stop", "completed"], ["length", "hit_length_cap"], ["tool_calls", "wants_tool"],
  ])("maps %s", (wire, domain) => {
    const result = parseReply(reply(wire, wire === "tool_calls" ? [tool] : undefined), call);
    expect(result.ok && result.reply.stop).toBe(domain);
  });
  it.each([
    { ...tool, function: { name: "graph_health", arguments: "{" } },
    { ...tool, function: { name: "graph_health", arguments: "[]" } },
    { ...tool, function: { name: "missing", arguments: "{}" } },
  ])("refuses malformed/unknown tool calls", (bad) => {
    expect(parseReply(reply("tool_calls", [bad]), call)).toMatchObject({
      ok: false, failure: { kind: "malformed_reply" },
    });
  });
  it("refuses inconsistent finish reason, duplicate ids, bad usage and unsupported stops", () => {
    for (const raw of [
      reply("stop", [tool]), reply("tool_calls"), reply("tool_calls", [tool, tool]),
      reply("content_filter"), { ...reply(), usage: { prompt_tokens: "10", completion_tokens: 2 } },
    ]) expect(parseReply(raw, call).ok).toBe(false);
  });
  it("translates tools and one message per result, with a stable failure prefix", () => {
    const messages = toMessages([
      { from: "model", text: "", calls: [{ id: "t1", name: "graph_health", input: { graph: "atlas" } }] },
      { from: "tools", results: [
        { id: "t1", output: "denied", failed: true }, { id: "t2", output: "yes", failed: false },
      ] },
    ]);
    expect(messages).toEqual([
      { role: "assistant", content: null, tool_calls: [{
        id: "t1", type: "function", function: { name: "graph_health", arguments: '{"graph":"atlas"}' },
      }] },
      { role: "tool", tool_call_id: "t1", content: "[tool_error] denied" },
      { role: "tool", tool_call_id: "t2", content: "yes" },
    ]);
  });
  it("folds fragmented CRLF/UTF-8 and sends the pinned wire request", async () => {
    const http = httpFor(sse(chunk({ role: "assistant" }), chunk({ content: "héllo" }),
      chunk({}, "stop"), usage), true);
    const progress = vi.fn();
    const result = await gateway(http).complete(call, { onProgress: progress });
    expect(result).toMatchObject({ ok: true, reply: {
      text: "héllo", requestId: "req_test", usage: { inputTokens: 10, outputTokens: 2 },
    } });
    const [url, init] = http.mock.calls[0]!;
    expect(String(url)).toBe("http://127.0.0.1:8081/v1/chat/completions");
    expect(init?.redirect).toBe("error");
    expect(JSON.parse(String(init?.body))).toMatchObject({
      model: profile.id, temperature: 0, seed: 42, stream: true, stream_options: { include_usage: true },
      tools: [{ type: "function", function: { name: "graph_health", parameters: call.tools[0]!.inputSchema } }],
    });
    expect(progress).toHaveBeenCalledWith({ kind: "text", chars: 5 });
  });
  it("assembles streamed tool argument fragments", async () => {
    const http = httpFor(sse(
      chunk({ tool_calls: [{ index: 0, id: "t1", type: "function", function: { name: "graph_health", arguments: '{"graph":' } }] }),
      chunk({ tool_calls: [{ index: 0, function: { arguments: '"atlas"}' } }] }),
      chunk({}, "tool_calls"), usage,
    ));
    expect(await gateway(http).complete(call)).toMatchObject({
      ok: true, reply: { calls: [{ id: "t1", name: "graph_health", input: { graph: "atlas" } }] },
    });
  });
  it.each([401, 400, 503])("classifies HTTP %s without fallback", async (status) => {
    const http = vi.fn<typeof fetch>(async () => new Response("synthetic error", { status }));
    expect(await gateway(http).complete(call)).toMatchObject({ ok: false, failure: { kind: "rejected", status } });
    expect(http).toHaveBeenCalledTimes(1);
  });
  it("classifies throttling and connection failures", async () => {
    expect(await gateway(async () => new Response("", { status: 429, headers: { "retry-after": "2" } }))
      .complete(call)).toMatchObject({ ok: false, failure: { kind: "throttled", retryAfterMs: 2000 } });
    expect(await gateway(async () => { throw new TypeError("offline"); }).complete(call))
      .toMatchObject({ ok: false, failure: { kind: "transport" } });
  });
  it("refuses missing usage, missing DONE, malformed chunks and a JSON response", async () => {
    for (const text of [
      sse(chunk({ content: "x" }, "stop")),
      sse(chunk({ content: "x" }, "stop"), usage).replace("data: [DONE]\r\n\r\n", ""),
      "data: {bad}\n\n", sse({ id: "x", choices: [{ index: 0, delta: { content: 3 }, finish_reason: null }] }),
    ]) expect(await gateway(httpFor(text)).complete(call)).toMatchObject({ ok: false, failure: { kind: "malformed_reply" } });
    expect(await gateway(async () => new Response("{}")).complete(call))
      .toMatchObject({ ok: false, failure: { kind: "malformed_reply" } });
  });
  it("keeps partial text and cancels the reader on abort", async () => {
    const controller = new AbortController();
    const cancelled = vi.fn();
    const http: typeof fetch = async () => new Response(new ReadableStream({
      start(sink) { sink.enqueue(new TextEncoder().encode(sse(chunk({ content: "partial" })).replace("data: [DONE]\r\n\r\n", ""))); },
      cancel: cancelled,
    }), { headers: { "content-type": "text/event-stream" } });
    expect(await gateway(http).complete(call, {
      signal: controller.signal, onProgress: () => controller.abort(),
    })).toEqual({ ok: false, failure: { kind: "aborted", partialText: "partial" } });
    expect(cancelled).toHaveBeenCalledOnce();
    const fetchSpy = vi.fn<typeof http>(http);
    await gateway(fetchSpy).complete(call, { signal: AbortSignal.abort() });
    expect(fetchSpy).not.toHaveBeenCalled();
  });
});

describe("profile, trace and replay compatibility", () => {
  it.each(["https://example.com/v1", "http://localhost:8081", "http://127.0.0.1.evil/", "http://127.0.0.1/v2",
    "http://user:pass@127.0.0.1/", "http://127.0.0.1/?q=x"])("refuses %s", (url) => {
    expect(() => localEndpoint(url)).toThrow();
  });
  it("hashes all profile fields canonically and refuses missing pins", () => {
    expect(profileHash({ ...profile })).toBe(profileHash(profile));
    expect(profileHash({ ...profile, seed: 43 })).not.toBe(profileHash(profile));
    expect(() => profileHash({ ...profile, chatTemplateSha256: "" })).toThrow();
  });
  it("records outcomes and replays offline, refusing a different request", async () => {
    const recorded = new RecordingGateway(gateway(httpFor(sse(chunk({ content: "ok" }, "stop"), usage))));
    const result = await recorded.complete(call);
    expect(await new ReplayGateway(recorded.calls).complete(call)).toEqual(result);
    expect(JSON.stringify(recorded.calls)).not.toContain("test-secret");
    await expect(new ReplayGateway(recorded.calls).complete({ ...call, maxTokens: 1 })).rejects.toThrow("mismatch");
    const raw: unknown = JSON.parse(JSON.stringify({
      measurement: "model measurement", hash, profileHash: profileHash(profile), profile, calls: recorded.calls,
    }));
    expect(await ReplayGateway.fromRecording(raw).complete(call)).toEqual(result);
    expect(() => new ReplayGateway([{ call, result: { ok: true, reply: { text: "unchecked" } } }])).toThrow();
  });
  it("old traces need no profile; new metadata changes neither replay nor workflow paths", () => {
    const old: TraceEvent[] = [
      { kind: "job_started", at: 1, title: "test", owner: "test", instruction: "hello", costCeilingTokens: 100 },
      { kind: "job_ended", at: 3, outcome: "landed", modelCalls: 0, tokensSpent: 0, notes: [] },
    ];
    const added: TraceEvent[] = [
      old[0]!, { kind: "model_profile", at: 1, profile }, old[1]!,
    ];
    expect(parseTrace(old.map((e) => JSON.stringify(e)).join("\n")).every((l) => l.ok)).toBe(true);
    expect(rebuildResumePoint(added)).toEqual(rebuildResumePoint(old));
    const graph = { name: "test", start: "started", terminal: ["landed"], nodes: ["started", "landed"], guards: [],
      edges: [{ from: "started", to: "landed" }] };
    expect(walk(graph, {}, added)).toEqual(walk(graph, {}, old));
    expect(costReport(old, PRICES.local)).toMatchObject({ ok: true,
      report: { wallMs: 2, gpuSeconds: null, totals: { microUsd: 0 } } });
    // Existing reports do not gain extra fields.
    const priced = costReport(old, PRICES["claude-opus-4-8"]);
    expect(priced.ok && Object.hasOwn(priced.report, "gpuSeconds")).toBe(false);
  });
  it("adds only instrumented GPU time, never an estimate from wall time", () => {
    const events: TraceEvent[] = [
      { kind: "job_started", at: 1, title: "test", owner: "test", instruction: "hello", costCeilingTokens: 100 },
      { kind: "call_started", at: 2, call: 1 },
      { kind: "model_timing", at: 10, call: 1, wallMs: 8, gpuSeconds: 0.003 },
      { kind: "reply", at: 10, call: 1, stop: "completed", text: "ok", calls: [],
        inputTokens: 10, outputTokens: 2, requestId: "test" },
      { kind: "job_ended", at: 11, outcome: "landed", modelCalls: 1, tokensSpent: 12, notes: [] },
    ];
    expect(costReport(events, PRICES.local)).toMatchObject({
      ok: true, report: { gpuSeconds: 0.003, wallMs: 10, agrees: true, totals: { tokens: 12, microUsd: 0 } },
    });
    expect(costReport(events.filter((e) => e.kind !== "model_timing"), PRICES.local))
      .toMatchObject({ ok: true, report: { gpuSeconds: null } });
  });
});
