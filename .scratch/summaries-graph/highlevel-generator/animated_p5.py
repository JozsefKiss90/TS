"""Phase 5 of the high-level lab diagram, rebuilt as a 21-step animated sequence.

Same method as animated_p0.py and animated_p1.py, whose helpers this file imports:
  - evidence comes from the repo-root Graphify graph; only EXTRACTED edges are cited, and the
    build fails if a cited node or edge is missing;
  - term definitions are read from wiki/terms/*.md at build time; a missing note fails the build;
  - measured numbers come from the lesson maps wiki/lessons/lesson-0028..0031 and the lab 17
    and lab 18 READMEs.
The sequence starts from Phase 4's last picture (highlevel.py, Phase 4), with the parts Phase 5
changes drawn faded. It ends on the static Phase 5 diagram of highlevel.py plus three adapter
markers, a profile tag, an ADR 0006 tag and one dotted Phase 6 gate outline.
One precision change to highlevel.py: the task source names tasks/benchmark-v1.json, the one
file both live runners read, where highlevel.py writes tasks/*.json.

Usage: python3 animated_p5.py <out.html> [<narrative.md>]
"""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animated_p0 as P0  # noqa: E402  (shared lookups, card helpers, CSS, page JS)
import animated_p1 as P1  # noqa: E402  (frame, texts, note, arrow, el, ev_edge with a file filter)
import dock  # noqa: E402  (terminal dock: recorded runs, lesson-vs-recording notes)
import views  # noqa: E402  (class, module and data-flow views on the same steps)
import embed  # noqa: E402  (embed mode: one component, controlled by a framing page)

ROOT, REL = P0.ROOT, P0.REL
W, H = 1000, 544
XB, ROWS, NW, NH, SRC_X, SRC_W = P0.XB, P0.ROWS, P0.NW, P0.NH, P0.SRC_X, P0.SRC_W
cx, nx, g, ghost, label, wiki_term = P0.cx, P0.nx, P0.g, P0.ghost, P0.label, P0.wiki_term
ev_node, ev_edge = P0.ev_node, P1.ev_edge
frame, texts, variants, note, arrow, hitline, el = P1.frame, P1.texts, P1.variants, P1.note, P1.arrow, P1.hitline, P1.el
RED, SLATE = "#b85450", "#5a7d9a"

LESSONS = {
    "0013": ("MCP Anatomy", "lessons/0013-mcp-anatomy.html", "wiki/lessons/lesson-0013-mcp-anatomy.md"),
    "0016": ("Evidence Enters the Loop", "lessons/0016-evidence-enters-the-loop.html", "wiki/lessons/lesson-0016-evidence-enters-the-loop.md"),
    "0010": ("Approval Gates and Permissions", "lessons/0010-approval-gates-and-permissions.html", "wiki/lessons/lesson-0010-approval-gates-and-permissions.md"),
    "0011": ("The Trace Is What Happened", "lessons/0011-the-trace-is-what-happened.html", "wiki/lessons/lesson-0011-the-trace-is-what-happened.md"),
    "0018": ("The Loop Walks the Graph", "lessons/0018-the-loop-walks-the-graph.html", "wiki/lessons/lesson-0018-the-loop-walks-the-graph.md"),
    "0019": ("Interruption Is a State", "lessons/0019-interruption-is-a-state.html", "wiki/lessons/lesson-0019-interruption-is-a-state.md"),
    "0024": ("Landing the Outputs", "lessons/0024-landing-the-outputs.html", "wiki/lessons/lesson-0024-landing-the-outputs.md"),
    "0025": ("Golden Tasks", "lessons/0025-golden-tasks.html", "wiki/lessons/lesson-0025-golden-tasks.md"),
    "0027": ("The Regression Gate", "lessons/0027-the-regression-gate.html", "wiki/lessons/lesson-0027-the-regression-gate.md"),
    "0028": ("The Local Gateway", "lessons/0028-the-local-gateway.html", "wiki/lessons/lesson-0028-the-local-gateway.md"),
    "0029": ("The First Live Benchmark", "lessons/0029-the-first-live-benchmark.html", "wiki/lessons/lesson-0029-the-first-live-benchmark.md"),
    "0030": ("The Agent SDK, Evaluated", "lessons/0030-the-agent-sdk-evaluated.html", "wiki/lessons/lesson-0030-the-agent-sdk-evaluated.md"),
    "0031": ("Adopt, Wrap, or Keep", "lessons/0031-adopt-wrap-or-keep.html", "wiki/lessons/lesson-0031-adopt-wrap-or-keep.md"),
}
for k, (_, l, m) in LESSONS.items():
    assert (ROOT / l).exists() and (ROOT / m).exists(), f"lesson {k} files missing"


def lessons(*ks):
    return [dict(n=k, title=LESSONS[k][0], href=P0.links.repo_href(LESSONS[k][1]), map=P0.links.repo_href(LESSONS[k][2]), obs=LESSONS[k][2][:-3]) for k in ks]


L17, L18 = "17-local-gateway/", "18-agent-sdk/"

# ------------------------------------------------------------------ the 21 steps
STEPS = [
    dict(t="Where Phase 4 ended", lab="Phase 4",
         what="Phase 4's last picture returns. Faded: the model service, ModelGateway and its seeded fake, the focal colour on landTrace, the task source and two bar labels.",
         where="Every box keeps its Phase 4 slot. Phase 5 adds no new box to the loop.",
         why="Phase 5 changes the model behind the port, not the loop. Most of the picture stays as it was.",
         ev=[ev_edge("17-local-gateway/src/live-trials.ts", "imports", "NamedLoop", L17),
             ev_edge("runOnce()", "calls", "runAndLand()", "16-benchmark")],
         terms=["model-gateway", "workflow-graph"], les=["0027", "0028"]),
    dict(t="A local server takes the model slot", lab="lab 17 · lesson 0028",
         what="The source card changes to llama-server. It serves a Qwen3.8-27B model on the local GPU through an OpenAI-compatible API.",
         where="It keeps the top source slot, which the lab 01 mock held since Phase 0.",
         why="Phase 5 measures a real model, and ADR 0004 pins it to a local profile. The server must exist before any adapter can call it.",
         ev=[ev_edge("llama-server (llama.cpp)", "implements", "OpenAI-compatible API"),
             ev_edge("llama-server (llama.cpp)", "references", "Qwen3.8-27B"),
             ev_node("llama-server b13070", L17 + "README.md")],
         terms=["openai-compatible-api"], les=["0028"]),
    dict(t="A new adapter behind the same port", lab="lab 17 · lesson 0028",
         what="A marker for OpenAICompatGateway appears under ModelGateway, with a dashed arrow into the port. The card names it as the adapter.",
         where="It hangs under the port, as the lab 05 adapters did. The code above the port never learns which adapter answers.",
         why="It needs the server from step 2. The class implements the lab 07 ModelGateway unchanged, so the loop needs no edit.",
         ev=[ev_edge("OpenAICompatGateway", "implements", "ModelGateway", L17 + "src"),
             ev_edge("Local gateway adapter", "implements", "ModelGateway (lab 07 port)"),
             ev_node("OpenAICompatGateway", L17 + "src/openai-compat-gateway.ts")],
         terms=["adapter", "port", "model-gateway"], les=["0028"]),
    dict(t="ModelGateway, the focal box", lab="lesson 0028",
         what="ModelGateway turns to the accent colour, and so do its four arrows. The landTrace card and its LAND arrow return to grey.",
         where="The port keeps its slot in the call column. Nothing moves.",
         why="The one idea of Phase 5 is that a new model needs only a new adapter. The port is where that holds, so it is the focal box.",
         ev=[ev_edge("ModelGateway port (complete(call, options))", "references", "GatewayResult"),
             ev_edge("OpenAICompatGateway", "implements", "ModelGateway port", "lessons/0028")],
         terms=["model-gateway", "port"], les=["0028"]),
    dict(t="The wire changes, the port does not", lab="lab 17 · fixture plain",
         what="The wire label becomes POST /v1/chat/completions. A dashed box shows the plain fixture: \"ready\", 59 tokens in, 27 out, 912 ms.",
         where="The label sits on the wire, because the endpoint, the auth header and the tool argument format change there. The box sits under the adapter.",
         why="It needs the adapter from step 3. Input tokens now arrive in the last frame, so the budget check sees them only when a call ends.",
         ev=[ev_node("OpenAI-compatible API (POST /v1/chat/completions)", "lessons/0028"),
             ev_node("Live fixtures (plain", L17 + "README.md"),
             ev_edge(".complete()", "calls", "toMessages()", L17 + "src/openai-compat")],
         terms=["openai-compatible-api", "fixture"], les=["0028"]),
    dict(t="A tool call arrives in pieces", lab="lab 17 · tool-ask, tool-answer",
         what="A dashed box shows two live fixtures. The tool-ask call asked for graph_health once. The tool-answer call read the result back.",
         where="It sits in the decide column, under gateToolCall, which receives the joined call.",
         why="Tool arguments now arrive as a JSON string, sent in pieces. The adapter joins and parses them, so gateToolCall sees the same ToolCall as in lab 07.",
         ev=[ev_edge(".complete()", "calls", "parseReply()", L17 + "src/openai-compat"),
             ev_node("parseReply()", L17 + "src/openai-compat-gateway.ts"),
             ev_node("Chunk", L17 + "src/openai-compat-gateway.ts")],
         terms=["json-boundary", "zod-schema"], les=["0028"]),
    dict(t="An abort frees the slot", lab="lab 17 · fixture cancelled",
         what="A cut lands on the wire. The adapter aborted after 200 progress characters, all of them reasoning, and kept an empty partial text.",
         where="The cut sits on the wire, because closing the request is the only stop signal the server gets.",
         why="It needs the stream from step 5. The slot was idle 106 ms after the abort, in one sample. Cancellation works as in lab 07: abort the request.",
         ev=[ev_node("abortAfterChars()", L17 + "src/abort-after.ts"),
             ev_edge("capture()", "calls", "abortAfterChars()", L17),
             ev_edge("Slot (llama-server request place)", "conceptually_related_to", "llama-server")],
         terms=["cancellation", "slot", "partial-artifact"], les=["0028"]),
    dict(t="Record live, replay offline", lab="lab 17 · lesson 0028",
         what="Two markers appear. RecordingGateway keeps each call and result, and ReplayGateway answers from a recording. A dashed box shows the five fixtures replayed.",
         where="Both hang under the port with dashed arrows, because both implement ModelGateway. The recorder wraps the adapter.",
         why="Live runs cost GPU time and their replies can vary. A recording replays offline, and ReplayGateway refuses any call that differs from the recorded one.",
         ev=[ev_edge("ReplayGateway", "implements", "Replay (answer from recording"),
             ev_edge("RecordingGateway", "shares_data_with", "RecordedCall"),
             ev_node("RecordingGateway", L17 + "src/recording-gateway.ts"),
             ev_node("ReplayGateway", L17 + "src/recording-gateway.ts")],
         terms=["replay", "fixture", "adapter"], les=["0028"]),
    dict(t="A profile pins each number", lab="lab 17 · lesson 0028",
         what="A tag under llama-server names the profile file. It pins the server build, the model and template hashes, the sampling settings and the seed.",
         where="It hangs under the server card, because it describes the server, not the loop.",
         why="A live number means little without the model that made it. Each live series and each trace now carries the profile.",
         ev=[ev_node("Model profile (ModelProfile, local-qwen38)", "lessons/0028"),
             ev_edge("OpenAICompatGateway", "shares_data_with", "Model profile"),
             ev_node("profileHash()", L17 + "src/profile.ts"),
             ev_edge("Lesson 0028 — The Local Gateway", "references", "model_profile and model_timing trace lines")],
         terms=["model-profile"], les=["0028"]),
    dict(t="Zod at the new boundaries", lab="lab 17",
         what="The label of the Zod bar changes. It now names the OpenAI-compatible reply frames and the recording files.",
         where="The bar spans the loop, because the rule covers every boundary, not one box.",
         why="Lab 17 added two kinds of outside bytes. The adapter parses each stream frame before use. ReplayGateway parses a recording before it trusts it.",
         ev=[ev_node("Chunk", L17 + "src/openai-compat-gateway.ts"),
             ev_node("RecordingSchema", L17 + "src/recording-gateway.ts"),
             ev_edge("OpenAICompatGateway", "references", "malformed_reply failure")],
         terms=["zod-schema", "runtime-validation", "json-boundary"], les=["0028"]),
    dict(t="The live runner reads benchmark-v1", lab="lab 17 · lesson 0029",
         what="The task source names tasks/benchmark-v1.json, which holds the four golden tasks of lab 16. Each task nests a spec that TaskSpecSchema admits.",
         where="It keeps the second source slot. Its arrow still enters TaskSpec, because the spec rules did not change.",
         why="A live score must answer the same frozen benchmark. The runner checks the benchmark hash before it makes any request.",
         ev=[ev_edge("runLiveTrials()", "calls", "benchmarkHash()", L17),
             ev_edge("runLiveTrials()", "references", "benchmark-v1 (sha256"),
             ev_edge("golden-task.ts", "imports", "TaskSpecSchema", "16-benchmark"),
             ev_node("BENCHMARK_V1_HASH", L17 + "src/live-trials.ts")],
         terms=["golden-task", "benchmark", "task-spec"], les=["0029", "0025"]),
    dict(t="Three live series", lab="lab 17 · lesson 0029",
         what="A dashed box shows three series of 20 trials per task. Every series scored the same, and protocol validity was 140 of 140.",
         where="It sits in the empty lower slots of the decide and record columns, above the benchmark gate that judges it.",
         why="Three of four tasks failed on one grader. The reply restates the tool's numbers in its own words, and reports_tool_output wants the exact string.",
         ev=[ev_edge("runLiveTrials()", "implements", "Series (one full"),
             ev_edge("runLiveTrials()", "calls", "RecordingGateway", L17),
             ev_edge("Live evidence 2026-12-16", "references", "reports_tool_output"),
             ev_node("Protocol validity", "lessons/0029")],
         terms=["series", "protocol-validity", "grader", "pass-rate"], les=["0029"]),
    dict(t="A separate gate for live runs", lab="lab 16 · ADR 0005",
         what="The benchmark gate bar now names the live-run gate and ADR 0005. A dashed box shows how the live baseline was promoted.",
         where="The gate stays on the bar under the loop, because it judges whole runs, not one box.",
         why="Live inference is not bit-exact, so seeds cannot pair trials. The gate compares pass rates with confidence intervals and refuses new failing graders.",
         ev=[ev_edge("ADR 0005 — Promotion rule", "rationale_for", "LiveBaseline"),
             ev_edge("Live gate (live-baseline.ts)", "references", "newFailureFrequency"),
             ev_edge("wilson(passed, n)", "implements", "Confidence interval"),
             ev_edge("Live evidence 2026-12-16", "references", "ADR 0005")],
         terms=["confidence-interval", "baseline", "promotion", "pass-rate"], les=["0029"]),
    dict(t="An agent SDK as the whole loop", lab="lab 18 · lesson 0030",
         what="A route box for lab 18 appears with two parts: sdkLoop and the Qwen Code CLI. The CLI is a child process and runs the tool loop itself.",
         where="It takes the empty lower row of the call and decide columns. It sits beside the loop, because it replaces the loop for one test.",
         why="Phase 5 asks which jobs an agent SDK can take from Hermes. Lab 18 plugs sdkLoop into the NamedLoop slot of lab 16, so the runner and graders stay.",
         ev=[ev_edge("sdkLoop (lab 18)", "implements", "NamedLoop (lab 16)"),
             ev_edge("@qwen-code/sdk 0.1.56", "implements", "Agent SDK"),
             ev_edge("sdkLoop", "references", "@qwen-code/sdk 0.1.56 (Qwen"),
             ev_node("sdkLoop()", L18 + "src/sdk-loop.ts")],
         terms=["agent-sdk"], les=["0030"]),
    dict(t="A recording proxy on the CLI's wire", lab="lab 18 · lesson 0030",
         what="The route gains a recording proxy and llama-server. The proxy forwards each request unchanged and keeps a copy.",
         where="It sits between the CLI and the server, inside the route box, because the CLI calls the model itself.",
         why="The CLI bypasses ModelGateway, so the trace sees only what the SDK reports. The proxy judges each reply with the lab 17 parser.",
         ev=[ev_edge("runSdkSeries()", "calls", "startWireProxy()", L18),
             ev_edge("Recording proxy", "references", "OpenAICompatGateway"),
             ev_edge("wire-proxy.ts", "imports", "OpenAICompatGateway", L18),
             ev_edge("Recording proxy", "shares_data_with", "Protocol validity")],
         terms=["recording-proxy", "protocol-validity"], les=["0030"]),
    dict(t="What the CLI does unless told", lab="lab 18 · lesson 0030",
         what="A dashed box shows the CLI's defaults against a scripted server: a long system prompt, 31 built-in tools and a hidden extra call.",
         where="It sits beside the route box, in the empty lower slot of the record column.",
         why="Defaults change what the model sees. A settings file per job cut the first request from 36,815 to 2,479 bytes and removed the hidden call.",
         ev=[ev_edge("Per-job settings.json", "rationale_for", "System prompt"),
             ev_edge("Per-job settings.json", "rationale_for", "Hidden managed-memory"),
             ev_edge("Recording proxy", "rationale_for", "Hidden managed-memory"),
             ev_node("sdkSettings()", L18 + "src/sdk-settings.ts")],
         terms=["system-prompt", "recording-proxy"], les=["0030"]),
    dict(t="One live series through the SDK", lab="lab 18 · lesson 0030",
         what="A dashed box shows one live series. Pass counts matched the lab 12 loop, but the SDK used about twice the tokens.",
         where="It takes the same slot beside the route box.",
         why="The live gate refused the series. The added text of the CLI pushed every grounded-audit trial over its 2,000-token ceiling, so two new graders failed.",
         ev=[ev_edge("SDK live series 2026-12-17", "references", "Live gate"),
             ev_edge("SDK live series 2026-12-17", "conceptually_related_to", "Series (one full"),
             ev_edge("System prompt (CLI default", "rationale_for", "SDK live series")],
         terms=["series", "grader", "system-prompt"], les=["0030"]),
    dict(t="A held job cannot park", lab="lab 18 · lesson 0031",
         what="A dashed box shows probe 1: a held call with no operator. The job ends retry_later, and the server saw a call the trace missed.",
         where="It sits in the same slot, near the parked-job queue that the SDK route cannot use.",
         why="Lab 12 parks a held call in one record and runs it once on approval. The session file of the CLI is a second record, and resume ran the tool 0 times.",
         ev=[ev_edge("park-probe.test.ts", "rationale_for", "ADR 0006"),
             ev_edge("park-probe.test.ts", "references", "Park a held call"),
             ev_edge("Session file", "conceptually_related_to", "Park a held call"),
             ev_edge("QueryOptions.resume", "shares_data_with", "Session file")],
         terms=["parked-run", "session-file"], les=["0031", "0019"]),
    dict(t="A deadline does not reach the server", lab="lab 18 · lesson 0031",
         what="A cut lands between sdkLoop and the CLI. A dashed box shows probe 2: the job ended on time, but the CLI kept running.",
         where="The cut sits on the route, because the abort stops sdkLoop and not the request of the CLI.",
         why="The CLI became an orphan process, and its request stayed open for the 60 s watched. The abort of lab 17 freed the slot in 106 ms.",
         ev=[ev_edge("deadline-probe.test.ts", "rationale_for", "ADR 0006"),
             ev_edge("deadline-probe.test.ts", "references", "Orphan process"),
             ev_edge("Orphan process", "references", "Qwen Code CLI"),
             ev_edge("processesIn(folder) / stopProcesses", "references", "Orphan process")],
         terms=["orphan-process", "cancellation", "slot"], les=["0031", "0028"]),
    dict(t="ADR 0006 keeps every job", lab="lesson 0031 · ADR 0006",
         what="The route box goes. A tag on the bar of the workflow graph records ADR 0006: Hermes keeps all seven jobs in the lab 12 loop.",
         where="The tag sits on the bar, because the decision is about who runs the loop.",
         why="For each job, Hermes could adopt the SDK, wrap it, or keep its own code. Every measurement favoured keep, and a test checks the gate result.",
         ev=[ev_edge("ADR 0006 — Keep the loop", "implements", "Adopt / wrap / keep"),
             ev_edge("SDK live series 2026-12-17", "rationale_for", "ADR 0006"),
             ev_edge("adr-0006.test.ts (exit criterion test)", "implements", "Phase 5 exit criterion"),
             ev_edge("ADR 0006 — Keep the loop", "references", "NamedLoop (lab 16)")],
         terms=["architecture-decision-record", "agent-sdk"], les=["0031"]),
    dict(t="What Phase 6 needs first", lab="ROADMAP · Phase 6",
         what="A dotted outline on the bar of the benchmark gate marks Phase 6, work with several agents. It opens only on benchmark evidence.",
         where="It sits on the benchmark bar, because a benchmark result is the only way into that phase. No box in the loop is drawn for it.",
         why="No Phase 6 lesson has shipped. The roadmap first needs a task where the ceiling of one agent, not its tuning, is the blocker.",
         ev=[ev_edge("Phase 5 exit criterion", "references", "Live gate"),
             ev_edge("adr-0006.test.ts (Phase 5 exit check)", "references", "src/live-baseline.ts")],
         terms=["benchmark"], les=["0031"]),
]

SUMMARY = [
    "Phase 5 covers labs 17 and 18 and lessons 0028 to 0031. It puts a local model behind the same ModelGateway port, then tests an agent SDK against that route.",
    "Lab 17 adds OpenAICompatGateway, an adapter for llama-server. Nothing above the port changes. "
    "Five live exchanges were recorded, and they replay offline through the same adapter.",
    "Lesson 0029 runs benchmark-v1 live, three times. Every series scored the same. "
    "ADR 0005 adds a separate gate for live runs, and a live baseline was promoted under it.",
    "Lab 18 lets the Qwen Code CLI run the whole loop. It used about twice the tokens and failed the live gate. "
    "ADR 0006 keeps every job in the lab 12 loop.",
    "The focal box is ModelGateway, because the port let a new model in with no change to the loop.",
]

# ------------------------------------------------------------------ card information
S = {i: st for i, st in enumerate(STEPS, 1)}
LG = []   # legend keys, filled below
INFO = {
    "band": dict(t="Stage band", kind="frame", step=1,
                 role="It fixes the five columns that all six phase diagrams share. In Phase 5 no column gains a box.",
                 ev=[], terms=[], les=[]),
    "zone-out": dict(t="Outside the loop", kind="zone", step=1,
                     role="It holds what the loop reads but does not own: the model server, the task file and the MCP server.",
                     ev=[], terms=[], les=["0028"]),
    "zone-loop": dict(t="Hermes loop · hermes-sdk-lab", kind="zone", step=1,
                      role="It holds the code the labs write. Lab 17 adds code under the port only. Lab 18 tries a route that replaces the loop, and ADR 0006 refuses it.",
                      ev=S[20]["ev"][:1], terms=["workflow-graph"], les=["0031"]),
    "src-model": dict(t="Model source · llama-server", kind="source card", step=1,
                      role="In Phase 4 it was the lab 01 mock, the fake and the lab 08 fixtures. From step 2 it is llama-server, serving a pinned local Qwen model over HTTP.",
                      ev=S[2]["ev"], terms=["openai-compatible-api", "slot", "fake"], les=["0028"]),
    "tasks": dict(t="Task source · specs and golden tasks", kind="source card", step=1,
                  role="In Phase 4 it named specs/*.json and lab 16's tasks/*.json. From step 11 it names tasks/benchmark-v1.json: four golden tasks, each with a nested spec. Both live runners read this one file and check its hash first.",
                  ev=S[11]["ev"], terms=["golden-task", "benchmark", "task-spec"], les=["0025", "0029"]),
    "mcp": dict(t="MCP server", kind="source card", step=1,
                role="Unchanged from Phase 2. It serves search_evidence over stdio. In lab 18 the CLI reaches the lab 07 tools through a second, in-process MCP server.",
                ev=[ev_node("buildServer()", "10-graph-evidence/src/build-server.ts")], terms=["mcp"], les=["0013", "0030"]),
    "spec": dict(t="TaskSpec", kind="card", step=1,
                 role="Unchanged. Each golden task nests a spec that TaskSpecSchema admits, so the live runs obey the same bounds as every earlier run.",
                 ev=[S[11]["ev"][2], ev_node("TaskSpecSchema", "07-tool-loop/src/task-spec.ts")], terms=["task-spec"], les=["0025"]),
    "mg": dict(t="ModelGateway", kind="focal card · port", step=1,
               role="The one interface the loop uses for model calls. Phase 5 adds three classes under it and changes nothing above it. It is the focal box from step 4.",
               ev=S[3]["ev"] + S[4]["ev"][:1], terms=["model-gateway", "port", "adapter"], les=["0028"]),
    "chip-oai": dict(t="OpenAICompatGateway", kind="marker", step=3,
                     role="It turns a ModelCall into POST /v1/chat/completions with bearer auth and stream true. It parses each frame and joins tool argument pieces. It never retries or falls back to a cloud API.",
                     ev=S[3]["ev"] + S[6]["ev"][:1], terms=["adapter", "openai-compatible-api", "zod-schema"], les=["0028"]),
    "chip-rec": dict(t="RecordingGateway", kind="marker", step=8,
                     role="It wraps another gateway and keeps each call, result and timing. It also writes a model_timing line to the trace.",
                     ev=S[8]["ev"][1:3], terms=["replay", "trace"], les=["0028", "0029"]),
    "chip-rep": dict(t="ReplayGateway", kind="marker", step=8,
                     role="It answers each call from a recording, in order. A call that differs from the recorded one is refused.",
                     ev=[S[8]["ev"][0], S[8]["ev"][3]], terms=["replay", "fixture"], les=["0028"]),
    "gate": dict(t="gateToolCall", kind="card", step=1,
                 role="Unchanged. It receives the same ToolCall from the new adapter. In lab 18 the CLI asks it through canUseTool.",
                 ev=[ev_edge("sdk-loop.ts", "imports", "gateToolCall()", L18), ev_node("gateToolCall()", "07-tool-loop/src/approval.ts")],
                 terms=["approval-gate"], les=["0010", "0030"]),
    "queue": dict(t="Parked-job queue", kind="card", step=1,
                  role="Unchanged. It holds a held job with one record until the operator answers. Probe 1 of lesson 0031 showed the SDK route cannot do this.",
                  ev=[ev_node("answerParked()", "12-workflow-graph/src/queue.ts"), S[18]["ev"][1]], terms=["parked-run", "checkpoint"], les=["0019", "0031"]),
    "tp": dict(t="TracePort", kind="card · port", step=1,
               role="Unchanged as a port. Live runs add model_profile and model_timing lines, which the lab 12 walker skips.",
               ev=[ev_edge("recording-gateway.ts", "imports", "TracePort", L17), S[9]["ev"][3]], terms=["trace", "port"], les=["0011", "0028"]),
    "ev": dict(t="EvidencePort", kind="card · port", step=1,
               role="Unchanged. The grounded-audit task uses it. Lesson 0031 found that the pack check runs in Hermes on both routes.",
               ev=[ev_node("McpEvidenceAdapter", "11-evidence-in-the-loop/src/mcp-evidence.ts")], terms=["evidence-port"], les=["0016", "0031"]),
    "land": dict(t="landTrace", kind="card", step=1,
                 role="It turns each finished trace into artifact.json. It was the focal box of Phase 4. From step 4 it is grey again, because Phase 5 does not change it.",
                 ev=[S[1]["ev"][1], ev_node("landTrace()", "14-reliability/src/landing.ts")], terms=["artifact"], les=["0024"]),
    "bar": dict(t="Workflow graph · runGraph", kind="bar", step=1,
                role="It drives every job, as in Phase 3. Both live runners call it through the NamedLoop slot of lab 16. From step 20 it carries the ADR 0006 tag.",
                ev=[S[1]["ev"][0], ev_node("runGraph()", "12-workflow-graph/src/interpreter.ts")], terms=["workflow-graph", "graph-interpreter"], les=["0018"]),
    "drops": dict(t="Loop drops", kind="edges", step=1,
                  role="The dashed drops show that runGraph calls the model port, the gate and the trace on each step.",
                  ev=[ev_node("runGraph()", "12-workflow-graph/src/interpreter.ts")], terms=["workflow-graph"], les=["0018"]),
    "wire": dict(t="The wire", kind="edge", step=1,
                 role="It carries each call out and each reply in. From step 5 it is POST /v1/chat/completions on a loopback address, streamed.",
                 ev=S[5]["ev"], terms=["openai-compatible-api", "server-sent-events"], les=["0028"]),
    "task-edge": dict(t="Task edge", kind="edge", step=1,
                      role="It carries each nested spec into TaskSpec for admission.",
                      ev=S[11]["ev"][2:3], terms=["task-spec"], les=["0025"]),
    "mcp-edge": dict(t="Evidence edge", kind="edge", step=1,
                     role="It carries evidence from the MCP server into EvidencePort over stdio.",
                     ev=[ev_node("McpEvidenceAdapter", "11-evidence-in-the-loop/src/mcp-evidence.ts")], terms=["mcp", "evidence-port"], les=["0016"]),
    "spec2mg": dict(t="Spec to call", kind="edge", step=1,
                    role="It carries the admitted spec into each model call. From step 4 it is accent, because it ends at the focal box.",
                    ev=S[11]["ev"][2:3], terms=["task-spec"], les=["0025"]),
    "ev2mg": dict(t="Evidence to call", kind="edge", step=1,
                  role="It carries the context pack into the first model call. From step 4 it is accent, because it ends at the focal box.",
                  ev=[ev_node("EvidencePort", "11-evidence-in-the-loop/src/context-pack.ts")], terms=["context-pack"], les=["0016"]),
    "reply": dict(t="REPLY edge", kind="edge", step=1,
                  role="It carries each GatewayResult to gateToolCall. From step 4 it is accent, because it starts at the focal box.",
                  ev=S[4]["ev"][:1], terms=["tool-use-block"], les=["0028"]),
    "event": dict(t="EVENT edge", kind="edge", step=1,
                  role="It carries each decision to TracePort. Phase 5 does not change it.",
                  ev=[ev_node("TracePort", "07-tool-loop/src/trace.ts")], terms=["trace"], les=["0011"]),
    "hold": dict(t="HOLD edge", kind="edge", step=1,
                 role="It carries a held call to the parked-job queue. Phase 5 does not change it.",
                 ev=[ev_node("answerParked()", "12-workflow-graph/src/queue.ts")], terms=["parked-run"], les=["0019"]),
    "landedge": dict(t="LAND edge", kind="edge", step=1,
                     role="It carries a finished trace to landTrace. It was accent in Phase 4 and is grey from step 4.",
                     ev=[S[1]["ev"][1]], terms=["artifact"], les=["0024"]),
    "zod": dict(t="Zod boundary schemas", kind="bar", step=1,
                role="One rule across the loop: bytes from outside are parsed before typed code uses them. Phase 5 adds the stream frames and the recording files.",
                ev=S[10]["ev"], terms=["runtime-validation", "zod-schema", "json-boundary"], les=["0028"]),
    "bench": dict(t="Benchmark gate", kind="bar", step=1,
                  role="It scores benchmark-v1 and gates changes. In Phase 4 it judged runs on fakes under ADR 0003. From step 13 it also holds the live-run gate of ADR 0005.",
                  ev=S[13]["ev"], terms=["benchmark", "regression-gate", "baseline"], les=["0027", "0029"]),
    "profile": dict(t="Model profile tag", kind="marker", step=9,
                    role="It names profiles/local-qwen38.json. Its hash goes into each series, the live baseline and the model_profile trace line.",
                    ev=S[9]["ev"], terms=["model-profile"], les=["0028", "0029"]),
    "plain": dict(t="Fixture plain", kind="temporary mark", step=5,
                  role="One live call: \"ready\", 59 tokens in, 27 out, 912 ms. Replayed offline through the adapter, it gave the recorded result.",
                  ev=S[5]["ev"][1:2], terms=["fixture"], les=["0028"]),
    "toolask": dict(t="Fixtures tool-ask and tool-answer", kind="temporary mark", step=6,
                    role="The tool-ask call ended wants_tool with one graph_health call, 354 tokens in and 70 out. The tool-answer call read the result back at 417 tokens in.",
                    ev=S[6]["ev"], terms=["json-boundary"], les=["0028"]),
    "cut": dict(t="Fixture cancelled", kind="temporary mark", step=7,
                role="The abort came after 200 progress characters, all reasoning. The partial text was empty, and the slot was idle 106 ms later.",
                ev=S[7]["ev"], terms=["cancellation", "slot", "partial-artifact"], les=["0028"]),
    "replayrun": dict(t="Five fixtures replayed", kind="temporary mark", step=8,
                      role="The five fixtures are plain, tool-ask, tool-answer, cancelled and unauthorized. Each replays offline to the recorded result. Lab 17 has 52 tests, all offline.",
                      ev=S[8]["ev"], terms=["replay", "fixture"], les=["0028"]),
    "series3": dict(t="Three live series", kind="temporary mark", step=12,
                    role="Each series ran 20 trials per task, with k = 4. The capped-audit task passed 20 of 20, the other three 0 of 20, on reports_tool_output. Each series used 69,620 tokens.",
                    ev=S[12]["ev"], terms=["series", "protocol-validity", "grader"], les=["0029"]),
    "promote": dict(t="Live baseline promoted", kind="temporary mark", step=13,
                    role="Series 2 and 3 passed the gate against series 1. The owner chose 0.05 and accepted ADR 0005, and the live baseline was written.",
                    ev=S[13]["ev"], terms=["promotion", "baseline", "confidence-interval"], les=["0029"]),
    "lane": dict(t="Lab 18 route · sdkLoop and the Qwen Code CLI", kind="trial route", step=14,
                 role="The route ran the whole loop in the CLI, behind the NamedLoop slot. ADR 0006 keeps every job in Hermes, so the route goes at step 20. Lab 18 stays as a test bench.",
                 ev=S[14]["ev"], terms=["agent-sdk"], les=["0030", "0031"]),
    "lane-proxy": dict(t="Recording proxy and llama-server", kind="trial route", step=15,
                       role="The proxy forwards every request unchanged and keeps a copy. It counts calls on the wire, because the CLI does not use ModelGateway.",
                       ev=S[15]["ev"], terms=["recording-proxy", "protocol-validity"], les=["0030"]),
    "defaults": dict(t="CLI defaults", kind="temporary mark", step=16,
                     role="With default options, the first request was 36,815 bytes with a 15,047-character system prompt. With the settings file it was 2,479 bytes.",
                     ev=S[16]["ev"], terms=["system-prompt"], les=["0030"]),
    "sdkseries": dict(t="SDK live series", kind="temporary mark", step=17,
                      role="Same pass counts as lab 12, 138,826 tokens against 69,620. The first grounded call took 871 input tokens against 390. The live gate refused it.",
                      ev=S[17]["ev"], terms=["series", "grader"], les=["0030"]),
    "park": dict(t="Probe 1 · park", kind="temporary mark", step=18,
                 role="A held call with no operator ended retry_later, with 1 reply line in the trace and 2 calls at the server. A resume with approval ran the tool 0 times.",
                 ev=S[18]["ev"], terms=["parked-run", "session-file"], les=["0031"]),
    "deadline": dict(t="Probe 2 · deadline", kind="temporary mark", step=19,
                     role="A 4,000 ms deadline ended the job out_of_time on time. The CLI lived on, and its request stayed open for the 60 s watched.",
                     ev=S[19]["ev"], terms=["orphan-process", "cancellation"], les=["0031"]),
    "adr6": dict(t="ADR 0006 tag", kind="marker", step=20,
                 role="All seven jobs stay in Hermes: loop, tools, permissions, budgets, deadline, trace and evidence. Lab 18 stays as a test bench.",
                 ev=S[20]["ev"], terms=["architecture-decision-record"], les=["0031"]),
    "g-p6": dict(t="Phase 6 gate (planned)", kind="outline", step=21,
                 role="Planned, cited to ROADMAP.md. Phase 6 opens only when a benchmark shows that one agent's ceiling is the blocker. Nothing in Phase 5 runs there.",
                 ev=S[21]["ev"], terms=["benchmark"], les=["0031"]),
    "lg-old": dict(t="Legend · from Phase 4", kind="legend", step=1, role="A faded symbol is its Phase 4 version. Phase 5 changes it at a later step.", ev=[], terms=[], les=[]),
    "lg-data": dict(t="Legend · data passes", kind="legend", step=1, role="A grey arrow means data moves in the arrow's direction.", ev=[], terms=[], les=[]),
    "lg-drive": dict(t="Legend · driven by the loop", kind="legend", step=1, role="A dashed drop from the bar means runGraph calls this box on each step.", ev=[], terms=["workflow-graph"], les=["0018"]),
    "lg-impl": dict(t="Legend · implements the port", kind="legend", step=3, role="A dashed arrow from a marker to a port means the marker's class implements that interface.", ev=[], terms=["port", "adapter"], les=["0028"]),
    "lg-focal": dict(t="Legend · focal box", kind="legend", step=4, role="The accent card is the one idea this phase adds that later phases keep.", ev=[], terms=[], les=[]),
    "lg-accent": dict(t="Legend · touches the focal box", kind="legend", step=4, role="An accent arrow starts or ends at the focal box.", ev=[], terms=[], les=[]),
    "lg-tmp": dict(t="Legend · one measured run", kind="legend", step=5, role="A dashed box shows one measured run from a lesson map or lab README. It disappears at the next step.", ev=[], terms=[], les=[]),
    "lg-route": dict(t="Legend · trial route", kind="legend", step=14, role="A slate dash-dot box is the lab 18 route, tested for several steps and then removed.", ev=[], terms=["agent-sdk"], les=["0030"]),
    "lg-later": dict(t="Legend · planned", kind="legend", step=21, role="A dotted outline marks planned work, cited to ROADMAP.md. Nothing in Phase 5 runs there.", ev=[], terms=[], les=[]),
}


# ------------------------------------------------------------------ SVG helpers
def mini(x, y, w, h, n1, n2):
    return (f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" stroke="rgba(90,125,154,.7)" stroke-width=".9"/>'
            f'<text class="sub strong" x="{x + w / 2:.0f}" y="{y + 16}" text-anchor="middle">{escape(n1)}</text>'
            f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 28}" text-anchor="middle">{escape(n2)}</text>')


def chip(x, y, w, h, n1, n2=None, d=0, arrow_x=None, arrow_top=None):
    s = (f'<rect class="hit" x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"/>'
         f'<text class="sub strong" x="{x + w / 2:.0f}" y="{y + (12 if n2 else h / 2 + 3):.0f}" text-anchor="middle">{escape(n1)}</text>')
    if n2:
        s += f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 23}" text-anchor="middle">{escape(n2)}</text>'
    if arrow_x is not None:
        s += f'<path d="M{arrow_x:.0f} {y} V{arrow_top}" stroke="var(--muted)" stroke-dasharray="3,2" fill="none" marker-end="url(#arh)"/>'
    return s


def cross_bar(y, badge, color, name):
    fill, stroke = (f"rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},.05)", color) if color else ("rgba(45,49,66,.04)", "rgba(45,49,66,.30)")
    tc = color or "var(--muted)"
    bw = len(badge) * 4.6 + 10
    return (f'<rect class="hit" x="4" y="{y}" width="960" height="40" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
            f'<rect x="12" y="{y + 8}" width="{bw:.0f}" height="12" rx="2" fill="none" stroke="{tc}" stroke-width=".8"/>'
            f'<text class="role" x="{12 + bw / 2:.0f}" y="{y + 17}" text-anchor="middle" fill="{tc}">{badge}</text>'
            f'<text class="name" x="{24 + bw:.0f}" y="{y + 18}">{escape(name)}</text>')


def bar_sub(y, text, x=80):
    return f'<text class="sub" x="{x}" y="{y + 31}">{escape(text)}</text>'


def elbow(x1, y1, xt, x2, y2):
    return f"M{x1:.0f} {y1} H{xt - 8} Q{xt} {y1} {xt} {y1 - 8} V{y2 + 8} Q{xt} {y2} {xt + 8} {y2} H{x2:.0f}"


def edge(key, d, lab=None, lab_at=None, accent_from=None, accent_to=None, old_accent_to=None, anchor="middle"):
    """An edge that may switch colour: grey before accent_from, accent from it (or accent until old_accent_to)."""
    out = []
    lb = lambda acc: (label(*lab_at, lab, "var(--accent)" if acc else "var(--muted)", anchor=anchor) if lab else "")
    if old_accent_to:   # accent in Phase 4 (faded), grey once Phase 5 moves the focus
        out.append(el(key, 1, hitline(d) + arrow(d, accent=True) + lb(True), to=old_accent_to, cls="old"))
        out.append(el(key, old_accent_to + 1, hitline(d) + arrow(d) + lb(False), cls="draw"))
    elif accent_from:
        out.append(el(key, 1, hitline(d) + arrow(d) + lb(False), to=accent_from - 1, cls=""))
        out.append(el(key, accent_from, hitline(d) + arrow(d, accent=True) + lb(True), cls="draw"))
    else:
        out.append(el(key, 1, hitline(d) + arrow(d) + lb(False), cls=""))
    return "".join(out)


def build_svg():
    C0, C1, C2, C3, C4 = (nx(c) for c in range(5))
    R0, R1, R2 = ROWS
    FOC = 4   # the step at which ModelGateway becomes the focal box
    o = [f'<svg id="dia" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="p5t p5d">',
         '<title id="p5t">Phase 5 · a local model behind the same port</title>',
         '<desc id="p5d">High-level diagram of labs 17 and 18, built in 21 steps: llama-server replaces the mock, OpenAICompatGateway '
         'implements the unchanged ModelGateway port, live series meet a separate gate, and an agent SDK route is tested and then refused by ADR 0006.</desc>',
         '<defs>'
         '<marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
         '<marker id="ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
         '<marker id="arh" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#fff" stroke="var(--muted)" stroke-width=".8"/></marker>'
         '<marker id="ars" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="var(--muted)"/></marker>'
         f'<marker id="arl" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="{SLATE}"/></marker>'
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

    # 1 · workflow graph bar and its drops (unchanged from Phase 4)
    o.append(el("bar", 1, frame(208, 52, 744, 44, "GRAPH")
                + '<text class="name" x="262" y="72">Workflow graph</text>'
                + '<text class="sub" x="262" y="84">runGraph · step, park, resume · lab 12</text>', cls=""))
    for x in (cx(2), cx(3), cx(4)):
        o.append(el("drops", 1, f'<path class="hit-line" d="M{x:.0f} 96 V{R0}" stroke="transparent" stroke-width="10" fill="none"/>'
                    f'<path d="M{x:.0f} 96 V{R0}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ars)"/>', cls=""))
    # 20 · ADR 0006 tag on the bar
    tag = "ADR 0006 · all seven jobs kept"
    tw = len(tag) * 4.85 + 14
    o.append(el("adr6", 20, f'<rect class="hit" x="{940 - tw:.0f}" y="66" width="{tw:.0f}" height="16" rx="8" fill="#fff" stroke="var(--ink)" stroke-width=".9"/>'
                f'<text class="sub strong" x="{940 - tw / 2:.0f}" y="77" text-anchor="middle">{tag}</text>'))

    # edges first, so cards sit over their ends
    d_wire = f"M{SRC_X + SRC_W} 136 H{C2:.0f}"
    o.append(edge("wire", d_wire, accent_from=FOC))
    o.append(el(None, 1, label(294, 129, "POST /v1/messages · streamed"), to=4, info=False, cls="old"))
    o.append(el(None, 5, label(294, 129, "POST /v1/chat/completions"), info=False, cls="txt"))
    o.append(el(None, 1, f'<path d="M{SRC_X + SRC_W} 136 H{C2 - 6:.0f}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-dasharray="2,7" class="flowline"/>',
                info=False, cls="flow"))
    o.append(edge("task-edge", f"M{SRC_X + SRC_W} 240 H{C1:.0f}"))
    o.append(edge("mcp-edge", f"M{SRC_X + SRC_W} 328 H{C1:.0f}"))
    o.append(edge("spec2mg", elbow(C1 + NW, 240, 376, C2, 152), accent_from=FOC))
    o.append(edge("ev2mg", elbow(C1 + NW, 328, 392, C2, 168), accent_from=FOC))
    o.append(edge("reply", f"M{C2 + NW:.0f} 152 H{C3:.0f}", "REPLY", (576, 145), accent_from=FOC))
    o.append(edge("event", f"M{C3 + NW:.0f} 152 H{C4:.0f}", "EVENT", (cx(3) + NW / 2 + 21, 145)))
    o.append(edge("hold", f"M{cx(3):.0f} {R0 + NH} V{R1}", "HOLD", (cx(3) + 9, 199), anchor="start"))
    o.append(edge("landedge", f"M{cx(4):.0f} {R0 + NH} V{R1}", "LAND", (cx(4) + 9, 199), old_accent_to=FOC - 1, anchor="start"))

    # sources
    o.append(el("src-model", 1, frame(SRC_X, R0, SRC_W, NH, "EXT") + texts(SRC_X, R0, SRC_W, "Model service", "lab 01 mock · fake", "HTTP · fixtures from lab 08"),
                to=1, cls="old"))
    o.append(el("src-model", 2, frame(SRC_X, R0, SRC_W, NH, "EXT") + texts(SRC_X, R0, SRC_W, "llama-server", "local Qwen on the GPU", "HTTP · server-sent events")))
    o.append(el("tasks", 1, frame(SRC_X, R1, SRC_W, NH, "FILES"), cls=""))
    o.append(el(None, 1, texts(SRC_X, R1, SRC_W, "Specs and golden tasks", "specs/*.json · lab 16 tasks/*.json", "a golden task nests a spec"), to=10, info=False, cls="old"))
    o.append(el(None, 11, texts(SRC_X, R1, SRC_W, "Specs and golden tasks", "tasks/benchmark-v1.json · lab 16", "a golden task nests a spec"), info=False, cls="txt"))
    o.append(el("mcp", 1, frame(SRC_X, R2, SRC_W, NH, "EXT") + texts(SRC_X, R2, SRC_W, "MCP server", "search_evidence tool", "stdio · labs 09–10"), cls=""))
    # 9 · profile tag under the server
    o.append(el("profile", 9, f'<rect class="hit" x="{SRC_X + 6}" y="189" width="{SRC_W - 12}" height="14" rx="7" fill="#fff" stroke="var(--ink)" stroke-width=".8"/>'
                f'<text class="sub strong" x="{SRC_X + SRC_W / 2:.0f}" y="199" text-anchor="middle">profile local-qwen38.json · pinned</text>'))

    # loop cards that Phase 5 keeps
    o.append(el("spec", 1, frame(C1, R1, NW, NH, "SPEC") + texts(C1, R1, NW, "TaskSpec", "TaskSpecSchema · admit", "+ evidenceQueries · lab 11"), cls=""))
    o.append(el("gate", 1, frame(C3, R0, NW, NH, "GATE") + texts(C3, R0, NW, "gateToolCall", "not_permitted · auto · hold", "lab 07"), cls=""))
    o.append(el("queue", 1, frame(C3, R1, NW, NH, "QUEUE") + texts(C3, R1, NW, "Parked-job queue", "parkedJobs · answerParked", "queue.ts · lab 12"), cls=""))
    o.append(el("tp", 1, frame(C4, R0, NW, NH, "PORT") + texts(C4, R0, NW, "TracePort", "port · JSON Lines events", "+ evidence_used · lab 11"), cls=""))
    o.append(el("ev", 1, frame(C1, R2, NW, NH, "PORT") + texts(C1, R2, NW, "EvidencePort", "port · McpEvidenceAdapter", "MCP client · lab 11"), cls=""))
    # landTrace: focal in Phase 4 (faded), plain from step 4
    land_t = ("landTrace", "artifact.json per run", "runAndLand · lab 14")
    o.append(el("land", 1, frame(C4, R1, NW, NH, "LAND", focal=True) + texts(C4, R1, NW, *land_t, focal=True), to=FOC - 1, cls="old"))
    o.append(el("land", FOC, frame(C4, R1, NW, NH, "LAND") + texts(C4, R1, NW, *land_t), cls="pop"))

    # ModelGateway: Phase 4 version faded, then the lab 17 version, focal from step 4
    o.append(el("mg", 1, frame(C2, R0, NW, NH, "PORT") + texts(C2, R0, NW, "ModelGateway", "port · fake and SDK adapters", "streams every call · lab 07"), to=2, cls="old"))
    o.append(el("mg", 3, frame(C2, R0, NW, NH, "PORT"), to=FOC - 1))
    o.append(el("mg", FOC, frame(C2, R0, NW, NH, "PORT", focal=True)))
    o.append(variants(C2, R0, NW, [(3, 3, "ModelGateway", "port · OpenAICompatGateway", "lab 17")]))
    o.append(variants(C2, R0, NW, [(FOC, 7, "ModelGateway", "port · OpenAICompatGateway", "lab 17"),
                                   (8, None, "ModelGateway", "port · OpenAICompatGateway", "record and replay · lab 17")], focal=True))
    # Phase 4's seeded fake marker (animated_p4.py step 15), faded; the step 3 adapter marker takes its place
    o.append(el(None, 1, f'<rect x="{C2:.0f}" y="206" width="72" height="34" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"/>'
                f'<text class="sub strong" x="{C2 + 36:.0f}" y="220" text-anchor="middle">Seeded fake</text>'
                f'<text class="sub" x="{C2 + 36:.0f}" y="231" text-anchor="middle">picks by seed</text>'
                f'<path d="M{C2 + 36:.0f} 206 V{R0 + NH + 2}" stroke="var(--muted)" stroke-dasharray="3,2" fill="none" marker-end="url(#arh)"/>',
                to=2, info=False, cls="old"))
    ox = cx(4) - 46
    o.append(el(None, 1, f'<path d="M{ox + 46:.0f} {R1 + NH} V{R2 + 8}" stroke="var(--muted)" stroke-dasharray="4,3" fill="none" marker-end="url(#ar)"/>'
                f'<rect x="{ox:.0f}" y="{R2 + 8}" width="92" height="34" rx="4" fill="#fff" stroke="rgba(45,49,66,.35)" stroke-width=".9"/>'
                f'<text class="sub strong" x="{ox + 46:.0f}" y="{R2 + 22}" text-anchor="middle">OTLP export</text>'
                f'<text class="sub" x="{ox + 46:.0f}" y="{R2 + 33}" text-anchor="middle">exportRun · lab 15</text>', to=1, info=False, cls="old"))
    # 3 · adapter marker, 8 · recorder and replay markers
    o.append(el("chip-oai", 3, chip(C2 + 12, 202, NW - 24, 28, "OpenAICompatGateway", "POST /v1/chat/completions", arrow_x=cx(2), arrow_top=R0 + NH + 2)))
    o.append(el("chip-rec", 8, chip(C2 - 6, 240, 78, 22, "RecordingGateway", arrow_x=C2 + 4, arrow_top=R0 + NH + 2)))
    o.append(el("chip-rep", 8, chip(C2 + 80, 240, 78, 22, "ReplayGateway", arrow_x=C2 + NW - 4, arrow_top=R0 + NH + 2), extra=' style="--d:120ms"'))

    # temporary marks, lesson 0028
    o.append(el("plain", 5, note(C2, R2, NW, ["fixture plain · live", "\"ready\" · 59 in · 27 out", "912 ms on llama-server", "replayed offline: equal"]), to=5, cls="tmp"))
    o.append(el("toolask", 6, arrow(f"M{cx(3):.0f} {R1 + NH} V{R2}", dash="4,3")
                + note(C3, R2, NW, ["tool-ask · wants_tool", "one graph_health call", "354 in · 70 out · 2,777 ms", "tool-answer · 417 in",
                                    "\"…has 3 orphan nodes.\""]), to=6, cls="tmp"))
    o.append(el("cut", 7, '<rect x="360" y="124" width="24" height="24" fill="var(--paper)"/>'
                '<path d="M364 146 L372 126 M372 146 L380 126" stroke="var(--ink)" stroke-width="1.6"/>'
                + label(204, 162, "abort · 200 chars, all reasoning", anchor="start")
                + label(204, 174, "partial text: empty", anchor="start")
                + label(204, 186, "slot idle 106 ms later", anchor="start"), to=7, cls="tmp"))
    o.append(el("replayrun", 8, note(C2, R2, NW, ["5 fixtures · captured live", "replayed offline · all equal", "changed call → refused",
                                                  "lab 17 · 52 tests offline"]), to=8, cls="tmp"))

    # temporary marks, lesson 0029 (wide box over the two empty lower slots)
    WX, WW = C3, C4 + NW - C3
    o.append(el("series3", 12, note(WX, R2, WW, ["3 live series · n = 20 per task · k = 4 · same hashes",
                                                 "capped-audit 20/20 · audit, held-audit, grounded-audit 0/20",
                                                 "each failure: reports_tool_output wants the exact string",
                                                 "protocol validity 140/140 · 69,620 tokens · ~483 GPU s each"]), to=12, cls="tmp"))
    o.append(el("promote", 13, note(WX, R2, WW, ["live gate · ADR 0005",
                                                 "pass rate within series 1's 95% Wilson interval",
                                                 "new failing grader: 1 in 20 passes, 2 refuse (0.05)",
                                                 "series 2 and 3 passed · benchmark-v1.live-qwen38.json"]), to=13, cls="tmp"))

    # 14–19 · the lab 18 route
    LX, LY, LW, LH = C2, R2, C3 + NW - C2, 74
    bx = [LX + 8 + i * 84 for i in range(4)]
    o.append(el("lane", 14, f'<rect class="hit" x="{LX:.0f}" y="{LY}" width="{LW:.0f}" height="{LH}" rx="6" fill="rgba(90,125,154,.06)" stroke="{SLATE}" '
                'stroke-width="1" stroke-dasharray="7,3,1.5,3"/>'
                f'<text class="eyebrow-t" x="{LX + 10:.0f}" y="{LY + 13}" style="fill:{SLATE}">LAB 18 · THE CLI RUNS THE LOOP, PAST THE PORT</text>'
                + mini(bx[0], LY + 22, 72, 40, "sdkLoop", "NamedLoop slot")
                + f'<path d="M{bx[0] + 72} {LY + 42} H{bx[1] - 1}" stroke="{SLATE}" fill="none" marker-end="url(#arl)"/>'
                + mini(bx[1], LY + 22, 72, 40, "Qwen Code CLI", "child process"), to=19))
    o.append(el("lane-proxy", 15, f'<path d="M{bx[1] + 72} {LY + 42} H{bx[2] - 1}" stroke="{SLATE}" fill="none" marker-end="url(#arl)"/>'
                + mini(bx[2], LY + 22, 72, 40, "proxy", "keeps each call")
                + f'<path d="M{bx[2] + 72} {LY + 42} H{bx[3] - 1}" stroke="{SLATE}" fill="none" marker-end="url(#arl)"/>'
                + mini(bx[3], LY + 22, 72, 40, "llama-server", "same server"), to=19))
    o.append(el("defaults", 16, note(C4, R2, NW, ["CLI defaults · scripted", "15,047-char system prompt", "31 built-in tools registered",
                                                  "a hidden memory call", "36,815 B → 2,479 B request"]), to=16, cls="tmp"))
    o.append(el("sdkseries", 17, note(C4, R2, NW, ["SDK series · live · n = 20", "same pass counts as lab 12", "138,826 vs 69,620 tokens",
                                                   "grounded call 1: 871 vs 390", "live gate: refused"]), to=17, cls="tmp"))
    o.append(el("park", 18, note(C4, R2, NW, ["probe 1 · held, no operator", "retry_later · 1 reply line", "2 calls at the server",
                                              "resume: tool ran 0 times", "continueLastTurn: not accepted"]), to=18, cls="tmp"))
    o.append(el("deadline", 19, f'<rect x="{bx[0] + 70}" y="{LY + 32}" width="16" height="20" fill="rgba(240,243,246,1)"/>'
                f'<path d="M{bx[0] + 72} {LY + 50} L{bx[0] + 78} {LY + 34} M{bx[0] + 78} {LY + 50} L{bx[0] + 84} {LY + 34}" stroke="var(--ink)" stroke-width="1.6"/>'
                + note(C4, R2, NW, ["probe 2 · deadline 4,000 ms", "job: out_of_time, on time", "CLI lives on as an orphan",
                                    "request open, 60 s watched", "lab 17 abort: idle 106 ms"]), to=19, cls="tmp"))

    # cross-cutting bars: Zod (security), benchmark gate (governance)
    o.append(el("zod", 1, cross_bar(388, "SECURITY", RED, "Zod boundary schemas"), cls=""))
    o.append(el(None, 1, bar_sub(388, "TaskSpec · model reply · trace lines · fixtures · graph export · evidence bundle · context pack · workflow graph · checkpoint · + artifact · golden tasks · scorecard"), to=9, info=False, cls="old"))
    o.append(el(None, 10, bar_sub(388, "TaskSpec · model reply · trace lines · and more · + OpenAI-compatible reply · recording"), info=False, cls="txt"))
    o.append(el("bench", 1, cross_bar(432, "GOVERNANCE", SLATE, "Benchmark gate"), to=12, cls="old"))
    o.append(el(None, 1, bar_sub(432, "benchmark-v1 · graders · scorecard · lab 16 · ADR 0003 · committed baseline", x=92), to=12, info=False, cls="old"))
    o.append(el("bench", 13, cross_bar(432, "GOVERNANCE", None, "Benchmark gate")))
    o.append(el(None, 13, bar_sub(432, "benchmark-v1 · live-run gate · ADRs 0003, 0005", x=92), info=False, cls="txt"))
    # 21 · Phase 6 gate outline (planned)
    p6 = "Phase 6 · several agents · opens only on benchmark evidence"
    pw = len(p6) * 4.6 + 20
    o.append(el("g-p6", 21, f'<rect class="hit" x="{952 - pw:.0f}" y="440" width="{pw:.0f}" height="24" rx="6" fill="rgba(245,245,245,.6)" stroke="var(--muted)" '
                f'stroke-width=".9" stroke-dasharray="1.5,3"/>'
                f'<text class="sub" x="{952 - pw / 2:.0f}" y="455" text-anchor="middle">{p6}</text>'))

    # legend
    o.append('<line x1="4" y1="484" x2="964" y2="484" stroke="rgba(45,49,66,.12)"/><text class="eyebrow-t" x="4" y="506">LEGEND</text>')
    col = [72, 250, 428, 606, 784]
    slots = [
        ("lg-old", 1, col[0], 506, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="rgba(45,49,66,.25)" opacity=".45"/>', "from Phase 4, changed here"),
        ("lg-data", 1, col[1], 506, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" marker-end="url(#ar)"/>', "data passes"),
        ("lg-drive", 1, col[2], 506, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="4,3" marker-end="url(#ars)"/>', "driven by the loop"),
        ("lg-impl", 3, col[3], 506, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" stroke-dasharray="3,2" marker-end="url(#arh)"/>', "implements the port"),
        ("lg-focal", 4, col[4], 506, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>', "focal: ModelGateway"),
        ("lg-accent", 4, col[0], 528, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>', "touches the focal box"),
        ("lg-tmp", 5, col[1], 528, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="#fff" stroke="var(--ink)" stroke-dasharray="3,3"/>', "one measured run, then gone"),
        ("lg-route", 14, col[2], 528, f'<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(90,125,154,.06)" stroke="{SLATE}" stroke-dasharray="7,3,1.5,3"/>', "lab 18 trial route"),
        ("lg-later", 21, col[3], 528, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="none" stroke="var(--muted)" stroke-dasharray="1.5,3"/>', "planned, gated (ROADMAP)"),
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
    return dict(phase="Phase 5", title="Phase 5 · a local model behind the same port",
                steps=steps, info=info, summary=SUMMARY, glossary=term_data(all_terms),
                lessons=lessons("0028", "0029", "0030", "0031"))


CSS = P1.CSS

REC = Path(__file__).resolve().parent.parent / "recordings" / "p5.json"

# Lesson values the recording reports differently. The live runs need the GPU, so the recorder repeats
# only the offline runs: tests, and lab 16's live gate on the committed series files. A test prints its
# name, not the numbers it checks, so most box numbers are checked but not printed. One differs: lesson
# 0031's 60 s watch ran once by hand, and the deadline probe watches 5 s.
DIFFS = [
    dict(step=19, run="18deadline", what="How long the open request was watched",
         needle="its request stayed open for the 60 s watched. The abort", lesson="60 s, watched once by hand",
         src="0031", pattern=r"model request open (\d+)ms$",
         fmt="5 s in the probe test, which then stops the CLI; the whole test took {} ms"),
]
for _d in DIFFS:
    _d["map"] = lessons(_d["src"])[0]["map"]

SHORT_LABELS = {
    "17test": "17 · pnpm test", "17fixtures": "17 · fixtures test", "17evidence": "17 · live-evidence test",
    "16livegate": "16 · live-gate · series 3", "16livepromote": "16 · live-gate --promote",
    "18offline": "18 · offline benchmark test", "18wire": "18 · wire-proxy test", "18settings": "18 · sdk-settings test",
    "18gate": "16 · live-gate · SDK series", "18evidence": "18 · live-evidence test",
    "18park": "18 · park probe", "18deadline": "18 · deadline probe", "18adr": "18 · ADR 0006 test",
}

T = r"^ ✓ tests/\S+ > .* > .*?"   # one vitest test, verbose reporter; the phrase may sit anywhere in its name
HANDOFF_P5 = [  # (source, regex on the recorded line, from lane, to lane, label template)
    ("client", T + r"(plain|tool-ask|tool-answer|unauthorized) gives the recorded result", "SVC", "HRM", "{0} · recorded result"),
    ("client", T + r"cancelled: an abort", "HRM", "SVC", "abort · no partial text"),
    ("client", T + r"sends the same request body", "HRM", "SVC", "same request body as live"),
    ("client", T + r"answers the recorded request and refuses a changed one", "SVC", "HRM", "replay refuses a changed call"),
    ("client", T + r"every series ran the frozen benchmark", "RDR", "RDR", "frozen benchmark, pinned profile"),
    ("client", T + r"series 2 and 3 pass", "RDR", "RDR", "series 2 and 3 pass ADR 0005"),
    ("client", T + r"the committed live baseline is that rule", "RDR", "RDR", "committed baseline is the rule"),
    ("client", T + r"a series with a new failing grader in two runs is refused", "RDR", "OPR", "new failing grader refused"),
    ("client", T + r"fails Qwen's reply", "RDR", "RDR", "reports_tool_output fails Qwen"),
    ("client", T + r"earns lab 12's grades", "SVC", "HRM", "CLI earns lab 12's grades"),
    ("client", T + r"forwards a chat call byte for byte", "SVC", "SVC", "proxy forwards, lab 17 judges"),
    ("client", T + r"forwards a broken stream unchanged", "SVC", "SVC", "broken stream · protocol failure"),
    ("client", T + r"turns off what the CLI would do unasked", "HRM", "SVC", "settings turn defaults off"),
    ("client", T + r"refuses to run when the CLI offers", "HRM", "SVC", "foreign tool refused"),
    ("client", T + r"the live gate refuses the series", "RDR", "OPR", "live gate refuses SDK series"),
    ("client", T + r"about 870 input tokens", "RDR", "RDR", "first call · about 870 tokens in"),
    ("client", T + r"over its 2,000-token ceiling", "RDR", "RDR", "grounded-audit over 2,000 tokens"),
    ("client", T + r"about twice lab 12's tokens", "RDR", "RDR", "SDK · about twice the tokens"),
    ("client", T + r"ends retry_later", "HRM", "OPR", "held call · retry_later"),
    ("client", T + r"session file, with the call cancelled", "SVC", "HRM", "session file · call cancelled"),
    ("client", T + r"does not run the held tool", "OPR", "SVC", "resume · tool not run"),
    ("client", T + r"continueLastTurn\(\) refuses", "OPR", "SVC", "continueLastTurn refused"),
    ("client", T + r"ends the Hermes job on time", "HRM", "OPR", "job ends on time, CLI runs on"),
    ("client", T + r"lab 12's loop passes in all three", "RDR", "RDR", "lab 12 loop · 3 series pass"),
    ("client", T + r"the SDK loop's live series .* is refused", "RDR", "OPR", "SDK series refused"),
    ("client", r"^ ✓ tests/(\S+) \((\d+) tests\)", "RDR", "RDR", "{0} · {1} tests"),
    ("client", r"^PASSED live gate", "RDR", "OPR", "live gate passed"),
    ("client", r"^REFUSED: (\w+):([\w-]+)", "RDR", "OPR", "refused · {0} in {1}"),
    ("client", r"^PROMOTED live baseline", "RDR", "OPR", "live baseline promoted"),
]
VIEWS = dict(
    labs=["16", "17", "18"], lab_dirs=["17-local-gateway", "18-agent-sdk"],
    lab_first_lesson={"16": "0025", "17": "0028", "18": "0030"}, last_lesson="0031",
    done_grep="Ship lesson 0031",               # def8ad7, lesson 0031 and ADR 0006
    class_per_lab=True, class_min_lesson="0028",  # lab 16's live-baseline.ts types; its older types are on Phase 4's page
    module_date_by_path=True,
    module_foreign=True,                        # labs 17 and 18 import labs 07, 12, 16 and 17
    timeline_skip=1,                            # step 1 recaps Phase 4
    class_columns=[["17 · openai-compat-gateway.ts", "17 · wire-recorder.ts"],
                   ["17 · recording-gateway.ts", "17 · gpu-meter.ts"],
                   ["16 · live-baseline.ts"],
                   ["18 · sdk-loop.ts", "18 · wire-proxy.ts"]],
    phase_i=5,
    # data-flow node -> the high-level card whose step it shares
    flow_cards={"RDR1": "bench", "HRM1": "spec", "SVC2": "mcp", "HRM3": "ev", "SVC4": "chip-oai", "HRM5": "gate",
                "OPR5": "queue", "HRM6": "land", "RDR6": "bench"},
    flow_steps={"RDR6": 13},                    # the live gate joins the benchmark bar at step 13
    flow_arrow_cards={},
    old_flow=[(views.DF.SVC4, 2), (views.DF.RDR6_4, 12)],   # Phase 4's nodes, until the new ones replace them
    flow_overrides={},
    flow_label_right={("SVC4", "HRM5")},       # LIVE REPLY would cross its own vertical segment
    handoff=HANDOFF_P5,
    lanename={"OPR": "operator", "HRM": "Hermes", "SVC": "model or evidence", "RDR": "reader or bench"},
    phase="Phase 5",
)


def page():
    data = json.dumps(data_blob(), ensure_ascii=False).replace("</", "<\\/")
    svg = build_svg()
    rec = dock.load(REC)
    diffs = dock.resolve_diffs(rec, DIFFS, svg + data)
    labels = {r["id"]: dock._label(r) for r in rec["runs"]} | SHORT_LABELS   # test runs share one command shape
    runs_blob = dock.blob(rec, len(STEPS), diffs, labels)
    dockdata = dock.data_tag(runs_blob)
    vsvgs, viewdata, vs = views.build(STEPS, INFO, runs_blob, VIEWS)
    left = ", ".join(f'<code>{x["label"]}</code> (lesson {x["lesson"]})' for x in vs["left_out"]) or "none"
    nrun = len(rec["runs"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Phase 5, built step by step · Hermes lab high-level diagram</title>
<meta name="claude:search" content="Animated high-level diagram of Phase 5 of the Hermes SDK lab, built in 21 steps, with a one-minute summary, a step list, selectable cards, Graphify evidence and wiki links.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}{dock.CSS}{views.CSS}{embed.CSS}
</style>
</head>
<body class="jv">
<div class="app">
<main>
<div><p class="eyebrow">High-level · Labs 17–18 · built in {len(STEPS)} steps</p>
<h1>Phase 5 · a local model behind the same port</h1>
<p class="lede">The diagram starts from Phase 4's last picture and builds in the order the lessons did. Each step adds or changes one group of symbols. A dashed box shows one measured run and disappears at the next step. At steps with a recorded run, the dock under the diagram replays the real output of that run.</p></div>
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
<p>Layout follows <code>highlevel-generator/highlevel.py</code>, Phase 5. This version adds three adapter markers under the port and a profile tag under llama-server. It also adds an ADR 0006 tag on the workflow graph bar and one dotted Phase 6 outline on the benchmark bar. Phase 6 gets no box in the loop: no Phase 6 lesson has shipped, and ROADMAP.md opens that phase only on benchmark evidence. The lab 18 route appears from step 14 to step 19 and is gone at step 20, because ADR 0006 keeps every job in the lab 12 loop. Steps 5, 6, 7, 8, 12, 13, 16, 17, 18 and 19 show one measured run each.</p>
<p>One precision change: the task source names <code>tasks/benchmark-v1.json</code>, the one file both live runners read (in lab 16), where <code>highlevel.py</code> writes <code>tasks/*.json</code>. The other Phase 5 labels in <code>highlevel.py</code> were checked against the lab source and found correct. Step 1 draws the last picture of <code>animated_p4.py</code>, faded where Phase 5 changes it. There, the spec source names <code>specs/*.json</code> and lab 16's <code>tasks/*.json</code>, and the seeded fake marker hangs under the port. The TaskSpec and queue subtitles follow <code>highlevel.py</code>, so they differ in wording from the Phase 4 page.</p>
<p>Evidence comes from <code>graphify-out/graph.json</code> at the repo root. Only EXTRACTED edges are cited, and the build fails if one is missing. Term definitions are read from <code>wiki/terms/</code> when the page is built. Measured numbers come from the lesson maps for lessons 0028 to 0031 and the READMEs of labs 17 and 18. Code links open in VS Code at the cited line. Generator: <code>highlevel-generator/animated_p5.py</code>.</p>
<p>The dock replays output that <code>recorder/record_p5.py</code> captured on {rec["meta"]["recorded_at"][:10]}, at commit <code>{rec["meta"]["git_head"]}</code>. Each run used a copy of <code>hermes-sdk-lab</code>. Lines keep their recorded timing. The path of the copy is shown as <code>hermes-sdk-lab</code>.</p>
<p>The live series need llama-server on the GPU, so no live run was repeated. The {nrun} recorded runs are the offline ones. Lab 16's live gate reads the committed series files of labs 17 and 18. The lab 17 tests replay the five fixtures through the adapter. The lab 18 tests start the real Qwen Code CLI against a local scripted server.</p>
<p>A test prints its name, not the numbers it checks. So most numbers in the dashed boxes are checked by a passing test, but they do not appear on screen. One red line marks a difference: lesson 0031 watched the open request for 60 s once by hand, and the probe test watches 5 s.</p>
<p>The tabs above the diagram switch to three more views on the same steps. The class view draws {vs["classes"]} types from the graph, with {vs["cedges"]} EXTRACTED edges between them, grouped by lab and file. Lab 16's older types are on the Phase 4 page. Its two live-baseline types arrived in Phase 5, so they appear here.</p>
<p>A type appears at the first step that cites it, or else at the first step of the lesson whose commit first declared it. Types declared after Phase 5: {left}.</p>
<p>The module view shows {vs["modules"]} modules and packages with the imports at commit <code>{vs["done"]["commit"]}</code>, which completed Phase 5. Dashed grey boxes are modules from earlier labs that labs 17 and 18 import. A dashed import carries types only.</p>
<p>The data-flow view takes its nodes from <code>dataflow-generator/dataflow.py</code>. The Phase 4 model node and grading node stay until steps 3 and 13 replace them. Green arrows on the right replay the recorded run. Each arrow comes from one recorded line, matched by a pattern in <code>highlevel-generator/animated_p5.py</code>. The recording yields {vs["handoffs"]} such handoffs.</p>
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
<script>{P1.JS}{dock.JS}{views.JS}{embed.JS}</script>
</body>
</html>
"""


def narrative_md():
    out = ["# Phase 5, built step by step", "", "## One-minute summary", ""]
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
    used = set(__import__("re").findall(r'data-info="([^"]+)"', svg))
    assert used == set(INFO), f"INFO and SVG keys differ: {sorted(used ^ set(INFO))}"
    Path(sys.argv[1]).write_text(page())
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(narrative_md())
    print("written", sys.argv[1], f"({len(STEPS)} steps, {len(INFO)} selectable items)")
