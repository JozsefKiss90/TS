import { existsSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import type { ModelGateway } from "../../07-tool-loop/src/gateway.js";
import { ModelProfileSchema, type ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import { writeAtomic } from "../../14-reliability/src/landing.js";
import { PRICES } from "../../14-reliability/src/prices.js";
import { benchmarkHash } from "../../16-benchmark/src/benchmark.js";
import { loadGoldenTasks } from "../../16-benchmark/src/golden-task.js";
import type { NamedLoop } from "../../16-benchmark/src/loop.js";
import { runOnce } from "../../16-benchmark/src/runner.js";
import { runTrials } from "../../16-benchmark/src/trials.js";
import { profileHash } from "./profile.js";
import { RecordingGateway } from "./recording-gateway.js";
import type { GpuMeter } from "./gpu-meter.js";

export const BENCHMARK_V1_HASH = "sha256:22a1ae48ac33a776a205f705783587144f0284a5eccbb3c6c4b4046020f218a6";

/** Explicit entry point; no live work at module import and no parallel requests. */
export async function runLiveTrials(o: {
  taskFile: string; root: string; loop: NamedLoop; profile: ModelProfile;
  gateway: (profile: ModelProfile) => ModelGateway;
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
  mkdirSync(o.root, { recursive: true });
  const metadata = { measurement: "model measurement", hash, profile, profileHash: profileHash(profile) };
  writeAtomic(join(o.root, "profile.json"), `${JSON.stringify(metadata, null, 2)}\n`);
  const measurements: {
    task: string; seed: number; calls: number; protocolValid: number; tokens: number;
    wallMs: number; gpuSeconds: number | null; recording: string;
    gpuMeasurement: "sampled_device_busy" | null;
    unreportedUsageCalls: number;
  }[] = [];
  const card = await runTrials(loaded.tasks, o.taskFile, o.root, o.loop, PRICES.local, {
    n: 20, k: 4,
    trialRunner: async (task, seed, root) => {
      const run = `${task.id}-s${seed}`;
      let recorded: RecordingGateway | undefined;
      const measuredLoop: NamedLoop = {
        name: o.loop.name,
        run: (spec, gateway, options) => {
          options.trace?.append({ kind: "model_profile", at: Date.now(), profile });
          recorded = new RecordingGateway(gateway, options.trace, o.gpu);
          return o.loop.run(spec, recorded, options);
        },
      };
      const began = performance.now();
      const score = await runOnce(task, o.gateway(profile), run, root, measuredLoop, PRICES.local);
      const calls = recorded?.calls ?? [];
      const recording = `recordings/${run}.json`;
      mkdirSync(join(root, "recordings"), { recursive: true });
      writeAtomic(join(root, recording), `${JSON.stringify({ ...metadata, calls }, null, 2)}\n`);
      measurements.push({
        task: task.id, seed, calls: calls.length,
        // Every invocation is in the denominator, including failed requests.
        protocolValid: calls.filter((c) => c.result.ok).length,
        tokens: calls.reduce((sum, c) => sum + (c.result.ok
          ? c.result.reply.usage.inputTokens + c.result.reply.usage.outputTokens : 0), 0),
        wallMs: performance.now() - began,
        gpuSeconds: calls.length > 0 && calls.every((c) => c.gpuSeconds !== null)
          ? calls.reduce((sum, c) => sum + (c.gpuSeconds ?? 0), 0) : null,
        gpuMeasurement: o.gpu ? "sampled_device_busy" : null,
        unreportedUsageCalls: calls.filter((c) => !c.result.ok).length,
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
      total: measurements.reduce((sum, t) => sum + t.calls, 0),
    },
  };
  writeAtomic(join(o.root, "series.json"), `${JSON.stringify(series, null, 2)}\n`);
  return { ...metadata, card, measurements };
}
