/**
 * One live benchmark-v1 series through the Qwen Code SDK (lesson 0030).
 *
 * The same runner, tasks, graders, n and k as lesson 0029's series, so the
 * series file passes to lab 16's live gate unchanged. What differs is where
 * the numbers come from: lab 17 counted calls at the port, and this runner
 * counts them on the wire, through the recording proxy. The trace's own
 * reply lines are kept beside them, so a call the SDK never reported shows
 * up as a difference.
 */
import { existsSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { ModelProfileSchema, type ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import { writeAtomic } from "../../14-reliability/src/landing.js";
import { PRICES } from "../../14-reliability/src/prices.js";
import { benchmarkHash } from "../../16-benchmark/src/benchmark.js";
import { loadGoldenTasks } from "../../16-benchmark/src/golden-task.js";
import { readEvents, runOnce } from "../../16-benchmark/src/runner.js";
import { runTrials } from "../../16-benchmark/src/trials.js";
import type { GpuMeter } from "../../17-local-gateway/src/gpu-meter.js";
import { BENCHMARK_V1_HASH } from "../../17-local-gateway/src/live-trials.js";
import { profileHash } from "../../17-local-gateway/src/profile.js";
import { LOOP_NAME, type QueryFn, sdkLoop } from "./sdk-loop.js";
import { startWireProxy } from "./wire-proxy.js";

/** The SDK loop never calls the runner's gateway; this one says so if it ever does. */
const NO_GATEWAY = { complete: () => Promise.reject(new Error("the SDK loop calls the model over HTTP, not through the port")) };

export async function runSdkSeries(o: {
  taskFile: string; root: string; profile: ModelProfile; query: QueryFn;
  /** llama-server's origin, for example http://127.0.0.1:8081. */
  upstream: string; apiKey: string;
  /** A fresh folder for each job's CLI home, outside the repository. */
  home: () => string;
  gpu?: GpuMeter;
  preflight?: () => Promise<void>;
}) {
  const profile = ModelProfileSchema.parse(o.profile);
  if (profile.sampling.temperature !== 0) throw new Error("benchmark runs require temperature zero");
  const loaded = loadGoldenTasks(o.taskFile);
  if (!loaded.ok) throw new Error(loaded.reason);
  const hash = benchmarkHash(o.taskFile);
  if (hash !== BENCHMARK_V1_HASH) throw new Error("benchmark_changed");
  if (existsSync(o.root)) throw new Error("live output directory already exists; preserve the previous evidence");
  await o.preflight?.();
  mkdirSync(join(o.root, "recordings"), { recursive: true });
  const metadata = { measurement: "model measurement" as const, loop: LOOP_NAME, hash, profile, profileHash: profileHash(profile) };
  writeAtomic(join(o.root, "profile.json"), `${JSON.stringify(metadata, null, 2)}\n`);

  const proxy = await startWireProxy({ upstream: o.upstream, profile, ...(o.gpu ? { gpu: o.gpu } : {}) });
  const loop = sdkLoop({ query: o.query, profile, baseUrl: proxy.baseUrl, apiKey: o.apiKey, home: o.home });
  const measurements: {
    task: string; seed: number; wireCalls: number; traceReplies: number; protocolValid: number;
    wireTokens: number; traceTokens: number; firstRequestBytes: number | null;
    wallMs: number; gpuSeconds: number | null; recording: string;
  }[] = [];
  try {
    const card = await runTrials(loaded.tasks, o.taskFile, o.root, loop, PRICES.local, {
      n: 20, k: 4,
      trialRunner: async (task, seed, root) => {
        const run = `${task.id}-s${seed}`;
        const from = proxy.calls.length;
        const began = performance.now();
        const score = await runOnce(task, NO_GATEWAY, run, root, loop, PRICES.local);
        const wallMs = performance.now() - began;
        const calls = proxy.calls.slice(from);
        const events = existsSync(join(root, "traces", `${run}.jsonl`)) ? readEvents(join(root, "traces", `${run}.jsonl`)) : [];
        const replies = events.flatMap((e) => (e.kind === "reply" ? [e] : []));
        const recording = `recordings/${run}.json`;
        writeAtomic(join(root, recording), `${JSON.stringify({ ...metadata, calls }, null, 2)}\n`);
        measurements.push({
          task: task.id, seed, wireCalls: calls.length, traceReplies: replies.length,
          // Every call on the wire is in the denominator, including failed requests.
          protocolValid: calls.filter((c) => c.result.ok).length,
          wireTokens: calls.reduce((sum, c) => sum + (c.result.ok ? c.result.reply.usage.inputTokens + c.result.reply.usage.outputTokens : 0), 0),
          traceTokens: replies.reduce((sum, r) => sum + r.inputTokens + r.outputTokens, 0),
          firstRequestBytes: calls[0] ? JSON.stringify(calls[0].request).length : null,
          wallMs,
          gpuSeconds: calls.length > 0 && calls.every((c) => c.gpuSeconds !== null) ? calls.reduce((sum, c) => sum + (c.gpuSeconds ?? 0), 0) : null,
          recording,
        });
        writeAtomic(join(root, "measurements.json"), `${JSON.stringify({ ...metadata, trials: measurements }, null, 2)}\n`);
        return { seed, variant: recording, pass: score.pass, failed: score.grades.filter((g) => !g.pass).map((g) => g.grader) };
      },
    });
    const series = {
      measurement: "model measurement" as const, hash, profileHash: metadata.profileHash, card,
      protocol: {
        valid: measurements.reduce((sum, t) => sum + t.protocolValid, 0),
        total: measurements.reduce((sum, t) => sum + t.wireCalls, 0),
      },
    };
    writeAtomic(join(o.root, "series.json"), `${JSON.stringify(series, null, 2)}\n`);
    return { ...metadata, card, measurements, series };
  } finally {
    await proxy.close();
  }
}
