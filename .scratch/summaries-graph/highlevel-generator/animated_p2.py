"""Phase 2 of the high-level lab diagram, rebuilt as an 18-step animated sequence.

Same method as animated_p0.py and animated_p1.py, whose helpers this file imports:
  - evidence comes from the repo-root Graphify graph; only EXTRACTED edges are cited, and the
    build fails if a cited node or edge is missing;
  - term definitions are read from wiki/terms/*.md at build time; a missing note fails the build;
  - measured numbers come from the lesson maps wiki/lessons/lesson-0013..0016 and the READMEs
    of labs 09, 10 and 11.
The sequence starts from Phase 1's last picture, drawn faded, and ends on the static Phase 2
diagram of highlevel.py plus a fifth exit tag, the adapter markers kept from Phase 1, and
dotted Phase 3 outlines.
Corrections to highlevel.py, listed in the page footer:
  - the loop bar read "runTask · admits the context pack". admitContextPack runs inside
    assembleContextPack, before runTask; runTask only checks the admitted pack (packFault);
  - the spec files live in specs/*.json, not tasks/*.json (carried over from Phase 1).

Usage: python3 animated_p2.py <out.html> [<narrative.md>]
"""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animated_p0 as P0  # noqa: E402  (shared lookups, card helpers, CSS, JS)
import animated_p1 as P1  # noqa: E402  (frame, texts, note, arrow, el, ev_edge with a file filter)
import dock  # noqa: E402  (terminal dock: recorded runs, lesson-vs-recording notes)
import views  # noqa: E402  (class, module and data-flow views on the same steps)
import embed  # noqa: E402  (embed mode: one component, controlled by a framing page)

ROOT, REL = P0.ROOT, P0.REL
W, H = 1000, 500
XB, ROWS, NW, NH, SRC_X, SRC_W = P0.XB, P0.ROWS, P0.NW, P0.NH, P0.SRC_X, P0.SRC_W
cx, nx, g, ghost, label, wiki_term = P0.cx, P0.nx, P0.g, P0.ghost, P0.label, P0.wiki_term
ev_node, ev_edge = P0.ev_node, P1.ev_edge
frame, texts, variants, arrow, hitline, el = P1.frame, P1.texts, P1.variants, P1.arrow, P1.hitline, P1.el
RED = P1.RED
NOTE_MAX = 31          # characters per line that fit a 152 px note at 7.5 px mono

LESSONS = {
    "0006": ("The Model Gateway", "lessons/0006-the-model-gateway.html", "wiki/lessons/lesson-0006-the-model-gateway.md"),
    "0007": ("The TaskSpec Is a Contract", "lessons/0007-the-taskspec-is-a-contract.html", "wiki/lessons/lesson-0007-the-taskspec-is-a-contract.md"),
    "0010": ("Approval Gates and Permissions", "lessons/0010-approval-gates-and-permissions.html", "wiki/lessons/lesson-0010-approval-gates-and-permissions.md"),
    "0011": ("The Trace Is What Happened", "lessons/0011-the-trace-is-what-happened.html", "wiki/lessons/lesson-0011-the-trace-is-what-happened.md"),
    "0012": ("Offline by Construction", "lessons/0012-offline-by-construction.html", "wiki/lessons/lesson-0012-offline-by-construction.md"),
    "0013": ("MCP Anatomy", "lessons/0013-mcp-anatomy.html", "wiki/lessons/lesson-0013-mcp-anatomy.md"),
    "0014": ("Evidence With Provenance", "lessons/0014-evidence-with-provenance.html", "wiki/lessons/lesson-0014-evidence-with-provenance.md"),
    "0015": ("Test It Without an LLM", "lessons/0015-test-it-without-an-llm.html", "wiki/lessons/lesson-0015-test-it-without-an-llm.md"),
    "0016": ("Evidence Enters the Loop", "lessons/0016-evidence-enters-the-loop.html", "wiki/lessons/lesson-0016-evidence-enters-the-loop.md"),
    "0017": ("Thinking in State Graphs", "lessons/0017-thinking-in-state-graphs.html", "wiki/lessons/lesson-0017-thinking-in-state-graphs.md"),
}
for k, (_, l, m) in LESSONS.items():
    assert (ROOT / l).exists() and (ROOT / m).exists(), f"lesson {k} files missing"


def lessons(*ks):
    return [dict(n=k, title=LESSONS[k][0], href=P0.links.repo_href(LESSONS[k][1]), map=P0.links.repo_href(LESSONS[k][2]), obs=LESSONS[k][2][:-3]) for k in ks]


L7, L9, L10, L11 = "07-tool-loop/", "09-mcp-server/", "10-graph-evidence/", "11-evidence-in-the-loop/"
PROV_RULE = "W3C PROV-DM evidence and confirmed two-source refinement"
PACK_RULES = "Context Pack admission and EvidencePort"

# ------------------------------------------------------------------ the 18 steps
STEPS = [
    dict(t="Where Phase 1 ended", lab="Phase 1",
         what="Phase 1's last picture returns, drawn faded: the supervisor loop, TaskSpec, three ports, the gate and the Zod bar. Two dotted outlines wait in the third row.",
         where="Every faded box keeps its Phase 1 slot. The dotted outlines mark the MCP server and EvidencePort.",
         why="Phase 2 adds evidence to a loop that already works. The faded start shows which parts it touches and which it leaves alone.",
         ev=[ev_edge("Lab 11 — Evidence enters the loop", "references", "Lab 07 — Bounded, gated and traced tool loop"),
             ev_edge("Lab 11 — Evidence enters the loop", "references", "Lab 10 — Evidence with provenance")],
         terms=["tool-loop", "approval-gate"], les=["0016"]),
    dict(t="What Phase 2 keeps", lab="labs 05–08",
         what="The parts that Phase 2 never edits turn solid: the model service, ModelGateway, the gate, ApprovalPort and their arrows.",
         where="They stay in their Phase 1 slots. The spec, the loop bar, TracePort and the Zod bar stay faded, because later steps change them.",
         why="Lab 11 imports the loop from lab 07 and copies nothing, so these parts run as Phase 1 left them. The gate is no longer the focus, so its arrows stay grey.",
         ev=[ev_node("runTask()", L7 + "src/supervisor.ts"),
             ev_edge("partB_theGroundedJob()", "calls", "runTask()", L11),
             ev_edge("11-evidence-in-the-loop/src/main.ts", "imports", "AnthropicModelGateway")],
         terms=["port", "model-gateway", "approval-gate"], les=["0016", "0010"]),
    dict(t="A tool leaves the process", lab="lab 09 · lesson 0013",
         what="The MCP server card replaces its dotted outline. Lab 09's server, dev-graph-mini, offers one tool, search_nodes, over eight nodes.",
         where="It takes the sources column, third row. It runs as its own process, so it sits outside the loop.",
         why="Phase 2 opens with a tool that a server hosts and describes. A client learns the tool's schema at runtime, so nothing is compiled in.",
         ev=[ev_edge("Lab 09 — Minimal MCP server anatomy", "references", "Lesson 0013 — MCP Anatomy"),
             ev_edge("Lab 09 — Minimal MCP server anatomy", "references", "MCP tool, static resource and resource template"),
             ev_edge("Model Context Protocol tool surface", "conceptually_related_to", "MCP resources versus tools"),
             ev_node("searchNodes()", L9 + "src/graph.ts")],
         terms=["mcp", "resource"], les=["0013"]),
    dict(t="Seven frames over standard io", lab="lab 09 · step 1",
         what="A piped probe sends seven JSON-RPC frames and draws six answers, out of order. A bad argument fails inside the result.",
         where="The result sits in the empty third row of the admit column, where a client will later live.",
         why="It needs the server from step 3. Each answer matches its request by id, never by position. An unknown node fails as error -32603.",
         ev=[ev_edge("Lab 09 — Minimal MCP server anatomy", "references", "MCP initialize, notification and JSON-RPC response IDs"),
             ev_edge("Transport owns stdout and server lifetime follows the pipe", "rationale_for", "MCP initialize, notification and JSON-RPC response IDs"),
             ev_edge("Model Context Protocol tool surface", "conceptually_related_to", "Standard-io JSON-RPC transport")],
         terms=["transport", "json-rpc"], les=["0013"]),
    dict(t="Answers carry provenance", lab="lab 10 · lesson 0014",
         what="The server card changes. Its tool is now search_evidence, and it answers through a KnowledgeGraph port.",
         where="The card keeps its slot. Its subtitle names the tool and the port that the tool reads.",
         why="Hermes may believe an answer only if it says who stands behind it. Each evidence item now carries its sources, its activity and its origin row.",
         ev=[ev_edge("Evidence With Provenance", "references", "W3C PROV-DM provenance"),
             ev_edge("W3C PROV-DM provenance", "references", "EvidenceBundleSchema"),
             ev_edge("KnowledgeGraph export and output boundaries", "references", "KnowledgeGraph"),
             ev_edge("JsonExportAdapter", "implements", "KnowledgeGraph", L10)],
         terms=["provenance", "evidence-item", "derivation", "port", "adapter"], les=["0014"]),
    dict(t="Two parses guard one answer", lab="lab 10 · lesson 0014",
         what="A result shows lesson 0014's measured run: 18 tests green, and two refusals that cost the server its answer or its start.",
         where="It sits in the third row of the admit column again, next to the server it describes.",
         why="The export file comes from Python, so the adapter parses it first. The output schema then parses every answer the handler returns.",
         ev=[ev_edge("MCP outputSchema plus client-side evidence parse", "implements", PROV_RULE),
             ev_edge("loadExport()", "calls", "parseExport()", L10),
             ev_node("ExportSchema", L10 + "src/export-adapter.ts"),
             ev_edge("Evidence With Provenance", "references", "dev_graph confidence lifecycle")],
         terms=["confidence", "schema-refinement", "json-boundary"], les=["0014"]),
    dict(t="A client parses the answer again", lab="lab 10 · lesson 0015",
         what="A scripted client connects over standard io in 864 ms. It finds 3 items for gate and 0 for kubernetes.",
         where="The result takes the same third-row slot, because the scripted client stands where EvidencePort will stand.",
         why="The data channel arrives typed unknown. The SDK checks it against JSON Schema only, so the client's own parse runs the refinement.",
         ev=[ev_node("client", L10 + "src/client.ts"),
             ev_edge("10-graph-evidence/src/client.ts", "imports", "EvidenceBundleSchema"),
             ev_edge("Test It Without an LLM", "references", "Three guards on an evidence answer"),
             ev_edge("Three guards on an evidence answer", "references", "dev_graph confidence lifecycle")],
         terms=["mcp-client", "schema-refinement"], les=["0015"]),
    dict(t="A fake behind the port, no pipe", lab="lab 10 · lesson 0015",
         what="The server card now reads buildServer(graph). A result compares five in-memory tests with one test over a pipe.",
         where="The change is on the server card, because the server became a function of its port.",
         why="A fake can now stand behind the port. The in-memory tests took 141 ms together. The one test over a pipe took 1,130 ms.",
         ev=[ev_edge("FakeKnowledgeGraph", "implements", "KnowledgeGraph", L10),
             ev_edge("connect()", "calls", "buildServer()", L10),
             ev_edge("Test It Without an LLM", "references", "In-memory MCP transport"),
             ev_node("In-memory protocol tests plus one stdio wiring test", L10 + "README.md")],
         terms=["fake", "in-memory-transport", "port"], les=["0015"]),
    dict(t="Recorded answers replay", lab="lab 10 · lesson 0015",
         what="A result shows three recorded fixtures. A tampered fixture is refused on read, and a replay returns the recorded items unchanged.",
         where="It hangs in the same third-row slot, beside the server that replays them.",
         why="It needs the fake from step 8, because a replay serves recorded items through it. Phase 2's exit rule holds: no model is needed.",
         ev=[ev_edge("Recorded bundle replay through a fake graph", "references", "FakeKnowledgeGraph"),
             ev_edge("loadFixture()", "calls", "parseFixture()", L10),
             ev_edge("replay()", "calls", "buildServer()", L10),
             ev_node("RecordedCallSchema", L10 + "src/fixtures.ts")],
         terms=["fixture", "fake"], les=["0015"]),
    dict(t="The spec names its questions", lab="lab 11 · lesson 0016",
         what="The TaskSpec card turns solid with two new fields: evidenceQueries and evidenceLimit.",
         where="It keeps its admit slot, second row. The change sits in the spec, before any evidence is fetched.",
         why="The spec is the authority on which questions a job may ask. The limit caps items per query, because each item costs tokens.",
         ev=[ev_node("TaskSpecSchema", L7 + "src/task-spec.ts"),
             ev_edge("readSpec()", "calls", "admitTaskSpec()", L11),
             ev_edge("EvidenceLimit controls repeated per-call context cost", "conceptually_related_to", PACK_RULES)],
         terms=["task-spec", "admissibility-check"], les=["0016", "0007"]),
    dict(t="EvidencePort, the focal box", lab="lab 11 · lesson 0016",
         what="EvidencePort replaces its dotted outline in the accent colour. A query and a limit go in, and one bundle comes back.",
         where="It takes the admit column, third row, level with the server it reads.",
         why="The loop needs evidence in its own words. One method is the whole port, and McpEvidenceAdapter implements it over MCP.",
         ev=[ev_node("EvidencePort", L11 + "src/context-pack.ts"),
             ev_edge("McpEvidenceAdapter", "implements", "EvidencePort"),
             ev_edge("Evidence Enters the Loop", "references", "EvidencePort before planning"),
             ev_edge("EvidencePort before planning", "references", "EvidencePort")],
         terms=["evidence-port", "port", "adapter"], les=["0016"]),
    dict(t="Queries over standard io", lab="lab 11 · part a",
         what="An accent arrow joins the server to EvidencePort. Two queries return one item each, and the pack renders to 509 characters.",
         where="The arrow crosses from the sources column into the admit column, along the third row.",
         why="It needs both ends in place. The adapter starts lab 10's server as a child process and parses each answer with EvidenceBundleSchema.",
         ev=[ev_edge("assembleOverStdio()", "calls", ".overStdio()"),
             ev_edge("assembleOverStdio()", "calls", "assembleContextPack()"),
             ev_edge("mcp-evidence.ts", "imports", "EvidenceBundleSchema"),
             ev_node("partA_assembleThePack()", L11 + "src/main.ts")],
         terms=["context-pack", "transport", "mcp-client"], les=["0016"]),
    dict(t="The pack is parsed: four rules", lab="lab 11 · part d",
         what="A result shows the four pack rules, each broken on purpose. Each one refuses with its own path.",
         where="It sits in the call column, third row, under the model adapters.",
         why="The merged answers arrive as unknown, so a parse admits the pack. The last rule is lesson 0014's refinement, running inside the pack's schema.",
         ev=[ev_edge("assembleContextPack()", "calls", "admitContextPack()"),
             ev_node("ContextPackSchema", L11 + "src/context-pack.ts"),
             ev_edge(PACK_RULES, "references", PROV_RULE),
             ev_edge("Admitted Context Pack", "references", "W3C PROV-DM provenance")],
         terms=["context-pack", "schema-refinement", "admissibility-check"], les=["0016"]),
    dict(t="The pack enters the first turn", lab="lab 11 · part b",
         what="An accent elbow climbs from EvidencePort into ModelGateway. The grounded job spent 494 tokens, and the same job without evidence spent 236.",
         where="It climbs beside the spec's arrow, because the pack and the spec both shape the first model call.",
         why="The pack text goes in front of the instruction in the first turn. Each call resends it, so it cost 129 input tokens per call.",
         ev=[ev_edge("packForDispatch()", "calls", "renderPack()"),
             ev_node("AdmittedPack", L7 + "src/supervisor.ts"),
             ev_edge("EvidenceLimit controls repeated per-call context cost", "conceptually_related_to", PACK_RULES),
             ev_node("partB_theGroundedJob()", L11 + "src/main.ts")],
         terms=["context-pack", "model-gateway"], les=["0016"]),
    dict(t="No pack, no dispatch", lab="lab 11 · part c",
         what="The loop bar turns solid and gains a fifth exit, no_evidence. Three faults end there with 0 model calls.",
         where="The change is on the loop bar, because runTask checks the pack before the first call.",
         why="The pack's parse never sees the spec. So runTask compares the pack's queries with the spec's queries, in order, before it spends anything.",
         ev=[ev_edge("runTask()", "calls", "packFault()", L7),
             ev_node("packFault()", L7 + "src/supervisor.ts"),
             ev_edge("Spec-authoritative packFault query matching", "conceptually_related_to", PACK_RULES),
             ev_node("partC_noPackNoDispatch()", L11 + "src/main.ts")],
         terms=["termination", "task-spec", "context-pack"], les=["0016"]),
    dict(t="The trace names the evidence", lab="lab 11 · lesson 0016",
         what="TracePort turns solid with a new event, evidence_used. One line names the queries, the snapshot, the ids and the size of the pack.",
         where="It keeps the record column, top row. A result under it shows the grounded run's line.",
         why="The pack text goes to the model and the reference goes to the trace. The graph keeps the claims, and the trace records which ones a job used.",
         ev=[ev_edge("Admitted Context Pack", "conceptually_related_to", "Evidence text versus evidence_used reference"),
             ev_edge("evidence_used records snapshot on each resumed run", "references", "TracePort JSONL record and trace-based resume"),
             ev_node("TraceEventSchema", L7 + "src/trace.ts")],
         terms=["trace", "json-lines"], les=["0016", "0011"]),
    dict(t="Zod at every boundary", lab="labs 10–11",
         what="The Zod bar turns solid with three new boundaries: the graph export, the evidence bundle and the context pack.",
         where="It spans the whole width, because the rule applies at every boundary, not in one box.",
         why="Phase 2 added its boundaries in two labs. A file from Python, an answer from a server and a merged pack are all parsed before use.",
         ev=[ev_node("ExportSchema", L10 + "src/export-adapter.ts"),
             ev_node("EvidenceBundleSchema", L10 + "src/evidence.ts"),
             ev_node("RecordedCallSchema", L10 + "src/fixtures.ts"),
             ev_node("ContextPackSchema", L11 + "src/context-pack.ts")],
         terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0014", "0015", "0016"]),
    dict(t="What Phase 3 fills in", lab="labs 12–13",
         what="A dotted outline surrounds the loop bar, and a dotted parked-job queue sits under ApprovalPort.",
         where="The queue takes the empty third row of the decide column. Its dotted arrow points at the port it replaces.",
         why="Phase 2 cannot pause a held job. Lab 12's runGraph saves a checkpoint after every step, so a held job can park and resume later.",
         ev=[ev_edge("Lab 12 — Workflow graph, interpreter and parked jobs", "references", "Lab 11 — Evidence enters the loop"),
             ev_edge("Parked approval queue across separate processes", "references", "Checkpoint state versus trace-based resume")],
         terms=["approval-gate"], les=["0017"]),
]

SUMMARY = [
    "Phase 2 covers labs 09 to 11 and lessons 0013 to 0016. It gives the loop evidence from a knowledge graph, read through a port.",
    "Lab 09 serves a small graph over MCP. A client discovers the tool's schema at runtime. "
    "Lab 10 adds provenance to every answer and puts the graph behind a KnowledgeGraph port. "
    "A fake and recorded fixtures then test the whole server with no model.",
    "Lab 11 adds EvidencePort to the loop. The spec names its questions, the answers become one Context Pack, and a parse admits the pack. "
    "The pack goes into the first turn, and the trace names the evidence used.",
    "The loop refuses a job whose pack is missing or answers other questions, with 0 model calls. "
    "EvidencePort is the focal box, because every later phase reads evidence through it.",
]

# ------------------------------------------------------------------ card information
S = {i: st for i, st in enumerate(STEPS, 1)}
INFO = {
    "band": dict(t="Stage band", kind="frame", step=1,
                 role="It fixes the five columns that all six phase diagrams share. Phase 2 fills the third row of the sources and admit columns.",
                 ev=[], terms=[], les=[]),
    "zone-out": dict(t="Outside the loop", kind="zone", step=1,
                     role="It holds what the loop reads but does not own. In Phase 2 an MCP server joins the model service and the spec files.",
                     ev=S[3]["ev"][:1], terms=["mcp"], les=["0013"]),
    "zone-loop": dict(t="Hermes loop · hermes-sdk-lab", kind="zone", step=1,
                      role="It holds the loop code. Lab 11 imports this code from lab 07 and changes it in three files, all additively.",
                      ev=S[2]["ev"][:2], terms=["tool-loop"], les=["0016"]),
    "model": dict(t="Model service", kind="source card", step=1,
                  role="It answers model calls, unchanged from Phase 1. Part b of lab 11 runs against the lab 01 mock, which counts one token per four characters.",
                  ev=S[2]["ev"][2:3], terms=["fake", "fixture"], les=["0012", "0016"]),
    "wire": dict(t="The wire", kind="edge", step=1,
                 role="It carries each model call out and each reply in. In Phase 2 the first request also carries the pack text, 1,005 bytes in all.",
                 ev=S[14]["ev"][:1], terms=["model-gateway"], les=["0016"]),
    "mg": dict(t="ModelGateway", kind="card · port", step=1,
               role="It is the loop's one interface for model calls, unchanged in Phase 2. The pack reaches it inside the first turn, not as a system prompt.",
               ev=S[2]["ev"][2:] + S[14]["ev"][1:2], terms=["model-gateway", "port"], les=["0006", "0016"]),
    "chip-sdk": dict(t="SDK adapter · AnthropicModelGateway", kind="marker", step=1,
                     role="It turns a model call into an SDK request. Lab 11's part b uses it against the mock to measure what the pack costs.",
                     ev=S[2]["ev"][2:3], terms=["adapter"], les=["0006", "0016"]),
    "chip-fake": dict(t="Fake gateway · FakeModelGateway", kind="marker", step=1,
                      role="It returns scripted replies with no network. Lab 11's part c uses it to prove that a refused pack costs 0 model calls.",
                      ev=[ev_edge("partC_noPackNoDispatch()", "calls", "FakeModelGateway")], terms=["fake"], les=["0006", "0016"]),
    "tasks": dict(t="Spec files · specs/*.json", kind="source card", step=1,
                  role="Operator files, one job each. Lab 11 adds two: audit-atlas-grounded.json asks for evidence, and audit-atlas-bare.json does not.",
                  ev=[ev_node("SPEC_DIR", L11 + "src/main.ts")], terms=["task-spec", "json-boundary"], les=["0016"]),
    "task": dict(t="Spec file to TaskSpec", kind="edge", step=1,
                 role="It carries a spec file's bytes to the admission parse. Lab 11 reads its specs through the same admitTaskSpec as lab 07.",
                 ev=S[10]["ev"][1:2], terms=["task-spec"], les=["0007"]),
    "old-spec": dict(t="TaskSpec (Phase 1)", kind="faded card", step=1,
                     role="Phase 1's spec carried bounds, tools and approval lists. In step 10 it gains the evidence fields.",
                     ev=S[10]["ev"][:1], terms=["task-spec"], les=["0007"]),
    "spec": dict(t="TaskSpec", kind="card", step=10,
                 role="It admits a job or refuses it. From lab 11 it also names the evidence queries and the items allowed per query. With no queries named, the job asks for no evidence. The limit defaults to 5.",
                 ev=S[10]["ev"], terms=["task-spec", "admissibility-check"], les=["0007", "0016"]),
    "spec2mg": dict(t="Spec to call", kind="edge", step=1,
                    role="It carries the admitted spec into each model call, as in Phase 1. The evidence arrow from step 14 climbs beside it.",
                    ev=[ev_node("runTask()", L7 + "src/supervisor.ts")], terms=["task-spec"], les=["0007"]),
    "drops": dict(t="Driven by the loop", kind="edges", step=1,
                  role="Dashed drops from the loop bar reach ModelGateway, the gate and TracePort. None reaches EvidencePort, because the pack is assembled before runTask starts.",
                  ev=S[12]["ev"][:2], terms=["tool-loop"], les=["0016"]),
    "old-loop": dict(t="Supervisor loop (Phase 1)", kind="faded bar", step=1,
                     role="Phase 1's runTask with its step bounds. In step 15 it gains the pack check and a fifth exit.",
                     ev=S[2]["ev"][:1], terms=["tool-loop", "termination"], les=["0016"]),
    "old-exits": dict(t="Four exits (Phase 1)", kind="faded tags", step=1,
                      role="Phase 1 ended every job as landed, gave_up, over_budget or out_of_time. Step 15 adds no_evidence.",
                      ev=[], terms=["termination"], les=[]),
    "loop": dict(t="Supervisor loop · runTask", kind="bar", step=15,
                 role="It drives every step of a job. From lab 11 it first checks the admitted pack against the spec with packFault. Then it puts the pack text in front of the first instruction.",
                 ev=S[15]["ev"] + S[14]["ev"][1:2], terms=["tool-loop", "context-pack"], les=["0016"]),
    "exits": dict(t="Five exits", kind="tags", step=15,
                  role="Every job ends as landed, gave_up, over_budget, out_of_time or no_evidence. The fifth one ends a job before the first model call.",
                  ev=S[15]["ev"][:2], terms=["termination"], les=["0016"]),
    "gate": dict(t="gateToolCall", kind="card", step=1,
                 role="Phase 1's focal box, unchanged. It still decides each tool call. In Phase 2 it is no longer the focus, so its arrows are grey.",
                 ev=[ev_edge("runTask()", "calls", "gateToolCall()", L7)], terms=["approval-gate"], les=["0010"]),
    "reply": dict(t="REPLY edge", kind="edge", step=1,
                  role="It carries each model reply to the gate, as in Phase 1. It is grey now, because the focal box moved to EvidencePort.",
                  ev=[], terms=["tool-use-block"], les=["0010"]),
    "ap": dict(t="ApprovalPort", kind="card · port", step=1,
               role="It asks an operator to approve a held call, unchanged in Phase 2. Phase 3 replaces it with a queue where a held job can park.",
               ev=[ev_node("ApprovalPort", L7 + "src/approval.ts")], terms=["port", "approval-gate", "default-deny"], les=["0010"]),
    "hold": dict(t="HOLD edge", kind="edge", step=1,
                 role="It carries a held call from the gate to ApprovalPort, unchanged in Phase 2.",
                 ev=[], terms=["approval-gate"], les=["0010"]),
    "event": dict(t="EVENT edge", kind="edge", step=1,
                  role="It carries each decision to TracePort. In Phase 2 the trace also receives one evidence_used event per job.",
                  ev=S[16]["ev"][:1], terms=["trace"], les=["0011", "0016"]),
    "old-tp": dict(t="TracePort (Phase 1)", kind="faded card", step=1,
                   role="Phase 1's trace wrote one JSON Lines event per decision. In step 16 it gains the evidence_used event.",
                   ev=S[16]["ev"][2:], terms=["trace", "json-lines"], les=["0011"]),
    "tp": dict(t="TracePort", kind="card · port", step=16,
               role="It appends one event per decision. From lab 11 it also records which evidence a job used: queries, snapshot, ids and characters.",
               ev=S[16]["ev"], terms=["trace", "json-lines", "port"], les=["0011", "0016"]),
    "old-zod": dict(t="Zod boundary schemas (Phase 1)", kind="faded bar", step=1,
                    role="Phase 1's four boundaries: the spec, the model reply, the trace lines and the fixtures. Step 17 adds three more.",
                    ev=[ev_node("TaskSpecSchema", L7 + "src/task-spec.ts")], terms=["runtime-validation"], les=["0012"]),
    "zod": dict(t="Zod boundary schemas", kind="bar", step=17,
                role="One rule across the loop: bytes from outside are parsed before typed code uses them. Phase 2 adds the graph export, the evidence bundle and the context pack.",
                ev=S[17]["ev"], terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0014", "0015", "0016"]),
    "g-mcp": dict(t="MCP server (outline from Phase 1)", kind="outline", step=1,
                  role="Phase 1 left this slot dotted. Step 3 fills it with lab 09's server.",
                  ev=S[1]["ev"][:1], terms=["mcp"], les=["0013"]),
    "g-ev": dict(t="EvidencePort (outline from Phase 1)", kind="outline", step=1,
                 role="Phase 1 left this slot dotted. Steps 4 to 9 show measured runs here, and step 11 fills it with EvidencePort.",
                 ev=S[1]["ev"][:1], terms=["evidence-port"], les=["0016"]),
    "mcp-card": dict(t="MCP server", kind="source card", step=3,
                     role="It hosts the evidence tool in its own process. Lab 09 serves eight nodes. Lab 10 adds provenance, a KnowledgeGraph port, a fake and fixtures.",
                     ev=S[3]["ev"][:2] + S[5]["ev"][3:] + S[8]["ev"][:2], terms=["mcp", "resource", "provenance", "fake"], les=["0013", "0014", "0015"]),
    "probe": dict(t="Seven frames, six answers", kind="temporary mark", step=4,
                  role="The piped probe drew six answers in the order 1, 2, 5, 6, 4, 3. A bad argument failed in the result, an unknown node as a protocol error.",
                  ev=S[4]["ev"], terms=["json-rpc", "transport"], les=["0013"]),
    "prov": dict(t="Lesson 0014's measured run", kind="temporary mark", step=6,
                 role="18 tests passed. A handler that dropped assembledBy failed in the result. A confirmed row with one source stopped the server at wiring.",
                 ev=S[6]["ev"], terms=["confidence", "schema-refinement"], les=["0014"]),
    "client": dict(t="Scripted client run", kind="temporary mark", step=7,
                   role="The client connected in 864 ms, found 3 items for gate and 0 for kubernetes, and parsed each bundle on its own side.",
                   ev=S[7]["ev"], terms=["mcp-client"], les=["0015"]),
    "inmem": dict(t="In memory against one pipe", kind="temporary mark", step=8,
                  role="Five in-memory tests took 141 ms together. One test over a pipe took 1,130 ms. The suite held 32 tests in six files.",
                  ev=S[8]["ev"], terms=["in-memory-transport", "fake"], les=["0015"]),
    "fixtures": dict(t="Recorded fixtures", kind="temporary mark", step=9,
                     role="The record script wrote three fixtures. A fixture with source kind blog was refused on read. Only assembledBy.adapter differed after a replay.",
                     ev=S[9]["ev"], terms=["fixture"], les=["0015"]),
    "ev": dict(t="EvidencePort", kind="focal card · port", step=11,
               role="It answers one query with one bundle, in the loop's own words. McpEvidenceAdapter implements it over MCP. It is the focal box, because every later phase reads evidence through it.",
               ev=S[11]["ev"], terms=["evidence-port", "port", "adapter"], les=["0016"]),
    "mcp": dict(t="Server to EvidencePort", kind="edge", step=12,
                role="It carries tools/call requests out and bundles back, over standard io. It is accent because it ends at the focal box.",
                ev=S[12]["ev"][:3], terms=["transport", "mcp-client"], les=["0016"]),
    "packa": dict(t="Part a · the pack", kind="temporary mark", step=12,
                  role="Two queries returned one item each from one snapshot. The pack rendered to 509 characters and cited MOD-004 and MOD-006.",
                  ev=S[12]["ev"][3:], terms=["context-pack"], les=["0016"]),
    "rules": dict(t="Part d · four rules", kind="temporary mark", step=13,
                  role="An empty pack, two snapshots, a repeated id and a one-source confirmed item were each refused with their own path.",
                  ev=S[13]["ev"], terms=["context-pack", "schema-refinement"], les=["0016"]),
    "ev2mg": dict(t="Pack to call", kind="edge", step=14,
                  role="It carries the rendered pack into the first turn, in front of the instruction. It is accent because it starts at the focal box.",
                  ev=S[14]["ev"][:2], terms=["context-pack"], les=["0016"]),
    "cost": dict(t="Part b · what the pack costs", kind="temporary mark", step=14,
                 role="Grounded: 2 calls, 494 tokens. Without evidence: 2 calls, 236 tokens. The difference is 129 input tokens on each call.",
                 ev=S[14]["ev"][2:], terms=["context-pack"], les=["0016"]),
    "refuse": dict(t="Part c · three refusals", kind="temporary mark", step=15,
                   role="No pack, a pack for other questions, and a pack for a spec that asked none. Each ended as no_evidence with 0 model calls.",
                   ev=S[15]["ev"][2:], terms=["termination"], les=["0016"]),
    "evused": dict(t="The evidence_used line", kind="temporary mark", step=16,
                   role="The grounded run's trace holds one evidence_used line: queries supervisor and trace, snapshot dev-graph-2026-09-09, two ids and 509 characters.",
                   ev=S[16]["ev"][:2], terms=["trace", "json-lines"], les=["0016"]),
    "g-graph": dict(t="Workflow graph (Phase 3)", kind="outline", step=18,
                    role="Lab 12 runs jobs with runGraph, and lab 07's runTask stays unchanged. runGraph saves a checkpoint after every step, so a job can stop and resume.",
                    ev=S[18]["ev"][:1], terms=[], les=["0017"]),
    "g-queue": dict(t="Parked-job queue (Phase 3)", kind="outline", step=18,
                    role="Lab 12 parks a held job in a queue. An operator answers it later, from another process.",
                    ev=S[18]["ev"], terms=["approval-gate"], les=["0017"]),
    "lg-old": dict(t="Legend · from Phase 1", kind="legend", step=1, role="A faded box is Phase 1's version. After step 2, a faded box is one that a later step changes.", ev=[], terms=[], les=[]),
    "lg-data": dict(t="Legend · data passes", kind="legend", step=1, role="A grey arrow means data moves in the arrow's direction.", ev=[], terms=[], les=[]),
    "lg-impl": dict(t="Legend · implements the port", kind="legend", step=1, role="A dashed arrow from a marker to a port means the marker's class implements that interface.", ev=[], terms=["port", "adapter"], les=["0006"]),
    "lg-drive": dict(t="Legend · driven by the loop", kind="legend", step=1, role="A dashed drop from the loop bar means runTask calls this box on every step.", ev=[], terms=["tool-loop"], les=[]),
    "lg-later": dict(t="Legend · arrives later", kind="legend", step=1, role="A dotted outline marks a slot a later phase fills. Nothing runs there yet.", ev=[], terms=[], les=[]),
    "lg-tmp": dict(t="Legend · one measured run", kind="legend", step=4, role="A dashed box shows one measured run from a lesson map or lab README. It disappears at the next step.", ev=[], terms=[], les=[]),
    "lg-focal": dict(t="Legend · focal box", kind="legend", step=11, role="The accent card is the one idea this phase adds that every later phase keeps.", ev=[], terms=[], les=[]),
    "lg-accent": dict(t="Legend · touches the focal box", kind="legend", step=12, role="An accent arrow starts or ends at the focal box.", ev=[], terms=[], les=[]),
}


# ------------------------------------------------------------------ SVG helpers
def note(x, y, w, lines, h=None):
    for ln in lines:
        assert len(ln) <= NOTE_MAX, f"note line too long ({len(ln)}): {ln!r}"
    assert len(lines) <= 5, "a note holds at most five lines"
    # Five lines fit a card's 64 px, so a third-row note stays clear of the zone label at y 370.
    return P1.note(x, y, w, lines, h or (NH if len(lines) == 5 else None))


KEEP = ' data-cls="2:live"'     # faded at step 1, solid from step 2


def exit_tags(names, x0=600):
    tags, tx = [], x0
    for t in names:
        tw = len(t) * 4.85 + 12
        tags.append(f'<rect x="{tx:.0f}" y="66" width="{tw:.0f}" height="16" rx="8" fill="#fff" stroke="var(--muted)" stroke-width=".8"/>'
                    f'<text class="sub" x="{tx + tw / 2:.0f}" y="77" text-anchor="middle">{t}</text>')
        tx += tw + 6
    return (f'<rect class="hit" x="560" y="62" width="{tx - 556:.0f}" height="24" fill="transparent"/>'
            '<text class="eyebrow-t" x="592" y="78" text-anchor="end">EXITS</text>' + "".join(tags))


def build_svg():
    C0, C1, C2, C3, C4 = (nx(c) for c in range(5))
    R0, R1, R2 = ROWS
    o = [f'<svg id="dia" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="p2t p2d">',
         '<title id="p2t">Phase 2 · evidence enters through a port</title>',
         '<desc id="p2d">High-level diagram of labs 09 to 11, built in 18 steps: an MCP server joins the sources, '
         'EvidencePort reads it, a parse admits the context pack, and the pack enters the first model call.</desc>',
         '<defs>'
         '<marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
         '<marker id="ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
         '<marker id="arh" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#fff" stroke="var(--muted)" stroke-width=".8"/></marker>'
         '<marker id="ars" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="var(--muted)"/></marker>'
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern>'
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

    # 1 · Phase 1's dotted outlines, under everything; replaced at 3 and 11
    o.append(el("g-mcp", 1, ghost(SRC_X, R2, SRC_W, NH, "MCP server", "search_evidence · labs 09–10"), to=2))
    o.append(el("g-ev", 1, ghost(C1, R2, NW, NH, "EvidencePort", "MCP client · lab 11")
                + f'<path d="M{SRC_X + SRC_W} 328 H{C1:.0f}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#ar)"/>', to=10))

    # loop bar: Phase 1 faded until 14, Phase 2 from 15
    o.append(el("old-loop", 1, frame(208, 52, 744, 44, "LOOP") + '<text class="name" x="270" y="72">Supervisor loop</text>'
                '<text class="sub" x="270" y="84">runTask · step bounds · lab 07</text>', to=14, cls="old"))
    o.append(el("old-exits", 1, exit_tags(("landed", "gave_up", "over_budget", "out_of_time")), to=14, cls="old"))
    o.append(el("loop", 15, frame(208, 52, 744, 44, "LOOP") + '<text class="name" x="270" y="72">Supervisor loop</text>'
                '<text class="sub" x="270" y="84">runTask · checks the pack · lab 11</text>'))
    o.append(el("exits", 15, exit_tags(("landed", "gave_up", "over_budget", "out_of_time", "no_evidence"))))
    o.append(el("drops", 1, "".join(f'<path class="hit-line" d="M{x:.0f} 96 V{R0}" stroke="transparent" stroke-width="10" fill="none"/>'
                                    f'<path d="M{x:.0f} 96 V{R0}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ars)"/>'
                                    for x in (cx(2), cx(3), cx(4))), cls="old", extra=KEEP))

    # wire and model service: kept
    d_wire = f"M{SRC_X + SRC_W} 136 H{C2:.0f}"
    o.append(el("wire", 1, hitline(d_wire) + arrow(d_wire, cls="") + label(294, 129, "POST /v1/messages · streamed"), cls="old", extra=KEEP))
    o.append(el(None, 2, f'<path d="M{SRC_X + SRC_W} 136 H{C2 - 6:.0f}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-dasharray="2,7" class="flowline"/>',
                info=False, cls="flow"))
    o.append(el("model", 1, frame(SRC_X, R0, SRC_W, NH, "EXT") + texts(SRC_X, R0, SRC_W, "Model service", "lab 01 mock · fake", "HTTP · fixtures from lab 08"),
                cls="old", extra=KEEP))
    o.append(el("tasks", 1, frame(SRC_X, R1, SRC_W, NH, "FILES") + texts(SRC_X, R1, SRC_W, "Spec files", "specs/*.json", "JSON from an operator"),
                cls="old", extra=KEEP))
    d_task = f"M{SRC_X + SRC_W} 240 H{C1:.0f}"
    o.append(el("task", 1, hitline(d_task) + arrow(d_task, cls=""), cls="old", extra=KEEP))

    # ModelGateway and its adapters: kept
    o.append(el("mg", 1, frame(C2, R0, NW, NH, "PORT") + texts(C2, R0, NW, "ModelGateway", "port · fake and SDK adapters", "streams every call · lab 07"),
                cls="old", extra=KEEP))
    for key, x, n1, n2 in (("chip-sdk", C2, "SDK adapter", "parses replies"), ("chip-fake", C2 + 80, "Fake gateway", "no network")):
        o.append(el(key, 1, f'<rect class="hit" x="{x:.0f}" y="206" width="72" height="34" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"/>'
                    f'<text class="sub strong" x="{x + 36:.0f}" y="220" text-anchor="middle">{n1}</text>'
                    f'<text class="sub" x="{x + 36:.0f}" y="231" text-anchor="middle">{n2}</text>'
                    f'<path d="M{x + 36:.0f} 206 V{R0 + NH + 2}" stroke="var(--muted)" stroke-dasharray="3,2" fill="none" marker-end="url(#arh)"/>',
                    cls="old", extra=KEEP))

    # TaskSpec: Phase 1 faded until 9, Phase 2 from 10
    o.append(el("old-spec", 1, frame(C1, R1, NW, NH, "SPEC") + texts(C1, R1, NW, "TaskSpec", "TaskSpecSchema · admit", "bounds · tools · approval"),
                to=9, cls="old"))
    o.append(el("spec", 10, frame(C1, R1, NW, NH, "SPEC") + texts(C1, R1, NW, "TaskSpec", "TaskSpecSchema · admit", "+ evidenceQueries · lab 11")))
    d_s2m = f"M{C1 + NW:.0f} 240 H368 Q376 240 376 232 V160 Q376 152 384 152 H{C2:.0f}"
    o.append(el("spec2mg", 1, hitline(d_s2m) + arrow(d_s2m, cls=""), cls="old", extra=KEEP))

    # gate, REPLY, ApprovalPort, HOLD, EVENT: kept, no longer accent
    o.append(el("gate", 1, frame(C3, R0, NW, NH, "GATE") + texts(C3, R0, NW, "gateToolCall", "not_permitted · auto · hold", "lab 07"), cls="old", extra=KEEP))
    d_reply = f"M{C2 + NW:.0f} 152 H{C3:.0f}"
    o.append(el("reply", 1, hitline(d_reply) + arrow(d_reply, cls="") + label(576, 145, "REPLY"), cls="old", extra=KEEP))
    o.append(el("ap", 1, frame(C3, R1, NW, NH, "PORT") + texts(C3, R1, NW, "ApprovalPort", "port · operator answers now", "lab 07"), cls="old", extra=KEEP))
    d_hold = f"M{cx(3):.0f} {R0 + NH} V{R1}"
    o.append(el("hold", 1, hitline(d_hold) + arrow(d_hold, cls="") + label(cx(3) + 9, 199, "HOLD", anchor="start"), cls="old", extra=KEEP))
    d_ev = f"M{C3 + NW:.0f} 152 H{C4:.0f}"
    o.append(el("event", 1, hitline(d_ev) + arrow(d_ev, cls="") + label(cx(3) + NW / 2 + 21, 145, "EVENT"), cls="old", extra=KEEP))

    # TracePort: Phase 1 faded until 15, Phase 2 from 16
    o.append(el("old-tp", 1, frame(C4, R0, NW, NH, "PORT") + texts(C4, R0, NW, "TracePort", "port · JSON Lines events", "lab 07"), to=15, cls="old"))
    o.append(el("tp", 16, frame(C4, R0, NW, NH, "PORT") + texts(C4, R0, NW, "TracePort", "port · JSON Lines events", "+ evidence_used · lab 11")))

    # Zod bar: Phase 1 faded until 16, Phase 2 from 17
    def zod(sub):
        return (f'<rect class="hit" x="4" y="388" width="960" height="40" rx="6" fill="rgba(184,84,80,.05)" stroke="{RED}" stroke-width="1"/>'
                f'<rect x="12" y="396" width="56" height="12" rx="2" fill="none" stroke="{RED}" stroke-width=".8"/>'
                f'<text class="role" x="40" y="405" text-anchor="middle" fill="{RED}">SECURITY</text>'
                f'<text class="name" x="80" y="406">Zod boundary schemas</text><text class="sub" x="80" y="419">{escape(sub)}</text>')
    o.append(el("old-zod", 1, zod("TaskSpec · model reply · trace lines · fixtures · parsed before typed code uses them"), to=16, cls="old"))
    o.append(el("zod", 17, zod("TaskSpec · model reply · trace lines · fixtures · + graph export · evidence bundle · context pack")))

    # 3 · MCP server, with subtitle changes at 5, 8 and 12
    o.append(el("mcp-card", 3, frame(SRC_X, R2, SRC_W, NH, "EXT")))
    o.append(variants(SRC_X, R2, SRC_W, [(3, 4, "MCP server", "dev-graph-mini · search_nodes", "stdio · eight nodes · lab 09"),
                                         (5, 7, "MCP server", "search_evidence · outputSchema", "KnowledgeGraph port · lab 10"),
                                         (8, 11, "MCP server", "buildServer(graph) · lab 10", "fake or JSON export behind it"),
                                         (12, None, "MCP server", "search_evidence tool", "stdio · labs 09–10")]))

    # temporary results in the third-row admit slot (steps 4, 6, 7, 8, 9)
    stdio = arrow(f"M{SRC_X + SRC_W} 328 H{C1:.0f}", dash="4,3")
    o.append(el("probe", 4, stdio + note(C1, R2, NW, ["piped probe · 7 frames in", "6 answers · ids 1 2 5 6 4 3",
                                                      "query: 42 → isError: true", "graph://node/nope → -32603"]), to=4, cls="tmp"))
    o.append(el("prov", 6, note(C1, R2, NW, ["lesson 0014 · 18 tests green", "tools/list: 7 source kinds",
                                             "no assembledBy → isError", "confirmed, 1 source → no start",
                                             "miss → empty bundle"]), to=6, cls="tmp"))
    o.append(el("client", 7, stdio + note(C1, R2, NW, ["client.ts · over stdio", "connected in 864 ms", "gate → 3 items",
                                                       "kubernetes → 0 items", "own parse runs the refinement"]), to=7, cls="tmp"))
    o.append(el("inmem", 8, note(C1, R2, NW, ["FakeKnowledgeGraph, in memory", "5 tests · 141 ms together", "1 stdio test · 1,130 ms",
                                              "32 tests · 6 files · green"]), to=8, cls="tmp"))
    o.append(el("fixtures", 9, note(C1, R2, NW, ["pnpm record → 3 fixtures", "kind blog → refused on read", "hand-made confirmed → refused",
                                                 "replay = recorded items", "differs: assembledBy.adapter"]), to=9, cls="tmp"))

    # 11 · EvidencePort (focal), 12 · the MCP edge
    o.append(el("ev", 11, frame(C1, R2, NW, NH, "PORT", focal=True) + texts(C1, R2, NW, "EvidencePort", "port · McpEvidenceAdapter", "MCP client · lab 11", focal=True)))
    d_mcp = f"M{SRC_X + SRC_W} 328 H{C1:.0f}"
    o.append(el("mcp", 12, hitline(d_mcp) + arrow(d_mcp, accent=True), cls="draw"))
    o.append(el("packa", 12, note(C2, R2, NW, ["audit-atlas-grounded.json", "2 queries · 1 item each", "snapshot dev-graph-2026-09-09",
                                               "pack text: 509 chars", "ids MOD-004, MOD-006"]), to=12, cls="tmp"))
    # 13 · four rules (temporary)
    o.append(el("rules", 13, note(C2, R2, NW, ["admitContextPack · 4 rules", "no match → items too_small", "2 snapshots → assembledFrom",
                                               "id twice → items", "1-source confirmed → refused"]), to=13, cls="tmp"))
    # 14 · pack enters the first call
    d_e2m = f"M{C1 + NW:.0f} 328 H384 Q392 328 392 320 V176 Q392 168 400 168 H{C2:.0f}"
    o.append(el("ev2mg", 14, hitline(d_e2m) + arrow(d_e2m, accent=True), cls="draw"))
    o.append(el("cost", 14, note(C2, R2, NW, ["grounded · 2 calls · 494 tok", "bare · 2 calls · 236 tok", "input 162, 248 vs 33, 119",
                                              "+129 input tokens per call", "request body 1,005 bytes"]), to=14, cls="tmp"))
    # 15 · refusals (temporary)
    o.append(el("refuse", 15, note(C3, R2, NW, ["3 faults → no_evidence", "no pack arrived", "pack answers other queries",
                                                "spec asked for none", "0 model calls each"]), to=15, cls="tmp"))
    # 16 · evidence_used (temporary)
    o.append(el("evused", 16, arrow(f"M{cx(4):.0f} {R0 + NH} V{R1}", dash="4,3")
                + note(C4, R1, NW, ["kind: evidence_used", "queries supervisor, trace", "snapshot dev-graph-2026-09-09",
                                    "ids MOD-004, MOD-006", "chars 509"]), to=16, cls="tmp"))

    # 18 · Phase 3 outlines
    o.append(el("g-graph", 18, '<rect class="hit" x="203" y="47" width="754" height="54" rx="7" fill="none" stroke="var(--muted)" stroke-width=".9" stroke-dasharray="1.5,3"/>'
                + label(216, 111, "Phase 3 · runGraph", anchor="start")))
    o.append(el("g-queue", 18, ghost(C3, R2, NW, NH, "Parked-job queue", "lab 12")
                + f'<path d="M{cx(3):.0f} {R2} V{R1 + NH + 2}" stroke="var(--muted)" stroke-dasharray="1.5,3" fill="none" marker-end="url(#ar)"/>'
                + label(cx(3) + 9, 287, "REPLACES", anchor="start")))

    # legend
    o.append('<line x1="4" y1="440" x2="964" y2="440" stroke="rgba(45,49,66,.12)"/><text class="eyebrow-t" x="4" y="462">LEGEND</text>')
    slots = [
        ("lg-old", 1, 72, 462, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="rgba(45,49,66,.25)" opacity=".45"/>', "from Phase 1, changed here"),
        ("lg-data", 1, 290, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" marker-end="url(#ar)"/>', "data passes"),
        ("lg-impl", 1, 508, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="3,2" marker-end="url(#arh)"/>', "implements the port"),
        ("lg-drive", 1, 726, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="4,3" marker-end="url(#ars)"/>', "driven by the loop"),
        ("lg-later", 1, 72, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="none" stroke="var(--muted)" stroke-dasharray="1.5,3"/>', "arrives in a later phase"),
        ("lg-tmp", 4, 290, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="var(--ink)" stroke-dasharray="3,3"/>', "one measured run, then gone"),
        ("lg-focal", 11, 508, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>', "focal: EvidencePort"),
        ("lg-accent", 12, 726, 484, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>', "touches the focal box"),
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
    return dict(phase="Phase 2", title="Phase 2 · evidence enters through a port",
                steps=steps, info=info, summary=SUMMARY, glossary=term_data(all_terms),
                lessons=lessons("0013", "0014", "0015", "0016"))


# Phase 1's CSS, plus: a faded element turns solid when its data-cls rule adds "live".
CSS = P1.CSS + """
.el.old.live.on{opacity:1}"""
JS = P1.JS


# ------------------------------------------------------------------ terminal dock and views
REC = Path(__file__).resolve().parent.parent / "recordings" / "p2.json"
# Numbers the page quotes from a lesson map that today's recording does not reproduce.
DIFFS = [
    dict(step=6, run="10test", what="Tests in lab 10", needle="18 tests passed", lesson="18 tests", src="0014",
         pattern=r"Tests\s+(\d+) passed", fmt="{} tests, after lessons 0015 and 0016 added theirs"),
    dict(step=7, run="10client", what="Time to connect", needle="864 ms", lesson="864 ms", src="0015",
         pattern=r"connected to \S+ in (\d+ ms)"),
    dict(step=8, run="10test", what="Five in-memory tests", needle="141 ms", lesson="141 ms", src="0015",
         pattern=r"server-in-memory\.test\.ts \(5 tests\) (\d+ms)", fmt="{} (vitest's time for the file)"),
    dict(step=8, run="10test", what="One test over a pipe", needle="1,130 ms", lesson="1,130 ms", src="0015",
         pattern=r"client-stdio\.test\.ts \(1 test\) (\d+ms)", fmt="{} (vitest's time for the file)"),
]
for _d in DIFFS:
    _d["map"] = lessons(_d["src"])[0]["map"]

HANDOFF_P2 = [  # (source, regex on the recorded line, from lane, to lane, label template)
    ("client", r'^\{"result".*"id":(\d+)\}\s*$', "SVC", "HRM", "answer to frame {0}"),
    ("client", r'^\{"jsonrpc":"2\.0","id":(\d+),"error"', "SVC", "HRM", "protocol error, frame {0}"),
    ("client", r"^connected to (\S+) in (\d+ ms)", "HRM", "SVC", "connect · {1}"),
    ("client", r'^search "(\w+)": (\d+) item', "SVC", "HRM", 'search "{0}" · {1} items'),
    ("client", r"^resource (\S+):", "SVC", "HRM", "resource {0}"),
    ("client", r"^recorded (\S+): (\d+) item", "SVC", "RDR", "fixture {0}"),
    ("client", r'^\s+query "(\w+)" → (\d+) item', "SVC", "HRM", 'query "{0}" · {1} item'),
    ("client", r"^chars\s+: (\d+)", "HRM", "HRM", "pack admitted · {0} chars"),
    ("client", r"^\s+(nothing matched|two snapshots|one id twice|confirmed on one source)\s+→", "HRM", "HRM", "refused · {0}"),
    ("client", r"^(no pack at all|a pack for other qs|a spec that asked none)\s*: no_evidence", "HRM", "OPR", "no_evidence · {0}"),
    ("client", r"^(grounded|ungrounded)\s*: ", "HRM", "OPR", "{0} result"),
    ("client", r'^\s+\+\s+0 ms\s+job "', "HRM", "RDR", "reader opens the trace"),
    ("client", r"^\s+\+\s+\d+ ms\s+evidence: (\d+) item", "RDR", "RDR", "evidence line · {0} items"),
    ("client", r"^\s+\+\s+\d+ ms\s+job ended: (\w+), \d+ calls, (\d+) tokens", "RDR", "RDR", "ended {0} · {1} tokens"),
    ("client", r"^ ✓ tests/(\S+)", "RDR", "RDR", "{0} passed"),
    ("mock", r"^POST /v1/messages\s+\((\S+)\)", "HRM", "SVC", "request {0}"),
    ("mock", r"^\s+(\S+) ⋯ message_delta \(stop_reason=(\w+)\)", "SVC", "HRM", "reply {0} · {1}"),
]

VIEWS = dict(
    labs=["09", "10", "11"], lab_dirs=["09-mcp-server", "10-graph-evidence", "11-evidence-in-the-loop"],
    lab_first_lesson={"09": "0013", "10": "0014", "11": "0016"}, last_lesson="0016",
    done_grep="Phase 2 complete",               # d13ba8d, lesson 0016 and lab 11
    class_per_lab=True, module_date_by_path=True,   # labs 09 and 10 are separate servers that share file names
    module_foreign=True,                        # lab 11 imports the loop from 07-tool-loop (Phase 1)
    timeline_skip=2,                            # steps 1-2 recap Phase 1 and cite lesson 0016 only as a pointer
    class_columns=[["09 · graph.ts"], ["10 · evidence.ts", "10 · graph-port.ts"],
                   ["10 · export-adapter.ts", "10 · fake-graph.ts", "10 · fixtures.ts"],
                   ["11 · context-pack.ts", "11 · mcp-evidence.ts"]],
    phase_i=2,
    # data-flow node -> the high-level card whose step it shares
    flow_cards={"OPR1": "tasks", "HRM1": "task", "SVC2": "mcp-card", "HRM3": "ev", "SVC4": "mg", "HRM5": "gate",
                "OPR5": "ap", "HRM6": "old-tp", "RDR6": "old-tp"},
    flow_arrow_cards={("HRM3", "SVC4"): "ev2mg"},
    old_flow=[],
    flow_overrides={"OPR1": {"tool": "specs/*.json · 06"}},
    flow_label_right={("SVC2", "HRM3")},
    handoff=HANDOFF_P2,
    lanename={"OPR": "operator", "HRM": "Hermes", "SVC": "model or evidence", "RDR": "reader"},
    phase="Phase 2",
)


def page():
    data = json.dumps(data_blob(), ensure_ascii=False).replace("</", "<\\/")
    temp_steps = sorted({v["step"] for v in INFO.values() if v["kind"] == "temporary mark"})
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
<title>Phase 2, built step by step · Hermes lab high-level diagram</title>
<meta name="claude:search" content="Animated high-level diagram of Phase 2 of the Hermes SDK lab, built in {len(STEPS)} steps, with a one-minute summary, a step list, selectable cards, Graphify evidence and wiki links.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}{dock.CSS}{views.CSS}{embed.CSS}
</style>
</head>
<body class="jv">
<div class="app">
<main>
<div><p class="eyebrow">High-level · Labs 09–11 · built in {len(STEPS)} steps</p>
<h1>Phase 2 · evidence enters through a port</h1>
<p class="lede">The diagram starts from Phase 1's last picture and builds in the order the labs did. Each step adds or changes one group of symbols. A dashed box shows one measured run and disappears at the next step. At steps with a recorded run, the dock under the diagram replays the real output of that run.</p></div>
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
<p>Layout follows <code>highlevel-generator/highlevel.py</code>, Phase 2. This version keeps Phase 1's two adapter markers and exit tags, adds a fifth exit, <code>no_evidence</code>, and draws dotted Phase 3 outlines. TaskSpec and TracePort subtitles name what lab 11 added to them. Steps {", ".join(map(str, temp_steps))} show one measured run each.</p>
<p>Two corrections to <code>highlevel.py</code>. Its loop bar reads "admits the context pack", but <code>admitContextPack</code> runs inside <code>assembleContextPack</code>, before <code>runTask</code>; <code>runTask</code> only checks the admitted pack with <code>packFault</code>. The spec source is <code>specs/*.json</code>, not <code>tasks/*.json</code>. Lab 11 changes the loop in <code>07-tool-loop/src</code> (spec, supervisor and trace), which it imports; "lab 11" on those cards names the exercise. Lab 09's tool is <code>search_nodes</code>; <code>search_evidence</code> arrives in lab 10.</p>
<p>Evidence comes from <code>graphify-out/graph.json</code> at the repo root. Only EXTRACTED edges are cited, and the build fails if one is missing. Term definitions are read from <code>wiki/terms/</code> when the page is built. Measured numbers come from the lesson maps for lessons 0013 to 0016 and the READMEs of labs 09, 10 and 11. Token counts come from the mock, which estimates one token per four characters. Code links open in VS Code at the cited line. Generator: <code>highlevel-generator/animated_p2.py</code>.</p>
<p>The dock replays output that <code>recorder/record_p2.py</code> captured on {rec["meta"]["recorded_at"][:10]}, at commit <code>{rec["meta"]["git_head"]}</code>. Each run used a copy of <code>hermes-sdk-lab</code>. The run that needs a model used a fresh mock on port {rec["meta"]["mock_port"]}. Lines keep their recorded timing. The path of the copy is shown as <code>hermes-sdk-lab</code>.</p>
<p>Yellow lines carry a number from a lesson map. Red lines carry a number that differs from it, and a note above the terminals gives both.</p>
<p>The tabs above the diagram switch to three more views on the same steps. The class view draws {vs["classes"]} types from the graph, with {vs["cedges"]} EXTRACTED edges between them, grouped by lab and file.</p>
<p>A type appears at the first step that cites it, or else at the first step of the lesson whose commit first declared it. Types declared after Phase 2 are left out: {left}.</p>
<p>The module view shows {vs["modules"]} modules and packages with the imports at commit <code>{vs["done"]["commit"]}</code>, which completed Phase 2. Dashed grey boxes are lab 07 modules from Phase 1 that lab 11 imports. A dashed import carries types only.</p>
<p>The data-flow view takes its nodes from <code>dataflow-generator/dataflow.py</code>. Each node appears with the high-level card it matches. Green arrows on its right replay the recorded run. Each arrow comes from one recorded line, matched by a pattern in <code>highlevel-generator/animated_p2.py</code>. The recording yields {vs["handoffs"]} such handoffs.</p>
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
    out = ["# Phase 2, built step by step", "", "## One-minute summary", ""]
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
    keys_in_svg = set(__import__("re").findall(r'data-info="([^"]+)"', svg))
    assert keys_in_svg == set(INFO), f"INFO/SVG mismatch: {keys_in_svg ^ set(INFO)}"
    Path(sys.argv[1]).write_text(page())
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(narrative_md())
    print("written", sys.argv[1], f"({len(STEPS)} steps, {len(INFO)} selectable items)")
