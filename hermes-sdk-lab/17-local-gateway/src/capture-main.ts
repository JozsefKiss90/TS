/**
 * Capture the lesson-0028 wire fixtures from a RUNNING local llama-server.
 *
 *   LLAMA_API_KEY_FILE=~/.config/llama/api-key pnpm capture --local-only
 *
 * Five short exchanges, run one at a time on the single slot:
 *
 *   plain         one answer, no tools
 *   tool-ask      the model asks for lab 07's graph_health tool
 *   tool-answer   the tool's output goes back; the model finishes
 *   cancelled     the gateway aborts mid-stream; /slots is polled until free
 *   unauthorized  a wrong key; the server answers 401 before any inference
 *
 * Each exchange writes two files:
 *
 *   fixtures/wire/<name>.json    the bytes the gateway read (no auth header)
 *   fixtures/replay/<name>.json  the port-level recording ReplayGateway reads
 *
 * One edit is made to the captured bytes: llama-server echoes the absolute
 * GGUF path in every chunk's `model` field. A workstation path never belongs
 * in a checked-in file (see model-profile.ts), so it becomes the file name.
 * Nothing else is changed.
 *
 * Writes refuse to overwrite: delete fixtures/ first to recapture.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { basename, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { z } from "zod";
import type { GatewayResult, ModelCall } from "../../07-tool-loop/src/gateway.js";
import { ModelProfileSchema } from "../../07-tool-loop/src/model-profile.js";
import { offerTools, runTool } from "../../07-tool-loop/src/tools.js";
import { abortAfterChars } from "./abort-after.js";
import { OpenAICompatGateway } from "./openai-compat-gateway.js";
import { profileHash } from "./profile.js";
import { RecordingGateway } from "./recording-gateway.js";
import { verifyLocalServer } from "./verify-server.js";
import { recordingFetch, type WireExchange } from "./wire-recorder.js";

const BASE = "http://127.0.0.1:8081/v1";
const here = (path: string): string => fileURLToPath(new URL(path, import.meta.url));

if (process.argv[2] !== "--local-only" || !process.env["LLAMA_API_KEY_FILE"]) {
  throw new Error("usage: LLAMA_API_KEY_FILE=<path> pnpm capture --local-only");
}
const apiKey = readFileSync(process.env["LLAMA_API_KEY_FILE"], "utf8").trim();
const profile = ModelProfileSchema.parse(JSON.parse(readFileSync(here("../profiles/local-qwen38.json"), "utf8")));
await verifyLocalServer(BASE, apiKey, profile);

const read = async (path: string): Promise<unknown> =>
  (await fetch(new URL(path, BASE), { headers: { authorization: `Bearer ${apiKey}` } })).json();
const slotBusy = async (): Promise<boolean> =>
  z.array(z.object({ is_processing: z.boolean() })).length(1).parse(await read("/slots"))[0]!.is_processing;

/** The absolute GGUF path, read once, so the redaction is exact and not a pattern guess. */
const modelPath = z.object({ model_path: z.string() }).parse(await read("/props")).model_path;
const redact = (text: string): string =>
  text.replaceAll(JSON.stringify(modelPath).slice(1, -1), basename(modelPath));

const fixtures = here("../fixtures/");
for (const dir of ["wire", "replay"]) mkdirSync(resolve(fixtures, dir), { recursive: true });
const write = (path: string, value: unknown): void => {
  if (existsSync(path)) throw new Error(`refusing to overwrite ${path}`);
  writeFileSync(path, `${JSON.stringify(value, null, 2)}\n`);
};

const summaries: Record<string, unknown>[] = [];

/** `key` defaults to the real key; `abortAt` aborts after that many progress chars. */
async function capture(
  name: string, call: ModelCall, options: { key?: string; abortAt?: number } = {},
): Promise<GatewayResult> {
  const { key = apiKey, abortAt } = options;
  let wire: WireExchange | undefined;
  const http = recordingFetch((exchange) => { wire = exchange; });
  const recorder = new RecordingGateway(new OpenAICompatGateway({ baseUrl: BASE, apiKey: key, profile }, http));
  const controller = new AbortController();
  const result = await recorder.complete(call, {
    signal: controller.signal,
    ...(abortAt !== undefined ? { onProgress: abortAfterChars(controller, abortAt) } : {}),
  });
  const extra: Record<string, unknown> = {};
  if (abortAt !== undefined) {
    // Poll until the server reports the slot idle. This is the evidence that
    // closing the stream stopped generation, not only the client's reading.
    const began = performance.now();
    let polls = 0;
    while (await slotBusy()) {
      if (++polls > 200) throw new Error("slot still busy 10 s after abort");
      await new Promise((r) => setTimeout(r, 50));
    }
    extra["slotFreeAfterMs"] = Math.round(performance.now() - began);
    extra["busyPolls"] = polls;
  }
  if (!wire) throw new Error(`${name}: no wire exchange recorded`);
  const recorded: WireExchange = wire;
  write(resolve(fixtures, "wire", `${name}.json`), {
    ...recorded, requestBody: redact(recorded.requestBody), responseBody: redact(recorded.responseBody),
  });
  write(resolve(fixtures, "replay", `${name}.json`), {
    // No `hash`: that field names a benchmark, and a capture runs none.
    measurement: "model measurement", profileHash: profileHash(profile),
    profile, calls: recorder.calls,
  });
  const summary = {
    name, wallMs: Math.round(recorder.calls[0]!.wallMs), responseBytes: recorded.responseBody.length,
    frames: recorded.responseBody.split("\n\n").filter((f) => f.startsWith("data:")).length,
    ...(result.ok
      ? { stop: result.reply.stop, toolCalls: result.reply.calls.length, usage: result.reply.usage,
        textChars: result.reply.text.length }
      : { failure: result.failure.kind }),
    ...extra,
  };
  console.log(JSON.stringify(summary));
  summaries.push(summary);
  return result;
}

const tools = offerTools(["graph_health"]);

await capture("plain", {
  transcript: [{ from: "operator", text: "Reply with one word: ready." }], maxTokens: 1024, tools: [],
});

const askCall: ModelCall = {
  transcript: [{ from: "operator",
    text: "Check the health of the atlas graph, then report its orphan count in one sentence." }],
  maxTokens: 2048, tools,
};
const asked = await capture("tool-ask", askCall);
if (!asked.ok || asked.reply.calls.length === 0) throw new Error("tool-ask: the model did not ask for a tool");
await capture("tool-answer", {
  transcript: [...askCall.transcript,
    { from: "model", text: asked.reply.text, calls: asked.reply.calls },
    { from: "tools", results: asked.reply.calls.map((c) => runTool(c, ["graph_health"])) }],
  maxTokens: 2048, tools,
});

await capture("cancelled", {
  transcript: [{ from: "operator", text: "Count from 1 to 300, one number per line." }],
  maxTokens: 4096, tools: [],
}, { abortAt: 200 });

await capture("unauthorized", {
  transcript: [{ from: "operator", text: "Reply with one word: ready." }], maxTokens: 64, tools: [],
}, { key: "not-the-key" });

write(resolve(fixtures, "capture-summary.json"), {
  capturedOn: new Date().toISOString().slice(0, 10), profileHash: profileHash(profile), summaries,
});
