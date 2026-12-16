import { afterEach, expect, it, vi } from "vitest";
import { sampledGpuMeter } from "../src/gpu-meter.js";
import { RecordingGateway } from "../src/recording-gateway.js";

afterEach(() => vi.useRealTimers());

it("integrates percentage-time, not wall time, and stops its timer", () => {
  vi.useFakeTimers();
  let busy = 50;
  const read = vi.fn(() => busy);
  const meter = sampledGpuMeter(read, { now: () => Date.now(), intervalMs: 100 });
  const stop = meter.start();
  vi.advanceTimersByTime(1000);
  busy = 50;
  const result = stop();
  expect(result.gpuSeconds).toBeCloseTo(0.5);
  expect(result.gpuSamples).toBe(12);
  expect(stop()).toBe(result);
  vi.advanceTimersByTime(1000);
  expect(read).toHaveBeenCalledTimes(12);
});

it("reports unknown, not zero, when a sample is missing or invalid", () => {
  vi.useFakeTimers();
  const read = vi.fn().mockReturnValueOnce(50).mockImplementationOnce(() => { throw new Error("missing sysfs"); })
    .mockReturnValue(50);
  const stop = sampledGpuMeter(read, { now: () => Date.now() }).start();
  vi.advanceTimersByTime(100);
  expect(stop().gpuSeconds).toBeNull();
  expect(sampledGpuMeter(() => 101).start()().gpuSeconds).toBeNull();
});

it("stops GPU instrumentation even when a gateway throws", async () => {
  const stop = vi.fn(() => ({ gpuSeconds: 0, gpuSamples: 2 }));
  const gateway = new RecordingGateway({ complete: async () => { throw new Error("fault"); } },
    undefined, { start: () => stop });
  await expect(gateway.complete({ transcript: [], maxTokens: 1, tools: [] })).rejects.toThrow("fault");
  expect(stop).toHaveBeenCalledOnce();
});
