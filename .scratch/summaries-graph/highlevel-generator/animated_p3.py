"""Phase 3 of the high-level lab diagram, rebuilt as a 22-step animated sequence.

Same method as animated_p0.py and animated_p1.py, whose helpers this file imports:
  - evidence comes from the repo-root Graphify graph; only EXTRACTED edges are cited, and the
    build fails if a cited node or edge is missing;
  - term definitions are read from wiki/terms/*.md at build time; a missing note fails the build;
  - measured numbers come from the lesson maps wiki/lessons/lesson-0017..0021.
The sequence starts from Phase 2's last picture (highlevel.py, Phase 2), drawn faded, and ends on
the static Phase 3 diagram of highlevel.py plus a graph-file marker, two engine markers, a guard
tag, a checkpoint card, and dotted Phase 4 outlines.
Corrections to highlevel.py's Phase 3: the spec source is specs/*.json, not tasks/*.json; the
queue card names parkedJobs and answerParked from queue.ts, because CheckpointPort is the
interpreter's save port (interpreter.ts), drawn here on its own checkpoint card; and lab 07's
runTask is not replaced: it still runs labs 08 and 11, while runGraph runs lab 12's jobs.

Usage: python3 animated_p3.py <out.html> [<narrative.md>]
"""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animated_p0 as P0  # noqa: E402  (shared lookups, card helpers, CSS)
import animated_p1 as P1  # noqa: E402  (ev_edge with a file filter, frame/texts/note/arrow, phase-neutral JS)
import dock  # noqa: E402  (terminal dock: recorded runs, lesson-vs-recording notes)
import views  # noqa: E402  (class, module and data-flow views on the same steps)
import embed  # noqa: E402  (embed mode: one component, controlled by a framing page)

ROOT, REL, GRAPH, NODES = P0.ROOT, P0.REL, P0.GRAPH, P0.NODES
W, H = 1000, 540
XB, ROWS, NW, NH, SRC_X, SRC_W = P0.XB, P0.ROWS, P0.NW, P0.NH, P0.SRC_X, P0.SRC_W
cx, nx, g, ghost, label, wiki_term = P0.cx, P0.nx, P0.g, P0.ghost, P0.label, P0.wiki_term
ev_node, ev_edge = P0.ev_node, P1.ev_edge
frame, texts, variants, note, arrow, hitline, el = P1.frame, P1.texts, P1.variants, P1.note, P1.arrow, P1.hitline, P1.el
RED, SLATE = "#b85450", "#5a7d9a"

LESSONS = {
    "0013": ("MCP Anatomy", "lessons/0013-mcp-anatomy.html", "wiki/lessons/lesson-0013-mcp-anatomy.md"),
    "0016": ("Evidence Enters the Loop", "lessons/0016-evidence-enters-the-loop.html", "wiki/lessons/lesson-0016-evidence-enters-the-loop.md"),
    "0017": ("Thinking in State Graphs", "lessons/0017-thinking-in-state-graphs.html", "wiki/lessons/lesson-0017-thinking-in-state-graphs.md"),
    "0018": ("The Loop Walks the Graph", "lessons/0018-the-loop-walks-the-graph.html", "wiki/lessons/lesson-0018-the-loop-walks-the-graph.md"),
    "0019": ("Interruption Is a State", "lessons/0019-interruption-is-a-state.html", "wiki/lessons/lesson-0019-interruption-is-a-state.md"),
    "0020": ("LangGraph.js, Evaluated", "lessons/0020-langgraph-js-evaluated.html", "wiki/lessons/lesson-0020-langgraph-js-evaluated.md"),
    "0021": ("The Spec Decides the Graph", "lessons/0021-the-spec-decides-the-graph.html", "wiki/lessons/lesson-0021-the-spec-decides-the-graph.md"),
    "0024": ("Landing the Outputs", "lessons/0024-landing-the-outputs.html", "wiki/lessons/lesson-0024-landing-the-outputs.md"),
    "0027": ("The Regression Gate", "lessons/0027-the-regression-gate.html", "wiki/lessons/lesson-0027-the-regression-gate.md"),
}
for k, (_, l, m) in LESSONS.items():
    assert (ROOT / l).exists() and (ROOT / m).exists(), f"lesson {k} files missing"
assert (ROOT / "docs/adr/0001-skip-langgraph-js-keep-the-port.md").exists(), "ADR 0001 missing"


def lessons(*ks):
    return [dict(n=k, title=LESSONS[k][0], href=P0.links.repo_href(LESSONS[k][1]), map=P0.links.repo_href(LESSONS[k][2]), obs=LESSONS[k][2][:-3]) for k in ks]


L12, L13 = "12-workflow-graph/", "13-graph-orchestration/"

# ------------------------------------------------------------------ the 22 steps
STEPS = [
    dict(t="Where Phase 2 ended", lab="Phase 2",
         what="Phase 2's last picture returns, drawn faded: three sources, the supervisor loop with five exits, six cards and two dotted Phase 3 outlines. EvidencePort is the focal box.",
         where="Each faded box keeps its Phase 2 slot. Phase 3 keeps most of them and changes three: the loop bar, ApprovalPort and the Zod bar.",
         why="Phase 3 changes how the loop is driven, not what it calls. The faded start shows which boxes stay and which ones change.",
         ev=[ev_edge("Lab 12 — Workflow graph", "references", "Lab 11 — Evidence enters the loop"),
             ev_node("EvidencePort", "11-evidence-in-the-loop/src/context-pack.ts")],
         terms=["evidence-port", "context-pack", "mcp"], les=["0016"]),
    dict(t="What Phase 3 keeps", lab="lab 12",
         what="The sources, TaskSpec, ModelGateway, gateToolCall, TracePort and EvidencePort turn solid, with their edges. EvidencePort loses the accent colour. The two adapter markers under ModelGateway are dropped, and both adapters stay in lab 07.",
         where="Every one keeps its slot. Lab 12 imports this code from lab 07 and copies nothing.",
         why="The boxes must stand before the graph can drive them. Lab 12 moves the supervisor's work into handlers and leaves each port unchanged.",
         ev=[ev_edge("handlers.ts", "imports", "gateToolCall()", L12),
             ev_edge("handlers.ts", "imports", "ModelGateway", L12),
             ev_edge("handlers.ts", "imports", "TracePort", L12),
             ev_edge("handlers.ts", "imports", "AdmittedPack", L12)],
         terms=["port", "model-gateway", "approval-gate", "trace"], les=["0017", "0018"]),
    dict(t="The lifecycle written as data", lab="lab 12 · lesson 0017",
         what="A marker for graphs/job-lifecycle.json appears on the loop bar. It holds 13 nodes, 26 edges and 6 guard names.",
         where="It sits on the loop bar in place of the five exit tags, because each exit is a terminal node in the file.",
         why="The graph must exist before anything walks it. A strict parse admits the file, and a claims key or an events key is refused.",
         ev=[ev_edge("Thinking in State Graphs", "references", "Workflow graph as admitted data"),
             ev_edge("load-graph.ts", "imports", "admitWorkflowGraph()", L12),
             ev_node("WorkflowGraphSchema", L12 + "src/workflow-graph.ts"),
             ev_node("GRAPH_PATH", L12 + "src/main.ts")],
         terms=["workflow-graph", "terminal-node", "zod-schema"], les=["0017"]),
    dict(t="Recorded runs walk the graph", lab="lab 12 · part B",
         what="A walk reads six recorded traces against the graph. All six are legal and complete, and together they take 10 of the 26 edges.",
         where="The result hangs under TracePort, because the walk reads the trace files that TracePort wrote.",
         why="It needs the graph from step 3. The walk makes 0 model calls. A trace with one line moved is refused at line 3.",
         ev=[ev_edge("Trace walker", "references", "Workflow graph as admitted data"),
             ev_edge("Recorded-trace legality walker", "references", "TracePort JSONL record"),
             ev_edge("partB_replayTheRecordings()", "calls", "walk()", L12),
             ev_node("walk()", L12 + "src/walker.ts")],
         terms=["trace", "workflow-graph"], les=["0017"]),
    dict(t="A guard on the hold edge", lab="lab 12 · lesson 0017",
         what="A tag named gate_held appears on the HOLD edge. A guard is a named rule that must pass before a move.",
         where="It sits on the edge from the gate down to the operator's slot, which is the edge gating to awaiting_approval.",
         why="The gate's hold answer becomes an edge rule here. Each of the six guards reads only the event the run is leaving.",
         ev=[ev_edge("Workflow graph as admitted data", "references", "Named edge guard"),
             ev_edge("Trace walker", "references", "Named edge guard"),
             ev_node("jobLifecycleGuards", L12 + "src/guards.ts")],
         terms=["guard", "approval-gate"], les=["0017"]),
    dict(t="The graph drives the loop", lab="lab 12 · lesson 0018",
         what="The loop bar becomes the workflow graph bar, in slate. The function runGraph now picks each move, and its three drops are drawn again.",
         where="It keeps the loop bar's place, because it drives every card under it.",
         why="Lesson 0017's graph only described the supervisor. Now each node handler names the move it wants, and the graph allows or refuses it.",
         ev=[ev_edge("The Loop Walks the Graph", "references", "Graph interpreter and node handlers"),
             ev_edge("Graph interpreter and node handlers", "references", "Workflow graph as admitted data"),
             ev_edge("handlers.ts", "imports", "runGraph()", L12),
             ev_node("runGraph()", L12 + "src/interpreter.ts"),
             ev_node("jobLifecycleHandlers", L12 + "src/handlers.ts")],
         terms=["graph-interpreter", "node-handler", "workflow-graph"], les=["0018"]),
    dict(t="A move the graph lacks", lab="lab 12 · part E",
         what="One edge is removed from the file: tool_ran to calling. The audit job is refused at step 5, after 1 of 2 model calls.",
         where="The result sits in the empty slot under ModelGateway, because the refusal stops the second call.",
         why="It needs the driving graph from step 6. A move the graph does not hold now ends the run as a typed refusal.",
         ev=[ev_edge("Graph-driven handlers and typed move refusal", "implements", "Admitted workflow graph"),
             ev_edge("partE_anEdgeTheGraphDoesNotHold()", "calls", "startJob()", L12),
             ev_node("Refusal", L12 + "src/interpreter.ts")],
         terms=["graph-interpreter", "workflow-graph"], les=["0018"]),
    dict(t="A checkpoint after every step", lab="lab 12 · lesson 0018",
         what="A checkpoint card appears, with a dashed SAVE line from the graph bar. One file per job holds the step, the node and the state.",
         where="It takes the record column, third row. The trace holds what the run did, and the checkpoint holds where the run is.",
         why="It needs the interpreter from step 6, which saves after each move. A Zod parse admits the file when it is read back.",
         ev=[ev_edge("Graph interpreter and node handlers", "references", "Per-step checkpoint"),
             ev_node("CheckpointPort", L12 + "src/interpreter.ts"),
             ev_edge("JobOptions", "references", "CheckpointPort", L12),
             ev_edge("checkpoint.ts", "imports", "JobStateSchema", L12),
             ev_node("CHECKPOINT_DIR", L12 + "src/main.ts")],
         terms=["checkpoint", "port", "zod-schema"], les=["0018"]),
    dict(t="Killed, then resumed two ways", lab="lab 12 · part F",
         what="A run is killed at step 4 while a held call waits. The trace resume lands at 3 calls and 110 tokens.",
         where="The result hangs between TracePort and the checkpoint, because it compares the two records.",
         why="It needs the checkpoint from step 8. The checkpoint resume keeps the held call and asks the operator again. It lands at 2 calls and 80 tokens.",
         ev=[ev_edge("Checkpoint versus trace resume", "references", "Per-step checkpoint"),
             ev_edge("Checkpoint versus trace resume", "references", "Resume by folding trace events"),
             ev_edge("partF_killedAndResumed()", "calls", "resumeJob()", L12)],
         terms=["checkpoint", "trace"], les=["0018"]),
    dict(t="The parked-job queue, the focal box", lab="lab 12 · lesson 0019",
         what="ApprovalPort becomes the parked-job queue, the focal box. The HOLD edge turns to the accent colour.",
         where="It keeps ApprovalPort's slot under the gate, because it answers the same held call.",
         why="A held call now parks the run, and the process exits. The run waits as a checkpoint, so any later process can answer it.",
         ev=[ev_edge("Interruption Is a State", "references", "Parked run"),
             ev_edge("Interruption Is a State", "references", "Three-level approval gate"),
             ev_node("PARKING_NODE", L12 + "src/queue.ts"),
             ev_node("answerParked()", L12 + "src/queue.ts")],
         terms=["parked-run", "approval-queue", "approval-gate"], les=["0019"]),
    dict(t="The queue reads the checkpoints", lab="lab 12 · lesson 0019",
         what="An accent arrow labelled PARKED runs from the checkpoint card to the queue.",
         where="It climbs from the record column into the decide column, because the queue is built from checkpoint files.",
         why="It needs both cards. The queue holds no list of its own: it keeps each checkpoint that stands at awaiting_approval with no verdict.",
         ev=[ev_edge("Approval queue derived from checkpoints", "references", "Per-step checkpoint"),
             ev_edge("Parked approval queue across separate processes", "references", "Checkpoint state versus trace-based resume"),
             ev_edge("queue.ts", "imports", "JobCheckpoint", L12),
             ev_node("parkedJobs()", L12 + "src/queue.ts")],
         terms=["approval-queue", "checkpoint"], les=["0019"]),
    dict(t="A held call parks the run", lab="lab 12 · parts G–H",
         what="Part G parks the held audit at step 4, after 1 of 2 model calls, with four trace lines. Part H finds one waiting job.",
         where="The result sits under ModelGateway, because the park stops the run before its second call.",
         why="It needs the queue from steps 10 and 11. Each part runs in its own shell, so the queue is read by a new process.",
         ev=[ev_edge("partG_aHeldCallParksTheRun()", "calls", "startJob()", L12),
             ev_edge("partH_theQueue()", "calls", "parkedJobs()", L12),
             ev_edge("readCheckpointDir()", "calls", "admitCheckpoint()", L12)],
         terms=["parked-run", "approval-queue"], les=["0019"]),
    dict(t="A verdict from another process", lab="lab 12 · part I",
         what="A dashed arrow carries the verdict from the queue into the checkpoint. The trace file is not touched.",
         where="It runs from the queue to the checkpoint card, because the verdict is written into the checkpoint's state.",
         why="It needs a parked job from step 12. An answer for a job that already landed is refused.",
         ev=[ev_edge("partI_theVerdict()", "calls", "answerParked()", L12),
             ev_edge("Approval queue derived from checkpoints", "conceptually_related_to", "Verdict is state first")],
         terms=["approval-queue", "checkpoint"], les=["0019"]),
    dict(t="The parked run resumes", lab="lab 12 · part J",
         what="A third process resumes the run. It lands at 2 model calls and 80 tokens, the same as lesson 0018's in-process resume.",
         where="The result sits under ModelGateway, because the resumed run makes the second call.",
         why="It needs the verdict from step 13. The handler records the approval event, and the trace grows to nine lines in one file.",
         ev=[ev_edge("partJ_theResume()", "calls", "resumeJob()", L12),
             ev_edge("Approval queue derived from checkpoints", "references", "Parked run")],
         terms=["parked-run", "trace"], les=["0019"]),
    dict(t="Two engines behind one signature", lab="lab 13 · lesson 0020",
         what="Two markers appear on the graph bar: lab 12's interpreter and LangGraph.js. Both run the graph behind the signature of runGraph.",
         where="They sit on the bar, because the engine is the part of the bar that walks the graph.",
         why="Lab 13 tests a framework against lab 12's own interpreter. A router on each node asks lab 12's findOpenEdge, so the rules stay on the edges.",
         ev=[ev_edge("Lesson 0020 — LangGraph.js, Evaluated", "references", "LangGraph.js"),
             ev_edge("LangGraph.js", "implements", "runGraph engine port"),
             ev_edge("langgraph-runner.ts", "imports", "findOpenEdge()", L13),
             ev_node("runGraph()", L13 + "src/langgraph-runner.ts"),
             ev_node("swapTheInterpreter()", L13 + "vitest.config.ts")],
         terms=["langgraph-js", "conditional-edge", "port"], les=["0020"]),
    dict(t="Lab 12's tests on the framework", lab="lab 13 · pnpm test",
         what="Lab 12's 74 tests pass in lab 13 unchanged, with the interpreter swapped for the framework. Thirty of them reach runGraph.",
         where="The result sits under ModelGateway, in the slot the earlier results used.",
         why="It needs both engines from step 15. In part A the same audit lands, and the two records disagree in size: 7 checkpoints against 10.",
         ev=[ev_edge("runGraph signature as engine-substitution port", "references", "Graph-driven handlers"),
             ev_edge("partA_sameJobTwoRecords()", "calls", "frameworkCheckpoints()", L13),
             ev_edge("vitest.config.ts", "contains", "swapTheInterpreter()", L13)],
         terms=["checkpointer", "conditional-edge"], les=["0020"]),
    dict(t="One pause, two records", lab="lab 13 · parts B–C",
         what="Part B pauses the held audit with interrupt() and resumes it with Command. It lands at 2 calls and 80 tokens.",
         where="The result sits under ModelGateway again, and disappears at the next step.",
         why="It needs the framework engine. Two records now say the job waits: lab 12's checkpoint and the framework's thread. Part C's answer \"maybe\" is refused.",
         ev=[ev_edge("Native interrupt and Command resume", "references", "LangGraph checkpointer and thread"),
             ev_edge("LangGraph interrupt, Command resume and MemorySaver", "conceptually_related_to", "Parked approval queue"),
             ev_edge("partB_pausedAndResumed()", "calls", "answerOnThread()", L13),
             ev_edge("partC_refusedAnswer()", "calls", "waitingAt()", L13)],
         terms=["interrupt", "thread", "checkpointer"], les=["0020"]),
    dict(t="The spec decides the graph", lab="lab 13 · lesson 0021",
         what="An arrow labelled graphForSpec climbs from TaskSpec to the graph bar. Each job runs on a graph cut down from its spec.",
         where="It rises through the empty admit slot, because the admitted spec is the input that cuts the graph.",
         why="A job that holds nothing still had the approval edge in lab 12. Now an empty approvalRequired list removes that node and its 5 edges.",
         ev=[ev_edge("Lesson 0021 — The Spec Decides the Graph", "references", "TaskSpec-derived job graph"),
             ev_edge("approvalRequired graph pruning", "rationale_for", "TaskSpec-derived job graph"),
             ev_edge("evidenceQueries graph pruning", "rationale_for", "TaskSpec-derived job graph"),
             ev_edge("graph-for-spec.ts", "imports", "admitWorkflowGraph()", L13),
             ev_edge("graph-for-spec.ts", "imports", "TaskSpec", L13)],
         terms=["job-graph", "task-spec"], les=["0021"]),
    dict(t="Job graphs, measured", lab="lab 13 · parts D–E",
         what="The audit's job graph has 11 nodes, 17 edges and 3 guards, against 13, 26 and 6 for the full graph.",
         where="The result sits under ModelGateway, where the earlier results sat.",
         why="It needs graphForSpec from step 18. A held spec on the audit's graph is refused at step 4. A missing pack is refused at step 1, with 0 calls.",
         ev=[ev_edge("partD_threeSpecsThreeGraphs()", "calls", "graphForSpec()", L13),
             ev_edge("partE_runsUnderTheJobGraph()", "calls", "dispatch()", L13),
             ev_edge("dispatch()", "calls", "requireJobGraph()", L13),
             ev_edge("Trace walk against the spec's job graph", "references", "TaskSpec-derived job graph")],
         terms=["job-graph", "guard"], les=["0021"]),
    dict(t="ADR 0001 skips the framework", lab="lesson 0021 · ADR 0001",
         what="The LangGraph.js marker turns dashed and reads skipped, ADR 0001. Lab 12's interpreter keeps the graph.",
         where="The change is on the bar, on the engine marker that the decision removes.",
         why="Lessons 0018 to 0021 measured both engines first. The framework replaced 66 lines of loop with 157 lines and 21 packages, and it kept a second record.",
         ev=[ev_edge("Lesson 0021 — The Spec Decides the Graph", "cites", "ADR 0001"),
             ev_edge("Lab 13 — LangGraph evaluation", "references", "ADR 0001"),
             ev_edge("ADR 0001 — Skip LangGraph.js, keep the port", "references", "runGraph signature as engine-substitution port")],
         terms=["architecture-decision-record", "port", "langgraph-js"], les=["0021"]),
    dict(t="Zod at two new boundaries", lab="labs 12–13",
         what="The Zod bar turns solid and adds the workflow graph and the checkpoint to its list.",
         where="It spans the whole width, because the rule applies at every boundary, not in one box.",
         why="Phase 3 added two files that cross a process boundary. Each one is parsed when read, and a job graph goes through the same parse.",
         ev=[ev_node("WorkflowGraphSchema", L12 + "src/workflow-graph.ts"),
             ev_node("CheckpointSchema", L12 + "src/checkpoint.ts"),
             ev_node("JobStateSchema", L12 + "src/job-state.ts"),
             ev_edge("readCheckpointDir()", "calls", "admitCheckpoint()", L12)],
         terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0017", "0018"]),
    dict(t="What Phase 4 fills in", lab="labs 14–16",
         what="Dotted outlines appear for landTrace, joined to TracePort, and for a benchmark gate bar under the Zod bar.",
         where="Phase 4 puts landTrace in the record column, second row. The benchmark gate spans the width, because it judges the whole loop.",
         why="Phase 3 ends a run but leaves no landed output. Lab 14 lands each finished trace, and it lands nothing while a run is parked.",
         ev=[ev_edge("Land failed runs, do not land parked runs", "references", "Parked approval queue across separate processes")],
         terms=["artifact", "golden-task", "benchmark"], les=["0024", "0027"]),
]

SUMMARY = [
    "Phase 3 covers labs 12 and 13 and lessons 0017 to 0021. The loop's control flow becomes data: a workflow graph of 13 nodes and 26 edges.",
    "Lab 12 writes the graph, walks recorded traces against it, and then lets it drive the run. "
    "The function runGraph runs a handler, asks the graph whether the move exists, and saves a checkpoint after every step.",
    "A held call now parks the run. The parked-job queue is the set of checkpoints waiting at awaiting_approval, so another process can answer later.",
    "Lab 13 runs the same graph on LangGraph.js and cuts each job's graph from its spec. ADR 0001 skips the framework and keeps the interpreter. "
    "The focal box is the parked-job queue, because it lets a job wait without a process.",
]

# ------------------------------------------------------------------ card information
S = {i: st for i, st in enumerate(STEPS, 1)}
INFO = {
    "band": dict(t="Stage band", kind="frame", step=1,
                 role="It fixes the five columns that all six phase diagrams share. Phase 3 adds no column and moves no box between columns.",
                 ev=[], terms=[], les=[]),
    "zone-out": dict(t="Outside the loop", kind="zone", step=1,
                     role="It holds what the loop reads but does not own: the model service, the spec files and the MCP server.",
                     ev=[], terms=[], les=["0016"]),
    "zone-loop": dict(t="Hermes loop · hermes-sdk-lab", kind="zone", step=1,
                      role="It holds the code the labs write. In Phase 3 the graph bar drives it, and the checkpoint keeps its place across processes.",
                      ev=S[2]["ev"][:1], terms=["workflow-graph"], les=["0017"]),
    "model": dict(t="Model service", kind="source card", step=1,
                  role="It answers model calls. Labs 12 and 13 use lab 07's fake gateway with scripted replies, so no part needs the mock or a network.",
                  ev=S[2]["ev"][1:2], terms=["fake", "model-gateway"], les=["0018"]),
    "wire": dict(t="The wire", kind="edge", step=1,
                 role="It carries each model call out and each reply in. Phase 3 does not change it: the handler for calling makes the same gateway call as lab 07's supervisor.",
                 ev=S[2]["ev"][1:2], terms=["model-gateway"], les=["0018"]),
    "tasks": dict(t="Spec files · specs/*.json", kind="source card", step=1,
                  role="Operator files that describe one job each. Labs 12 and 13 build their audit specs in code with the same admitTaskSpec parse.",
                  ev=[S[18]["ev"][4]], terms=["task-spec", "json-boundary"], les=["0021"]),
    "task-edge": dict(t="Spec files to TaskSpec", kind="edge", step=1,
                      role="It carries spec bytes to the parse that admits them. Phase 3 does not change it.",
                      ev=[], terms=["task-spec"], les=[]),
    "mcp": dict(t="MCP server", kind="source card", step=1,
                role="It answers evidence queries over stdio. Phase 3 does not change it. In lesson 0021 the spec's evidence queries decide whether the grounded node stays.",
                ev=S[18]["ev"][2:3], terms=["mcp"], les=["0013", "0021"]),
    "mcp-edge": dict(t="MCP server to EvidencePort", kind="edge", step=1,
                     role="It carries evidence bundles to EvidencePort. Phase 3 does not change it.",
                     ev=[], terms=["mcp", "evidence-port"], les=["0016"]),
    "spec": dict(t="TaskSpec", kind="card", step=1,
                 role="It admits a job or refuses it. From lesson 0021 the admitted spec also cuts the job's graph: an empty approval list removes the approval node.",
                 ev=S[18]["ev"][:2], terms=["task-spec", "job-graph"], les=["0021"]),
    "spec2mg": dict(t="Spec to call", kind="edge", step=1,
                    role="It carries the admitted spec into each model call. Phase 3 does not change it.",
                    ev=[], terms=["task-spec"], les=[]),
    "mg": dict(t="ModelGateway", kind="card · port", step=1,
               role="It is the one interface for model calls. The handler for calling uses it exactly as lab 07's supervisor did.",
               ev=S[2]["ev"][1:2], terms=["model-gateway", "port"], les=["0018"]),
    "ev": dict(t="EvidencePort", kind="card · port", step=1,
               role="Phase 2's focal box. Its pack is admitted before the run starts and used in the grounded node, which is one node of the graph.",
               ev=S[1]["ev"][1:] + S[2]["ev"][3:4], terms=["evidence-port", "context-pack"], les=["0016", "0018"]),
    "ev2mg": dict(t="Evidence to call", kind="edge", step=1,
                  role="It carries the admitted pack into the first model call. Phase 3 does not change it.",
                  ev=[], terms=["context-pack"], les=["0016"]),
    "gate": dict(t="gateToolCall", kind="card", step=1,
                 role="It still answers not_permitted, auto or hold. Its answer now picks an edge: gate_held leads to awaiting_approval, gate_decided to the tool.",
                 ev=S[2]["ev"][:1] + S[5]["ev"][2:], terms=["approval-gate", "guard"], les=["0017"]),
    "reply": dict(t="REPLY edge", kind="edge", step=1,
                  role="It carries each reply to the gate. In the graph two guards split it: reply_wants_tool leads to gating, and reply_finished leads to landed.",
                  ev=S[5]["ev"][2:], terms=["guard"], les=["0017"]),
    "tp": dict(t="TracePort", kind="card · port", step=1,
               role="It appends one event per decision. Phase 3 keeps the trace vocabulary unchanged, so a resumed run continues the same file.",
               ev=S[2]["ev"][2:3] + S[4]["ev"][1:2], terms=["trace", "json-lines"], les=["0017", "0019"]),
    "event": dict(t="EVENT edge", kind="edge", step=1,
                  role="It carries each decision to TracePort. Phase 3 does not change it.",
                  ev=[], terms=["trace"], les=[]),
    "bar": dict(t="Workflow graph · runGraph", kind="bar", step=1,
                role="Until step 6 it is Phase 2's supervisor loop. From step 6 runGraph drives each card: run a handler, check the edge, save a checkpoint, move.",
                ev=S[6]["ev"], terms=["workflow-graph", "graph-interpreter", "node-handler"], les=["0018"]),
    "old-ap": dict(t="ApprovalPort (Phase 2)", kind="faded card", step=1,
                   role="It asked an operator in the same process and waited. In step 10 the parked-job queue takes its slot.",
                   ev=S[10]["ev"][1:2], terms=["approval-gate", "default-deny"], les=["0019"]),
    "hold": dict(t="HOLD edge", kind="edge", step=1,
                 role="It carries a held call from the gate. In the graph it is the edge gating to awaiting_approval, under the guard gate_held. From step 10 it is accent.",
                 ev=S[5]["ev"], terms=["guard", "approval-gate"], les=["0017", "0019"]),
    "exits": dict(t="Five exits (Phase 2)", kind="faded tags", step=1,
                  role="The supervisor loop's exits. In the graph file each one is a terminal node, so the graph-file marker takes their place at step 3.",
                  ev=S[3]["ev"][:1], terms=["terminal-node"], les=["0017"]),
    "chips": dict(t="Adapter markers (Phase 2)", kind="faded marks", step=1,
                  role="The SDK adapter and the fake gateway behind ModelGateway. Both stay in lab 07, and labs 12 and 13 run every job on the fake.",
                  ev=S[2]["ev"][1:2], terms=["fake", "model-gateway"], les=["0018"]),
    "g-graph": dict(t="Phase 3 outline · runGraph", kind="faded outline", step=1,
                    role="Phase 2's dotted outline for this phase's loop bar. The workflow graph bar fills it at step 6.",
                    ev=S[6]["ev"][:1], terms=["graph-interpreter"], les=["0018"]),
    "g-queue": dict(t="Phase 3 outline · parked-job queue", kind="faded outline", step=1,
                    role="Phase 2's dotted outline for the queue. At step 10 the queue takes ApprovalPort's slot instead.",
                    ev=S[10]["ev"][:1], terms=["approval-queue"], les=["0019"]),
    "gfile": dict(t="Graph file · job-lifecycle.json", kind="marker", step=3,
                  role="The graph, read from graphs/job-lifecycle.json: 13 nodes, 26 edges, 6 guard names. It holds names only, and a strict parse admits it.",
                  ev=S[3]["ev"], terms=["workflow-graph", "terminal-node", "zod-schema"], les=["0017"]),
    "walk": dict(t="Six recordings walked", kind="temporary mark", step=4,
                 role="Six recordings from labs 07 and 11 walked legal and complete, taking 10 of 26 edges, with 0 model calls.",
                 ev=S[4]["ev"], terms=["trace", "workflow-graph"], les=["0017"]),
    "guard": dict(t="Guard · gate_held", kind="tag", step=5,
                  role="The guard on the hold edge. It passes when the event being left is a gate decision of hold.",
                  ev=S[5]["ev"], terms=["guard"], les=["0017"]),
    "noedge": dict(t="A refused move", kind="temporary mark", step=7,
                   role="With tool_ran to calling removed from the file, the audit job was refused at step 5 after 1 of 2 model calls.",
                   ev=S[7]["ev"], terms=["graph-interpreter"], les=["0018"]),
    "cp": dict(t="Checkpoint · checkpoints/*.json", kind="card · file", step=8,
               role="One file per job, replaced after every step through CheckpointPort. It holds the step, the node and the state, and refuses an events key.",
               ev=S[8]["ev"], terms=["checkpoint", "port", "zod-schema"], les=["0018"]),
    "save": dict(t="SAVE line", kind="edge", step=8,
                 role="It shows runGraph saving a checkpoint after each move. A resume reads the file back and starts from that node.",
                 ev=S[8]["ev"][1:3], terms=["checkpoint", "graph-interpreter"], les=["0018"]),
    "kill": dict(t="Two resumes compared", kind="temporary mark", step=9,
                 role="The run was killed at step 4. The trace rebuild dropped the unanswered ask, so the model was asked again. The checkpoint kept the ask, so the operator was asked again.",
                 ev=S[9]["ev"], terms=["checkpoint", "trace"], les=["0018"]),
    "ap": dict(t="Parked-job queue", kind="focal card", step=10,
               role="The set of checkpoints that stand at awaiting_approval with no verdict. It lets a job wait with no process behind it, and any process can answer.",
               ev=S[10]["ev"] + S[11]["ev"][3:], terms=["approval-queue", "parked-run"], les=["0019"]),
    "parked": dict(t="PARKED edge", kind="edge", step=11,
                   role="It shows the queue built from checkpoint files. It is accent because it ends at the focal box.",
                   ev=S[11]["ev"], terms=["approval-queue", "checkpoint"], les=["0019"]),
    "park": dict(t="Parked and queued", kind="temporary mark", step=12,
                 role="Part G parked the held audit at step 4 with four trace lines. Part H read two checkpoint files and found one waiting.",
                 ev=S[12]["ev"], terms=["parked-run"], les=["0019"]),
    "verdict": dict(t="The verdict", kind="temporary mark", step=13,
                    role="Part I wrote approved into the checkpoint's state. The trace gets the approval event only when the run resumes.",
                    ev=S[13]["ev"], terms=["approval-queue"], les=["0019"]),
    "resumej": dict(t="The resume", kind="temporary mark", step=14,
                    role="Part J landed at 2 model calls and 80 tokens. The gap between the gate line and the approval line was 19 seconds.",
                    ev=S[14]["ev"], terms=["parked-run", "trace"], les=["0019"]),
    "eng12": dict(t="Engine · lab 12 interpreter", kind="marker", step=15,
                  role="The loop in interpreter.ts, 66 code lines of traversal. ADR 0001 keeps it as the engine that runs every job.",
                  ev=S[6]["ev"][3:4] + S[20]["ev"][2:], terms=["graph-interpreter"], les=["0018", "0021"]),
    "englg": dict(t="Engine · LangGraph.js", kind="marker", step=15,
                  role="Lab 13's runner builds a StateGraph from lab 12's graph and keeps runGraph's type. A test plugin swaps it in for lab 12's interpreter.",
                  ev=S[15]["ev"], terms=["langgraph-js", "conditional-edge", "checkpointer"], les=["0020"]),
    "swap": dict(t="Lab 12's tests on the framework", kind="temporary mark", step=16,
                 role="Lab 12's 74 tests passed on the framework. Part A landed the audit, with 7 checkpoints from lab 12's port and 10 from the framework.",
                 ev=S[16]["ev"], terms=["checkpointer"], les=["0020"]),
    "pause": dict(t="One pause, two records", kind="temporary mark", step=17,
                  role="Part B paused at step 4 and resumed with Command. Part C's resume value \"maybe\" was refused, and the thread still waited.",
                  ev=S[17]["ev"], terms=["interrupt", "thread"], les=["0020"]),
    "g4s": dict(t="graphForSpec edge", kind="edge", step=18,
                role="It carries the admitted spec into the graph. The function removes what the spec makes unreachable, and the result passes admitWorkflowGraph.",
                ev=S[18]["ev"], terms=["job-graph", "task-spec"], les=["0021"]),
    "jobgraph": dict(t="Job graphs, measured", kind="temporary mark", step=19,
                     role="The audit's job graph has 11 nodes, 17 edges and 3 guards. Both refusals happen on either engine.",
                     ev=S[19]["ev"], terms=["job-graph"], les=["0021"]),
    "adr": dict(t="ADR 0001 · skip LangGraph.js, keep the port", kind="marker", step=20,
                role="The course's first architecture decision record. It skips the framework and keeps runGraph's signature as the place a later engine plugs in.",
                ev=S[20]["ev"], terms=["architecture-decision-record", "port"], les=["0021"]),
    "zod": dict(t="Zod boundary schemas", kind="bar", step=1,
                role="One rule across the loop: bytes from outside are parsed before typed code uses them. Phase 3 adds the graph file and the checkpoint.",
                ev=S[21]["ev"], terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0017", "0018"]),
    "g-land": dict(t="landTrace (Phase 4)", kind="outline", step=22,
                   role="Lab 14 turns each finished trace into artifact.json. A parked run is not landed until it resumes and ends.",
                   ev=S[22]["ev"], terms=["artifact"], les=["0024"]),
    "g-bench": dict(t="Benchmark gate (Phase 4)", kind="outline", step=22,
                    role="Lab 16 scores golden tasks against benchmark-v1 and judges any loop that runs them.",
                    ev=S[22]["ev"], terms=["golden-task", "benchmark"], les=["0027"]),
    "lg-old": dict(t="Legend · from Phase 2", kind="legend", step=1, role="A faded box is Phase 2's version. Phase 3 keeps it or changes it.", ev=[], terms=[], les=[]),
    "lg-data": dict(t="Legend · data passes", kind="legend", step=1, role="A grey arrow means data moves in the arrow's direction.", ev=[], terms=[], les=[]),
    "lg-drive": dict(t="Legend · driven by the bar", kind="legend", step=1, role="A dashed drop from the top bar means the loop calls this box on every step.", ev=[], terms=["graph-interpreter"], les=["0018"]),
    "lg-tmp": dict(t="Legend · one measured run", kind="legend", step=4, role="A dashed box shows one measured run from a lesson map. It disappears at the next step.", ev=[], terms=[], les=[]),
    "lg-guard": dict(t="Legend · guard on an edge", kind="legend", step=5, role="A rounded tag on an edge names the guard that must pass before that move.", ev=[], terms=["guard"], les=["0017"]),
    "lg-slate": dict(t="Legend · new in Phase 3", kind="legend", step=6, role="A slate bar is new or changed in this phase.", ev=[], terms=[], les=[]),
    "lg-focal": dict(t="Legend · focal box", kind="legend", step=10, role="The accent card is the one idea this phase adds that every later phase keeps.", ev=[], terms=[], les=[]),
    "lg-accent": dict(t="Legend · touches the focal box", kind="legend", step=10, role="An accent arrow starts or ends at the focal box.", ev=[], terms=[], les=[]),
    "lg-later": dict(t="Legend · arrives later", kind="legend", step=1, role="A dotted outline marks a slot a later phase fills. Until steps 6 and 10 the outlines are Phase 3's own. From step 22 they belong to Phase 4.", ev=[], terms=[], les=[]),
}


# ------------------------------------------------------------------ SVG helpers
def dashed(d):
    """A dashed arrow. P1.arrow sets pathLength="1", which scales a 4,3 dash past the whole path and
    draws it solid, and the draw-in CSS overrides the dash too; so drop both here."""
    return arrow(d, dash="4,3", cls="").replace(' pathLength="1"', "")


def card(x, y, w, role, name, s1, s2, focal=False, dash=None):
    return frame(x, y, w, NH, role, focal=focal, dash=dash) + texts(x, y, w, name, s1, s2, focal)


def pair(key, body, new_from=2, old_to=1, new_body=None, cls="pop"):
    """Phase 2's faded version up to old_to, then the live version from new_from."""
    return (el(key, 1, body, to=old_to, cls="old")
            + el(key, new_from, new_body if new_body is not None else body, cls=cls))


def chip(x, y, w, n1, n2, dash=None, muted=False):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    op = ' opacity=".7"' if muted else ""
    return (f'<rect class="hit" x="{x}" y="{y}" width="{w}" height="30" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"{d}/>'
            f'<g{op}><text class="sub strong" x="{x + w / 2:.0f}" y="{y + 13}" text-anchor="middle">{escape(n1)}</text>'
            f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 24}" text-anchor="middle">{escape(n2)}</text></g>')


def zod_bar(sub):
    return (f'<rect class="hit" x="4" y="388" width="960" height="40" rx="6" fill="rgba(184,84,80,.05)" stroke="{RED}" stroke-width="1"/>'
            f'<rect x="12" y="396" width="56" height="12" rx="2" fill="none" stroke="{RED}" stroke-width=".8"/>'
            f'<text class="role" x="40" y="405" text-anchor="middle" fill="{RED}">SECURITY</text>'
            f'<text class="name" x="80" y="406">Zod boundary schemas</text>'
            f'<text class="sub" x="80" y="419">{escape(sub)}</text>')


def build_svg():
    C0, C1, C2, C3, C4 = (nx(c) for c in range(5))
    R0, R1, R2 = ROWS
    o = [f'<svg id="dia" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="p3t p3d">',
         '<title id="p3t">Phase 3 · the loop becomes a graph that can park a job</title>',
         '<desc id="p3d">High-level diagram of labs 12 and 13, built in 22 steps: a workflow graph file, a walk of recorded traces, '
         'a graph that drives the loop, a checkpoint after every step, a parked-job queue, LangGraph.js tested and skipped, and job graphs cut from the spec.</desc>',
         '<defs>'
         '<marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
         '<marker id="ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
         '<marker id="ars" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="var(--muted)"/></marker>'
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern>'
         f'<path id="p-verdict" d="M{C3 + NW:.0f} 250 H822 Q830 250 830 258 V{R2}"/>'
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots)" opacity=".55"/>']

    # 1 · band and zones
    s, e = g("band", 1, info="band", cls="pop")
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

    # 22 · ghosts first, so they sit under everything
    o.append(el("g-land", 22, ghost(C4, R1, NW, NH, "landTrace", "artifact.json per run · lab 14")
                + f'<path d="M{cx(4):.0f} {R0 + NH} V{R1}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#ar)"/>'))
    o.append(el("g-bench", 22, '<rect class="hit" x="4" y="434" width="960" height="40" rx="6" fill="rgba(245,245,245,.6)" stroke="var(--muted)" stroke-width=".9" stroke-dasharray="1.5,3"/>'
                '<text class="ghost-n" x="80" y="452">Benchmark gate</text>'
                '<text class="sub" x="80" y="465">benchmark-v1 · graders · scorecard · lab 16 · Phase 4</text>'))

    # bar: Phase 2's supervisor loop (faded, 1-5), then the workflow graph (6+)
    o.append(el("bar", 1, frame(208, 52, 744, 44, "LOOP") + '<text class="name" x="270" y="72">Supervisor loop</text>'
                '<text class="sub" x="270" y="84">runTask · checks the pack · lab 11</text>', to=5, cls="old"))
    for x in (cx(2), cx(3), cx(4)):
        o.append(el(None, 1, f'<path d="M{x:.0f} 96 V{R0}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ars)"/>', to=5, info=False, cls="old"))
    tags, tx = [], 600
    for t in ("landed", "gave_up", "over_budget", "out_of_time", "no_evidence"):
        tw = len(t) * 4.85 + 12
        tags.append(f'<rect x="{tx:.0f}" y="66" width="{tw:.0f}" height="16" rx="8" fill="#fff" stroke="var(--muted)" stroke-width=".8"/>'
                    f'<text class="sub" x="{tx + tw / 2:.0f}" y="77" text-anchor="middle">{t}</text>')
        tx += tw + 6
    o.append(el("exits", 1, f'<rect class="hit" x="560" y="62" width="{tx - 556:.0f}" height="24" fill="transparent"/>'
                '<text class="eyebrow-t" x="592" y="78" text-anchor="end">EXITS</text>' + "".join(tags), to=2, cls="old"))
    # Phase 2's dotted Phase 3 outlines, faded until the real boxes arrive (6, 10)
    o.append(el("g-graph", 1, '<rect class="hit" x="203" y="47" width="754" height="54" rx="7" fill="none" stroke="var(--muted)" stroke-width=".9" stroke-dasharray="1.5,3"/>'
                + label(216, 111, "Phase 3 · runGraph", anchor="start"), to=5, cls="old"))
    o.append(el("g-queue", 1, ghost(C3, R2, NW, NH, "Parked-job queue", "lab 12")
                + f'<path d="M{cx(3):.0f} {R2} V{R1 + NH + 2}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#ar)"/>'
                + label(cx(3) + 9, 287, "REPLACES", anchor="start"), to=9, cls="old"))
    sl_fill, sl_stroke = "rgba(90,125,154,.07)", "rgba(90,125,154,.55)"
    o.append(el("bar", 6, f'<rect class="hit" x="208" y="52" width="744" height="44" rx="6" fill="{sl_fill}" stroke="{sl_stroke}" stroke-width="1"/>'
                f'<rect x="216" y="58" width="33" height="12" rx="2" fill="none" stroke="{SLATE}" stroke-width=".8"/>'
                f'<text class="role" x="232" y="67" text-anchor="middle" fill="{SLATE}">GRAPH</text>'
                f'<text class="name" x="270" y="72" fill="{SLATE}">Workflow graph</text>'))
    for frm, to, sub in ((6, 7, "runGraph · handlers name the move"), (8, 9, "runGraph · step, save, resume · lab 12"),
                         (10, None, "runGraph · step, park, resume · lab 12")):
        o.append(el(None, frm, f'<text class="sub" x="270" y="84">{sub}</text>', to=to, info=False, cls="txt"))
    for x in (cx(2), cx(3), cx(4)):
        o.append(el(None, 6, f'<path class="ln" pathLength="1" d="M{x:.0f} 96 V{R0}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ars)"/>',
                    info=False, cls="draw"))

    # 3 · graph file marker; 15 · engine markers; 20 · ADR
    o.append(el("gfile", 3, chip(466, 59, 152, "graphs/job-lifecycle.json", "13 nodes · 26 edges · 6 guards")))
    o.append(el("eng12", 15, chip(630, 59, 150, "lab 12 interpreter", "runGraph · interpreter.ts")))
    o.append(el("englg", 15, chip(790, 59, 154, "LangGraph.js", "langgraph-runner.ts · lab 13"), to=19, extra=' style="--d:120ms"'))
    o.append(el("adr", 20, chip(790, 59, 154, "LangGraph.js · skipped", "ADR 0001 · keep the port", dash="3,2", muted=True)))

    # wire, sources, edges: faded at 1, solid from 2
    d_wire = f"M{SRC_X + SRC_W} 136 H{C2:.0f}"
    o.append(pair("wire", hitline(d_wire) + arrow(d_wire) + label(294, 129, "POST /v1/messages · streamed")))
    o.append(pair("model", card(SRC_X, R0, SRC_W, "EXT", "Model service", "lab 01 mock · fake", "HTTP · fixtures from lab 08")))
    o.append(pair("tasks", card(SRC_X, R1, SRC_W, "FILES", "Spec files", "specs/*.json", "JSON from an operator")))
    o.append(pair("mcp", card(SRC_X, R2, SRC_W, "EXT", "MCP server", "search_evidence tool", "stdio · labs 09–10")))
    d_task = f"M{SRC_X + SRC_W} 240 H{C1:.0f}"
    o.append(pair("task-edge", hitline(d_task) + arrow(d_task)))
    d_mcp = f"M{SRC_X + SRC_W} 328 H{C1:.0f}"
    o.append(pair("mcp-edge", hitline(d_mcp) + arrow(d_mcp)))
    d_s2m = f"M{C1 + NW:.0f} 240 H368 Q376 240 376 232 V160 Q376 152 384 152 H{C2:.0f}"
    o.append(pair("spec2mg", hitline(d_s2m) + arrow(d_s2m)))
    d_e2m = f"M{C1 + NW:.0f} 328 H384 Q392 328 392 320 V176 Q392 168 400 168 H{C2:.0f}"
    o.append(pair("ev2mg", hitline(d_e2m) + arrow(d_e2m, accent=True), new_body=hitline(d_e2m) + arrow(d_e2m)))

    # cards kept from Phase 2
    o.append(pair("spec", card(C1, R1, NW, "SPEC", "TaskSpec", "TaskSpecSchema · admit", "+ evidenceQueries · lab 11")))
    o.append(pair("ev", card(C1, R2, NW, "PORT", "EvidencePort", "port · McpEvidenceAdapter", "MCP client · lab 11", focal=True),
                  new_body=card(C1, R2, NW, "PORT", "EvidencePort", "port · McpEvidenceAdapter", "MCP client · lab 11")))
    for key, x, n1, n2 in (("chips", C2, "SDK adapter", "parses replies"), ("chips", C2 + 80, "Fake gateway", "no network")):
        o.append(el(key, 1, f'<rect class="hit" x="{x:.0f}" y="206" width="72" height="34" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"/>'
                    f'<text class="sub strong" x="{x + 36:.0f}" y="220" text-anchor="middle">{n1}</text>'
                    f'<text class="sub" x="{x + 36:.0f}" y="231" text-anchor="middle">{n2}</text>'
                    f'<path d="M{x + 36:.0f} 206 V{R0 + NH + 2}" stroke="var(--muted)" stroke-dasharray="3,2" fill="none"/>', to=1, cls="old"))
    o.append(pair("mg", card(C2, R0, NW, "PORT", "ModelGateway", "port · fake and SDK adapters", "streams every call · lab 07")))
    o.append(pair("gate", card(C3, R0, NW, "GATE", "gateToolCall", "not_permitted · auto · hold", "lab 07")))
    o.append(pair("tp", card(C4, R0, NW, "PORT", "TracePort", "port · JSON Lines events", "+ evidence_used · lab 11")))
    d_reply = f"M{C2 + NW:.0f} 152 H{C3:.0f}"
    o.append(pair("reply", hitline(d_reply) + arrow(d_reply) + label(576, 145, "REPLY")))
    d_ev = f"M{C3 + NW:.0f} 152 H{C4:.0f}"
    o.append(pair("event", hitline(d_ev) + arrow(d_ev) + label(cx(3) + NW / 2 + 21, 145, "EVENT")))

    # ApprovalPort (faded, 1-9) and HOLD (faded 1-9, accent from 10)
    o.append(el("old-ap", 1, card(C3, R1, NW, "PORT", "ApprovalPort", "port · operator answers now", "lab 07"), to=9, cls="old"))
    d_hold = f"M{cx(3):.0f} {R0 + NH} V{R1}"
    o.append(el("hold", 1, hitline(d_hold) + arrow(d_hold) + label(cx(3) + 9, 199, "HOLD", anchor="start"), to=9, cls="old"))
    o.append(el("hold", 10, hitline(d_hold) + arrow(d_hold, accent=True) + label(cx(3) + 9, 199, "HOLD", "var(--accent)", anchor="start"), cls="draw"))

    # 4 · walk (temporary)
    o.append(el("walk", 4, dashed(f"M{cx(4):.0f} {R0 + NH} V{R1}")
                + note(C4, R1, NW, ["walk · 6 recordings", "all legal and complete", "10 of 26 edges taken", "0 model calls",
                                    "one line moved → line 3"], h=NH + 5), to=4, cls="tmp"))
    # 5 · guard tag on HOLD
    tw = len("gate_held") * 4.85 + 12
    o.append(el("guard", 5, f'<rect class="hit" x="706" y="189" width="{tw:.0f}" height="14" rx="7" fill="#fff" stroke="var(--ink)" stroke-width=".8"/>'
                f'<text class="sub strong" x="{706 + tw / 2:.0f}" y="199" text-anchor="middle">gate_held</text>'))
    # 7 · refused move (temporary)
    o.append(el("noedge", 7, note(C2, R1, NW, ["pnpm job e · edge removed", "tool_ran → calling", "refused at step 5",
                                               "after 1 of 2 model calls"]), to=7, cls="tmp"))
    # 8 · checkpoint card + SAVE line
    o.append(el("cp", 8, card(C4, R2, NW, "FILE", "Checkpoint", "CheckpointPort · one per job", "checkpoints/*.json · lab 12")))
    d_save = f"M950 96 V328 H{C4 + NW + 2:.0f}"
    o.append(el("save", 8, hitline(d_save) + dashed(d_save) + label(946, 200, "SAVE", anchor="end"), cls="draw"))
    # 9 · kill and resume (temporary)
    o.append(el("kill", 9, note(C4, R1, NW, ["killed at step 4, call held", "trace: the model asked again", "3 calls · 110 tokens",
                                             "checkpoint: operator asked", "2 calls · 80 tokens"], h=NH + 5), to=9, cls="tmp"))
    # 10 · the queue (focal)
    o.append(el("ap", 10, card(C3, R1, NW, "QUEUE", "Parked-job queue", "parkedJobs · answerParked", "queue.ts · lab 12", focal=True)))
    # 11 · PARKED edge
    d_park = f"M{C4:.0f} 328 H708 Q700 328 700 320 V{R1 + NH + 2}"
    o.append(el("parked", 11, hitline(d_park) + arrow(d_park, accent=True) + label(752, 321, "PARKED", "var(--accent)"), cls="draw"))
    # 12 · park (temporary)
    o.append(el("park", 12, note(C2, R1, NW, ["pnpm job g · held audit", "parks at step 4", "1 of 2 model calls · 4 lines",
                                              "pnpm job h · the queue", "2 checkpoints · 1 waiting"], h=NH + 5), to=12, cls="tmp"))
    # 13 · verdict (temporary, animated)
    dot = ('<circle r="3.5" fill="var(--ink)" opacity="0"><animateMotion begin="indefinite" dur="0.9s" fill="freeze" data-delay="0">'
           '<mpath href="#p-verdict"/></animateMotion><set attributeName="opacity" to="1" begin="indefinite" data-delay="0"/></circle>')
    o.append(el("verdict", 13, dashed(f"M{C3 + NW:.0f} 250 H822 Q830 250 830 258 V{R2}")
                + label(792, 243, "approved")
                + note(C2, R1, NW, ["pnpm job i approved", "verdict into the state", "trace file untouched",
                                    "a landed job: refused"]) + dot, to=13, cls="tmp"))
    # 14 · resume (temporary)
    o.append(el("resumej", 14, note(C2, R1, NW, ["pnpm job j · resumed", "landed · 2 calls · 80 tokens", "9 trace lines, one file",
                                                 "gate to approval: 19 s"]), to=14, cls="tmp"))
    # 16 · swap (temporary)
    o.append(el("swap", 16, note(C2, R1, NW, ["pnpm test · lab 13", "lab 12's 74 tests, unchanged", "30 of them reach runGraph",
                                              "part a · checkpoints saved", "port 7 · framework 10"], h=NH + 5), to=16, cls="tmp"))
    # 17 · pause (temporary)
    o.append(el("pause", 17, note(C2, R1, NW, ["part b · interrupt(), step 4", "Command resume: approved", "landed · 2 calls · 80 tokens",
                                               "port steps 1 2 3 4 4 5 6 7 8", "part c · \"maybe\" refused"], h=NH + 5), to=17, cls="tmp"))
    # 18 · graphForSpec
    d_g4s = f"M{C1 + 4:.0f} {R1} V98"          # left of the wire label, which spans x 223-365
    o.append(el("g4s", 18, hitline(d_g4s) + arrow(d_g4s) + label(C1 + 12, 166, "graphForSpec", anchor="start"), cls="draw"))
    # 19 · job graphs (temporary)
    o.append(el("jobgraph", 19, note(C2, R1, NW, ["nodes · edges · guards", "full graph: 13 · 26 · 6", "audit: 11 · 17 · 3",
                                                  "held spec → no_edge, step 4", "no pack → no_edge, 0 calls"], h=NH + 5), to=19, cls="tmp"))

    # Zod bar: faded 1-20, solid from 21
    o.append(el("zod", 1, zod_bar("TaskSpec · model reply · trace lines · fixtures · + graph export · evidence bundle · context pack"), to=20, cls="old"))
    o.append(el("zod", 21, zod_bar("TaskSpec · model reply · trace lines · fixtures · graph export · evidence bundle · context pack · + workflow graph · checkpoint")))

    # legend
    o.append('<line x1="4" y1="484" x2="964" y2="484" stroke="rgba(45,49,66,.12)"/><text class="eyebrow-t" x="4" y="504">LEGEND</text>')
    xs = (72, 250, 428, 606, 784)
    slots = [
        ("lg-old", 1, xs[0], 504, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="rgba(45,49,66,.25)" opacity=".45"/>', "from Phase 2, changed here"),
        ("lg-data", 1, xs[1], 504, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" marker-end="url(#ar)"/>', "data passes"),
        ("lg-drive", 1, xs[2], 504, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="4,3" marker-end="url(#ars)"/>', "driven by the top bar"),
        ("lg-tmp", 4, xs[3], 504, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="var(--ink)" stroke-dasharray="3,3"/>', "one measured run, then gone"),
        ("lg-guard", 5, xs[4], 504, '<rect x="0" y="-10" width="26" height="12" rx="6" fill="#fff" stroke="var(--ink)" stroke-width=".8"/>', "guard on an edge"),
        ("lg-slate", 6, xs[0], 526, f'<rect x="0" y="-9" width="20" height="10" rx="2" fill="{sl_fill}" stroke="{sl_stroke}"/>', "new or changed in Phase 3"),
        ("lg-focal", 10, xs[1], 526, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>', "focal: Parked-job queue"),
        ("lg-accent", 10, xs[2], 526, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>', "touches the focal box"),
        ("lg-later", 1, xs[3], 526, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="none" stroke="var(--muted)" stroke-dasharray="1.5,3"/>', "arrives in a later phase"),
    ]
    for key, step, x, y, icon, text in slots:
        o.append(el(key, step, f'<rect class="hit" x="{x - 4}" y="{y - 13}" width="{40 + len(text) * 4.9:.0f}" height="18" fill="transparent"/>'
                    f'<g transform="translate({x} {y})">{icon}</g><text class="legend" x="{x + 36}" y="{y}">{text}</text>', cls="pop legend-item"))
    o.append("</svg>")
    return "\n".join(o)


# ------------------------------------------------------------------ page
def term_data(slugs):
    return [wiki_term(s) for s in slugs]


TITLE = "Phase 3 · the loop becomes a graph that can park a job"


def data_blob():
    steps = [dict(n=i, t=st["t"], lab=st["lab"], what=st["what"], where=st["where"], why=st["why"],
                  ev=st["ev"], terms=term_data(st["terms"]), les=lessons(*st["les"])) for i, st in enumerate(STEPS, 1)]
    info = {k: dict(t=v["t"], kind=v["kind"], step=v["step"], role=v["role"], ev=v["ev"],
                    terms=term_data(v["terms"]), les=lessons(*v["les"])) for k, v in INFO.items()}
    all_terms = sorted({s for st in STEPS for s in st["terms"]} | {s for v in INFO.values() for s in v["terms"]})
    return dict(phase="Phase 3", title=TITLE, steps=steps, info=info, summary=SUMMARY, glossary=term_data(all_terms),
                lessons=lessons("0017", "0018", "0019", "0020", "0021"))


CSS = P1.CSS
JS = P1.JS


REC = Path(__file__).resolve().parent.parent / "recordings" / "p3.json"

# Lesson values the recording reports differently. Step 14's 19-second gap is an operator's wait:
# the recorder runs part j right after part i, so it has no comparable line and no diff.
DIFFS = [
    dict(step=16, run="13test", what="Tests run in lab 13", needle="Lab 12's 74 tests passed on the framework",
         lesson="74 tests", src="0020", pattern=r"Tests\s+(\d+) passed",
         fmt="{} tests: lab 12's 74 and lab 13's own, after lesson 0021 added tests"),
]
for _d in DIFFS:
    _d["map"] = lessons(_d["src"])[0]["map"]

LANDED = r"^\s*(?:result|resumed|audit, dispatched)\s+: landed, (\d+) (?:model )?calls, (\d+) tokens"
HANDOFF_P3 = [  # (source, regex on the recorded line, from lane, to lane, label template)
    ("client", r"^\s+(\S+)\.jsonl\s+legal, complete, (\d+) events", "RDR", "RDR", "walk {0} · {1} events"),
    ("client", r"^(\d+) of (\d+) edges taken", "RDR", "RDR", "{0} of {1} edges taken"),
    ("client", r"^\s+kind: '(\w+)'", "HRM", "OPR", "refused · {0}"),
    ("client", r"kind: 'parked', step: (\d+)", "HRM", "OPR", "parked at step {0}"),
    ("client", r"^\s*last checkpoint\s*: (step \d+, node \w+)", "HRM", "HRM", "last checkpoint · {0}"),
    ("client", r"^\s+crashed\s+: (.+)", "HRM", "HRM", "{0}"),
    ("client", r"^\s+read back\s+: (step \d+, node \w+)", "HRM", "HRM", "read back · {0}"),
    ("client", r"^\s+checkpoint file\s+: \S+/(\S+\.json)", "HRM", "HRM", "saved {0}"),
    ("client", r"^\s+(\S+\.json)\s+step \d+, node (\w+), verdict (\w+)", "OPR", "OPR", "queue reads {0} · {1}"),
    ("client", r"^(\d+) waiting for an operator", "HRM", "OPR", "{0} waiting"),
    ("client", r"^\s+after\s+: .*verdict (\w+)", "OPR", "HRM", "verdict {0} written"),
    ("client", LANDED, "HRM", "OPR", "landed · {0} calls, {1} tokens"),
    ("client", r"^\s+tool runs\s+: (\S+) → ran \((\w+)\)", "HRM", "HRM", "{0} ran · {1}"),
    ("client", r"^\s+walked\s+: (legal, complete)", "HRM", "RDR", "trace {0}"),
    ("client", r"^paused\s+: parked at (\w+), step (\d+)", "HRM", "OPR", "paused at {0}"),
    ("client", r"^(lab 12|framework) checkpoints\s+: (\d+)", "HRM", "HRM", "{0} checkpoints · {1}"),
    ("client", r"^refused\s+: (\$ZodError)", "HRM", "OPR", "resume value refused"),
    ("client", r"^(audit|held|grounded)\s+: (\d+) nodes, (\d+) edges", "OPR", "HRM", "{0} job graph · {1} nodes"),
    ("client", r"refused: no_edge (\w+) > (\w+)", "HRM", "OPR", "no_edge {0} > {1}"),
    ("client", r"^ ✓ (?:\.\./12-workflow-graph/)?tests/(\S+)", "RDR", "RDR", "{0} passed"),
]
VIEWS = dict(
    labs=["12", "13"], lab_dirs=["12-workflow-graph", "13-graph-orchestration"],
    lab_first_lesson={"12": "0017", "13": "0020"}, last_lesson="0021",
    done_grep="Phase 3 complete",               # 9c19ec4, lesson 0021 and ADR 0001
    class_per_lab=True, module_date_by_path=True,
    module_foreign=True,                        # lab 12 imports the loop and trace from 07-tool-loop (Phase 1)
    timeline_skip=2,                            # steps 1-2 recap Phase 2 and cite its lessons only as pointers
    class_columns=[["12 · workflow-graph.ts", "12 · walker.ts"], ["12 · interpreter.ts"],
                   ["12 · handlers.ts", "12 · checkpoint.ts", "12 · job-state.ts", "12 · queue.ts"],
                   ["13 · langgraph-runner.ts", "13 · job-thread.ts", "13 · graph-for-spec.ts"]],
    phase_i=3,
    # data-flow node -> the high-level card whose step it shares
    flow_cards={"OPR1": "tasks", "HRM1": "spec", "SVC2": "mcp", "HRM3": "ev", "SVC4": "mg", "HRM5": "parked",
                "OPR5": "ap", "HRM6": "cp", "RDR6": "tp"},
    flow_arrow_cards={},
    old_flow=[],
    flow_overrides={"OPR1": {"tool": "specs/*.json · 06"}},
    flow_label_right={("OPR5", "HRM6")},
    handoff=HANDOFF_P3,
    lanename={"OPR": "operator", "HRM": "Hermes", "SVC": "model or evidence", "RDR": "reader"},
    phase="Phase 3",
)


def page():
    data = json.dumps(data_blob(), ensure_ascii=False).replace("</", "<\\/")
    temp = ", ".join(str(i) for i, s in enumerate(STEPS, 1) if any(v["step"] == i and v["kind"] == "temporary mark" for v in INFO.values()))
    svg = build_svg()
    rec = dock.load(REC)
    diffs = dock.resolve_diffs(rec, DIFFS, svg + data)
    runs_blob = dock.blob(rec, len(STEPS), diffs)
    dockdata = dock.data_tag(runs_blob)
    vsvgs, viewdata, vs = views.build(STEPS, INFO, runs_blob, VIEWS)
    left = ", ".join(f'<code>{x["label"]}</code> (lesson {x["lesson"]})' for x in vs["left_out"]) or "none"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Phase 3, built step by step · Hermes lab high-level diagram</title>
<meta name="claude:search" content="Animated high-level diagram of Phase 3 of the Hermes SDK lab, built in {len(STEPS)} steps, with a one-minute summary, a step list, selectable cards, Graphify evidence and wiki links.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}{dock.CSS}{views.CSS}{embed.CSS}
</style>
</head>
<body class="jv">
<div class="app">
<main>
<div><p class="eyebrow">High-level · Labs 12–13 · built in {len(STEPS)} steps</p>
<h1>{TITLE}</h1>
<p class="lede">The diagram starts from Phase 2's last picture and builds in the order the lessons did. Each step adds or changes one group of symbols. A dashed box shows one measured run and disappears at the next step. At steps with a recorded run, the dock under the diagram replays the real output of that run.</p></div>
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
<p>Layout follows <code>highlevel-generator/highlevel.py</code>, Phase 3. This version adds a marker for the graph file, two engine markers and a guard tag. It also adds a checkpoint card with its SAVE line, and dotted Phase 4 outlines. Steps {temp} show one measured run each.</p>
<p>Corrections to the static diagram. The spec source is <code>specs/*.json</code>, not <code>tasks/*.json</code>. The queue card names <code>parkedJobs</code> and <code>answerParked</code> from <code>queue.ts</code>. <code>CheckpointPort</code> is the save port in <code>interpreter.ts</code>, so it sits on the checkpoint card. The static caption says runGraph replaces runTask. Lab 07's runTask is unchanged and still runs labs 08 and 11, while runGraph runs the jobs of labs 12 and 13.</p>
<p>Evidence comes from <code>graphify-out/graph.json</code> at the repo root. Only EXTRACTED edges are cited, and the build fails if one is missing. Term definitions are read from <code>wiki/terms/</code> when the page is built. Measured numbers come from the lesson maps for lessons 0017 to 0021. Code links open in VS Code at the cited line. Generator: <code>highlevel-generator/animated_p3.py</code>.</p>
<p>The dock replays output that <code>recorder/record_p3.py</code> captured on {rec["meta"]["recorded_at"][:10]}, at commit <code>{rec["meta"]["git_head"]}</code>. Each run used a copy of <code>hermes-sdk-lab</code>. No run needed the mock, because labs 12 and 13 use scripted replies. Lines keep their recorded timing. The path of the copy is shown as <code>hermes-sdk-lab</code>.</p>
<p>Parts G, H, J, I and J of lab 12 ran in that order, as in lesson 0019. The recorder ran each part right after the last one. Step 14's gap of 19 seconds was an operator's wait, so the recording has no value to compare with it.</p>
<p>Yellow lines carry a number from a lesson map. Red lines carry a number that differs from it, and a note above the terminals gives both.</p>
<p>The tabs above the diagram switch to three more views on the same steps. The class view draws {vs["classes"]} types from the graph, with {vs["cedges"]} EXTRACTED edges between them, grouped by lab and file.</p>
<p>A type appears at the first step that cites it, or else at the first step of the lesson whose commit first declared it. Types declared after Phase 3 are left out: {left}.</p>
<p>The module view shows {vs["modules"]} modules and packages with the imports at commit <code>{vs["done"]["commit"]}</code>, which completed Phase 3. Dashed grey boxes are lab 07 modules from Phase 1 that lab 12 imports. A dashed import carries types only.</p>
<p>The data-flow view takes its nodes from <code>dataflow-generator/dataflow.py</code>. Each node appears with the high-level card it matches. Green arrows on its right replay the recorded run. Each arrow comes from one recorded line, matched by a pattern in <code>highlevel-generator/animated_p3.py</code>. The recording yields {vs["handoffs"]} such handoffs.</p>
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
    out = ["# Phase 3, built step by step", "", "## One-minute summary", ""]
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
    svg = build_svg()
    for k, v in INFO.items():
        assert 1 <= v["step"] <= len(STEPS), k
        assert f'data-info="{k}"' in svg, f"INFO key {k} has no element"
    Path(sys.argv[1]).write_text(page())
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(narrative_md())
    print("written", sys.argv[1], f"({len(STEPS)} steps, {len(INFO)} selectable items)")
