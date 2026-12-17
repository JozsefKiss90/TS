import { createServer, type Server } from "node:http";
import { readFileSync } from "node:fs";
import { afterEach, describe, expect, it } from "vitest";
import { startWireProxy, type WireProxy } from "../src/wire-proxy.js";
import { PROFILE } from "./support.js";

/** A captured llama-server exchange from lesson 0028 (b13070, Qwen3.8-27B). */
const TOOL_ASK = JSON.parse(readFileSync(new URL("../../17-local-gateway/fixtures/wire/tool-ask.json", import.meta.url), "utf8")) as {
  requestBody: string; responseBody: string; contentType: string;
};

/** An upstream that answers every POST with one canned body and keeps what it received. */
async function upstream(body: string, contentType = "text/event-stream"): Promise<{ origin: string; received: string[]; server: Server }> {
  const received: string[] = [];
  const server = createServer((req, res) => {
    let raw = "";
    req.on("data", (d: Buffer) => (raw += d.toString("utf8")));
    req.on("end", () => {
      received.push(`${req.method} ${req.url} ${raw}`);
      res.writeHead(200, { "content-type": req.method === "GET" ? "application/json" : contentType });
      res.end(req.method === "GET" ? "{\"ok\":true}" : body);
    });
  });
  await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
  return { origin: `http://127.0.0.1:${(server.address() as { port: number }).port}`, received, server };
}

const open: { proxy?: WireProxy; server?: Server }[] = [];
afterEach(async () => {
  for (const o of open.splice(0)) {
    await o.proxy?.close();
    if (o.server !== undefined) await new Promise((r) => o.server!.close(r));
  }
});

describe("the recording wire proxy", () => {
  it("forwards a chat call byte for byte and judges the reply with lab 17's parser", async () => {
    const up = await upstream(TOOL_ASK.responseBody);
    const proxy = await startWireProxy({ upstream: up.origin, profile: PROFILE });
    open.push({ proxy, server: up.server });
    const response = await fetch(`${proxy.baseUrl}/chat/completions`, {
      method: "POST", headers: { "content-type": "application/json", authorization: "Bearer k" }, body: TOOL_ASK.requestBody,
    });
    expect(await response.text()).toBe(TOOL_ASK.responseBody);
    expect(up.received).toEqual([`POST /v1/chat/completions ${TOOL_ASK.requestBody}`]);
    expect(proxy.calls).toHaveLength(1);
    const result = proxy.calls[0]!.result;
    expect(result.ok && result.reply.stop).toBe("wants_tool");
    expect(result.ok && result.reply.usage).toEqual({ inputTokens: 354, outputTokens: 70 });
  });

  it("forwards a broken stream unchanged and records it as a protocol failure", async () => {
    const truncated = TOOL_ASK.responseBody.slice(0, TOOL_ASK.responseBody.indexOf("\"usage\""));
    const up = await upstream(truncated);
    const proxy = await startWireProxy({ upstream: up.origin, profile: PROFILE });
    open.push({ proxy, server: up.server });
    const response = await fetch(`${proxy.baseUrl}/chat/completions`, { method: "POST", body: TOOL_ASK.requestBody });
    expect(await response.text()).toBe(truncated);
    expect(proxy.calls[0]!.result.ok).toBe(false);
  });

  it("records a call whose upstream is unreachable, answers 502, and stops the GPU meter", async () => {
    const closed = await upstream("");
    await new Promise((r) => closed.server.close(r));
    let started = 0, stopped = 0;
    const gpu = { start: () => { started++; return () => { stopped++; return { gpuSeconds: 0 }; }; } };
    const proxy = await startWireProxy({ upstream: closed.origin, profile: PROFILE, gpu: gpu as never });
    open.push({ proxy });
    const response = await fetch(`${proxy.baseUrl}/chat/completions`, { method: "POST", body: TOOL_ASK.requestBody });
    expect(response.status).toBe(502);
    expect([started, stopped]).toEqual([1, 1]);
    expect(proxy.calls).toHaveLength(1);
    expect(proxy.calls[0]!.status).toBe(502);
    const result = proxy.calls[0]!.result;
    expect(!result.ok && result.failure.kind).toBe("transport");
  });

  it("passes other requests through and records only model calls", async () => {
    const up = await upstream("");
    const proxy = await startWireProxy({ upstream: up.origin, profile: PROFILE });
    open.push({ proxy, server: up.server });
    const response = await fetch(new URL("/props", proxy.baseUrl));
    expect(await response.json()).toEqual({ ok: true });
    expect(up.received).toEqual(["GET /props "]);
    expect(proxy.calls).toHaveLength(0);
  });
});
