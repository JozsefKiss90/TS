"""Phase 4 of the high-level lab diagram, rebuilt as a 21-step animated sequence.

Same method as animated_p0.py and animated_p1.py, whose helpers this file imports:
  - evidence comes from the repo-root Graphify graph; only EXTRACTED edges are cited, and the
    build fails if a cited node or edge is missing;
  - term definitions are read from wiki/terms/*.md at build time; a missing note fails the build;
  - measured numbers come from the lesson maps wiki/lessons/lesson-0022..0027 and the lab READMEs.
The sequence starts from Phase 3's last picture (highlevel.py, Phase 3), drawn faded, and ends on
the static Phase 4 diagram of highlevel.py plus an OTLP export marker, a seeded-fake marker and
dotted Phase 5 outlines.
One correction to highlevel.py: the loop's spec files live in specs/*.json, not tasks/*.json.
Lab 16's tasks/*.json hold golden tasks, which nest a spec; step 11 names both.

Usage: python3 animated_p4.py <out.html> [<narrative.md>]
"""
import json
import re
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animated_p0 as P0  # noqa: E402  (shared lookups, card helpers, CSS, page script)
import animated_p1 as P1  # noqa: E402  (frame, note, arrow, el helpers; phase-neutral page script)
import dock  # noqa: E402  (terminal dock: recorded runs, lesson-vs-recording notes)
import views  # noqa: E402  (class, module and data-flow views on the same steps)
import embed  # noqa: E402  (embed mode: one component, controlled by a framing page)

ROOT, REL = P0.ROOT, P0.REL
W, H = 1000, 548
XB, ROWS, NW, NH, SRC_X, SRC_W = P0.XB, P0.ROWS, P0.NW, P0.NH, P0.SRC_X, P0.SRC_W
cx, nx, ghost, label, wiki_term, card = P0.cx, P0.nx, P0.ghost, P0.label, P0.wiki_term, P0.card
ev_node, ev_edge = P0.ev_node, P1.ev_edge
frame, texts, variants, note, arrow, hitline, el = P1.frame, P1.texts, P1.variants, P1.note, P1.arrow, P1.hitline, P1.el
RED, SLATE = "#b85450", "#5a7d9a"
ZOD3 = "TaskSpec · model reply · trace lines · fixtures · graph export · evidence bundle · context pack · workflow graph · checkpoint"  # Phase 3's last Zod text


def rgba(hexc, a):
    h = hexc.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


# ------------------------------------------------------------------ lessons (titles read from the maps)
LESSON_FILES = {
    "0019": ("lessons/0019-interruption-is-a-state.html", "wiki/lessons/lesson-0019-interruption-is-a-state.md"),
    "0021": ("lessons/0021-the-spec-decides-the-graph.html", "wiki/lessons/lesson-0021-the-spec-decides-the-graph.md"),
    "0022": ("lessons/0022-what-the-run-cost.html", "wiki/lessons/lesson-0022-what-the-run-cost.md"),
    "0023": ("lessons/0023-opentelemetry-evaluated.html", "wiki/lessons/lesson-0023-opentelemetry-evaluated.md"),
    "0024": ("lessons/0024-landing-the-outputs.html", "wiki/lessons/lesson-0024-landing-the-outputs.md"),
    "0025": ("lessons/0025-golden-tasks.html", "wiki/lessons/lesson-0025-golden-tasks.md"),
    "0026": ("lessons/0026-many-runs-one-verdict.html", "wiki/lessons/lesson-0026-many-runs-one-verdict.md"),
    "0027": ("lessons/0027-the-regression-gate.html", "wiki/lessons/lesson-0027-the-regression-gate.md"),
    "0028": ("lessons/0028-the-local-gateway.html", "wiki/lessons/lesson-0028-the-local-gateway.md"),
    "0030": ("lessons/0030-the-agent-sdk-evaluated.html", "wiki/lessons/lesson-0030-the-agent-sdk-evaluated.md"),
}
LESSONS = {}
for k, (l, m) in LESSON_FILES.items():
    assert (ROOT / l).exists() and (ROOT / m).exists(), f"lesson {k} files missing"
    title = re.search(r"^title:\s*(.+)$", (ROOT / m).read_text(), re.M).group(1).strip()
    LESSONS[k] = (title, l, m)


def lessons(*ks):
    return [dict(n=k, title=LESSONS[k][0], href=P0.links.repo_href(LESSONS[k][1]), map=P0.links.repo_href(LESSONS[k][2]), obs=LESSONS[k][2][:-3]) for k in ks]


L12, L14, L15, L16 = "12-workflow-graph/", "14-reliability/", "15-opentelemetry/", "16-benchmark/"

# ------------------------------------------------------------------ the 21 steps
STEPS = [
    dict(t="Where Phase 3 ended", lab="Phase 3",
         what="Phase 3's last picture returns, drawn faded: the workflow graph bar, six cards, the checkpoint, three sources and the Zod bar. Two dotted outlines wait.",
         where="Every faded box keeps its Phase 3 slot. The dotted outlines mark landTrace under TracePort and a benchmark gate under the Zod bar.",
         why="Phase 4 builds on what the loop leaves behind, not on a new loop. The faded start shows that the loop itself does not change.",
         ev=[ev_node("runGraph()", L12 + "src/interpreter.ts"),
             ev_edge("Trace-derived cost spans and totals agreement", "references", "TracePort JSONL record"),
             ev_edge("Land failed runs, do not land parked runs", "references", "Parked approval queue")],
         terms=["workflow-graph", "parked-run"], les=["0019", "0021"]),
    dict(t="The loop under test stays the same", lab="labs 12, 14–16",
         what="The loop's cards return to full strength. The graph bar loses its Phase 3 colour, and the queue stops being the focal box. Phase 3's own markers leave: the labels on the graph bar, the guard tag and the checkpoint card.",
         where="Every card that stays keeps its Phase 3 slot. The checkpoint's slot, under the record column, is now empty.",
         why="Labs 14 to 16 read what lab 12's loop writes, and they leave its code unchanged. The checkpoint still saves after every step. In lab 16, only the file loop.ts names lab 12.",
         ev=[ev_edge("loop.ts", "imports", "startJob()", L16),
             ev_node("REAL_LOOP", L16 + "src/loop.ts"),
             ev_edge("Planted defects", "references", "REAL_LOOP / NamedLoop / Loop")],
         terms=["workflow-graph", "trace"], les=["0025"]),
    dict(t="A report read from the trace", lab="lab 14 · lesson 0022",
         what="A cost report card appears under TracePort, joined by an arrow labelled READ. The function costReport turns one trace file into spans.",
         where="It takes the record column, second row, because it reads what TracePort wrote.",
         why="Every trace line records a time, and every reply records its tokens. A span pairs two lines into one model call or one tool run.",
         ev=[ev_node("costReport()", L14 + "src/cost-report.ts"),
             ev_edge("Lesson 0022 — What the Run Cost", "references", "Trace-derived CostReport"),
             ev_edge("Trace-derived CostReport", "references", "Model span"),
             ev_edge("Trace-derived cost spans and totals agreement", "references", "TracePort JSONL record")],
         terms=["span", "cost-report", "trace"], les=["0022"]),
    dict(t="The sums agree with the record", lab="lab 14 · lesson 0022",
         what="A dashed box shows audit-atlas as three spans: two model calls and one tool run, with times, tokens and dollars.",
         where="It hangs under the cost report, in the empty third row.",
         why="A report must match the record before anyone trusts it. The spans sum to 217 tokens, the same total that job_ended wrote.",
         ev=[ev_edge("Trace-derived CostReport", "references", "Tool span and heldMs"),
             ev_edge("Trace-derived CostReport", "references", "Integer micro-dollar model pricing"),
             ev_node("PRICES", L14 + "src/prices.ts")],
         terms=["span", "cost-report"], les=["0022"]),
    dict(t="A cut-off call and the 80% alert", lab="lab 14 · lesson 0022",
         what="A dashed box shows the tight-budget run. Call 2 was cut off, so its 126 tokens are a remainder, marked estimated.",
         where="It takes the same slot under the cost report.",
         why="A cut-off call has no reply line, so the report books the gap to job_ended. The alert line is 152 tokens, and the total reached 191 at call 2.",
         ev=[ev_edge("Estimated cut-off call remainder", "references", "Model span"),
             ev_edge("Trace-derived CostReport", "references", "80% ceiling alert attribution"),
             ev_edge("Trace-derived cost spans and totals agreement", "references", "Cut-off-call remainder"),
             ev_node("ALERT_SHARE", L14 + "src/cost-report.ts")],
         terms=["budget-alert", "partial-artifact", "termination"], les=["0022"]),
    dict(t="The same spans, exported as OTLP", lab="lab 15 · lesson 0023",
         what="A marker for the OTLP export hangs under the cost report. The function exportRun calls costReport, then hands each span to OpenTelemetry JS.",
         where="It sits below the loop's path, because it reads finished traces after the run and sends nothing.",
         why="Lesson 0023 tests a library against the spans that lesson 0022 built by hand. Lab 14 still decides which lines make a span.",
         ev=[ev_edge("exportRun()", "calls", "costReport()", L15),
             ev_edge("Post-run OpenTelemetry span export", "references", "Trace-derived cost spans"),
             ev_node("exportRun()", L15 + "src/export-run.ts")],
         terms=["otlp", "exporter", "span", "semantic-convention"], les=["0023"]),
    dict(t="A lossless round trip, then a decision", lab="lab 15 · ADR 0002",
         what="A dashed box shows audit-atlas exported as four spans and read back equal to lab 14's spans.",
         where="It sits in the decide column, third row, beside the export marker.",
         why="The round trip lost nothing on seven runs, so ADR 0002 adopts OTLP as the export format. Ids change on every export, so the trace file stays the record.",
         ev=[ev_edge("Lossless span round trip", "rationale_for", "ADR 0002"),
             ev_edge("Lesson 0023 — OpenTelemetry, Evaluated", "cites", "ADR 0002"),
             ev_edge("In-memory exporter round-trip equivalence", "references", "Post-run OpenTelemetry span export"),
             ev_node("readBack()", L15 + "src/read-back.ts")],
         terms=["exporter", "otlp", "architecture-decision-record", "trace"], les=["0023"]),
    dict(t="landTrace, the focal box", lab="lab 14 · lesson 0024",
         what="The cost report card becomes landTrace, the focal box. Its arrow turns to the accent colour and reads LAND.",
         where="It keeps the cost report's slot, because it writes that report as its first file.",
         why="Every run now leaves one artifact folder with its output, its status and links to its trace and cost report. A dead process can still land later, from its trace file.",
         ev=[ev_node("landTrace()", L14 + "src/landing.ts"),
             ev_edge("runAndLand()", "calls", "landTrace()", L14),
             ev_edge("landTrace()", "calls", "buildArtifact()", L14),
             ev_edge("buildArtifact()", "calls", "costReport()", L14),
             ev_edge("Trace-derived artifact landing", "references", "Run artifact folder")],
         terms=["artifact", "trace", "cost-report"], les=["0024"]),
    dict(t="Two files, written in order", lab="lab 14 · lesson 0024",
         what="A dashed box shows one folder: cost-report.json first, artifact.json last. Seven recordings land as five done and two failed.",
         where="It sits in the decide column, third row, with an arrow from landTrace.",
         why="A reader opens only artifact.json. A kill between the two writes leaves a folder that reads as not landed, and landing again completes it.",
         ev=[ev_edge("artifact.json written last", "rationale_for", "Run artifact folder"),
             ev_edge("Temporary-file rename write", "rationale_for", "Run artifact folder"),
             ev_edge("Run artifact folder", "references", "Failed artifact with partial output"),
             ev_node("writeAtomic()", L14 + "src/landing.ts")],
         terms=["atomic-write", "artifact", "partial-artifact"], les=["0024"]),
    dict(t="A parked run lands nothing yet", lab="lab 14 · lesson 0024",
         what="A crossed arrow runs from the parked-job queue to landTrace. A dashed box shows parked-audit, which landed only after it ended.",
         where="The arrow crosses the gap between the decide and record columns, in the second row.",
         why="A parked run has not ended, so runAndLand lands nothing. After the operator answered, parked-audit landed as done, at 80 tokens.",
         ev=[ev_edge("Typed park defers landing", "conceptually_related_to", "Trace-derived artifact landing"),
             ev_edge("Land failed runs, do not land parked runs", "references", "Parked approval queue"),
             ev_node("RunAndLand", L14 + "src/run-and-land.ts")],
         terms=["parked-run", "artifact"], les=["0024", "0019"]),
    dict(t="Golden tasks carry a spec", lab="lab 16 · lesson 0025",
         what="The spec source card changes. It now also names lab 16's tasks/*.json, where each golden task nests a spec.",
         where="It keeps the sources column, second row, because a golden task's spec passes TaskSpecSchema like any other spec.",
         why="A benchmark needs fixed inputs before it can score anything. A golden task stores a spec, a recorded fixture, the expected ending and grader names.",
         ev=[ev_edge("golden-task.ts", "imports", "TaskSpecSchema", L16),
             ev_edge("admitGoldenTasks", "references", "Golden tasks (tasks/golden.json)"),
             ev_edge("Golden task", "references", "Recorded trace fixture replay"),
             ev_node("GoldenTaskSchema", L16 + "src/golden-task.ts")],
         terms=["golden-task", "task-spec", "fixture"], les=["0025"]),
    dict(t="The benchmark gate", lab="lab 16 · lesson 0025",
         what="A second bar appears under the loop: the benchmark gate. Five graders read each landed artifact and its trace. One scorecard holds every grade.",
         where="It spans the whole width, because it judges any loop that runs the tasks, not one box.",
         why="Outputs had to land before anything could score them. The graders import types only, so the loop cannot change what judges it.",
         ev=[ev_edge("Grader ≠ graded", "rationale_for", "Artifact-and-trace grader"),
             ev_edge("Artifact-and-trace grader", "references", "Run artifact folder"),
             ev_edge("runOnce()", "calls", "runAndLand()", L16),
             ev_edge("runGolden", "shares_data_with", "scorecard.json")],
         terms=["grader", "scorecard", "golden-task"], les=["0025"]),
    dict(t="Planted defects prove the graders can fail", lab="lab 16 · lesson 0025",
         what="A dashed box shows four loops through one runner. The real loop passes 13 of 13 grades, and each planted defect fails at least one.",
         where="It sits in the decide column, third row, above the benchmark bar.",
         why="A grader that never fails proves nothing. Under drops-the-pack, the grounded-audit task fails three of its four grades.",
         ev=[ev_edge("Planted loop defect", "references", "Artifact-and-trace grader"),
             ev_edge("asks_before_held_tool", "references", "gateToolCall (lab 07"),
             ev_node("DEFECTS", L16 + "src/defects.ts")],
         terms=["planted-defect", "grader"], les=["0025"]),
    dict(t="Zod admits what lands and what is graded", lab="labs 14 and 16",
         what="The Zod bar's text changes. It now names the artifact, the golden tasks and the scorecard.",
         where="It still spans the whole width, because the rule still applies at every boundary.",
         why="Phase 4 adds three files that cross a boundary. A reader opens artifact.json only through ArtifactSchema, and the task file is parsed strictly.",
         ev=[ev_node("ArtifactSchema", L14 + "src/artifact.ts"),
             ev_node("GoldenTaskSchema", L16 + "src/golden-task.ts"),
             ev_node("ScorecardSchema", L16 + "src/runner.ts")],
         terms=["zod-schema", "runtime-validation", "json-boundary"], les=["0024", "0025"]),
    dict(t="A seeded fake behind the port", lab="lab 16 · lesson 0026",
         what="A marker for SeededFakeGateway hangs under ModelGateway, with a dashed arrow that shows it implements the port.",
         where="It sits under the port, in the slot where Phase 1 drew the SDK adapter.",
         why="One trial is one sample, so a benchmark needs many trials. A seed picks one of several recordings, so the task file sets the failure rate.",
         ev=[ev_edge("SeededFakeGateway", "implements", "ModelGateway", L16),
             ev_edge("Seeded fake gateway", "references", "Recorded trace fixture replay"),
             ev_node("pickVariant()", L16 + "src/seeded-gateway.ts")],
         terms=["seeded-fake", "fake", "port", "trial"], les=["0026"]),
    dict(t="Twenty trials, one rate", lab="lab 16 · lesson 0026",
         what="A dashed box shows 20 trials of each task. The audit task passes 19 of 20, so its pass^4 is 0.800.",
         where="It hangs under the seeded fake, in the call column, third row.",
         why="Seed 4 picked the parked recording, which drops the tool's numbers. A rerun with seed 4 failed the same grade on the same recording.",
         ev=[ev_edge("Lesson 0026 — Many Runs, One Verdict", "references", "Trial: one graded run"),
             ev_edge("pass^k reliability estimate", "references", "Trial: one graded run"),
             ev_edge("Failed-trial seed rerun", "references", "Seeded fake gateway"),
             ev_node("runTrials()", L16 + "src/trials.ts")],
         terms=["trial", "pass-rate", "pass-hat-k"], les=["0026"]),
    dict(t="Four thousand trials", lab="lab 16 · lesson 0026",
         what="A dashed box shows ten series of 400 audit trials, at a true pass rate of 90%.",
         where="It takes the same slot under the seeded fake.",
         why="A pass rate from few trials moves a lot. After 10 trials it ranged from 70% to 100%. All 4,000 trials gave 90.3%.",
         ev=[ev_edge("Pass rate", "references", "Trial: one graded run"),
             ev_edge("pass@k best-of-k success", "references", "Trial: one graded run"),
             ev_edge("pass^k reliability estimate", "cites", "τ-bench"),
             ev_node("settlePoint()", L16 + "src/trials.ts")],
         terms=["pass-rate", "pass-hat-k", "pass-at-k"], les=["0026"]),
    dict(t="The benchmark is frozen as benchmark-v1", lab="lab 16 · lesson 0027",
         what="The benchmark bar's text changes. It now names benchmark-v1, its committed baseline and ADR 0003.",
         where="The bar keeps its place under the loop.",
         why="A score means nothing if the tasks change under it. A hash covers the task file and its three recordings, and the gate checks the hash first.",
         ev=[ev_edge("Lesson 0027 — The Regression Gate", "cites", "ADR 0003"),
             ev_edge("benchmark-v1 frozen benchmark", "references", "Normalized SHA-256 benchmark hash"),
             ev_edge("Pure regression gate", "references", "Committed baseline scorecard"),
             ev_node("benchmarkHash()", L16 + "src/benchmark.ts")],
         terms=["benchmark", "baseline", "regression-gate"], les=["0027"]),
    dict(t="The regression gate", lab="lab 16 · lesson 0027",
         what="A dashed box shows the gate's verdicts. The real loop passes, and each planted defect is refused for its regressions.",
         where="It sits in the decide column, third row, above the benchmark bar.",
         why="A regression is a failure that the baseline does not list, by task, seed and grader. A weight changed from 9 to 3 was refused before any trial.",
         ev=[ev_edge("Pure regression gate", "references", "Task-seed-grader regression"),
             ev_edge("gate (regression gate)", "references", "Baseline (baselines/benchmark-v1.json"),
             ev_node("gate()", L16 + "src/gate.ts"),
             ev_node("checkBenchmark()", L16 + "src/gate.ts")],
         terms=["regression", "regression-gate", "baseline"], les=["0027"]),
    dict(t="Ten clean runs to promote", lab="lab 16 · ADR 0003",
         what="A dashed box shows promotion. A proposed ADR is refused at once, and the real loop is promoted after ten clean runs.",
         where="It takes the same slot as the gate's verdicts.",
         why="One gate run can miss a defect that waits. The drops-the-pack-after-200 defect passed one gate run and was refused on run 3.",
         ev=[ev_edge("Ten-clean-run baseline promotion", "references", "Committed baseline scorecard"),
             ev_edge("drops-the-pack-after-200 state-leak defect", "references", "Ten-clean-run baseline promotion"),
             ev_edge("promote", "cites", "ADR 0003"),
             ev_node("promote()", L16 + "src/promote.ts")],
         terms=["promotion", "baseline", "architecture-decision-record"], les=["0027"]),
    dict(t="What Phase 5 fills in", lab="labs 17–18",
         what="Dotted outlines appear for llama-server, an OpenAI-compatible adapter and an Agent SDK loop.",
         where="The server sits over the model service it replaces. The adapter hangs under the port. The Agent SDK loop takes the decide column's third row, because it would replace the whole loop.",
         why="ADR 0003 names benchmark-v1 as what Phase 5 answers to. Lab 17 puts a local model behind the same port, and lab 18 runs the benchmark through an Agent SDK.",
         ev=[ev_edge("OpenAICompatGateway", "implements", "ModelGateway", "17-local-gateway/"),
             ev_edge("llama-server (llama.cpp)", "implements", "OpenAI-compatible API"),
             ev_edge("sdkLoop", "implements", "REAL_LOOP / NamedLoop / Loop"),
             ev_edge("Opt-in live benchmark runner", "references", "benchmark-v1 frozen benchmark")],
         terms=["openai-compatible-api", "agent-sdk", "model-gateway"], les=["0028", "0030"]),
]

SUMMARY = [
    "Phase 4 covers labs 14 to 16 and lessons 0022 to 0027. It leaves the loop unchanged and builds readers of what the loop leaves behind.",
    "Lab 14 reads one trace file and computes a span per model call and per tool run, with time, tokens and dollars. "
    "Lab 15 exports the same spans as OTLP, and ADR 0002 keeps the trace file as the record.",
    "Lab 14 then lands every run as one artifact folder. The function landTrace writes the cost report first and artifact.json last. "
    "It is the focal box, because every later score reads what it wrote.",
    "Lab 16 runs golden tasks through the loop and grades what landed. Seeded trials give a pass rate. "
    "A regression gate compares each change with the frozen baseline of ADR 0003.",
]

# ------------------------------------------------------------------ card information
S = {i: st for i, st in enumerate(STEPS, 1)}
INFO = {
    "band": dict(t="Stage band", kind="frame", step=1,
                 role="It fixes the five columns that all six phase diagrams share. Phase 4 puts landTrace in the record column, second row.",
                 ev=[], terms=[], les=[]),
    "zone-out": dict(t="Outside the loop", kind="zone", step=1,
                     role="It holds what the loop reads but does not own: the model service, the spec and task files, and the MCP server.",
                     ev=[], terms=["mcp"], les=[]),
    "zone-loop": dict(t="Hermes loop · hermes-sdk-lab", kind="zone", step=1,
                      role="It holds the code the labs write. In Phase 4 the loop inside it is lab 12's, unchanged. The new code reads what the loop leaves behind.",
                      ev=S[2]["ev"], terms=["workflow-graph"], les=["0025"]),
    "loop": dict(t="Workflow graph · runGraph", kind="bar", step=1,
                 role="Lab 12's interpreter drives every step, parks a held job and resumes it. Phase 4 does not change it, so the bar loses its Phase 3 colour.",
                 ev=S[1]["ev"][:1] + S[2]["ev"][:2], terms=["workflow-graph", "graph-interpreter", "checkpoint"], les=["0021"]),
    "drops": dict(t="Drops from the graph bar", kind="edges", step=1,
                  role="Each dashed drop shows that runGraph calls this box on every step: the model call, the gate and the trace.",
                  ev=S[1]["ev"][:1], terms=["workflow-graph"], les=["0021"]),
    "model": dict(t="Model service", kind="source card", step=1,
                  role="It answers model calls. In Phase 4 no model runs: the benchmark replays recorded replies through a fake, so every score measures the code.",
                  ev=S[15]["ev"][:2], terms=["fake", "fixture"], les=["0025", "0026"]),
    "specs": dict(t="Spec files and golden tasks", kind="source card", step=1,
                  role="Operator spec files in specs/*.json. From step 11 it also names lab 16's tasks/*.json, where each golden task nests a spec.",
                  ev=S[11]["ev"], terms=["task-spec", "golden-task"], les=["0025"]),
    "mcp": dict(t="MCP server", kind="source card", step=1,
                role="It serves evidence over stdio. The grounded-audit task replays a run that used it, and one grader checks that the pack was used.",
                ev=S[13]["ev"][:1], terms=["mcp", "context-pack"], les=["0025"]),
    "wire": dict(t="The wire", kind="edge", step=1,
                 role="It carries model calls out and replies in. In Phase 4 the replies come from recordings, so no network is used.",
                 ev=S[15]["ev"][1:2], terms=["fixture"], les=["0026"]),
    "task-edge": dict(t="Spec to TaskSpec", kind="edge", step=1,
                      role="It carries a spec into TaskSpecSchema. A golden task's spec takes the same path.",
                      ev=S[11]["ev"][:1], terms=["task-spec"], les=["0025"]),
    "mcp-edge": dict(t="MCP to EvidencePort", kind="edge", step=1,
                     role="It carries evidence from the server into the port. Phase 4 does not change it.",
                     ev=[], terms=["evidence-port"], les=[]),
    "spec2mg": dict(t="Spec to call", kind="edge", step=1,
                    role="It carries the admitted spec into each model call. The capped-audit task allows one call, and a grader checks that the run gives up.",
                    ev=S[13]["ev"][:1], terms=["task-spec"], les=["0025"]),
    "ev2mg": dict(t="Pack to call", kind="edge", step=1,
                  role="It carries the context pack into the first model call. Lab 14 estimates the pack at 128 tokens per call, from 509 characters.",
                  ev=S[3]["ev"][1:2], terms=["context-pack"], les=["0022"]),
    "spec": dict(t="TaskSpec", kind="card", step=1,
                 role="It admits a job or refuses it. Golden tasks nest this same schema, so a benchmark spec passes the same check.",
                 ev=S[11]["ev"][:1], terms=["task-spec", "admissibility-check"], les=["0025"]),
    "mg": dict(t="ModelGateway", kind="card · port", step=1,
               role="It is the one interface the loop uses for model calls. In Phase 4 a seeded fake implements it, so trials repeat exactly.",
               ev=S[15]["ev"][:1], terms=["model-gateway", "port"], les=["0026"]),
    "gate": dict(t="gateToolCall", kind="card", step=1,
                 role="It decides each tool call. A hand edit that returns auto for a held tool fails one grade, and the regression gate finds 20 regressions.",
                 ev=S[13]["ev"][1:2], terms=["approval-gate"], les=["0025", "0027"]),
    "queue": dict(t="Parked-job queue", kind="card", step=1,
                  role="It lists the checkpoints that wait for an operator. In Phase 3 it was the focal box. A parked run lands nothing until it ends.",
                  ev=S[10]["ev"][1:], terms=["parked-run", "approval-queue"], les=["0019", "0024"]),
    "tp": dict(t="TracePort", kind="card · port", step=1,
               role="It appends one event per decision to a JSON Lines file. Every Phase 4 box reads that file, so the trace stays the record.",
               ev=S[3]["ev"][3:], terms=["trace", "json-lines"], les=["0022", "0023"]),
    "ev": dict(t="EvidencePort", kind="card · port", step=1,
               role="It reads evidence over MCP and packs it with the spec. Phase 4 does not change it.",
               ev=[], terms=["evidence-port", "context-pack"], les=[]),
    "reply": dict(t="REPLY edge", kind="edge", step=1,
                  role="It carries each model reply to the gate. In Phase 4 it is grey, because it does not touch the focal box.",
                  ev=[], terms=["tool-use-block"], les=[]),
    "event": dict(t="EVENT edge", kind="edge", step=1,
                  role="It carries each decision to TracePort. These events are what every Phase 4 reader works from.",
                  ev=S[3]["ev"][3:], terms=["trace"], les=["0022"]),
    "hold": dict(t="HOLD edge", kind="edge", step=1,
                 role="It carries a held call to the queue. It was accent in Phase 3, when the queue was the focal box.",
                 ev=[], terms=["approval-gate", "parked-run"], les=["0019"]),
    "zod": dict(t="Zod boundary schemas", kind="bar", step=1,
                role="One rule across the loop: bytes from outside are parsed before typed code uses them. Phase 4 adds the artifact, the golden tasks and the scorecard.",
                ev=S[14]["ev"], terms=["zod-schema", "runtime-validation", "json-boundary"], les=["0024", "0025"]),
    "cost": dict(t="Cost report · costReport", kind="card", step=3,
                 role="It pairs trace lines into spans and sums time, tokens and dollars. Step 8 turns it into landTrace, which writes this report first.",
                 ev=S[3]["ev"], terms=["span", "cost-report"], les=["0022"]),
    "read": dict(t="READ edge", kind="edge", step=3,
                 role="It shows the cost report reading the trace file that TracePort wrote. From step 8 it reads LAND.",
                 ev=S[3]["ev"][3:], terms=["trace"], les=["0022"]),
    "sums": dict(t="audit-atlas, three spans", kind="temporary mark", step=4,
                 role="Two model calls and one tool run sum to 217 tokens, priced at $0.002765. All seven recordings agree with job_ended.",
                 ev=S[4]["ev"], terms=["span", "cost-report"], les=["0022"]),
    "alert": dict(t="A remainder and an alert", kind="temporary mark", step=5,
                  role="Call 2 of tight-budget was cut off. The report books its 126 tokens as an estimated remainder and places the alert at call 2.",
                  ev=S[5]["ev"], terms=["budget-alert", "partial-artifact"], les=["0022"]),
    "otlp": dict(t="OTLP export · exportRun", kind="marker", step=6,
                 role="It emits lab 14's spans through OpenTelemetry JS after the run and builds an OTLP body that it never sends. The loop imports none of it.",
                 ev=S[6]["ev"] + S[7]["ev"][:1], terms=["otlp", "exporter", "semantic-convention"], les=["0023"]),
    "roundtrip": dict(t="Read back, equal", kind="temporary mark", step=7,
                      role="Audit-atlas became 4 spans and read back equal to lab 14's. The OTLP body was 3733 bytes, from a 1268-byte trace file.",
                      ev=S[7]["ev"], terms=["exporter", "otlp"], les=["0023"]),
    "land": dict(t="landTrace", kind="focal card", step=8,
                 role="It reads one trace file and writes one folder per run under artifacts/: the cost report first, artifact.json last. Every grader in lab 16 reads what it wrote.",
                 ev=S[8]["ev"] + S[12]["ev"][1:3], terms=["artifact", "atomic-write", "cost-report"], les=["0024", "0025"]),
    "landedge": dict(t="LAND edge", kind="edge", step=8,
                     role="It carries the trace file from TracePort to landTrace. It is accent because it ends at the focal box.",
                     ev=S[8]["ev"][1:2] + [ev_edge("run-and-land.ts", "imports", "TracePort", L14)], terms=["trace", "artifact"], les=["0024"]),
    "folder": dict(t="One folder per run", kind="temporary mark", step=9,
                   role="Two files, written in order. Seven recordings landed: five done, and two failed with their partial text kept.",
                   ev=S[9]["ev"], terms=["atomic-write", "artifact", "partial-artifact"], les=["0024"]),
    "parked": dict(t="Nothing lands while parked", kind="temporary mark", step=10,
                   role="A parked run returns a typed park, so nothing lands. The parked-audit recording landed as done once it ended.",
                   ev=S[10]["ev"], terms=["parked-run"], les=["0024"]),
    "bench": dict(t="Benchmark gate", kind="bar", step=12,
                  role="It runs golden tasks through any loop, lands each run, grades what landed and compares the scorecard with the frozen baseline.",
                  ev=S[12]["ev"] + S[18]["ev"][:2], terms=["benchmark", "grader", "scorecard", "baseline", "regression-gate"], les=["0025", "0026", "0027"]),
    "defects": dict(t="Four loops, one runner", kind="temporary mark", step=13,
                    role="The same tasks and graders ran on the real loop and three planted defects. Each defect failed the grade written to catch it.",
                    ev=S[13]["ev"], terms=["planted-defect", "grader"], les=["0025"]),
    "seeded": dict(t="Seeded fake · SeededFakeGateway", kind="marker", step=15,
                   role="It replays the recording its seed picked, so trial i always uses seed i and a failed trial reruns exactly.",
                   ev=S[15]["ev"], terms=["seeded-fake", "fake", "port"], les=["0026"]),
    "trials": dict(t="Twenty trials per task", kind="temporary mark", step=16,
                   role="The audit task passed 19 of 20 trials, and seed 4 failed reports_tool_output. The grounded-audit task passed 20 of 20.",
                   ev=S[16]["ev"], terms=["trial", "pass-rate", "pass-hat-k"], les=["0026"]),
    "settle": dict(t="4,000 trials", kind="temporary mark", step=17,
                   role="Ten series of 400 trials. pass^4 measured 0.666 against 0.656 for a true rate of 90%.",
                   ev=S[17]["ev"], terms=["pass-rate", "pass-hat-k", "pass-at-k"], les=["0026"]),
    "verdicts": dict(t="The gate's verdicts", kind="temporary mark", step=19,
                     role="The real loop passed. Each planted defect was refused for its regressions, and a changed weight was refused before any trial ran.",
                     ev=S[19]["ev"], terms=["regression", "regression-gate"], les=["0027"]),
    "promote": dict(t="Promotion", kind="temporary mark", step=20,
                    role="A proposed ADR was refused after 0 runs. Once ADR 0003 was accepted, the real loop was promoted after 10 clean runs.",
                    ev=S[20]["ev"], terms=["promotion", "baseline"], les=["0027"]),
    "g-llama": dict(t="llama-server (Phase 5)", kind="outline", step=21,
                    role="Lab 17 runs a local model behind an OpenAI-compatible API. It replaces the mock in the sources column.",
                    ev=S[21]["ev"][1:2], terms=["openai-compatible-api"], les=["0028"]),
    "g-compat": dict(t="OpenAI-compatible adapter (Phase 5)", kind="outline", step=21,
                     role="Lab 17's OpenAICompatGateway implements the same ModelGateway port, so nothing above the port changes.",
                     ev=S[21]["ev"][:1], terms=["model-gateway", "adapter"], les=["0028"]),
    "g-sdk": dict(t="Agent SDK loop (Phase 5)", kind="outline", step=21,
                  role="Lab 18 runs benchmark-v1 with an Agent SDK as the whole loop, through the same NamedLoop type the planted defects use.",
                  ev=S[21]["ev"][2:], terms=["agent-sdk", "benchmark"], les=["0030"]),
    "lg-old": dict(t="Legend · from Phase 3", kind="legend", step=1, role="A faded box is Phase 3's version. Phase 4 changes it or keeps it.", ev=[], terms=[], les=[]),
    "lg-data": dict(t="Legend · data passes", kind="legend", step=1, role="A grey arrow means data moves in the arrow's direction.", ev=[], terms=[], les=[]),
    "lg-drive": dict(t="Legend · driven by the graph", kind="legend", step=1, role="A dashed drop from the graph bar means runGraph calls this box on every step.", ev=[], terms=["workflow-graph"], les=["0021"]),
    "lg-rule": dict(t="Legend · boundary rule", kind="legend", step=1, role="The red bar is a rule that applies at every boundary of the loop, not in one box.", ev=[], terms=["runtime-validation"], les=[]),
    "lg-tmp": dict(t="Legend · one measured run", kind="legend", step=4, role="A dashed box shows one measured run from a lesson map or a lab README. It disappears at the next step.", ev=[], terms=[], les=[]),
    "lg-focal": dict(t="Legend · focal box", kind="legend", step=8, role="The accent card is the one idea this phase adds that every later phase keeps.", ev=[], terms=[], les=[]),
    "lg-accent": dict(t="Legend · touches the focal box", kind="legend", step=8, role="An accent arrow starts or ends at the focal box.", ev=[], terms=[], les=[]),
    "lg-new": dict(t="Legend · new in this phase", kind="legend", step=12, role="The slate bar is the rule this phase adds over the whole loop: the benchmark gate.", ev=[], terms=["benchmark"], les=["0025"]),
    "lg-impl": dict(t="Legend · implements the port", kind="legend", step=15, role="A dashed arrow from a marker to a port means the marker's class implements that interface.", ev=[], terms=["port", "fake"], les=["0026"]),
    "lg-later": dict(t="Legend · arrives later", kind="legend", step=21, role="A dotted outline marks what a later phase adds. Nothing in Phase 4 runs there.", ev=[], terms=[], les=[]),
}


# ------------------------------------------------------------------ SVG helpers
def gbar(slate):
    """The workflow graph bar; slate in Phase 3's faded copy, neutral from step 2."""
    if slate:   # Phase 3's colours, as animated_p3.py draws the bar
        fill, stroke, tcol = "rgba(90,125,154,.07)", "rgba(90,125,154,.55)", SLATE
    else:
        fill, stroke, tcol = "#fff", "rgba(45,49,66,.25)", "var(--muted)"
    name_col = SLATE if slate else "var(--ink)"
    return (f'<rect class="hit" x="208" y="52" width="744" height="44" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
            f'<rect x="216" y="58" width="33" height="12" rx="2" fill="none" stroke="{tcol}" stroke-width=".8"/>'
            f'<text class="role" x="232" y="67" text-anchor="middle" fill="{tcol}">GRAPH</text>'
            f'<text class="name" x="270" y="72" fill="{name_col}">Workflow graph</text>'
            '<text class="sub" x="270" y="84">runGraph · step, park, resume · lab 12</text>')


def xbar_frame(y, color, badge, name):
    bw = len(badge) * 4.6 + 10
    return (f'<rect class="hit" x="4" y="{y}" width="960" height="40" rx="6" fill="{rgba(color, .05)}" stroke="{color}" stroke-width="1"/>'
            f'<rect x="12" y="{y + 8}" width="{bw:.0f}" height="12" rx="2" fill="none" stroke="{color}" stroke-width=".8"/>'
            f'<text class="role" x="{12 + bw / 2:.0f}" y="{y + 17}" text-anchor="middle" fill="{color}">{badge}</text>'
            f'<text class="name" x="80" y="{y + 18}">{escape(name)}</text>')


def xbar_sub(y, x0, text):
    return f'<text class="sub" x="{x0}" y="{y + 31}">{escape(text)}</text>'


def elbow(x1, y1, xt, x2, y2):
    return f"M{x1:.0f} {y1} H{xt - 8} Q{xt} {y1} {xt} {y1 - 8} V{y2 + 8} Q{xt} {y2} {xt + 8} {y2} H{x2:.0f}"


def chip(x, y, n1, n2, w=72, dotted=False):
    st = 'fill="rgba(245,245,245,.6)" stroke="var(--muted)" stroke-dasharray="1.5,3"' if dotted else 'fill="#fff" stroke="rgba(45,49,66,.35)"'
    return (f'<rect class="hit" x="{x:.0f}" y="{y}" width="{w}" height="34" rx="4" {st} stroke-width=".9"/>'
            f'<text class="sub strong" x="{x + w / 2:.0f}" y="{y + 14}" text-anchor="middle">{escape(n1)}</text>'
            f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 25}" text-anchor="middle">{escape(n2)}</text>')


def build_svg():
    C0, C1, C2, C3, C4 = (nx(c) for c in range(5))
    R0, R1, R2 = ROWS
    o = [f'<svg id="dia" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="p4t p4d">',
         '<title id="p4t">Phase 4 · landed runs and a gate over the whole loop</title>',
         '<desc id="p4d">High-level diagram of labs 14 to 16, built in 21 steps: a cost report read from the trace, an OTLP export, '
         'landTrace writing one artifact folder per run, golden tasks, seeded trials and a regression gate over the unchanged loop.</desc>',
         '<defs>'
         '<marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
         '<marker id="ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
         '<marker id="arh" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#fff" stroke="var(--muted)" stroke-width=".8"/></marker>'
         '<marker id="ars" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="var(--muted)"/></marker>'
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern>'
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots)" opacity=".55"/>']

    # 1 · band and zones (frame: not faded)
    s, e = P0.g("band", 1, info="band", cls="pop")
    o.append(s)
    for i, name in enumerate(P0.CHEV):
        x0, x1 = XB[i], XB[i + 1]
        if i == 0:
            pts = f"{x0},4 {x1 - 12},4 {x1},18 {x1 - 12},32 {x0},32"
        elif i == 4:
            pts = f"{x0},4 {XB[5]},4 {XB[5]},32 {x0},32 {x0 + 12},18"
        else:
            pts = f"{x0},4 {x1 - 12},4 {x1},18 {x1 - 12},32 {x0},32 {x0 + 12},18"
        o.append(f'<polygon class="hit" points="{pts}" fill="{P0.BAND[i % 2]}" style="--d:{i * 90}ms"/>'
                 f'<text class="band" x="{cx(i):.0f}" y="21" text-anchor="middle">{name}</text>')
    o.append(e)
    o.append(el("zone-out", 1, '<rect class="hit" x="4" y="40" width="184" height="336" rx="6" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.20)" '
                'stroke-width=".8" stroke-dasharray="6,3"/><text class="eyebrow-t" x="16" y="58">OUTSIDE THE LOOP</text>', cls=""))
    o.append(el("zone-loop", 1, '<rect class="hit" x="196" y="40" width="768" height="336" rx="8" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.18)" stroke-width="1.2"/>'
                '<text class="eyebrow-t" x="212" y="370">HERMES LOOP · hermes-sdk-lab</text>', cls=""))

    # 21 · ghosts first, so they sit under everything
    o.append(el("g-llama", 21, ghost(SRC_X, 64, SRC_W, 46, "llama-server", "replaces the mock · lab 17")))
    o.append(el("g-compat", 21, chip(C2 + 80, 206, "OpenAI-compat", "lab 17 adapter", dotted=True)
                + f'<path d="M{C2 + 116:.0f} 206 V{R0 + NH + 2}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#arh)"/>'))
    o.append(el("g-sdk", 21, ghost(C3, R2, NW, NH, "Agent SDK loop", "runs benchmark-v1 · lab 18")))

    # ---- Phase 3's picture: a faded copy at step 1, the live copy from step 2
    def core(frm, to, faded):
        cls_box, cls_ln = ("old", "old") if faded else ("pop", "draw")
        out = []
        out.append(el("loop", frm, gbar(slate=faded), to=to, cls=cls_box))
        drops = "".join(f'<path d="M{x:.0f} 96 V{R0}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ars)"/>'
                        for x in (cx(2), cx(3), cx(4)))
        out.append(el("drops", frm, f'<rect class="hit" x="{cx(2) - 8:.0f}" y="96" width="{cx(4) - cx(2) + 16:.0f}" height="24" fill="transparent"/>' + drops,
                      to=to, cls=cls_box))
        # sources
        out.append(el("model", frm, card(SRC_X, R0, SRC_W, NH, "EXT", "Model service", "lab 01 mock · fake", "HTTP · fixtures from lab 08"), to=to, cls=cls_box))
        out.append(el("specs", frm, frame(SRC_X, R1, SRC_W, NH, "FILES"), to=to, cls=cls_box))
        if faded:
            out.append(el(None, 1, texts(SRC_X, R1, SRC_W, "Spec files", "specs/*.json", "JSON from an operator"), to=1, info=False, cls="old"))
        out.append(el("mcp", frm, card(SRC_X, R2, SRC_W, NH, "EXT", "MCP server", "search_evidence tool", "stdio · labs 09–10"), to=to, cls=cls_box))
        # edges from sources
        for key, d in (("wire", f"M{SRC_X + SRC_W} 136 H{C2:.0f}"), ("task-edge", f"M{SRC_X + SRC_W} 240 H{C1:.0f}"),
                       ("mcp-edge", f"M{SRC_X + SRC_W} 328 H{C1:.0f}"),
                       ("spec2mg", elbow(C1 + NW, 240, 376, C2, 152)), ("ev2mg", elbow(C1 + NW, 328, 392, C2, 168))):
            out.append(el(key, frm, hitline(d) + arrow(d), to=to, cls=cls_ln))
        # cards
        out.append(el("spec", frm, card(C1, R1, NW, NH, "SPEC", "TaskSpec", "TaskSpecSchema · admit", "+ evidenceQueries · lab 11"), to=to, cls=cls_box))
        out.append(el("mg", frm, card(C2, R0, NW, NH, "PORT", "ModelGateway", "port · fake and SDK adapters", "streams every call · lab 07"), to=to, cls=cls_box))
        out.append(el("gate", frm, card(C3, R0, NW, NH, "GATE", "gateToolCall", "not_permitted · auto · hold", "lab 07"), to=to, cls=cls_box))
        out.append(el("queue", frm, card(C3, R1, NW, NH, "QUEUE", "Parked-job queue", "parkedJobs · answerParked", "queue.ts · lab 12", focal=faded), to=to, cls=cls_box))
        out.append(el("tp", frm, card(C4, R0, NW, NH, "PORT", "TracePort", "port · JSON Lines events", "+ evidence_used · lab 11"), to=to, cls=cls_box))
        out.append(el("ev", frm, card(C1, R2, NW, NH, "PORT", "EvidencePort", "port · McpEvidenceAdapter", "MCP client · lab 11"), to=to, cls=cls_box))
        # loop edges
        d_reply, d_ev, d_hold = f"M{C2 + NW:.0f} 152 H{C3:.0f}", f"M{C3 + NW:.0f} 152 H{C4:.0f}", f"M{cx(3):.0f} {R0 + NH} V{R1}"
        out.append(el("reply", frm, hitline(d_reply) + arrow(d_reply) + label(576, 145, "REPLY"), to=to, cls=cls_ln))
        out.append(el("event", frm, hitline(d_ev) + arrow(d_ev) + label(768, 145, "EVENT"), to=to, cls=cls_ln))
        hc = "var(--accent)" if faded else "var(--muted)"
        out.append(el("hold", frm, hitline(d_hold) + arrow(d_hold, accent=faded) + label(cx(3) + 9, 199, "HOLD", hc, anchor="start"), to=to, cls=cls_ln))
        # Zod bar frame
        out.append(el("zod", frm, xbar_frame(388, RED, "SECURITY", "Zod boundary schemas"), to=to, cls=cls_box))
        return out

    o.extend(core(1, 1, True))
    o.append(el(None, 1, xbar_sub(388, 80, ZOD3), to=1, info=False, cls="old"))
    # Phase 3's own markers, faded at step 1 only (as animated_p3.py draws its step 22)
    def p3chip(x, w, n1, n2, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<rect x="{x}" y="59" width="{w}" height="30" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"{d}/>'
                f'<text class="sub strong" x="{x + w / 2:.0f}" y="72" text-anchor="middle">{escape(n1)}</text>'
                f'<text class="sub" x="{x + w / 2:.0f}" y="83" text-anchor="middle">{escape(n2)}</text>')
    tw = len("gate_held") * 4.85 + 12
    d_save, d_park, d_g4s = f"M950 96 V328 H{C4 + NW + 2:.0f}", f"M{C4:.0f} 328 H708 Q700 328 700 320 V{R1 + NH + 2}", f"M{C1 + 4:.0f} {R1} V98"
    o.append(el(None, 1, p3chip(466, 152, "graphs/job-lifecycle.json", "13 nodes · 26 edges · 6 guards")
                + p3chip(630, 150, "lab 12 interpreter", "runGraph · interpreter.ts")
                + p3chip(790, 154, "LangGraph.js · skipped", "ADR 0001 · keep the port", dash="3,2")
                + label(294, 129, "POST /v1/messages · streamed")
                + f'<rect x="706" y="189" width="{tw:.0f}" height="14" rx="7" fill="#fff" stroke="var(--ink)" stroke-width=".8"/>'
                  f'<text class="sub strong" x="{706 + tw / 2:.0f}" y="199" text-anchor="middle">gate_held</text>'
                + card(C4, R2, NW, NH, "FILE", "Checkpoint", "CheckpointPort · one per job", "checkpoints/*.json · lab 12")
                + arrow(d_save, dash="4,3") + label(946, 200, "SAVE", anchor="end")
                + arrow(d_park, accent=True) + label(752, 321, "PARKED", "var(--accent)")
                + arrow(d_g4s) + label(C1 + 12, 166, "graphForSpec", anchor="start")
                + ghost(C4, R1, NW, NH, "landTrace", "artifact.json per run · lab 14")
                + f'<path d="M{cx(4):.0f} {R0 + NH} V{R1}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#ar)"/>'
                + '<rect x="4" y="434" width="960" height="40" rx="6" fill="rgba(245,245,245,.6)" stroke="var(--muted)" stroke-width=".9" stroke-dasharray="1.5,3"/>'
                  '<text class="ghost-n" x="80" y="452">Benchmark gate</text>'
                  '<text class="sub" x="80" y="465">benchmark-v1 · graders · scorecard · lab 16 · Phase 4</text>',
                to=1, info=False, cls="old"))
    o.extend(core(2, None, False))
    o.append(variants(SRC_X, R1, SRC_W, [(2, 10, "Spec files", "specs/*.json", "JSON from an operator"),
                                        (11, None, "Specs and golden tasks", "specs/*.json · lab 16 tasks/*.json", "a golden task nests a spec")]))
    o.append(el(None, 2, xbar_sub(388, 80, ZOD3), to=13, info=False, cls="txt"))
    o.append(el(None, 14, xbar_sub(388, 80, ZOD3 + " · + artifact · golden tasks · scorecard"),
                info=False, cls="txt"))

    # 3 · cost report card and READ edge (to step 7); 8 · landTrace focal and LAND edge
    d_land = f"M{cx(4):.0f} {R0 + NH} V{R1}"
    o.append(el("cost", 3, card(C4, R1, NW, NH, "REPORT", "Cost report", "costReport · spans · dollars", "lab 14 · lesson 0022"), to=7))
    o.append(el("read", 3, hitline(d_land) + arrow(d_land) + label(cx(4) + 9, 199, "READ", anchor="start"), to=7, cls="draw"))
    o.append(el("land", 8, card(C4, R1, NW, NH, "LAND", "landTrace", "artifact.json per run", "runAndLand · lab 14", focal=True)))
    o.append(el("landedge", 8, hitline(d_land) + arrow(d_land, accent=True) + label(cx(4) + 9, 199, "LAND", "var(--accent)", anchor="start"), cls="draw"))

    # 4, 5 · cost report measurements (temporary, under the card)
    o.append(el("sums", 4, arrow(f"M{cx(4):.0f} {R1 + NH} V{R2}", dash="4,3")
                + note(C4, R2, NW, ["audit-atlas · 3 spans", "call 1 · 1654 ms · 65 tokens", "tool · 1 ms · auto",
                                    "call 2 · 1013 ms · 152 tokens", "217 tokens · $0.002765 · agrees"]), to=4, cls="tmp"))
    o.append(el("alert", 5, arrow(f"M{cx(4):.0f} {R1 + NH} V{R2}", dash="4,3")
                + note(C4, R2, NW, ["tight-budget · ceiling 190", "call 1 · 65 tokens", "call 2 cut off · 126 estimated",
                                    "191 ≥ 152 → alert at call 2", "$0.004315 at most"]), to=5, cls="tmp"))

    # 6 · OTLP export marker
    ox = cx(4) - 46
    o.append(el("otlp", 6, f'<path d="M{ox + 46:.0f} {R1 + NH} V{R2 + 8}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ar)"/>'
                + chip(ox, R2 + 8, "OTLP export", "exportRun · lab 15", w=92)
                + label(ox + 46, R2 + 58, "offline · sends nothing")))
    # 7 · round trip (temporary)
    o.append(el("roundtrip", 7, arrow(f"M{ox:.0f} {R2 + 25} H{C3 + NW:.0f}", dash="4,3")
                + note(C3, R2, NW, ["audit-atlas → 4 spans", "1 job span + 3 step spans", "read back equal to lab 14",
                                    "OTLP JSON 3733 B, trace 1268 B", "fresh ids on every export"]), to=7, cls="tmp"))

    # 9 · folder (temporary)
    o.append(el("folder", 9, arrow(f"M{C4 + 10:.0f} {R1 + NH} V{R2 + 30} H{C3 + NW:.0f}", dash="4,3")
                + note(C3, R2, NW, ["artifacts/<run>/", "1 cost-report.json · first", "2 artifact.json · last",
                                    "7 runs: 5 done, 2 failed", "failed keep 46 and 24 chars"]), to=9, cls="tmp"))
    # 10 · parked (temporary)
    o.append(el("parked", 10, arrow(f"M{C3 + NW:.0f} 240 H{C4:.0f}", dash="4,3")
                + '<path d="M763 233 L775 247 M775 233 L763 247" stroke="var(--ink)" stroke-width="1.6"/>'
                + arrow(f"M{cx(3):.0f} {R1 + NH} V{R2}", dash="4,3")
                + note(C3, R2, NW, ["parked → nothing lands", "a park has not ended", "operator answers, job ends",
                                    "parked-audit lands: done", "15 chars · 80 tokens"]), to=10, cls="tmp"))

    # 12 · benchmark bar (slate), with sub variants at 12 and 18
    o.append(el("bench", 12, xbar_frame(432, SLATE, "GOVERNANCE", "Benchmark gate")))
    o.append(el(None, 12, xbar_sub(432, 80, "golden tasks · five graders · scorecard · lab 16 · grader ≠ graded"), to=17, info=False, cls="txt"))
    o.append(el(None, 18, xbar_sub(432, 80, "benchmark-v1 · graders · scorecard · lab 16 · ADR 0003 · committed baseline"), info=False, cls="txt"))

    # 13 · four loops (temporary)
    o.append(el("defects", 13, note(C3, R2, NW, ["one runner, four loops", "real · 13 of 13 grades", "ignores-approval-list · 12",
                                                 "ignores-call-cap · 12", "drops-the-pack · 10 of 13"]), to=13, cls="tmp"))

    # 15 · seeded fake marker
    o.append(el("seeded", 15, chip(C2, 206, "Seeded fake", "picks by seed")
                + f'<path d="M{C2 + 36:.0f} 206 V{R0 + NH + 2}" stroke="var(--muted)" stroke-dasharray="3,2" fill="none" marker-end="url(#arh)"/>'))
    # 16, 17 · trials (temporary, under the seeded fake)
    o.append(el("trials", 16, arrow(f"M{C2 + 36:.0f} 240 V{R2}", dash="4,3")
                + note(C2, R2, NW, ["n 20 · k 4 · trial i, seed i", "audit · 19 of 20 · rate 0.95", "audit · pass^4 0.800",
                                    "seed 4 · reports_tool_output", "grounded-audit · 20 of 20"]), to=16, cls="tmp"))
    o.append(el("settle", 17, arrow(f"M{C2 + 36:.0f} 240 V{R2}", dash="4,3")
                + note(C2, R2, NW, ["10 series × 400 · true 90%", "after 10 trials: 70–100%", "after 100 trials: 87–95%",
                                    "all: 3,614 of 4,000 (90.3%)", "pass^4 0.666 · 0.9^4 0.656"]), to=17, cls="tmp"))

    # 19, 20 · gate and promotion (temporary)
    o.append(el("verdicts", 19, note(C3, R2, NW, ["pnpm gate · 80 trials", "real · passed, audit 19/20", "approval-list · 20 regressions",
                                                  "drops-the-pack · 60", "weight 9 → 3 · refused first"]), to=19, cls="tmp"))
    o.append(el("promote", 20, note(C3, R2, NW, ["ADR proposed · 0 runs, refused", "ADR 0003 accepted:", "promoted after 10 clean runs",
                                                 "…-after-200: refused on run 3", "pass^10 at 90% · 0.362"]), to=20, cls="tmp"))

    # legend
    o.append('<line x1="4" y1="486" x2="964" y2="486" stroke="rgba(45,49,66,.12)"/><text class="eyebrow-t" x="4" y="508">LEGEND</text>')
    xs, ys = (72, 250, 428, 606, 784), (508, 530)
    slots = [
        ("lg-old", 1, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="rgba(45,49,66,.25)" opacity=".45"/>', "from Phase 3, changed here"),
        ("lg-data", 1, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" marker-end="url(#ar)"/>', "data passes"),
        ("lg-drive", 1, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="4,3" marker-end="url(#ars)"/>', "driven by the graph"),
        ("lg-rule", 1, f'<rect x="0" y="-9" width="20" height="10" rx="2" fill="{rgba(RED, .06)}" stroke="{RED}"/>', "boundary rule"),
        ("lg-tmp", 4, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="var(--ink)" stroke-dasharray="3,3"/>', "one measured run, then gone"),
        ("lg-focal", 8, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>', "focal: landTrace"),
        ("lg-accent", 8, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>', "touches the focal box"),
        ("lg-new", 12, f'<rect x="0" y="-9" width="20" height="10" rx="2" fill="{rgba(SLATE, .06)}" stroke="{SLATE}"/>', "new in this phase"),
        ("lg-impl", 15, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="3,2" marker-end="url(#arh)"/>', "implements the port"),
        ("lg-later", 21, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="none" stroke="var(--muted)" stroke-dasharray="1.5,3"/>', "arrives in a later phase"),
    ]
    for i, (key, step, icon, text) in enumerate(slots):
        x, y = xs[i % 5], ys[i // 5]
        o.append(el(key, step, f'<rect class="hit" x="{x - 4}" y="{y - 13}" width="{40 + len(text) * 4.9:.0f}" height="18" fill="transparent"/>'
                    f'<g transform="translate({x} {y})">{icon}</g><text class="legend" x="{x + 36}" y="{y}">{text}</text>', cls="pop legend-item"))
    o.append("</svg>")
    return "\n".join(o)


# ------------------------------------------------------------------ page
def term_data(slugs):
    return [wiki_term(s) for s in slugs]


def data_blob():
    steps = [dict(n=i, t=st["t"], lab=st["lab"], what=st["what"], where=st["where"], why=st["why"],
                  ev=st["ev"], terms=term_data(st["terms"]), les=lessons(*st["les"])) for i, st in enumerate(STEPS, 1)]
    info = {k: dict(t=v["t"], kind=v["kind"], step=v["step"], role=v["role"], ev=v["ev"],
                    terms=term_data(v["terms"]), les=lessons(*v["les"])) for k, v in INFO.items()}
    all_terms = sorted({s for st in STEPS for s in st["terms"]} | {s for v in INFO.values() for s in v["terms"]})
    return dict(phase="Phase 4", title="Phase 4 · landed runs and a gate over the whole loop",
                steps=steps, info=info, summary=SUMMARY, glossary=term_data(all_terms),
                lessons=lessons("0022", "0023", "0024", "0025", "0026", "0027"))


CSS = P1.CSS
JS = P1.JS
TMP_STEPS = sorted({v["step"] for v in INFO.values() if v["kind"].startswith("temporary")})


REC = Path(__file__).resolve().parent.parent / "recordings" / "p4.json"

# Lesson values the recording reports differently: none. Every number in the dashed boxes is
# reproduced. The README's run times (about 50 s to settle, about 20 s to promote) are not on the page.
DIFFS = []

SHORT_LABELS = {
    "16all": "16 · bench --all", "16trials": "16 · trials", "16settle": "16 · trials --settle",
    "16gate": "16 · gate · real loop", "16gate-approval": "16 · gate · ignores-approval-list",
    "16gate-cap": "16 · gate · ignores-call-cap", "16gate-pack": "16 · gate · drops-the-pack",
    "16gate-weight": "16 · gate · weight 9 → 3", "16promote-proposed": "16 · promote · ADR proposed",
    "16promote": "16 · promote · ADR accepted",
}

HANDOFF_P4 = [  # (source, regex on the recorded line, from lane, to lane, label template)
    ("client", r"^(\S+)\.jsonl$", "RDR", "RDR", "price {0}"),
    ("client", r"^\s+total: (\d+) calls, (\d+) tokens, (\$[\d.]+)", "RDR", "RDR", "{1} tokens · {2}"),
    ("client", r"^\s+job_ended: .*->\s+(agrees|differs)", "RDR", "RDR", "job_ended {0}"),
    ("client", r"^\s+80% alert: at call (\d+)", "RDR", "OPR", "80% alert at call {0}"),
    ("client", r"^\s+spans exported\s+(\d+)", "RDR", "RDR", "{0} spans exported"),
    ("client", r"^\s+equal to lab 14\s+(yes|no)", "RDR", "RDR", "read back equal · {0}"),
    ("client", r"^\s+OTLP JSON\s+(\d+) bytes", "RDR", "RDR", "OTLP body · {0} bytes"),
    ("client", r"^\s+(done|failed)\s+\w+\s+.*->\s+(\S+)/$", "HRM", "RDR", "land {1} · {0}"),
    ("client", r"^ ✓ tests/(\S+) \((\d+) tests\)", "RDR", "RDR", "{0} · {1} tests"),
    ("client", r"^=== ([\w-]+): (\d+) of 4 tasks pass", "RDR", "RDR", "{0} · {1} of 4 tasks"),
    ("client", r"^FAIL ([\w-]+)\s+(?:done|failed)", "RDR", "RDR", "task {0} fails"),
    ("client", r"^=== ([\w-]+): (\d+) of (\d+) trials pass", "RDR", "RDR", "{0} · {1} of {2} trials"),
    ("client", r"^FAIL (\w+) seed (\d+)", "RDR", "RDR", "{0} seed {1} fails"),
    ("client", r"^series\s+(\d+) .* 400 ([\d.]+%)", "RDR", "RDR", "series {0} · {1}"),
    ("client", r"^pass\^(\d): ([\d.]+)", "RDR", "RDR", "pass^{0} {1}"),
    ("client", r"^([\w-]+)\s+(\d+) of 20\s+pass\^4", "RDR", "RDR", "{0} · {1} of 20"),
    ("client", r"^PASSED ([\w-]+):", "RDR", "OPR", "gate passed {0}"),
    ("client", r"^REFUSED ([\w-]+): (\d+) regressions", "RDR", "OPR", "refused {0} · {1} regressions"),
    ("client", r"^REFUSED [\w-]+: (benchmark changed)", "RDR", "OPR", "refused · {0}"),
    ("client", r"^REFUSED promotion of [\w-]+ after (\d+) clean runs", "RDR", "OPR", "promotion refused · {0} runs"),
    ("client", r"^PROMOTED ([\w-]+) after (\d+) clean runs", "RDR", "OPR", "promoted {0} · {1} runs"),
]
VIEWS = dict(
    labs=["14", "15", "16"], lab_dirs=["14-reliability", "15-opentelemetry", "16-benchmark"],
    lab_first_lesson={"14": "0022", "15": "0023", "16": "0025"}, last_lesson="0027",
    done_grep="Phase 4 complete",               # 71e715a, lesson 0027 and ADR 0003
    class_per_lab=True, module_date_by_path=True,
    module_foreign=True,                        # labs 14 and 16 import lab 07's loop and lab 12's graph
    timeline_skip=2,                            # step 1 recaps Phase 3; step 2 cites lesson 0025 only as a pointer
    class_columns=[["14 · cost-report.ts", "14 · prices.ts"],
                   ["14 · artifact.ts", "14 · landing.ts", "14 · run-and-land.ts", "15 · read-back.ts", "15 · telemetry.ts"],
                   ["16 · golden-task.ts", "16 · graders.ts", "16 · loop.ts", "16 · defects.ts"],
                   ["16 · runner.ts", "16 · seeded-gateway.ts", "16 · trials.ts", "16 · benchmark.ts"],
                   ["16 · gate.ts", "16 · promote.ts"]],
    phase_i=4,
    # data-flow node -> the high-level card whose step it shares
    flow_cards={"RDR1": "bench", "HRM1": "spec", "SVC2": "mcp", "HRM3": "ev", "SVC4": "mg", "HRM5": "gate",
                "OPR5": "queue", "HRM6": "land", "RDR6": "bench"},
    flow_arrow_cards={},
    old_flow=[],
    flow_overrides={},
    flow_label_right=set(),
    handoff=HANDOFF_P4,
    lanename={"OPR": "operator", "HRM": "Hermes", "SVC": "model or evidence", "RDR": "reader or bench"},
    phase="Phase 4",
)


def page():
    data = json.dumps(data_blob(), ensure_ascii=False).replace("</", "<\\/")
    tmp = ", ".join(str(s) for s in TMP_STEPS[:-1]) + " and " + str(TMP_STEPS[-1])
    svg = build_svg()
    rec = dock.load(REC)
    diffs = dock.resolve_diffs(rec, DIFFS, svg + data)
    labels = {r["id"]: dock._label(r) for r in rec["runs"]} | SHORT_LABELS   # lab 16 runs share one command
    runs_blob = dock.blob(rec, len(STEPS), diffs, labels)
    dockdata = dock.data_tag(runs_blob)
    vsvgs, viewdata, vs = views.build(STEPS, INFO, runs_blob, VIEWS)
    left = ", ".join(f'<code>{x["label"]}</code> (lesson {x["lesson"]})' for x in vs["left_out"]) or "none"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Phase 4, built step by step · Hermes lab high-level diagram</title>
<meta name="claude:search" content="Animated high-level diagram of Phase 4 of the Hermes SDK lab, built in {len(STEPS)} steps, with a one-minute summary, a step list, selectable cards, Graphify evidence and wiki links.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}{dock.CSS}{views.CSS}{embed.CSS}
</style>
</head>
<body class="jv">
<div class="app">
<main>
<div><p class="eyebrow">High-level · Labs 14–16 · built in {len(STEPS)} steps</p>
<h1>Phase 4 · landed runs and a gate over the whole loop</h1>
<p class="lede">The diagram starts from Phase 3's last picture and builds in the order the lessons did. Each step adds or changes one group of symbols. A dashed box shows one measured run and disappears at the next step. At steps with a recorded run, the dock under the diagram replays the real output of that run.</p></div>
<div class="controls">
<button id="prev" aria-label="previous step">◀</button><button id="play" class="primary">▶ play</button><button id="next" aria-label="next step">▶</button>
<button id="all">show all</button><span class="counter" id="counter"></span>
<div class="ticks" id="ticks"></div>
</div>
{views.HTML_TABS}
<div class="stage">{svg}{vsvgs}</div>{views.DEFS_SVG}
{views.HTML_BELOW}
<p class="caption" id="caption"></p>
{dock.HTML}
<footer>
<p>Layout follows <code>highlevel-generator/highlevel.py</code>, Phase 4. This version adds an OTLP export marker for lab 15, a seeded-fake marker under the port, and dotted Phase 5 outlines. The static diagram leaves lab 15 out because it reads finished traces offline. Here it is a marker below landTrace, off the loop's path. Steps {tmp} show one measured run each.</p>
<p>Step 1 copies the last picture of <code>animated_p3.py</code>. From step 2, Phase 3's own markers leave, as in <code>highlevel.py</code>'s Phase 4. They are the graph-file and engine chips, the wire label, the guard tag, graphForSpec, and the checkpoint card with its SAVE and PARKED lines. Their code is unchanged. The queue and TaskSpec cards keep Phase 3's subtitles, so the queue names <code>parkedJobs</code> from <code>queue.ts</code> and not <code>CheckpointPort</code>.</p>
<p>Correction: <code>highlevel.py</code> labels the spec source <code>tasks/*.json</code>. The loop's spec files live in <code>specs/*.json</code> (labs 06, 07 and 11). Lab 16's <code>tasks/*.json</code> hold golden tasks, which nest a spec, so step 11 names both folders.</p>
<p>Evidence comes from <code>graphify-out/graph.json</code> at the repo root. Only EXTRACTED edges are cited, and the build fails if one is missing. Term definitions are read from <code>wiki/terms/</code> when the page is built. Measured numbers come from the lesson maps for lessons 0022 to 0027 and the READMEs of labs 14 to 16. Every Phase 4 number measures the benchmark code on recordings and fakes, not a model. Code links open in VS Code at the cited line. Generator: <code>highlevel-generator/animated_p4.py</code>.</p>
<p>The dock replays output that <code>recorder/record_p4.py</code> captured on {rec["meta"]["recorded_at"][:10]}, at commit <code>{rec["meta"]["git_head"]}</code>. Each run used a copy of <code>hermes-sdk-lab</code>. No run needed the mock, because labs 14 to 16 replay recorded traces. Lines keep their recorded timing. The path of the copy is shown as <code>hermes-sdk-lab</code>.</p>
<p>Two runs at steps 19 and 20 change a file in the copy first, as the README's measurements did. One sets the audit weight from 9 to 3. The other sets ADR 0003's status back to proposed. Each change is undone after its run.</p>
<p>Every number in the dashed boxes appears in the recording, so no line is red. Yellow lines carry a number from a lesson map.</p>
<p>The tabs above the diagram switch to three more views on the same steps. The class view draws {vs["classes"]} types from the graph, with {vs["cedges"]} EXTRACTED edges between them, grouped by lab and file.</p>
<p>A type appears at the first step that cites it, or else at the first step of the lesson whose commit first declared it. Types declared after Phase 4 are left out: {left}.</p>
<p>The module view shows {vs["modules"]} modules and packages with the imports at commit <code>{vs["done"]["commit"]}</code>, which completed Phase 4. Dashed grey boxes are lab 07 and lab 12 modules from earlier phases that labs 14 and 16 import. A dashed import carries types only.</p>
<p>The data-flow view takes its nodes from <code>dataflow-generator/dataflow.py</code>. Each node appears with the high-level card it matches. Green arrows on its right replay the recorded run. Each arrow comes from one recorded line, matched by a pattern in <code>highlevel-generator/animated_p4.py</code>. The recording yields {vs["handoffs"]} such handoffs.</p>
{P0.LINKMODE}
</footer>
</main>
<aside>
<section class="box" id="top"></section>
<section class="box"><p class="eyebrow">Step by step</p><h2>How the diagram is built</h2><ol class="steps" id="steps"></ol></section>
</aside>
</div>
<script type="application/json" id="data">{data}</script>
{P0.wiki_tag()}
{dockdata}
{viewdata}
<script>{JS}{dock.JS}{views.JS}{embed.JS}</script>
</body>
</html>
"""


def narrative_md():
    out = ["# Phase 4, built step by step", "", "## One-minute summary", ""]
    out += [p + "\n" for p in SUMMARY]
    out += ["## Steps", ""]
    for i, s in enumerate(STEPS, 1):
        out += [f"### {i}. {s['t']}", "", s["what"], "", s["where"], "", s["why"], ""]
    out += ["## Cards", ""]
    for v in INFO.values():
        out += [f"### {v['t']}", "", v["role"], ""]
    return "\n".join(out)


if __name__ == "__main__":
    assert 5 <= len(STEPS) <= 25
    for k, v in INFO.items():
        assert 1 <= v["step"] <= len(STEPS), k
    svg = build_svg()
    for k in INFO:
        assert f'data-info="{k}"' in svg, f"INFO key {k} has no symbol"
    Path(sys.argv[1]).write_text(page())
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(narrative_md())
    print("written", sys.argv[1], f"({len(STEPS)} steps, {len(INFO)} selectable items)")
