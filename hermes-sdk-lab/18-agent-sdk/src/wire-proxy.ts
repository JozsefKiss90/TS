/**
 * The recording wire proxy (lesson 0030).
 *
 * The SDK's CLI calls the model itself, so lab 17's RecordingGateway never
 * sees a call. The proxy sits on the wire instead: the CLI's base URL
 * points here, and every request goes on to llama-server unchanged.
 *
 * Each model call is kept with its request, wall time, sampled GPU time,
 * and a verdict from lab 17's own stream parser. That gives the SDK run
 * the same protocol validity and token counts as the hand-written loop,
 * and it counts calls the SDK's messages never report.
 *
 * The proxy buffers each reply before it answers the CLI, so the CLI sees
 * no streaming. Wall time per call is unchanged; time to first token is not
 * measured.
 */
import { createServer, type IncomingMessage } from "node:http";
import { performance } from "node:perf_hooks";
import type { GatewayResult, ModelCall } from "../../07-tool-loop/src/gateway.js";
import type { ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import type { GpuMeter } from "../../17-local-gateway/src/gpu-meter.js";
import { OpenAICompatGateway } from "../../17-local-gateway/src/openai-compat-gateway.js";

export interface ProxiedCall {
  /** The request body as the CLI sent it, parsed. */
  request: unknown;
  status: number;
  wallMs: number;
  gpuSeconds: number | null;
  /** Lab 17's verdict on the reply bytes. Not ok means a protocol failure. */
  result: GatewayResult;
}

export interface WireProxy {
  /** Give this to the CLI as its OpenAI base URL. */
  baseUrl: string;
  calls: ProxiedCall[];
  close(): Promise<void>;
}

const read = (req: IncomingMessage): Promise<Buffer> => new Promise((resolve, reject) => {
  const parts: Buffer[] = [];
  req.on("data", (d: Buffer) => parts.push(d));
  req.on("end", () => resolve(Buffer.concat(parts)));
  req.on("error", reject);
});

/** Lab 17's parser checks tool names against the call, so the call lists the request's tools. */
function callFrom(request: unknown): ModelCall {
  const tools = (request as { tools?: { function?: { name?: unknown } }[] } | null)?.tools ?? [];
  return {
    transcript: [], maxTokens: 1,
    tools: tools.flatMap((t) => typeof t.function?.name === "string"
      ? [{ name: t.function.name, description: "", inputSchema: { type: "object" as const, properties: {}, required: [] } }]
      : []),
  };
}

/** Lab 17's gateway, fed the recorded bytes instead of the network. */
async function judge(profile: ModelProfile, request: unknown, status: number, contentType: string, body: Buffer): Promise<GatewayResult> {
  const replay: typeof fetch = () => Promise.resolve(new Response(new Uint8Array(body), { status, headers: { "content-type": contentType } }));
  return new OpenAICompatGateway({ baseUrl: "http://127.0.0.1/v1", apiKey: "unused", profile }, replay).complete(callFrom(request));
}

export async function startWireProxy(o: { upstream: string; profile: ModelProfile; gpu?: GpuMeter }): Promise<WireProxy> {
  const calls: ProxiedCall[] = [];
  const server = createServer((req, res) => {
    void (async () => {
      const body = await read(req);
      const headers = new Headers();
      for (const [name, value] of Object.entries(req.headers)) {
        if (typeof value === "string" && !["host", "content-length", "connection"].includes(name)) headers.set(name, value);
      }
      const model = req.method === "POST" && (req.url ?? "").endsWith("/chat/completions");
      let request: unknown = null;
      if (model) {
        try { request = JSON.parse(body.toString("utf8")); } catch { /* kept as null; the verdict still stands */ }
      }
      const began = performance.now();
      const stopGpu = model ? o.gpu?.start() : undefined;
      let upstream: Response;
      let reply: Buffer;
      try {
        upstream = await fetch(new URL(req.url ?? "/", o.upstream), {
          method: req.method ?? "GET", headers, redirect: "error",
          ...(body.length > 0 ? { body: new Uint8Array(body) } : {}),
        });
        reply = Buffer.from(await upstream.arrayBuffer());
      } catch (error: unknown) {
        // A transport failure is still a call on the wire: it counts in the
        // protocol denominator as an invalid reply, and the meter stops.
        const gpu = stopGpu?.();
        if (model) {
          calls.push({
            request, status: 502, wallMs: performance.now() - began, gpuSeconds: gpu?.gpuSeconds ?? null,
            result: { ok: false, failure: { kind: "transport", detail: String(error) } },
          });
        }
        throw error;
      }
      const wallMs = performance.now() - began;
      const gpu = stopGpu?.();
      const contentType = upstream.headers.get("content-type") ?? "application/octet-stream";
      if (model) {
        calls.push({ request, status: upstream.status, wallMs, gpuSeconds: gpu?.gpuSeconds ?? null, result: await judge(o.profile, request, upstream.status, contentType, reply) });
      }
      res.writeHead(upstream.status, { "content-type": contentType });
      res.end(reply);
    })().catch((error: unknown) => {
      res.writeHead(502, { "content-type": "text/plain" });
      res.end(`wire proxy: ${String(error)}`);
    });
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const port = (server.address() as { port: number }).port;
  return {
    baseUrl: `http://127.0.0.1:${port}/v1`,
    calls,
    close: () => new Promise((resolve) => { server.closeAllConnections(); server.close(() => resolve()); }),
  };
}
