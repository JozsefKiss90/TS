import { readFileSync } from "node:fs";
import { performance } from "node:perf_hooks";

export interface GpuMeasurement {
  gpuSeconds: number | null;
  gpuSamples: number;
}

export interface GpuMeter {
  start(): () => GpuMeasurement;
}

/**
 * Integrate device-wide busy percentage over time (trapezoidal sampling).
 * This is a sampled estimate, not a per-process hardware counter. Other GPU
 * users, including the desktop, contribute. Missing samples invalidate it.
 */
export function sampledGpuMeter(
  readBusy: () => number,
  { now = () => performance.now(), intervalMs = 100 }: { now?: () => number; intervalMs?: number } = {},
): GpuMeter {
  if (!Number.isFinite(intervalMs) || intervalMs <= 0) throw new Error("invalid GPU sampling interval");
  return {
    start() {
      let seconds = 0, samples = 0, valid = true, previous: { at: number; busy: number } | undefined;
      const sample = (): void => {
        const at = now();
        try {
          const busy = readBusy();
          if (!Number.isFinite(busy) || busy < 0 || busy > 100) throw new Error("invalid GPU busy percentage");
          samples++;
          if (previous) seconds += (at - previous.at) / 1000 * (previous.busy + busy) / 200;
          previous = { at, busy };
        } catch { valid = false; }
      };
      sample();
      const timer = setInterval(sample, intervalMs);
      timer.unref();
      let result: GpuMeasurement | undefined;
      return () => {
        if (result) return result;
        clearInterval(timer);
        sample();
        result = { gpuSeconds: valid && samples >= 2 ? seconds : null, gpuSamples: samples };
        return result;
      };
    },
  };
}

/** Opt-in sysfs path, e.g. /sys/bus/pci/devices/0000:03:00.0/gpu_busy_percent. */
export function sysfsGpuMeter(path: string): GpuMeter {
  return sampledGpuMeter(() => {
    const text = readFileSync(path, "utf8").trim();
    if (!/^\d+$/.test(text)) throw new Error("invalid GPU busy sample");
    return Number(text);
  });
}
