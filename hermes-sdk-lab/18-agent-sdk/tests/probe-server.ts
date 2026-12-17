/**
 * A scripted OpenAI-compatible model server for lesson 0031's probes.
 *
 * It answers POST /v1/chat/completions from a script, in llama-server's
 * stream shape (lab 18's `toStream`), and keeps what the probes measure:
 * every request body, and when a client dropped a reply before its end.
 * A `null` step streams one token every 100 ms and never finishes, which
 * stands in for a long generation.
 */
import { createServer } from "node:http";
import type { GatewayResult } from "../../07-tool-loop/src/gateway.js";
import { toStream } from "../src/gateway-server.js";

type Reply = Extract<GatewayResult, { ok: true }>["reply"];

export interface ProbeServer {
  baseUrl: string;
  /** Request bodies of every model call, in order. */
  requests: { messages: { role: string; content: unknown }[] }[];
  /** Milliseconds since start at which a client dropped an unfinished reply. */
  dropped: number[];
  close(): Promise<void>;
}

export const toolCall = (name: string, input: unknown): Reply => ({
  stop: "wants_tool", text: "", calls: [{ id: `call_${name}`, name, input }],
  usage: { inputTokens: 100, outputTokens: 10 }, requestId: null,
} as Reply);

export const text = (body: string): Reply => ({
  stop: "completed", text: body, calls: [], usage: { inputTokens: 120, outputTokens: 20 }, requestId: null,
} as Reply);

export async function startProbeServer(script: (Reply | null)[]): Promise<ProbeServer> {
  const start = Date.now();
  const requests: ProbeServer["requests"] = [];
  const dropped: number[] = [];
  const server = createServer((req, res) => {
    const parts: Buffer[] = [];
    req.on("data", (d: Buffer) => parts.push(d));
    req.on("end", () => {
      // The CLI also asks GET /v1/models and GET /props; those are not model calls.
      if (req.method !== "POST") {
        res.writeHead(404);
        res.end();
        return;
      }
      const step = script[Math.min(requests.length, script.length - 1)];
      requests.push(JSON.parse(Buffer.concat(parts).toString("utf8")));
      res.writeHead(200, { "content-type": "text/event-stream" });
      if (step !== null && step !== undefined) {
        res.end(toStream({ ok: true, reply: step }, `probe-${requests.length}`));
        return;
      }
      const frame = { id: "slow", object: "chat.completion.chunk", created: 0, model: "probe", choices: [{ index: 0, delta: { role: "assistant", content: "a" }, finish_reason: null }] };
      const tick = setInterval(() => res.write(`data: ${JSON.stringify(frame)}\n\n`), 100);
      res.on("close", () => {
        clearInterval(tick);
        if (!res.writableEnded) dropped.push(Date.now() - start);
      });
    });
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  return {
    baseUrl: `http://127.0.0.1:${(server.address() as { port: number }).port}/v1`,
    requests,
    dropped,
    close: () => new Promise((resolve) => { server.closeAllConnections(); server.close(() => resolve()); }),
  };
}
