/**
 * Lesson 0029's evidence: three live series of benchmark-v1 on the pinned
 * Qwen profile, committed as scores and measurements only. The recordings and
 * wire files stay outside the repo (they hold prompts and model output).
 */
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import type { Seen } from "../../16-benchmark/src/graders.js";
import { GRADERS } from "../../16-benchmark/src/graders.js";
import { gate, LiveBaselineSchema, LiveSeriesSchema, wilson, type LiveSeries } from "../../16-benchmark/src/live-baseline.js";
import { passHatK } from "../../16-benchmark/src/trials.js";
import { profileHash } from "../src/profile.js";
import { BENCHMARK_V1_HASH } from "../src/live-trials.js";

const read = (path: string): unknown => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const series = [1, 2, 3].map((i) => LiveSeriesSchema.parse(read(`../evidence/2026-12-16/series-${i}.json`)));
const profile = read("../profiles/local-qwen38.json");

/** ADR 0005's rule, built from series 1 without accepting the ADR or writing a baseline. */
function ruleFrom(first: LiveSeries, newFailureFrequency: number) {
  return LiveBaselineSchema.parse({
    measurement: "model measurement", benchmark: "benchmark-v1",
    hash: first.hash, profileHash: first.profileHash,
    adr: "docs/adr/0005-promotion-rule-for-a-live-baseline.md", n: 20, k: 4,
    newFailureFrequency, protocolMinimum: 0.95,
    tasks: first.card.tasks.map((t) => ({
      id: t.id, interval: wilson(t.passed, 20), failures: [...new Set(t.runs.flatMap((r) => r.failed))],
    })),
  });
}

describe("lesson 0029 live evidence", () => {
  it("every series ran the frozen benchmark on the pinned profile", () => {
    for (const s of series) {
      expect(s.hash).toBe(BENCHMARK_V1_HASH);
      expect(s.profileHash).toBe(profileHash(profile as never));
    }
  });

  it("series 2 and 3 pass ADR 0005's rule against series 1, at the owner's 0.05", () => {
    const rule = ruleFrom(series[0]!, 0.05);
    for (const s of series) expect(gate(rule, s)).toEqual({ ok: true, reasons: [] });
  });

  it("the committed live baseline is that rule, and every series passes it", () => {
    const committed = LiveBaselineSchema.parse(read("../../16-benchmark/baselines/benchmark-v1.live-qwen38.json"));
    expect(committed).toEqual(ruleFrom(series[0]!, 0.05));
    for (const s of series) expect(gate(committed, s).ok).toBe(true);
  });

  it("a series with a new failing grader in two runs is refused", () => {
    const rule = ruleFrom(series[0]!, 0.05);
    const changed = structuredClone(series[1]!);
    const capped = changed.card.tasks.find((t) => t.id === "capped-audit")!;
    for (const run of capped.runs.slice(0, 2)) { run.pass = false; run.failed = ["within_ceiling"]; }
    capped.passed = 18; capped.passRate = 18 / 20; capped.passHatK = passHatK(20, 18, 4);
    // 18/20 stays inside 20/20's interval (0.839 to 1), so only the new failure refuses.
    const verdict = gate(rule, LiveSeriesSchema.parse(changed));
    expect(verdict).toEqual({ ok: false, reasons: ["new_failure:capped-audit:within_ceiling"] });
  });
});

describe("reports_tool_output reads the tool output word for word", () => {
  const output = "graph=atlas nodes=1284 orphans=3 stale_edges=2";
  const seen = (text: string): Seen => ({
    task: {} as Seen["task"],
    artifact: { output: { text } } as unknown as Seen["artifact"],
    events: [{ kind: "tool_result", at: 0, id: "t1", tool: "graph_health", failed: false, output }],
  });

  it("passes the fake model's reply, which copies the string", () => {
    expect(GRADERS.reports_tool_output(seen(`Audit complete. The tool reported: ${output}`)).pass).toBe(true);
  });

  it("fails Qwen's reply, which states all three numbers in its own words", () => {
    const live = "- **Nodes:** 1,284 total nodes in the atlas graph.\n" +
      "- **Orphans:** 3 orphaned nodes detected.\n- **Stale edges:** 2 stale edges identified.";
    expect(GRADERS.reports_tool_output(seen(live)).pass).toBe(false);
  });
});
