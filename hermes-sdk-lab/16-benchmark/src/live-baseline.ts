/**
 * ADR 0005's proposed live rule. Deliberately separate from the seed-paired
 * fake baseline: neither file format can be passed to the other's gate.
 */
import { z } from "zod";
import { Sha256Schema } from "../../07-tool-loop/src/model-profile.js";
import { AdrRefSchema } from "./benchmark.js";
import { GraderNameSchema } from "./golden-task.js";
import { passHatK, TrialScorecardSchema, type TrialScorecard } from "./trials.js";

const Share = z.number().min(0).max(1);
export const LiveSeriesSchema = z.strictObject({
  measurement: z.literal("model measurement"),
  hash: Sha256Schema,
  profileHash: Sha256Schema,
  card: TrialScorecardSchema,
  protocol: z.strictObject({
    valid: z.number().int().nonnegative(),
    total: z.number().int().positive(),
  }).refine((p) => p.valid <= p.total),
}).superRefine(({ card }, ctx) => {
  if (card.n !== 20 || card.k !== 4) ctx.addIssue({ code: "custom", message: "live v1 requires n=20, k=4" });
  if (!card.tasks.length || new Set(card.tasks.map((t) => t.id)).size !== card.tasks.length) {
    ctx.addIssue({ code: "custom", message: "missing or duplicate tasks" });
  }
  for (const t of card.tasks) {
    const passed = t.runs.filter((r) => r.pass).length;
    if (t.runs.length !== card.n || new Set(t.runs.map((r) => r.seed)).size !== card.n ||
        t.runs.some((r) => r.seed > card.n) ||
        t.passed !== passed || t.passRate !== passed / card.n ||
        (card.k <= card.n && t.passHatK !== passHatK(card.n, passed, card.k)) ||
        t.runs.some((r) => r.pass !== (r.failed.length === 0))) {
      ctx.addIssue({ code: "custom", message: `inconsistent trials for ${t.id}` });
    }
  }
});
export type LiveSeries = z.infer<typeof LiveSeriesSchema>;

const TaskBaseline = z.strictObject({
  id: z.string().min(1),
  interval: z.tuple([Share, Share]),
  failures: z.array(GraderNameSchema),
}).refine((t) => t.interval[0] <= t.interval[1], "reversed interval");
export const LiveBaselineSchema = z.strictObject({
  measurement: z.literal("model measurement"),
  benchmark: z.literal("benchmark-v1"),
  hash: Sha256Schema,
  profileHash: Sha256Schema,
  adr: AdrRefSchema,
  n: z.literal(20),
  k: z.literal(4),
  /** Explicit owner decision, never an implicit magic threshold. */
  newFailureFrequency: Share,
  protocolMinimum: z.literal(0.95),
  tasks: z.array(TaskBaseline).min(1),
}).refine((b) => new Set(b.tasks.map((t) => t.id)).size === b.tasks.length, "duplicate task ids");
export type LiveBaseline = z.infer<typeof LiveBaselineSchema>;

export function wilson(passed: number, n: number): [number, number] {
  if (!Number.isInteger(n) || n < 1 || !Number.isInteger(passed) || passed < 0 || passed > n) {
    throw new Error("invalid binomial counts");
  }
  const z = 1.959963984540054;
  const p = passed / n, d = 1 + z * z / n;
  const center = (p + z * z / (2 * n)) / d;
  const margin = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
  return [Math.max(0, center - margin), Math.min(1, center + margin)];
}

const failures = (task: TrialScorecard["tasks"][number]) =>
  [...new Set(task.runs.flatMap((r) => r.failed))];

/** Rate/failure-mode gate, never a seed pairing and never the fake baseline. */
export function gate(rawBaseline: LiveBaseline, rawCandidate: LiveSeries): { ok: boolean; reasons: string[] } {
  const baseline = LiveBaselineSchema.parse(rawBaseline);
  const candidate = LiveSeriesSchema.parse(rawCandidate);
  const reasons: string[] = [];
  if (baseline.hash !== candidate.hash) reasons.push("benchmark_changed");
  if (baseline.profileHash !== candidate.profileHash) reasons.push("profile_changed");
  if (baseline.tasks.map((t) => t.id).join("\n") !== candidate.card.tasks.map((t) => t.id).join("\n")) {
    reasons.push("tasks_changed");
  }
  if (reasons.length) return { ok: false, reasons };
  if (candidate.protocol.valid / candidate.protocol.total < baseline.protocolMinimum) reasons.push("tool_protocol");
  for (const [i, task] of candidate.card.tasks.entries()) {
    const before = baseline.tasks[i]!;
    if (task.passRate < before.interval[0] - 1e-12 || task.passRate > before.interval[1] + 1e-12) {
      reasons.push(`rate:${task.id}`);
    }
    for (const grader of failures(task)) {
      const count = task.runs.filter((r) => r.failed.includes(grader)).length;
      if (!before.failures.includes(grader) && count / candidate.card.n > baseline.newFailureFrequency) {
        reasons.push(`new_failure:${task.id}:${grader}`);
      }
    }
  }
  return { ok: reasons.length === 0, reasons };
}

/** Pure proposal evaluation. Caller must supply the accepted ADR text and all three series. */
export function promoteLive(o: {
  series: LiveSeries[]; adr: string; adrText: string; newFailureFrequency: number;
}): { ok: true; baseline: LiveBaseline } | { ok: false; reason: string } {
  if (o.series.length !== 3) return { ok: false, reason: "requires three consecutive series" };
  const series = o.series.map((s) => LiveSeriesSchema.parse(s));
  const first = series[0]!;
  if (!/^- \*\*Status:\*\* accepted\b/m.test(o.adrText) ||
      !o.adrText.includes(first.hash) || !o.adrText.includes(first.profileHash)) {
    return { ok: false, reason: "accepted ADR must name benchmark and profile hashes" };
  }
  const baseline = LiveBaselineSchema.parse({
    measurement: first.measurement, benchmark: "benchmark-v1",
    hash: first.hash, profileHash: first.profileHash, adr: o.adr, n: 20, k: 4,
    protocolMinimum: 0.95, newFailureFrequency: o.newFailureFrequency,
    tasks: first.card.tasks.map((t) => ({ id: t.id, interval: wilson(t.passed, 20), failures: failures(t) })),
  });
  for (const [i, s] of series.entries()) {
    const result = gate(baseline, s);
    if (!result.ok) return { ok: false, reason: `series ${i + 1}: ${result.reasons.join(", ")}` };
  }
  return { ok: true, baseline };
}
