/**
 * ADR 0006's exit check (lesson 0031): the route Hermes keeps passes the
 * live benchmark's own gate, and the SDK route does not.
 *
 * Phase 5's exit criterion asks this of the adopted route and forbids the
 * fake baseline as the judge. Both routes ran the same frozen benchmark on
 * the same pinned profile; only the loop differs.
 */
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { gate, LiveBaselineSchema, LiveSeriesSchema } from "../../16-benchmark/src/live-baseline.js";

const read = (path: string): unknown => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const baseline = LiveBaselineSchema.parse(read("../../16-benchmark/baselines/benchmark-v1.live-qwen38.json"));
const series = (path: string) => LiveSeriesSchema.parse(read(path));

describe("ADR 0006: the kept route against the live gate", () => {
  it("lab 12's loop passes in all three live series of lesson 0029", () => {
    for (const n of [1, 2, 3]) {
      expect(gate(baseline, series(`../../17-local-gateway/evidence/2026-12-16/series-${n}.json`))).toEqual({ ok: true, reasons: [] });
    }
  });

  it("the SDK loop's live series of lesson 0030 is refused, on the same profile and benchmark", () => {
    const sdk = series("../evidence/2026-12-17/series-1.json");
    const kept = series("../../17-local-gateway/evidence/2026-12-16/series-1.json");
    expect([sdk.hash, sdk.profileHash]).toEqual([kept.hash, kept.profileHash]);
    expect(gate(baseline, sdk).ok).toBe(false);
  });
});
