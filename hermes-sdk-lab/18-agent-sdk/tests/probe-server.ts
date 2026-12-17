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
import { stopProcesses } from "../src/cli-processes.js";
import { toStream } from "../src/gateway-server.js";
import { freshDir } from "./support.js";

type Reply = Extract<GatewayResult, { ok: true }>["reply"];

export interface ProbeServer {
  baseUrl: string;
  /** Request bodies of every model call, in order. */
  requests: { messages: { role: string; content: unknown }[] }[];
  /** Milliseconds since start at which a client dropped an unfinished reply. */
  dropped: number[];
  /** Frames written so far on never-ending replies. */
  slowFrames(): number;
  close(): Promise<void>;
}

export const toolCall = (name: string, input: Record<string, unknown>): Reply => ({
  stop: "wants_tool", text: "", calls: [{ id: `call_${name}`, name, input }],
  usage: { inputTokens: 100, outputTokens: 10 }, requestId: null,
} satisfies Reply);

export const text = (body: string): Reply => ({
  stop: "completed", text: body, calls: [], usage: { inputTokens: 120, outputTokens: 20 }, requestId: null,
} satisfies Reply);

/** The SDK's CLI calls the model itself, so the runner's gateway must never be used. */
export const UNUSED_GATEWAY = { complete: () => Promise.reject(new Error("the SDK loop must not use the gateway")) };

export const sleep = (ms: number): Promise<void> => new Promise((r) => setTimeout(r, ms));

/**
 * Fresh job folders that are cleaned up after each test: any CLI process
 * still running in one is stopped, because the probes show it may outlive
 * the job.
 */
export function jobFolders() {
  const made: string[] = [];
  return {
    make: (): string => { const dir = freshDir(); made.push(dir); return dir; },
    stopAll: (): void => { for (const dir of made.splice(0)) stopProcesses(dir); },
  };
}

export async function startProbeServer(script: (Reply | null)[]): Promise<ProbeServer> {
  const start = Date.now();
  const requests: ProbeServer["requests"] = [];
  const dropped: number[] = [];
  let slowFrames = 0;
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
      const tick = setInterval(() => { res.write(`data: ${JSON.stringify(frame)}\n\n`); slowFrames++; }, 100);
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
    slowFrames: () => slowFrames,
    close: () => new Promise((resolve) => { server.closeAllConnections(); server.close(() => resolve()); }),
  };
}
