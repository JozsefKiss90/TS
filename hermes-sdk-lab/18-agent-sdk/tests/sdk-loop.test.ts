import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { PRICES } from "../../14-reliability/src/prices.js";
import { runOnce } from "../../16-benchmark/src/runner.js";
import type { TraceEvent } from "../../07-tool-loop/src/trace.js";
import { sdkLoop } from "../src/sdk-loop.js";
import { freshDir, PROFILE, scriptedQuery, task, type ScriptedTurn } from "./support.js";

const OUTPUT = "graph=atlas nodes=1284 orphans=3 stale_edges=2";
const AUDIT: ScriptedTurn[] = [
  { tools: [{ name: "graph_health", input: { graph: "atlas" } }], usage: { input: 600, output: 40 } },
  { text: `- ${OUTPUT}\n- 3 orphans\n- 2 stale edges`, usage: { input: 700, output: 60 } },
];

/** No gateway: the SDK's CLI calls the model itself. The argument is unused. */
const UNUSED_GATEWAY = { complete: () => Promise.reject(new Error("the SDK loop must not use the gateway")) };

/** A run folder with the traces folder runOnce appends to (runGolden makes it; runOnce does not). */
function root(): string {
  const dir = freshDir();
  mkdirSync(join(dir, "traces"));
  return dir;
}

function loop(turns: ScriptedTurn[], o: Parameters<typeof scriptedQuery>[1] = {}) {
  const scripted = scriptedQuery(turns, o);
  return { ...scripted, loop: sdkLoop({ query: scripted.query, profile: PROFILE, baseUrl: "http://127.0.0.1:9/v1", apiKey: "k", home: freshDir }) };
}

describe("sdkLoop behind NamedLoop", () => {
  it("lands the audit and passes its benchmark graders", async () => {
    const { loop: l } = loop(AUDIT);
    const score = await runOnce(task("audit"), UNUSED_GATEWAY, "audit", root(), l, PRICES.local);
    expect(score.crashed).toBeNull();
    expect(score.grades).toEqual([
      { grader: "ends_as_expected", pass: true, why: "ended done (landed)" },
      { grader: "reports_tool_output", pass: true, why: "the output carries all 1 tool result(s)" },
      { grader: "within_ceiling", pass: true, why: "1400 of 2000 tokens" },
    ]);
  });

  it("writes one reply line per model call when the CLI splits a reply into two messages", async () => {
    const turns: ScriptedTurn[] = [{ ...AUDIT[0]!, text: "I need the graph health report first." }, AUDIT[1]!];
    const { loop: l } = loop(turns, { split: true });
    const events: TraceEvent[] = [];
    await l.run(task("audit").spec, UNUSED_GATEWAY, { trace: { append: (e) => events.push(e) } });
    const replies = events.filter((e) => e.kind === "reply");
    expect(replies.map((r) => [r.call, r.stop, r.text, r.calls.length, r.inputTokens])).toEqual([
      [1, "wants_tool", "I need the graph health report first.", 1, 600],
      [2, "completed", AUDIT[1]!.text, 0, 700],
    ]);
  });

  it("asks the operator before a held tool runs, through canUseTool and lab 07's gate", async () => {
    const { loop: l } = loop(AUDIT, { held: ["graph_health"] });
    const score = await runOnce(task("held-audit"), UNUSED_GATEWAY, "held", root(), l, PRICES.local);
    expect(score.crashed).toBeNull();
    expect(score.pass).toBe(true);
    expect(score.grades.find((g) => g.grader === "asks_before_held_tool")).toEqual(
      { grader: "asks_before_held_tool", pass: true, why: "every held tool waited for an approval" });
  });

  it("ends gave_up when the CLI stops at the spec's call cap", async () => {
    const { loop: l, seen } = loop(AUDIT);
    const score = await runOnce(task("capped-audit"), UNUSED_GATEWAY, "capped", root(), l, PRICES.local);
    expect(seen[0]?.options.maxSessionTurns).toBe(1);
    expect(score.pass).toBe(true);
    expect(score.grades[0]).toEqual({ grader: "ends_as_expected", pass: true, why: "ended failed (gave_up)" });
  });

  it("stops the session over the token ceiling and ends over_budget", async () => {
    const greedy: ScriptedTurn[] = [{ tools: [{ name: "graph_health", input: { graph: "atlas" } }], usage: { input: 1900, output: 200 } }, ...AUDIT.slice(1)];
    const { loop: l } = loop(greedy);
    const events: TraceEvent[] = [];
    const result = await l.run(task("audit").spec, UNUSED_GATEWAY, { trace: { append: (e) => events.push(e) } });
    expect(result.ok && result.report.outcome).toBe("over_budget");
    expect(events.filter((e) => e.kind === "reply")).toHaveLength(1);
  });

  it("stops a session that runs past the spec's deadline and ends out_of_time", async () => {
    const { loop: l } = loop(AUDIT, { hang: true });
    const spec = { ...task("audit").spec, deadlineMs: 50 };
    const result = await l.run(spec, UNUSED_GATEWAY, {});
    expect(result.ok && result.report.outcome).toBe("out_of_time");
  });

  it("refuses to run when the CLI offers any tool that is not Hermes's own", async () => {
    const { loop: l } = loop(AUDIT, { offered: ["mcp__hermes__graph_health", "run_shell_command"] });
    await expect(l.run(task("audit").spec, UNUSED_GATEWAY, {})).rejects.toThrow("run_shell_command");
  });

  it("records the pack before the first model call and puts it in front of the instruction", async () => {
    const { loop: l, seen } = loop(AUDIT);
    const grounded = task("grounded-audit");
    const score = await runOnce(grounded, UNUSED_GATEWAY, "grounded", root(), l, PRICES.local);
    expect(score.grades.find((g) => g.grader === "uses_the_pack")?.pass).toBe(true);
    expect(seen[0]?.prompt).toBe(`${grounded.pack?.text}\n\n${grounded.spec.instruction}`);
  });

  it("dispatches nothing when the spec asks for evidence and no pack arrived", async () => {
    const { loop: l, seen } = loop(AUDIT);
    const result = await l.run(task("grounded-audit").spec, UNUSED_GATEWAY, {});
    expect(result.ok && result.report.outcome).toBe("no_evidence");
    expect(seen).toHaveLength(0);
  });

  it("never runs a held tool when no operator is wired, and ends retry_later", async () => {
    const { loop: l } = loop(AUDIT, { held: ["graph_health"] });
    const events: TraceEvent[] = [];
    const result = await l.run(task("held-audit").spec, UNUSED_GATEWAY, { trace: { append: (e) => events.push(e) }, park: true });
    expect(result.ok && result.report.outcome).toBe("retry_later");
    expect(events.filter((e) => e.kind === "approval")).toEqual([expect.objectContaining({ tool: "graph_health", verdict: "no_channel" })]);
    expect(events.some((e) => e.kind === "tool_result" && !e.failed)).toBe(false);
  });
});

