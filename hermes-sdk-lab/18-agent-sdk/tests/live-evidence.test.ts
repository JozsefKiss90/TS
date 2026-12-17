/**
 * Lesson 0030's evidence: one live benchmark-v1 series through the Qwen Code
 * SDK on the pinned profile, committed as scores, measurements and per-call
 * token usage only. The recordings, traces and artifacts stay outside the
 * repo (they hold prompts and model output).
 *
 * The comparison is with lesson 0029's series 1 through lab 12's loop, on
 * the same profile and benchmark.
 */
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { gate, LiveBaselineSchema, LiveSeriesSchema } from "../../16-benchmark/src/live-baseline.js";
import { BENCHMARK_V1_HASH } from "../../17-local-gateway/src/live-trials.js";
import { profileHash } from "../../17-local-gateway/src/profile.js";
import { PROFILE } from "./support.js";

const read = (path: string): unknown => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const series = LiveSeriesSchema.parse(read("../evidence/2026-12-17/series-1.json"));
const sdk = read("../evidence/2026-12-17/measurements-1.json") as {
  loop: string; trials: { task: string; wireCalls: number; traceReplies: number; protocolValid: number; wireTokens: number; traceTokens: number }[];
};
const lab12 = read("../../17-local-gateway/evidence/2026-12-16/measurements-1.json") as { trials: { task: string; tokens: number }[] };
const tokensOf = (trials: { task: string }[], task: string, f: (t: never) => number): number[] =>
  trials.filter((t) => t.task === task).map((t) => f(t as never));

describe("lesson 0030 live evidence", () => {
  it("ran the frozen benchmark on the pinned profile, through the SDK loop", () => {
    expect(series.hash).toBe(BENCHMARK_V1_HASH);
    expect(series.profileHash).toBe(profileHash(PROFILE));
    expect(sdk.loop).toBe("qwen-sdk");
  });

  it("every call on the wire parsed and has a reply line in its trace", () => {
    expect(series.protocol).toEqual({ valid: 140, total: 140 });
    for (const t of sdk.trials) {
      expect([t.wireCalls, t.wireTokens]).toEqual([t.traceReplies, t.traceTokens]);
    }
  });

  it("the live gate refuses the series, on grounded-audit's two new failing graders", () => {
    const baseline = LiveBaselineSchema.parse(read("../../16-benchmark/baselines/benchmark-v1.live-qwen38.json"));
    expect(gate(baseline, series)).toEqual({
      ok: false,
      reasons: ["new_failure:grounded-audit:ends_as_expected", "new_failure:grounded-audit:within_ceiling"],
    });
  });

  it("grounded-audit went over its 2,000-token ceiling in every trial, and lab 12 never did", () => {
    expect(tokensOf(sdk.trials, "grounded-audit", (t: { wireTokens: number }) => t.wireTokens).every((n) => n > 2000)).toBe(true);
    expect(tokensOf(lab12.trials, "grounded-audit", (t: { tokens: number }) => t.tokens).every((n) => n <= 2000)).toBe(true);
  });

  it("each task cost the SDK loop about twice lab 12's tokens", () => {
    for (const task of ["audit", "held-audit", "capped-audit", "grounded-audit"]) {
      const ours = tokensOf(sdk.trials, task, (t: { wireTokens: number }) => t.wireTokens).reduce((a, b) => a + b, 0);
      const theirs = tokensOf(lab12.trials, task, (t: { tokens: number }) => t.tokens).reduce((a, b) => a + b, 0);
      expect(ours / theirs).toBeGreaterThan(1.7);
      expect(ours / theirs).toBeLessThan(2.3);
    }
  });

  describe("per-call usage, read from the recordings", () => {
    type Trials = { task: string; seed: number; calls: [number, number][] }[];
    const usage = read("../evidence/2026-12-17/call-usage-1.json") as { sdk: { trials: Trials }; lab12: { trials: Trials } };
    const sum = (calls: [number, number][]): number => calls.reduce((a, [i, o]) => a + i + o, 0);

    it("sums to the committed per-trial totals of both series", () => {
      for (const t of sdk.trials as unknown as { task: string; seed: number; wireTokens: number }[]) {
        const u = usage.sdk.trials.find((x) => x.task === t.task && x.seed === t.seed);
        expect(u && sum(u.calls)).toBe(t.wireTokens);
      }
      for (const t of lab12.trials as unknown as { task: string; seed: number; tokens: number }[]) {
        const u = usage.lab12.trials.find((x) => x.task === t.task && x.seed === t.seed);
        expect(u && sum(u.calls)).toBe(t.tokens);
      }
    });

    it("the first grounded-audit call costs the SDK about 870 input tokens, against lab 12's 390", () => {
      const first = (trials: Trials): number[] =>
        trials.filter((t) => t.task === "grounded-audit").map((t) => t.calls[0]![0]);
      expect(first(usage.sdk.trials)[0]).toBe(871);
      expect(first(usage.lab12.trials)[0]).toBe(390);
      expect(first(usage.sdk.trials).every((n) => n >= 867 && n <= 873)).toBe(true);
      expect(first(usage.lab12.trials).every((n) => n === 390)).toBe(true);
    });
  });
});
