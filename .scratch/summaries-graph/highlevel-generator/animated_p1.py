"""Phase 1 of the high-level lab diagram, rebuilt as a 21-step animated sequence.

Same method as animated_p0.py, whose helpers this file imports:
  - evidence comes from the repo-root Graphify graph; only EXTRACTED edges are cited, and the
    build fails if a cited node or edge is missing;
  - term definitions are read from wiki/terms/*.md at build time; a missing note fails the build;
  - measured numbers come from the lesson maps wiki/lessons/lesson-0006..0012.
The sequence starts from Phase 0's last picture, drawn faded, and ends on the static Phase 1
diagram of highlevel.py plus two adapter markers, four exit tags and dotted Phase 2 outlines.
One correction to highlevel.py: the spec files live in specs/*.json, not tasks/*.json.

Usage: python3 animated_p1.py <out.html> [<narrative.md>]
"""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animated_p0 as P0  # noqa: E402  (shared lookups, card helpers, CSS)
import dock  # noqa: E402  (terminal dock: recorded runs, lesson-vs-recording notes)
import views  # noqa: E402  (class, module and data-flow views on the same steps)
import embed  # noqa: E402  (embed mode: one component, controlled by a framing page)

ROOT, REL, GRAPH, NODES = P0.ROOT, P0.REL, P0.GRAPH, P0.NODES
W, H = 1000, 500
XB, ROWS, NW, NH, SRC_X, SRC_W = P0.XB, P0.ROWS, P0.NW, P0.NH, P0.SRC_X, P0.SRC_W
cx, nx, g, ghost, label, wiki_term = P0.cx, P0.nx, P0.g, P0.ghost, P0.label, P0.wiki_term
ev_node = P0.ev_node
RED = "#b85450"


def ev_edge(a, rel, b, file_part=""):
    """Like P0.ev_edge, but can pin the source node's file when a label exists in several labs."""
    for e in GRAPH["links"]:
        if e["confidence"] != "EXTRACTED" or e["relation"] != rel:
            continue
        s, t = NODES[e["source"]], NODES[e["target"]]
        if s["label"].startswith(a) and t["label"].startswith(b) and file_part in (s.get("source_file") or ""):
            f = e.get("source_file") or s.get("source_file") or ""
            return dict(kind="edge", a=s["label"], rel=rel, b=t["label"], file=f,
                        loc=e.get("source_location") or "", href=P0.src_href(f, e.get("source_location")))
    raise AssertionError(f"EXTRACTED edge not found: {a!r} -{rel}-> {b!r} in {file_part!r}")


LESSONS = {
    "0004": ("The response becomes a process", "lessons/0004-the-response-becomes-a-process.html", "wiki/lessons/lesson-0004-the-response-becomes-a-process.md"),
    "0005": ("Validate the boundary", "lessons/0005-validate-the-boundary.html", "wiki/lessons/lesson-0005-validate-the-boundary.md"),
    "0006": ("The Model Gateway", "lessons/0006-the-model-gateway.html", "wiki/lessons/lesson-0006-the-model-gateway.md"),
    "0006a": ("What Counts as Policy", "lessons/0006a-hermes-architecture-primer.html", "wiki/lessons/lesson-0006a-what-counts-as-policy.md"),
    "0006b": ("The Hermes Control Plane", "lessons/0006b-the-hermes-control-plane.html", "wiki/lessons/lesson-0006b-the-hermes-control-plane.md"),
    "0007": ("The TaskSpec Is a Contract", "lessons/0007-the-taskspec-is-a-contract.html", "wiki/lessons/lesson-0007-the-taskspec-is-a-contract.md"),
    "0008": ("Tool Use, the Loop's Heartbeat", "lessons/0008-tool-use-the-loops-heartbeat.html", "wiki/lessons/lesson-0008-tool-use-the-loops-heartbeat.md"),
    "0009": ("Bounds and Termination", "lessons/0009-bounds-and-termination.html", "wiki/lessons/lesson-0009-bounds-and-termination.md"),
    "0010": ("Approval Gates and Permissions", "lessons/0010-approval-gates-and-permissions.html", "wiki/lessons/lesson-0010-approval-gates-and-permissions.md"),
    "0011": ("The Trace Is What Happened", "lessons/0011-the-trace-is-what-happened.html", "wiki/lessons/lesson-0011-the-trace-is-what-happened.md"),
    "0012": ("Offline by Construction", "lessons/0012-offline-by-construction.html", "wiki/lessons/lesson-0012-offline-by-construction.md"),
    "0013": ("MCP Anatomy", "lessons/0013-mcp-anatomy.html", "wiki/lessons/lesson-0013-mcp-anatomy.md"),
    "0016": ("Evidence Enters the Loop", "lessons/0016-evidence-enters-the-loop.html", "wiki/lessons/lesson-0016-evidence-enters-the-loop.md"),
}
for k, (_, l, m) in LESSONS.items():
    assert (ROOT / l).exists() and (ROOT / m).exists(), f"lesson {k} files missing"


def lessons(*ks):
    return [dict(n=k, title=LESSONS[k][0], href=P0.links.repo_href(LESSONS[k][1]), map=P0.links.repo_href(LESSONS[k][2]), obs=LESSONS[k][2][:-3]) for k in ks]


L5, L6, L7, L8 = "05-model-gateway/", "06-taskspec/", "07-tool-loop/", "08-tested-adapters/"

# ------------------------------------------------------------------ the 21 steps
STEPS = [
    dict(t="Where Phase 0 ended", lab="Phase 0",
         what="The five stage columns return with Phase 0's last picture, drawn faded: the mock, the model client and MessageSchema.",
         where="Each faded box keeps its Phase 0 slot. Phase 1 changes each one in place, or moves it.",
         why="Phase 1 changes existing boxes before it adds new ones. The faded start shows what each change replaces.",
         ev=[ev_edge("Lesson 0001 — Trace One Request", "references", "Lab 05 — SDK behind a Hermes-owned port"),
             ev_edge("Lesson 0003 — The SDK Absorbs", "references", "Lab 05")],
         terms=["zod-schema", "safe-parse"], les=["0005"]),
    dict(t="The client becomes a port", lab="lab 05",
         what="The client card becomes ModelGateway, a port that Hermes owns. MessageSchema leaves the decide column and moves inside the adapter as WireReplySchema.",
         where="The port keeps the client's slot in the call column. The zone label changes to Hermes loop.",
         why="The port splits the code in two: Hermes policy above it, SDK mechanics below it. Only the adapter and main.ts import the SDK now.",
         ev=[ev_edge("Policy above, mechanics below", "rationale_for", "Provider-neutral ModelGateway port"),
             ev_edge("Model Gateway port", "implements", "Dependency inversion"),
             ev_node("ModelGateway", L5 + "src/gateway.ts"),
             ev_node("WireReplySchema", L5 + "src/anthropic-gateway.ts")],
         terms=["model-gateway", "port", "dependency-inversion", "hermes-policy"], les=["0006", "0006a"]),
    dict(t="Two adapters behind one port", lab="lab 05",
         what="Two markers appear under the port: the SDK adapter and the fake gateway. A dashed arrow from each shows that it implements the port.",
         where="They hang under ModelGateway, because the code above the port never learns which one answers. The source card becomes the model service.",
         why="A port runs only through an implementation. The fake ran the same supervisor offline in 0.6 ms, with the mock stopped.",
         ev=[ev_edge("AnthropicModelGateway", "implements", "ModelGateway", L5),
             ev_edge("FakeModelGateway", "implements", "ModelGateway", L5),
             ev_edge("Fake gateway records domain requests offline", "implements", "Provider-neutral ModelGateway port"),
             ev_node("partC_theFakeNeedsNoWire()", L5)],
         terms=["adapter", "fake"], les=["0006"]),
    dict(t="A drifted reply becomes data", lab="lab 05 · part B",
         what="Lab 04's drifted reply returns. The adapter refuses it as malformed_reply, and the job ends gave_up with 0 tokens booked.",
         where="The result sits in the empty decide column, where Phase 0's dashed path reached the ledger.",
         why="It follows the adapters, because the SDK adapter makes the refusal. Lab 04 booked \"1142\" from the same bytes. No exception crossed the port.",
         ev=[ev_edge("Provider-neutral ModelGateway port", "conceptually_related_to", "Provider failures translated into domain data"),
             ev_edge("Provider failures translated into domain data", "references", "Zod safeParse with issue paths"),
             ev_node("GatewayFailure", L5 + "src/gateway.ts"),
             ev_node("partB_failuresArriveAsData()", L5)],
         terms=["typed-error", "safe-parse", "discriminated-union"], les=["0006", "0005"]),
    dict(t="Spec files arrive from outside", lab="lab 06",
         what="A second source card appears for the spec files in specs/*.json.",
         where="It sits in the sources column, second row, level with the admit card that follows.",
         why="A job needs an input before anything can check it. The spec files are bytes from an operator, so they start outside the loop.",
         ev=[ev_edge("Lab 06 — No spec, no dispatch", "references", "Lab 05 — SDK behind a Hermes-owned port"),
             ev_node("SPEC_DIR", L6 + "src/main.ts")],
         terms=["task-spec", "json-boundary"], les=["0007"]),
    dict(t="TaskSpec admits the job", lab="lab 06",
         what="The TaskSpec card appears, with an arrow from the spec files. admitTaskSpec parses each file with TaskSpecSchema.",
         where="It takes the admit column, second row. No job reaches the model without passing it.",
         why="It needs the spec files from step 5. Lesson 0005 aimed safeParse at a reply. The same call now parses the job itself.",
         ev=[ev_edge("Lab 06 — No spec, no dispatch", "references", "TaskSpec admission gate"),
             ev_edge("TaskSpec admission contract", "references", "TaskSpecSchema"),
             ev_node("admitTaskSpec()", L6 + "src/task-spec.ts")],
         terms=["task-spec", "admissibility-check", "zod-schema"], les=["0007"]),
    dict(t="A bad spec costs nothing", lab="lab 06 · part B",
         what="A refused file shows its result: three rejections from one parse, zero requests and zero tokens.",
         where="The result hangs under TaskSpec, because the refusal ends the job before the call column.",
         why="The check must be seen to refuse before it is trusted. A refinement adds a rule no single field can carry: maxTokens may not exceed costCeilingTokens.",
         ev=[ev_node("partB_badSpecsSpendNothing()", L6),
             ev_edge("TaskSpec admission gate", "references", "Cross-field maxTokens ceiling refinement"),
             ev_edge("TaskSpec admission contract", "conceptually_related_to", "Cross-field refinement")],
         terms=["admissibility-check", "schema-refinement"], les=["0007"]),
    dict(t="The spec shapes the call", lab="lab 06 · part A",
         what="An elbow arrow joins TaskSpec to ModelGateway. The wire's max_tokens now comes from the spec.",
         where="It climbs from the admit row into the call row, because the spec feeds the call.",
         why="It needs both cards in place. The admitted job landed at 65 tokens. Defaults filled the two fields the file left out.",
         ev=[ev_node("runTask()", L6 + "src/supervisor.ts"),
             ev_node("partA_anAdmittedSpecRuns()", L6),
             ev_edge("Schema defaults and input/output types", "implements", "Empty allowedTools grants nothing")],
         terms=["task-spec"], les=["0007"]),
    dict(t="The supervisor loop", lab="lab 07 · lesson 0008",
         what="The supervisor loop bar appears across the top of the zone. A dashed drop shows that runTask drives the model call.",
         where="It spans the Hermes zone, because it drives every box under it.",
         why="Phase 0 made one call per run. A tool request needs a second call, so one function must own the order of calls.",
         ev=[ev_edge("Lab 07 — Bounded, gated and traced tool loop", "references", "Lab 06 — No spec, no dispatch"),
             ev_edge("Lab 07 — Bounded, gated and traced tool loop", "references", "Lessons 0008–0011"),
             ev_node("runTask()", L7 + "src/supervisor.ts")],
         terms=["tool-loop"], les=["0008"]),
    dict(t="A reply can ask for a tool", lab="lab 07 · lesson 0008",
         what="A REPLY arrow leads to a tool check card. runTool runs a named tool only if the spec's allowedTools lists it.",
         where="The card takes the decide column, top row, which MessageSchema left empty in step 2.",
         why="The model runs nothing. It names a tool in a tool_use block, and Hermes decides. allowedTools gets its first reader here.",
         ev=[ev_edge("Tool loop", "conceptually_related_to", "Tool offer is not enforcement"),
             ev_edge("runTask()", "calls", "runTool()", L7),
             ev_node("runTool()", L7 + "src/tools.ts"),
             ev_node("ToolUseBlock", L7 + "src/anthropic-gateway.ts")],
         terms=["tool-use-block", "tool-loop"], les=["0008"]),
    dict(t="One round trip", lab="lab 07 · parts A–B",
         what="A tool_use goes to the check, and a tool_result comes back for the next request. The counters show 2 calls and 217 tokens.",
         where="The return arc runs above the cards, back into ModelGateway. The counters sit in the empty record column.",
         why="It needs the check from step 10. Hermes resends the whole transcript, so input_tokens rose from 23 to 110. Part B refused graph_writeback.",
         ev=[ev_edge("Tool loop", "conceptually_related_to", "Hermes-owned stateless transcript"),
             ev_edge("Lab 07 — Bounded, gated and traced tool loop", "references", "Tool requests, validated arguments"),
             ev_node("partA_oneToolCallAnswered()", L7),
             ev_node("partB_theLoopWithAFake()", L7)],
         terms=["tool-use-block", "tool-result-block"], les=["0008"]),
    dict(t="Bounds on every exit", lab="lab 07 · lesson 0009",
         what="The loop bar gains four exits: landed, gave_up, over_budget and out_of_time. The wire now streams every call.",
         where="The exits sit on the loop bar, because runTask classifies every ending.",
         why="A loop needs bounds before it gains more power. The spec now carries maxModelCalls and deadlineMs. Part D's fake was ready for three calls and got two.",
         ev=[ev_edge("Three-moment budget enforcement", "implements", "Spec-declared termination bounds"),
             ev_edge("Lab 07 — Bounded, gated and traced tool loop", "references", "Spec-driven call cap, cost ceiling and deadline"),
             ev_node("raceBounds()", L7 + "src/supervisor.ts"),
             ev_node("partD_theCallCap()", L7)],
         terms=["termination"], les=["0009"]),
    dict(t="A stop in mid-generation", lab="lab 07 · parts E–F",
         what="A cut lands on the streaming wire. Part E kept 46 of 82 characters as a partial artifact.",
         where="The cut sits on the wire, because the bound acts while the reply arrives.",
         why="It needs streaming from step 12. A bound checked after the reply cannot stop it. The estimate reached 191 against a ceiling of 190.",
         ev=[ev_edge("Cancellation enforcement with partial artifact", "conceptually_related_to", "Three-moment budget enforcement"),
             ev_edge("Mid-stream abort retains partial", "rationale_for", "Spec-driven call cap"),
             ev_node("partE_theBudget()", L7),
             ev_node("partF_theDeadline()", L7)],
         terms=["partial-artifact", "termination", "cancellation"], les=["0009", "0004"]),
    dict(t="gateToolCall, the focal box", lab="lab 07 · lesson 0010",
         what="The tool check becomes gateToolCall, the focal box. It answers not_permitted, auto or hold. The REPLY arrow turns to the accent colour.",
         where="It keeps the tool check's slot, between the model call and the record column.",
         why="A tool can now need an operator's approval. One pure function reads the spec and returns one of three answers. Hermes, not the model, decides what runs.",
         ev=[ev_edge("runTask()", "calls", "gateToolCall()", L7),
             ev_node("gateToolCall()", L7 + "src/approval.ts"),
             ev_edge("Approval Gates and Permissions", "references", "Three-level approval gate"),
             ev_node("partG_theGateOffline()", L7)],
         terms=["approval-gate"], les=["0010"]),
    dict(t="ApprovalPort takes held calls", lab="lab 07 · lesson 0010",
         what="ApprovalPort appears under the gate, joined by an accent arrow labelled HOLD.",
         where="It sits in the decide column, second row, under the answer it serves.",
         why="Only a hold needs an answer from outside the loop. The wiring decides who answers. With no channel wired, default deny applies.",
         ev=[ev_node("ApprovalPort", L7 + "src/approval.ts"),
             ev_edge("Three-level approval gate", "conceptually_related_to", "ApprovalPort and default deny"),
             ev_edge("ApprovalPort and default deny", "conceptually_related_to", "Approval wait races job bounds")],
         terms=["port", "default-deny", "approval-gate"], les=["0010"]),
    dict(t="An operator answers, or does not", lab="lab 07 · parts H–I",
         what="A prompt asks approve graph_writeback? [y/N]. Yes ran the tool at 221 tokens. No sent is_error back, at 229 tokens.",
         where="It hangs under ApprovalPort, in the empty third row.",
         why="It needs the port from step 15. Part I's operator never answered. The 2000 ms deadline ended that job at about 2018 ms.",
         ev=[ev_node("terminalApprover()", L7),
             ev_node("partH_theGateLive()", L7),
             ev_node("partI_theWaitRacesTheDeadline()", L7),
             ev_edge("Approval wait races job bounds", "references", "Cancellation enforcement with partial artifact")],
         terms=["approval-gate", "termination"], les=["0010"]),
    dict(t="TracePort records each decision", lab="lab 07 · lesson 0011",
         what="TracePort appears in the record column, joined by an accent arrow labelled EVENT. Each decision becomes one JSON Lines event.",
         where="It takes the record column, top row, after the gate.",
         why="The gate's decisions lived only in the report, which died with the process. The trace appends one event per decision, when it happens.",
         ev=[ev_node("TracePort", L7 + "src/trace.ts"),
             ev_edge("Append-only trace through TracePort", "references", "TracePort"),
             ev_edge("The Trace Is What Happened", "references", "Append-only trace through TracePort"),
             ev_node("partJ_everyRunLeavesATrace()", L7)],
         terms=["trace", "json-lines", "port"], les=["0011"]),
    dict(t="A job rebuilt from its trace", lab="lab 07 · parts K–L",
         what="A trace file feeds a second run. The rebuild carries 183 tokens and 2 calls, and call 3 lands at 335 in total.",
         where="It hangs under TracePort, because the file is the only input the second run needs.",
         why="It needs the trace from step 17. The reader parses each line with safeParse. A tampered ledger field was refused as invalid_type.",
         ev=[ev_edge("Resume by folding trace events", "references", "Append-only trace through TracePort"),
             ev_edge("Trace replay is an untrusted boundary", "conceptually_related_to", "Append-only trace through TracePort"),
             ev_node("rebuildResumePoint()", L7),
             ev_node("parseTrace()", L7 + "src/trace.ts")],
         terms=["trace", "safe-parse", "json-boundary"], les=["0011"]),
    dict(t="Recorded fixtures replace the network", lab="lab 08 · lesson 0012",
         what="The model service gains fixtures from lab 08. A test run shows 29 tests green, with nothing listening on any port.",
         where="The change is on the source card and the wire, because replayFetch serves recorded bytes under the SDK.",
         why="Every box now exists, so the whole loop can be tested. The fake tests policy. The fixtures test the adapter's translations.",
         ev=[ev_edge("Lab 08 — Whole loop offline by construction", "references", "Lab 07 — Bounded, gated and traced tool loop"),
             ev_edge("Recorded fetch replay seam", "rationale_for", "Byte-identical second request"),
             ev_node("replayFetch()", L8 + "src/replay.ts"),
             ev_node("recordingFetch()", L8 + "src/record-fixtures.ts")],
         terms=["fixture", "fake", "adapter"], les=["0012"]),
    dict(t="Zod at every boundary", lab="labs 05–08",
         what="A bar for Zod boundary schemas appears under the loop. It names the spec, the model reply, the trace lines and the fixtures.",
         where="It spans the whole width, because the rule applies at every boundary, not in one box.",
         why="Phase 1 added its boundaries one lab at a time. MessageSchema's single check is now a rule over the whole loop.",
         ev=[ev_node("TaskSpecSchema", L7 + "src/task-spec.ts"),
             ev_node("WireReplySchema", L7 + "src/anthropic-gateway.ts"),
             ev_node("TraceEventSchema", L7 + "src/trace.ts"),
             ev_node("RecordedExchangeSchema", L8 + "src/replay.ts")],
         terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0005", "0007", "0011", "0012"]),
    dict(t="What Phase 2 fills in", lab="labs 09–11",
         what="Dotted outlines appear for an MCP server and EvidencePort, joined by a dotted arrow.",
         where="They take the third row of the sources and admit columns, which Phase 1 leaves empty.",
         why="Phase 1 has no evidence source. Its graph_health tool answers from canned data. Lab 11 adds the port that reads evidence over MCP.",
         ev=[ev_edge("Lab 11 — Evidence enters the loop", "references", "Lab 07 — Bounded, gated and traced tool loop")],
         terms=["mcp", "evidence-port"], les=["0013", "0016"]),
]

SUMMARY = [
    "Phase 1 covers labs 05 to 08 and lessons 0006 to 0012. It turns Phase 0's single call into a bounded loop with a gate at its centre.",
    "Lab 05 puts the SDK behind a port that Hermes owns. An SDK adapter and a fake both implement it, so a failed call comes back as data. "
    "Lab 06 adds a task spec, which is parsed before any token is spent.",
    "Lab 07 grows over four lessons. A reply can ask for a tool, and runTask answers it. "
    "The spec bounds the calls, the tokens and the time. gateToolCall decides each tool call: refuse it, run it, or hold it for the operator. "
    "TracePort writes one line per decision.",
    "Lab 08 replays recorded fixtures, so the whole loop runs in tests with nothing listening. "
    "The focal box is gateToolCall, because it is where Hermes, not the model, decides what runs.",
]

# ------------------------------------------------------------------ card information
S = {i: st for i, st in enumerate(STEPS, 1)}
INFO = {
    "band": dict(t="Stage band", kind="frame", step=1,
                 role="It fixes the five columns that all six phase diagrams share. In Phase 1 every column holds a box for the first time.",
                 ev=[], terms=[], les=[]),
    "zone-out": dict(t="Outside the loop", kind="zone", step=1,
                     role="It holds what the loop reads but does not own: the model service and the operator's spec files.",
                     ev=[], terms=[], les=["0006b"]),
    "zone-loop": dict(t="Hermes loop · hermes-sdk-lab", kind="zone", step=1,
                      role="It holds the code each lab writes. In step 2 its label changes from client code to Hermes loop, because the code above the port is Hermes policy.",
                      ev=S[2]["ev"][:1], terms=["hermes-policy", "composition-root"], les=["0006a", "0006b"]),
    "old-client": dict(t="Model client (Phase 0)", kind="faded card", step=1,
                       role="Phase 0's client called the mock with fetch, then with the SDK. In step 2 it becomes the ModelGateway port.",
                       ev=S[1]["ev"], terms=["sdk"], les=["0005"]),
    "old-schema": dict(t="MessageSchema (Phase 0)", kind="faded card", step=1,
                       role="Phase 0's focal box. In step 2 it moves inside the SDK adapter as WireReplySchema, so the parse still runs on every reply.",
                       ev=[S[2]["ev"][3]], terms=["zod-schema", "safe-parse"], les=["0005", "0006"]),
    "model": dict(t="Model service", kind="source card", step=1,
                  role="It answers model calls. The lab 01 mock serves the SDK adapter, the fake needs no network, and lab 08 adds recorded fixtures.",
                  ev=S[3]["ev"][:2] + S[19]["ev"][2:3], terms=["fake", "fixture"], les=["0006", "0012"]),
    "wire": dict(t="The wire", kind="edge", step=1,
                 role="It carries each model call out and each reply in. From step 12 every call streams, so a bound can stop a reply halfway.",
                 ev=S[13]["ev"][:1], terms=["server-sent-events", "cancellation"], les=["0004", "0009"]),
    "mg": dict(t="ModelGateway", kind="card · port", step=2,
               role="It is the one interface the loop uses for model calls. A call returns a GatewayResult: a reply, or a failure as data. The loop never imports the SDK.",
               ev=S[2]["ev"] + S[4]["ev"][2:3], terms=["model-gateway", "port", "dependency-inversion"], les=["0006"]),
    "chip-sdk": dict(t="SDK adapter · AnthropicModelGateway", kind="marker", step=3,
                     role="It turns a ModelCall into an SDK request, parses the reply with WireReplySchema, and turns SDK errors into GatewayFailure values.",
                     ev=[S[3]["ev"][0], S[2]["ev"][3]], terms=["adapter", "typed-error"], les=["0006"]),
    "chip-fake": dict(t="Fake gateway · FakeModelGateway", kind="marker", step=3,
                      role="It returns scripted replies with no network. Parts B, D, G and I of lab 07 use it to test policy quickly.",
                      ev=S[3]["ev"][1:], terms=["fake"], les=["0006", "0012"]),
    "drift": dict(t="Drift, refused as data", kind="temporary mark", step=4,
                  role="The same drifted bytes that booked \"1142\" in Phase 0 now end the job as gave_up. The adapter's parse found 2 issues.",
                  ev=S[4]["ev"], terms=["safe-parse", "typed-error"], les=["0006"]),
    "tasks": dict(t="Spec files · specs/*.json", kind="source card", step=5,
                  role="Operator files that describe one job each. They are bytes from outside, so the loop parses them before use.",
                  ev=S[5]["ev"], terms=["task-spec", "json-boundary"], les=["0007"]),
    "spec": dict(t="TaskSpec", kind="card", step=6,
                 role="It admits a job or refuses it. Lab 07 adds bounds, tools and approval lists to the same schema, so one file states the job's limits.",
                 ev=S[6]["ev"] + S[12]["ev"][1:2], terms=["task-spec", "admissibility-check", "schema-refinement"], les=["0007", "0009", "0010"]),
    "reject": dict(t="Three rejections, zero tokens", kind="temporary mark", step=7,
                   role="A bad file produced 3 rejections from one parse. The fake recorded 0 calls, so a bad spec costs nothing.",
                   ev=S[7]["ev"], terms=["admissibility-check", "schema-refinement"], les=["0007"]),
    "spec2mg": dict(t="Spec to call", kind="edge", step=8,
                    role="It carries the admitted spec into each model call. The wire's max_tokens comes from the spec, and lab 07 adds the tools it permits.",
                    ev=S[8]["ev"], terms=["task-spec"], les=["0007", "0008"]),
    "loop": dict(t="Supervisor loop · runTask", kind="bar", step=9,
                 role="It drives every step of a job: call, decide, record, repeat. It ends every job with one of four classified exits.",
                 ev=S[9]["ev"] + S[12]["ev"][2:3], terms=["tool-loop", "termination"], les=["0008", "0009"]),
    "toolcheck": dict(t="Tool check · runTool", kind="card", step=10,
                      role="In lesson 0008 the decide column holds one check: run a named tool only if allowedTools lists it. Step 14 turns it into gateToolCall.",
                      ev=S[10]["ev"], terms=["tool-use-block", "tool-loop"], les=["0008"]),
    "reply": dict(t="REPLY edge", kind="edge", step=10,
                  role="It carries each model reply to the decision. A reply either finishes or carries tool_use blocks. From step 14 it is accent, because it reaches the focal box.",
                  ev=S[10]["ev"][:2], terms=["tool-use-block"], les=["0008", "0010"]),
    "trip": dict(t="One round trip", kind="temporary marks", step=11,
                 role="Part A ran graph_health once and made 2 calls for 217 tokens. The second request resent the transcript with the tool_result added.",
                 ev=S[11]["ev"], terms=["tool-use-block", "tool-result-block"], les=["0008"]),
    "exits": dict(t="Four exits", kind="tags", step=12,
                  role="Every job ends as landed, gave_up, over_budget or out_of_time. runTask chooses one and the report states it.",
                  ev=S[12]["ev"], terms=["termination"], les=["0009"]),
    "cut": dict(t="Stop in mid-generation", kind="temporary mark", step=13,
                role="Part E aborted call 2 after 46 of 82 characters and kept them. An aborted call never gets message_delta, so its spend stays an estimate.",
                ev=S[13]["ev"], terms=["partial-artifact", "cancellation"], les=["0009"]),
    "gate": dict(t="gateToolCall", kind="focal card", step=14,
                 role="It reads the spec and returns not_permitted, auto or hold for each tool call. It is pure: no input and no clock. Phase 3 moves this decision onto the workflow graph's edges.",
                 ev=S[14]["ev"], terms=["approval-gate", "default-deny"], les=["0010"]),
    "ap": dict(t="ApprovalPort", kind="card · port", step=15,
               role="It asks someone outside the loop to approve a held call. A script, a terminal or nobody answers. The wait races the job's bounds.",
               ev=S[15]["ev"] + S[16]["ev"][:1], terms=["port", "approval-gate", "default-deny"], les=["0010"]),
    "hold": dict(t="HOLD edge", kind="edge", step=15,
                 role="It carries a held call from the gate to ApprovalPort. It is accent because it starts at the focal box.",
                 ev=S[15]["ev"][1:2], terms=["approval-gate"], les=["0010"]),
    "operator": dict(t="The operator's answer", kind="temporary mark", step=16,
                     role="Yes ran graph_writeback. No sent a tool_result with is_error true. Silence ended the job at its deadline.",
                     ev=S[16]["ev"], terms=["approval-gate", "termination"], les=["0010"]),
    "tp": dict(t="TracePort", kind="card · port", step=17,
               role="It appends one event per decision to a JSON Lines file. The trace decides nothing: deleting it changes no future run.",
               ev=S[17]["ev"], terms=["trace", "json-lines", "port"], les=["0011"]),
    "event": dict(t="EVENT edge", kind="edge", step=17,
                  role="It carries each decision to TracePort. It is accent because it starts at the focal box.",
                  ev=S[17]["ev"][1:2], terms=["trace"], les=["0011"]),
    "resume": dict(t="Rebuilt from the trace", kind="temporary mark", step=18,
                   role="Part L read the file, rebuilt the transcript, ledger and call count, and finished the job. The deadline restarted.",
                   ev=S[18]["ev"], terms=["trace", "safe-parse"], les=["0011"]),
    "fixtures": dict(t="Offline test run", kind="temporary mark", step=19,
                     role="29 tests across 6 files passed in about 12 seconds. The capstone replayed lab 07 Part A at 217 tokens and 8 trace events.",
                     ev=S[19]["ev"], terms=["fixture", "fake"], les=["0012"]),
    "zod": dict(t="Zod boundary schemas", kind="bar", step=20,
                role="One rule across the loop: bytes from outside are parsed before typed code uses them. Phase 1 has four such boundaries.",
                ev=S[20]["ev"], terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0005", "0007", "0011", "0012"]),
    "g-mcp": dict(t="MCP server (Phase 2)", kind="outline", step=21,
                  role="Labs 09 and 10 build a server with a search_evidence tool. It joins the sources column in Phase 2.",
                  ev=S[21]["ev"], terms=["mcp"], les=["0013"]),
    "g-ev": dict(t="EvidencePort (Phase 2)", kind="outline", step=21,
                 role="Lab 11's port reads evidence over stdio and packs it with the spec into the first model call.",
                 ev=S[21]["ev"], terms=["evidence-port"], les=["0016"]),
    "lg-old": dict(t="Legend · from Phase 0", kind="legend", step=1, role="A faded box is Phase 0's version. Phase 1 changes it or moves it.", ev=[], terms=[], les=[]),
    "lg-data": dict(t="Legend · data passes", kind="legend", step=1, role="A grey arrow means data moves in the arrow's direction.", ev=[], terms=[], les=[]),
    "lg-impl": dict(t="Legend · implements the port", kind="legend", step=3, role="A dashed arrow from a marker to a port means the marker's class implements that interface.", ev=[], terms=["port", "adapter"], les=["0006"]),
    "lg-tmp": dict(t="Legend · one measured run", kind="legend", step=4, role="A dashed box shows one measured run from a lesson map. It disappears at the next step.", ev=[], terms=[], les=[]),
    "lg-drive": dict(t="Legend · driven by the loop", kind="legend", step=9, role="A dashed drop from the loop bar means runTask calls this box on every step.", ev=[], terms=["tool-loop"], les=["0008"]),
    "lg-focal": dict(t="Legend · focal box", kind="legend", step=14, role="The accent card is the one idea this phase adds that every later phase keeps.", ev=[], terms=[], les=[]),
    "lg-accent": dict(t="Legend · touches the focal box", kind="legend", step=14, role="An accent arrow starts or ends at the focal box.", ev=[], terms=[], les=[]),
    "lg-later": dict(t="Legend · arrives later", kind="legend", step=21, role="A dotted outline marks a slot a later phase fills. Nothing in Phase 1 runs there.", ev=[], terms=[], les=[]),
}


# ------------------------------------------------------------------ SVG helpers
def frame(x, y, w, h, role, focal=False, dash=None):
    fill, stroke = ("rgba(191,69,32,.08)", "var(--accent)") if focal else ("#fff", "rgba(45,49,66,.25)")
    rw = len(role) * 4.6 + 10
    d = f' stroke-dasharray="{dash}"' if dash else ""
    tc = stroke if focal else "var(--muted)"
    return (f'<rect class="hit" x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{1.2 if focal else 1}"{d}/>'
            f'<rect x="{x + 8:.0f}" y="{y + 6}" width="{rw:.0f}" height="12" rx="2" fill="none" stroke="{tc}" stroke-width=".8"/>'
            f'<text class="role" x="{x + 8 + rw / 2:.0f}" y="{y + 15}" text-anchor="middle" fill="{tc}">{role}</text>')


def texts(x, y, w, name, s1, s2, focal=False):
    col = "var(--accent)" if focal else "var(--ink)"
    return (f'<text class="name" x="{x + w / 2:.0f}" y="{y + 36}" text-anchor="middle" fill="{col}">{escape(name)}</text>'
            + (f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 48}" text-anchor="middle">{escape(s1)}</text>' if s1 else "")
            + (f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 58}" text-anchor="middle">{escape(s2)}</text>' if s2 else ""))


def variants(x, y, w, rows, focal=False):
    out = []
    for frm, to, name, s1, s2 in rows:
        o, c = g(None, frm, to, cls="txt")
        out.append(o + texts(x, y, w, name, s1, s2, focal) + c)
    return "".join(out)


def note(x, y, w, lines, h=None):
    """A temporary dashed box with mono lines; the first line is bold."""
    h = h or 14 + 11 * len(lines)
    o = [f'<rect class="hit" x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="5" fill="#fff" stroke="var(--ink)" stroke-width=".9" stroke-dasharray="3,3"/>']
    for i, ln in enumerate(lines):
        o.append(f'<text class="sub{" strong" if i == 0 else ""}" x="{x + 8:.0f}" y="{y + 14 + 11 * i}">{escape(ln)}</text>')
    return "".join(o)


def arrow(d, accent=False, dash=None, cls="ln", w=None):
    stroke, mk = ("var(--accent)", "ara") if accent else ("var(--muted)", "ar")
    # A dashed arrow keeps its real length and skips the .ln draw-in: pathLength="1" would scale
    # the dash past the whole path, and the .el.draw .ln rule would replace the dash pattern.
    if dash:
        return (f'<path class="dash" d="{d}" fill="none" stroke="{stroke}" stroke-width="{w or (1.2 if accent else 1)}" '
                f'stroke-dasharray="{dash}" marker-end="url(#{mk})"/>')
    da = ""
    return f'<path class="{cls}" pathLength="1" d="{d}" fill="none" stroke="{stroke}" stroke-width="{w or (1.2 if accent else 1)}"{da} marker-end="url(#{mk})"/>'


def hitline(d):
    return f'<path class="hit-line" d="{d}" stroke="transparent" stroke-width="14" fill="none"/>'


def el(key, frm, body, to=None, info=True, cls="pop", extra=""):
    s, e = g(key, frm, to, info=key if info else None, cls=cls, extra=extra)
    return s + body + e


def build_svg():
    C0, C1, C2, C3, C4 = (nx(c) for c in range(5))
    R0, R1, R2 = ROWS
    o = [f'<svg id="dia" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="p1t p1d">',
         '<title id="p1t">Phase 1 · a supervisor loop with a gate at its centre</title>',
         '<desc id="p1d">High-level diagram of labs 05 to 08, built in 21 steps: the model client becomes a port with two adapters, '
         'a task spec is admitted, a bounded tool loop calls the model, gateToolCall decides each tool call, and TracePort records it.</desc>',
         '<defs>'
         '<marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
         '<marker id="ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
         '<marker id="arh" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#fff" stroke="var(--muted)" stroke-width=".8"/></marker>'
         '<marker id="ars" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="var(--muted)"/></marker>'
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern>'
         f'<path id="p-reply" d="M{C2 + NW:.0f} 152 H{C3:.0f}"/>'
         f'<path id="p-back" d="M{C3 + 24:.0f} {R0} C{C3 + 20:.0f} 102, {C2 + NW - 20:.0f} 102, {C2 + NW - 24:.0f} {R0}"/>'
         f'<path id="p-out" d="M{C2:.0f} 136 H{SRC_X + SRC_W}"/>'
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
    o.append(el("zone-loop", 1, '<rect class="hit" x="196" y="40" width="768" height="336" rx="8" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.18)" stroke-width="1.2"/>', cls=""))
    o.append(el(None, 1, '<text class="eyebrow-t" x="212" y="370">CLIENT CODE · hermes-sdk-lab · Phase 0</text>', to=1, info=False, cls="txt"))
    o.append(el(None, 2, '<text class="eyebrow-t" x="212" y="370">HERMES LOOP · hermes-sdk-lab</text>', info=False, cls="txt"))

    # 21 · ghosts first, so they sit under everything
    o.append(el("g-mcp", 21, ghost(SRC_X, R2, SRC_W, NH, "MCP server", "search_evidence · labs 09–10")))
    o.append(el("g-ev", 21, ghost(C1, R2, NW, NH, "EvidencePort", "MCP client · lab 11")
                + f'<path d="M{SRC_X + SRC_W} 328 H{C1:.0f}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#ar)"/>'))

    # 9 · loop bar, with drops at 9 (mg), 10 (decide) and 17 (record)
    o.append(el("loop", 9, frame(208, 52, 744, 44, "LOOP")
                + '<text class="name" x="270" y="72">Supervisor loop</text>'))
    o.append(el(None, 9, to=11, info=False, cls="txt", body='<text class="sub" x="270" y="84">runTask · tool loop · lab 07</text>'))
    o.append(el(None, 12, info=False, cls="txt", body='<text class="sub" x="270" y="84">runTask · step bounds · lab 07</text>'))
    for frm, x in ((9, cx(2)), (10, cx(3)), (17, cx(4))):
        o.append(el(None, frm, f'<path d="M{x:.0f} 96 V{R0}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ars)"/>', info=False, cls="draw"))
    # 12 · exits on the bar
    tags, tx = [], 600
    for t in ("landed", "gave_up", "over_budget", "out_of_time"):
        tw = len(t) * 4.85 + 12
        tags.append(f'<rect x="{tx:.0f}" y="66" width="{tw:.0f}" height="16" rx="8" fill="#fff" stroke="var(--muted)" stroke-width=".8"/>'
                    f'<text class="sub" x="{tx + tw / 2:.0f}" y="77" text-anchor="middle">{t}</text>')
        tx += tw + 6
    o.append(el("exits", 12, f'<rect class="hit" x="560" y="62" width="{tx - 556:.0f}" height="24" fill="transparent"/>'
                '<text class="eyebrow-t" x="592" y="78" text-anchor="end">EXITS</text>' + "".join(tags)))

    # wire: faded Phase 0 version at 1, live from 2, streaming from 12
    d_wire = f"M{SRC_X + SRC_W} 136 H{C2:.0f}"
    o.append(el(None, 1, arrow(d_wire) + label(294, 129, "stream: true · SSE"), to=1, info=False, cls="old"))
    o.append(el("wire", 2, hitline(d_wire) + arrow(d_wire), cls="draw"))
    o.append(el(None, 2, label(294, 129, "POST /v1/messages"), to=11, info=False, cls="txt"))
    o.append(el(None, 12, label(294, 129, "POST /v1/messages · streamed"), info=False, cls="txt"))
    o.append(el(None, 12, f'<path d="M{SRC_X + SRC_W} 136 H{C2 - 6:.0f}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-dasharray="2,7" class="flowline"/>',
                info=False, cls="flow"))

    # model service source: faded at 1, live from 2
    o.append(el("model", 1, frame(SRC_X, R0, SRC_W, NH, "EXT") + texts(SRC_X, R0, SRC_W, "Mock server", "mock-server.ts · lab 01", "HTTP · server-sent events"),
                to=1, cls="old"))
    o.append(el("model", 2, frame(SRC_X, R0, SRC_W, NH, "EXT")))
    o.append(variants(SRC_X, R0, SRC_W, [(2, 2, "Mock server", "mock-server.ts · lab 01", "HTTP · server-sent events"),
                                        (3, 18, "Model service", "lab 01 mock · or the fake", "HTTP · server-sent events"),
                                        (19, None, "Model service", "lab 01 mock · fake", "HTTP · fixtures from lab 08")]))

    # Phase 0 leftovers
    o.append(el("old-client", 1, frame(C2, R0, NW, NH, "CLIENT") + texts(C2, R0, NW, "Model client", "fetch → Anthropic SDK", "streamed events · labs 01–04"),
                to=1, cls="old"))
    o.append(el("old-schema", 1, frame(C3, R0, NW, NH, "PARSE") + texts(C3, R0, NW, "MessageSchema", "Zod parse of the reply", "lab 04"),
                to=2, cls="old"))
    o.append(el(None, 1, arrow(f"M{C2 + NW:.0f} 152 H{C3:.0f}") + label(576, 145, "REPLY"), to=1, info=False, cls="old"))
    # 2 · the schema moves into the adapter
    o.append(el(None, 2, arrow(f"M{cx(3):.0f} 184 C{cx(3):.0f} 214, {cx(2) + 50:.0f} 214, {cx(2) + 40:.0f} 192", dash="4,3")
                + label(cx(3) - 20, 222, "into the adapter · WireReplySchema"), to=2, info=False, cls="draw"))

    # 2 · ModelGateway
    o.append(el("mg", 2, frame(C2, R0, NW, NH, "PORT")))
    o.append(variants(C2, R0, NW, [(2, 2, "ModelGateway", "port · gateway.ts", "policy above · SDK below"),
                                   (3, 11, "ModelGateway", "port · fake and SDK adapters", "lab 05"),
                                   (12, None, "ModelGateway", "port · fake and SDK adapters", "streams every call · lab 07")]))
    # 3 · adapter markers
    for key, x, n1, n2, d in (("chip-sdk", C2, "SDK adapter", "parses replies", 0), ("chip-fake", C2 + 80, "Fake gateway", "no network", 120)):
        o.append(el(key, 3, f'<rect class="hit" x="{x:.0f}" y="206" width="72" height="34" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"/>'
                    f'<text class="sub strong" x="{x + 36:.0f}" y="220" text-anchor="middle">{n1}</text>'
                    f'<text class="sub" x="{x + 36:.0f}" y="231" text-anchor="middle">{n2}</text>'
                    f'<path d="M{x + 36:.0f} 206 V{R0 + NH + 2}" stroke="var(--muted)" stroke-dasharray="3,2" fill="none" marker-end="url(#arh)"/>',
                    extra=f' style="--d:{d}ms"'))

    # 4 · drift refused (temporary)
    o.append(el("drift", 4, label(SRC_X + 4, 112, "x-mock-scenario: drift", anchor="start")
                + arrow(f"M{C2 + NW:.0f} 152 H{C3:.0f}", dash="5,4")
                + note(C3, R0, NW, ["{ ok: false }", "kind: malformed_reply", "2 issues · outcome gave_up", "ledger 0 · Phase 0: \"1142\""], h=NH),
                to=4, cls="tmp"))

    # 5 · spec files, 6 · TaskSpec + task edge
    o.append(el("tasks", 5, frame(SRC_X, R1, SRC_W, NH, "FILES") + texts(SRC_X, R1, SRC_W, "Spec files", "specs/*.json", "JSON from an operator")))
    o.append(el("spec", 6, frame(C1, R1, NW, NH, "SPEC")))
    o.append(variants(C1, R1, NW, [(6, 11, "TaskSpec", "TaskSpecSchema · admit", "lab 06"),
                                   (12, 13, "TaskSpec", "+ maxModelCalls · deadlineMs", "lab 07 · lesson 0009"),
                                   (14, None, "TaskSpec", "TaskSpecSchema · admit", "bounds · tools · approval")]))
    d_task = f"M{SRC_X + SRC_W} 240 H{C1:.0f}"
    o.append(el(None, 6, hitline(d_task) + arrow(d_task), info=False, cls="draw"))
    # 7 · rejection (temporary)
    o.append(el("reject", 7, arrow(f"M{cx(1):.0f} {R1 + NH} V{R2}", dash="4,3")
                + note(C1, R2, NW, ["no-owner.json · refused", "3 rejections, one parse", "0 requests · 0 tokens"]),
                to=7, cls="tmp"))
    # 8 · spec feeds the call
    d_s2m = f"M{C1 + NW:.0f} 240 H368 Q376 240 376 232 V160 Q376 152 384 152 H{C2:.0f}"
    o.append(el("spec2mg", 8, hitline(d_s2m) + arrow(d_s2m), cls="draw"))
    o.append(el(None, 8, label(288, 168, "max_tokens ← the spec") + label(288, 182, "landed · 65 tokens"), to=8, info=False, cls="tmp"))

    # 10 · tool check, then 14 · gate (focal)
    o.append(el("toolcheck", 10, frame(C3, R0, NW, NH, "TOOLS") + texts(C3, R0, NW, "Tool check", "runTool · allowedTools", "tools.ts · lab 07"), to=13))
    o.append(el("gate", 14, frame(C3, R0, NW, NH, "GATE", focal=True)
                + texts(C3, R0, NW, "gateToolCall", "not_permitted · auto · hold", "lab 07", focal=True)))
    d_reply = f"M{C2 + NW:.0f} 152 H{C3:.0f}"
    o.append(el("reply", 10, hitline(d_reply) + arrow(d_reply) + label(576, 145, "REPLY"), to=13, cls="draw"))
    o.append(el("reply", 14, hitline(d_reply) + arrow(d_reply, accent=True) + label(576, 145, "REPLY", "var(--accent)"), cls="draw"))

    # 11 · round trip (temporary, animated)
    dots = []
    for pid, dl in (("p-reply", 0), ("p-back", 1000), ("p-out", 2000)):
        dots.append(f'<circle r="3.5" fill="var(--ink)" opacity="0"><animateMotion begin="indefinite" dur="0.9s" fill="freeze" data-delay="{dl}">'
                    f'<mpath href="#{pid}"/></animateMotion><set attributeName="opacity" to="1" begin="indefinite" data-delay="{dl}"/></circle>')
    o.append(el("trip", 11, f'<path d="M{C3 + 24:.0f} {R0} C{C3 + 20:.0f} 102, {C2 + NW - 20:.0f} 102, {C2 + NW - 24:.0f} {R0}" fill="none" stroke="var(--ink)" '
                  'stroke-width="1" stroke-dasharray="3,3" marker-end="url(#ar)"/>'
                + label(576, 145, "tool_use") + label(576, 109, "tool_result")
                + note(C4, R1, NW, ["Part A · graph_health ran", "2 calls · 217 tokens", "input_tokens 23 → 110", "Part B · writeback refused"])
                + "".join(dots), to=11, cls="tmp"))
    # 12 · Part D (temporary)
    o.append(el(None, 12, note(C4, R1, NW, ["Part D · maxModelCalls: 2", "fake ready for 3 calls", "made 2 → gave_up"]), to=12, info=False, cls="tmp"))
    # 13 · mid-generation stop (temporary)
    o.append(el("cut", 13, '<rect x="368" y="124" width="24" height="24" fill="var(--paper)"/>'
                '<path d="M372 146 L380 126 M380 146 L388 126" stroke="var(--ink)" stroke-width="1.6"/>'
                + label(288, 160, "Part E · 46 of 82 chars kept") + label(288, 172, "191 vs 190 → over_budget")
                + label(288, 184, "Part F · 2424 ms → out_of_time"), to=13, cls="tmp"))

    # 15 · ApprovalPort + HOLD
    o.append(el("ap", 15, frame(C3, R1, NW, NH, "PORT") + texts(C3, R1, NW, "ApprovalPort", "port · operator answers now", "lab 07")))
    d_hold = f"M{cx(3):.0f} {R0 + NH} V{R1}"
    o.append(el("hold", 15, hitline(d_hold) + arrow(d_hold, accent=True) + label(cx(3) + 9, 199, "HOLD", "var(--accent)", anchor="start"), cls="draw"))
    # 16 · operator (temporary)
    o.append(el("operator", 16, arrow(f"M{cx(3):.0f} {R1 + NH} V{R2}", dash="4,3")
                + note(C3, R2, NW, ["approve graph_writeback? [y/N]", "y → ran · 221 tokens", "n → is_error · 229 tokens", "silence → out_of_time"]),
                to=16, cls="tmp"))

    # 17 · TracePort + EVENT
    o.append(el("tp", 17, frame(C4, R0, NW, NH, "PORT") + texts(C4, R0, NW, "TracePort", "port · JSON Lines events", "lab 07")))
    d_ev = f"M{C3 + NW:.0f} 152 H{C4:.0f}"
    o.append(el("event", 17, hitline(d_ev) + arrow(d_ev, accent=True) + label(cx(3) + NW / 2 + 21, 145, "EVENT", "var(--accent)"), cls="draw"))
    # 18 · resume (temporary)
    o.append(el("resume", 18, arrow(f"M{cx(4):.0f} {R0 + NH} V{R1}", dash="4,3")
                + note(C4, R1, NW, ["tight-deadline.jsonl", "7 lines, one per event", "rebuild: 183 tokens · 2 calls", "call 3 lands · 335 in total",
                                    "tampered line → invalid_type"]), to=18, cls="tmp"))
    # 19 · fixtures (temporary marks; the source subtitle change is permanent)
    o.append(el("fixtures", 19, label(SRC_X + 4, 112, "pnpm test · 29 green · nothing listening", anchor="start")
                + label(294, 150, "replayFetch, under the SDK"), to=19, cls="tmp"))

    # 20 · Zod bar
    o.append(el("zod", 20, f'<rect class="hit" x="4" y="388" width="960" height="40" rx="6" fill="rgba(184,84,80,.05)" stroke="{RED}" stroke-width="1"/>'
                f'<rect x="12" y="396" width="56" height="12" rx="2" fill="none" stroke="{RED}" stroke-width=".8"/>'
                f'<text class="role" x="40" y="405" text-anchor="middle" fill="{RED}">SECURITY</text>'
                f'<text class="name" x="80" y="406">Zod boundary schemas</text>'
                f'<text class="sub" x="80" y="419">TaskSpec · model reply · trace lines · fixtures · parsed before typed code uses them</text>'))

    # legend
    o.append('<line x1="4" y1="440" x2="964" y2="440" stroke="rgba(45,49,66,.12)"/><text class="eyebrow-t" x="4" y="462">LEGEND</text>')
    slots = [
        ("lg-old", 1, 72, 462, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="rgba(45,49,66,.25)" opacity=".45"/>', "from Phase 0, changed here"),
        ("lg-data", 1, 290, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" marker-end="url(#ar)"/>', "data passes"),
        ("lg-impl", 3, 508, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="3,2" marker-end="url(#arh)"/>', "implements the port"),
        ("lg-tmp", 4, 726, 462, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="var(--ink)" stroke-dasharray="3,3"/>', "one measured run, then gone"),
        ("lg-drive", 9, 72, 484, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="4,3" marker-end="url(#ars)"/>', "driven by the loop"),
        ("lg-focal", 14, 290, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>', "focal: gateToolCall"),
        ("lg-accent", 14, 508, 484, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>', "touches the focal box"),
        ("lg-later", 21, 726, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="none" stroke="var(--muted)" stroke-dasharray="1.5,3"/>', "arrives in a later phase"),
    ]
    for key, step, x, y, icon, text in slots:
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
    return dict(phase="Phase 1", title="Phase 1 · a supervisor loop with a gate at its centre",
                steps=steps, info=info, summary=SUMMARY, glossary=term_data(all_terms),
                lessons=lessons("0006", "0006a", "0006b", "0007", "0008", "0009", "0010", "0011", "0012"))


CSS = P0.CSS + """
.ticks{grid-template-columns:repeat(var(--n),1fr)}
.el.old.on{opacity:.4}"""

# Phase 0's page script, made phase-neutral: titles come from the data, and any group whose
# animateMotion children carry data-delay plays them when its first step is entered.
JS = (P0.JS
      .replace("<h2>Phase 0 · a client and a schema, no loop yet</h2>'", "<h2>' + D.title + '</h2>'")
      .replace("`<h3>Role in Phase 0</h3>", "`<h3>Role in ${D.phase}</h3>")
      .replace("""  if(n === 8){
    $$('#dia [data-info="retry"] animateMotion, #dia [data-info="retry"] set').forEach(a =>
      setTimeout(() => { try{ a.beginElement(); }catch(_){} }, +a.dataset.delay + 300));
    const p5 = $('#dia [data-info="pip5"]'); p5 && p5.classList.add('pulse');
  }""", """  els.filter(e => +e.dataset.from === n).forEach(e =>
    e.querySelectorAll('animateMotion[data-delay], set[data-delay]').forEach(a =>
      setTimeout(() => { try{ a.beginElement(); }catch(_){} }, +a.dataset.delay + 300)));""")
      .replace("renderSteps(); renderSummary();", "document.getElementById('ticks').style.setProperty('--n', N);\nrenderSteps(); renderSummary();"))
_left = [s for s in ("Phase 0", "retry", "pip5") if s in JS]
assert not _left, f"phase-specific JS left over: {_left}"


# ------------------------------------------------------------------ terminal dock
REC = Path(__file__).resolve().parent.parent / "recordings" / "p1.json"
# Numbers the page quotes from a lesson map that today's recording does not reproduce.
# The recorded value is pulled from the recording by `pattern`; `needle` must still be on the page.
DIFFS = [
    dict(step=3, run="05c", what="Time for the fake run", needle="0.6 ms", lesson="0.6 ms", src="0006",
         pattern=r"elapsed: ([\d.]+ ms)"),
    dict(step=13, run="07f", what="Part F's end time", needle="2424 ms", lesson="about 2424 ms", src="0009",
         pattern=r"elapsed: (~\d+ ms)"),
    dict(step=18, run="07l", what="Ledger rebuilt from the trace", needle="183 tokens", lesson="183 tokens", src="0011",
         pattern=r"rebuilt from the file: .*tokensSpent: (\d+)", fmt="{} tokens"),
    dict(step=18, run="07l", what="Total after call 3", needle="335 in total", lesson="335 tokens", src="0011",
         pattern=r"tokensSpent: (\d+)", pick="last", fmt="{} tokens"),
    dict(step=19, run="08test", what="Time for the test run", needle="about 12 seconds", lesson="about 12 seconds", src="0012",
         pattern=r"Duration\s+(\d+ms)", fmt="{} (vitest's Duration line)"),
]
for _d in DIFFS:
    _d["map"] = lessons(_d["src"])[0]["map"]


VIEWS = dict(
    labs=["05", "06", "07", "08"], lab_dirs=["07-tool-loop", "08-tested-adapters"],
    lab_first_lesson={"05": "0006", "06": "0007", "07": "0008", "08": "0012"}, last_lesson="0012",
    done_grep="Phase 1 complete",
    class_columns=[["gateway.ts"], ["anthropic-gateway.ts", "fake-gateway.ts", "supervisor.ts", "task-spec.ts"],
                   ["tools.ts", "approval.ts", "trace.ts"], ["replay.ts", "record-fixtures.ts"]],
    phase_i=1,
    # data-flow node -> the high-level card whose step it shares
    flow_cards={"OPR1": "tasks", "HRM1": "spec", "SVC4": "mg", "HRM5": "gate", "OPR5": "ap", "HRM6": "tp", "RDR6": "resume"},
    flow_arrow_cards={("HRM1", "SVC4"): "spec2mg"},
    old_flow=[views.DF.HRM3_0, views.DF.SVC4_0, views.DF.HRM5_0],
    flow_overrides={"OPR1": {"tool": "specs/*.json · 06"}},
    handoff=views.HANDOFF_P1,
    lanename={"OPR": "operator", "HRM": "Hermes", "SVC": "model", "RDR": "reader"},
    phase="Phase 1",
)


def page():
    data = json.dumps(data_blob(), ensure_ascii=False).replace("</", "<\\/")
    svg = build_svg()
    rec = dock.load(REC)
    diffs = dock.resolve_diffs(rec, DIFFS, svg + data)
    runs_blob = dock.blob(rec, len(STEPS), diffs)
    dockdata = dock.data_tag(runs_blob)
    vsvgs, viewdata, vs = views.build(STEPS, INFO, runs_blob, VIEWS)
    left = ", ".join(f'<code>{x["label"]}</code> (lesson {x["lesson"]})' for x in vs["left_out"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Phase 1, built step by step · Hermes lab high-level diagram</title>
<meta name="claude:search" content="Animated high-level diagram of Phase 1 of the Hermes SDK lab, built in 21 steps, with a one-minute summary, a step list, selectable cards, Graphify evidence and wiki links.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}{dock.CSS}{views.CSS}{embed.CSS}
</style>
</head>
<body class="jv">
<div class="app">
<main>
<div><p class="eyebrow">High-level · Labs 05–08 · built in {len(STEPS)} steps</p>
<h1>Phase 1 · a supervisor loop with a gate at its centre</h1>
<p class="lede">The diagram starts from Phase 0's last picture and builds in the order the labs did. Each step adds or changes one group of symbols. A dashed box shows one measured run and disappears at the next step. At steps with a recorded run, the dock under the diagram replays the real output of that run.</p></div>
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
<p>Layout follows <code>highlevel-generator/highlevel.py</code>, Phase 1. This version adds two adapter markers under the port, four exit tags on the loop bar, and dotted Phase 2 outlines. It labels the spec source <code>specs/*.json</code>, the folder the labs read. Steps 4, 7, 8, 11, 12, 13, 16, 18 and 19 show one measured run each.</p>
<p>Evidence comes from <code>graphify-out/graph.json</code> at the repo root. Only EXTRACTED edges are cited, and the build fails if one is missing. Term definitions are read from <code>wiki/terms/</code> when the page is built. Measured numbers come from the lesson maps for lessons 0006 to 0012. Code links open in VS Code at the cited line. Generator: <code>highlevel-generator/animated_p1.py</code>.</p>
<p>The dock replays output that <code>recorder/record_p1.py</code> captured on {rec["meta"]["recorded_at"][:10]}, at commit <code>{rec["meta"]["git_head"]}</code>. Each run used a copy of <code>hermes-sdk-lab</code> and a fresh mock on port {rec["meta"]["mock_port"]}. Lines keep their recorded timing. The path of the copy is shown as <code>hermes-sdk-lab</code>. Yellow lines carry a number from a lesson map. Red lines carry a number that differs from it, and a note above the terminals gives both.</p>
<p>The tabs above the diagram switch to three more views on the same steps. The class view draws {vs["classes"]} types from the graph, with {vs["cedges"]} EXTRACTED edges between them. A type appears at the first step that cites it, or else at the first step of the lesson whose commit first declared it. Types declared after Phase 1 are left out: {left}. The module view shows {vs["modules"]} modules and packages with the imports at commit <code>{vs["done"]["commit"]}</code>, which completed Phase 1. A dashed import carries types only. The data-flow view takes its nodes from <code>dataflow-generator/dataflow.py</code>. Each node appears with the high-level card it matches. Green arrows on its right replay the recorded run. Each arrow comes from one recorded line, matched by a pattern in <code>highlevel-generator/views.py</code>. The recording yields {vs["handoffs"]} such handoffs.</p>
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
    out = ["# Phase 1, built step by step", "", "## One-minute summary", ""]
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
    Path(sys.argv[1]).write_text(page())
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(narrative_md())
    print("written", sys.argv[1], f"({len(STEPS)} steps, {len(INFO)} selectable items)")
