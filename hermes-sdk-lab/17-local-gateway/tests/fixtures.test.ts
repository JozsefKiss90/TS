/**
 * Lesson 0028: the REAL llama-server bytes, captured by `pnpm capture` on
 * 2026-12-16 (b13070-b40e0def7, Qwen3.8-27B UD-Q4_K_M), replayed offline.
 *
 * The expected values come from the port-level recording that was written
 * during the same live run, not from re-running the parser here. If the
 * adapter's parse changes, the two disagree and this file fails.
 */
import { readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
import type { ModelCall } from "../../07-tool-loop/src/gateway.js";
import { OpenAICompatGateway } from "../src/openai-compat-gateway.js";
import { RecordingSchema, ReplayGateway } from "../src/recording-gateway.js";
import { recordingFetch, type WireExchange } from "../src/wire-recorder.js";

const fixture = (path: string): unknown =>
  JSON.parse(readFileSync(new URL(`../fixtures/${path}`, import.meta.url), "utf8"));
const wireOf = (name: string) => fixture(`wire/${name}.json`) as WireExchange;
const recordingOf = (name: string) => RecordingSchema.parse(fixture(`replay/${name}.json`));

/** Serve the captured bytes in small pieces, the way a socket delivers them. */
function serve(wire: WireExchange): typeof fetch {
  const bytes = new TextEncoder().encode(wire.responseBody);
  return vi.fn<typeof fetch>(async () => new Response(new ReadableStream({
    start(controller) {
      for (let at = 0; at < bytes.length; at += 512) controller.enqueue(bytes.slice(at, at + 512));
      controller.close();
    },
  }), { status: wire.status, headers: wire.contentType ? { "content-type": wire.contentType } : {} }));
}

function replayThroughAdapter(name: string, abortAfterChars?: number) {
  const recording = recordingOf(name);
  const http = serve(wireOf(name));
  const gateway = new OpenAICompatGateway({
    baseUrl: "http://127.0.0.1:8081/v1", apiKey: "offline", profile: recording.profile,
  }, http);
  const controller = new AbortController();
  let seen = 0;
  const call = recording.calls[0]!.call as ModelCall;
  const result = gateway.complete(call, {
    signal: controller.signal,
    onProgress: (p) => {
      if (p.kind !== "text" || abortAfterChars === undefined) return;
      seen += p.chars;
      if (seen >= abortAfterChars) controller.abort();
    },
  });
  return { result, expected: recording.calls[0]!.result, http };
}

describe("real llama-server bytes, replayed through the adapter", () => {
  it.each(["plain", "tool-ask", "tool-answer", "unauthorized"])("%s gives the recorded result", async (name) => {
    const { result, expected } = replayThroughAdapter(name);
    expect(await result).toEqual(expected);
  });

  it("cancelled: an abort during reasoning keeps no partial text", async () => {
    const { result, expected } = replayThroughAdapter("cancelled", 200);
    expect(await result).toEqual(expected);
    expect(expected).toEqual({ ok: false, failure: { kind: "aborted", partialText: "" } });
  });

  it("sends the same request body the live run sent", async () => {
    const { result, http } = replayThroughAdapter("tool-ask");
    await result;
    const sent = JSON.parse(String(vi.mocked(http).mock.calls[0]![1]!.body));
    expect(sent).toEqual(JSON.parse(wireOf("tool-ask").requestBody));
  });
});

describe("the recordings replay at the port", () => {
  it("answers the recorded request and refuses a changed one", async () => {
    const recording = recordingOf("tool-ask");
    const call = recording.calls[0]!.call as ModelCall;
    expect(await ReplayGateway.fromRecording(fixture("replay/tool-ask.json")).complete(call))
      .toEqual(recording.calls[0]!.result);
    const changed = { ...call, maxTokens: call.maxTokens + 1 };
    await expect(ReplayGateway.fromRecording(fixture("replay/tool-ask.json")).complete(changed))
      .rejects.toThrow("recording request mismatch");
  });
});

describe("the wire recorder", () => {
  it("marks a stream the gateway read to [DONE] as complete", async () => {
    let saved: WireExchange | undefined;
    const http = recordingFetch((w) => { saved = w; }, serve(wireOf("plain")));
    const recording = recordingOf("plain");
    await new OpenAICompatGateway({
      baseUrl: "http://127.0.0.1:8081/v1", apiKey: "offline", profile: recording.profile,
    }, http).complete(recording.calls[0]!.call as ModelCall);
    expect(saved?.complete).toBe(true);
  });
});
