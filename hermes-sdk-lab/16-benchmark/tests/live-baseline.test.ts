import { describe, expect, it } from "vitest";
import { gate, LiveSeriesSchema, promoteLive, wilson, type LiveSeries } from "../src/live-baseline.js";
import { passHatK } from "../src/trials.js";

const hash = `sha256:${"a".repeat(64)}`, profileHash = `sha256:${"b".repeat(64)}`;
function series(passed = 18): LiveSeries {
  return {
    measurement: "model measurement", hash, profileHash, protocol: { valid: 20, total: 20 },
    card: { loop: "test", n: 20, k: 4, tasks: [{
      id: "audit", passed, passRate: passed / 20, passHatK: passHatK(20, passed, 4),
      runs: Array.from({ length: 20 }, (_, i) => ({
        seed: i + 1, variant: `recording-${i}`, pass: i < passed, failed: i < passed ? [] : ["reports_tool_output"],
      })),
    }] },
  };
}
const options = () => ({
  series: [series(), series(), series()],
  adr: "docs/adr/0005-promotion-rule-for-a-live-baseline.md",
  adrText: `- **Status:** accepted\n${hash}\n${profileHash}`,
  newFailureFrequency: 0.05,
});
function baseline() {
  const result = promoteLive(options());
  if (!result.ok) throw new Error(result.reason);
  return result.baseline;
}

describe("proposed live baseline policy (synthetic series)", () => {
  it("matches the Wilson interval for 18/20", () => {
    expect(wilson(18, 20)[0]).toBeCloseTo(0.698966, 5);
    expect(wilson(18, 20)[1]).toBeCloseTo(0.972134, 5);
    expect(() => wilson(21, 20)).toThrow();
  });
  it("promotes exactly three series only with accepted hashes and explicit threshold", () => {
    expect(promoteLive(options()).ok).toBe(true);
    expect(promoteLive({ ...options(), series: [series()] }).ok).toBe(false);
    expect(promoteLive({ ...options(), adrText: `- **Status:** proposed\n${hash}\n${profileHash}` }).ok).toBe(false);
    expect(promoteLive({ ...options(), adrText: `- **Status:** accepted\n${hash}` }).ok).toBe(false);
  });
  it("refuses changed benchmark, profile and task sets", () => {
    expect(gate(baseline(), { ...series(), hash: profileHash }).reasons).toContain("benchmark_changed");
    expect(gate(baseline(), { ...series(), profileHash: hash }).reasons).toContain("profile_changed");
    const candidate = series();
    candidate.card.tasks[0]!.id = "other";
    expect(gate(baseline(), candidate).reasons).toContain("tasks_changed");
  });
  it("compares rates rather than pairing seeds", () => {
    const candidate = series();
    candidate.card.tasks[0]!.runs.reverse();
    expect(gate(baseline(), candidate).ok).toBe(true);
    expect(gate(baseline(), series(2)).reasons).toContain("rate:audit");
  });
  it("requires >=95% protocol validity including failed invocations", () => {
    expect(gate(baseline(), { ...series(), protocol: { valid: 19, total: 20 } }).ok).toBe(true);
    expect(gate(baseline(), { ...series(), protocol: { valid: 18, total: 20 } }).reasons).toContain("tool_protocol");
  });
  it("refuses new grader failure modes above the explicit threshold", () => {
    const candidate = series();
    for (const run of candidate.card.tasks[0]!.runs.filter((r) => !r.pass)) run.failed = ["within_ceiling"];
    expect(gate(baseline(), candidate).reasons).toContain("new_failure:audit:within_ceiling");
  });
  it("refuses inconsistent series at the boundary", () => {
    const bad = series();
    bad.card.tasks[0]!.passed = 0;
    expect(LiveSeriesSchema.safeParse(bad).success).toBe(false);
    expect(LiveSeriesSchema.safeParse({ ...series(), protocol: { valid: 21, total: 20 } }).success).toBe(false);
    expect(LiveSeriesSchema.safeParse({ ...series(), card: { ...series().card, tasks: [] } }).success).toBe(false);
  });
});
