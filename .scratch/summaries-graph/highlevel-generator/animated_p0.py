"""Phase 0 of the high-level lab diagram, rebuilt as a 15-step animated sequence.

Every step adds or changes one group of symbols. Each step states what appears, why it sits
where it does, and why it appears at that point in the order. Evidence comes from two places:
  - the repo-root Graphify graph (graphify-out/graph.json): only EXTRACTED edges are cited,
    and the build fails if a cited edge or node is missing;
  - the wiki (wiki/terms/*.md, wiki/lessons/*.md): term definitions are read at build time,
    and the build fails if a cited term note is missing.
Layout reuses highlevel.py's grid, so the finished picture matches the static Phase 0 diagram
plus the six responsibility markers, the two parse outcomes and the Phase 1 outlines.

Usage: python3 animated_p0.py <out.html> [<narrative.md>]
"""
import json
import re
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wikinotes  # noqa: E402  (wiki notes drawn in the side panel)
import dock  # noqa: E402  (terminal dock: recorded runs, lesson-vs-recording notes)
import views  # noqa: E402  (class, module and data-flow views on the same steps)
import embed  # noqa: E402  (embed mode: one component, controlled by the meta page)
import links  # noqa: E402  (where links point: GitHub when published, local paths with HL_LINKS=local)

ROOT = Path(__file__).resolve().parents[3]          # /home/jozsef/Code/TS
REL = "../../"                                      # page sits in .scratch/summaries-graph/
GRAPH = json.loads((ROOT / "graphify-out/graph.json").read_text())

# ------------------------------------------------------------------ grid (from highlevel.py)
W, H = 1000, 500
CHEV = ["SOURCES", "ADMIT", "CALL", "DECIDE", "RECORD"]
XB = [0, 192, 384, 576, 768, 964]
SRC_X, SRC_W = 8, 176
NW, NH = 152, 64
ROWS = [120, 208, 296]
BAND = ["#2d3142", "#3d4460"]
MONO_8 = 4.85


def cx(c): return (XB[c] + XB[c + 1]) / 2
def nx(c): return cx(c) - NW / 2


# ------------------------------------------------------------------ evidence lookups
NODES = {n["id"]: n for n in GRAPH["nodes"]}


def find_node(label, file_part=""):
    hits = [n for n in GRAPH["nodes"] if n["label"].startswith(label) and file_part in (n.get("source_file") or "")]
    assert hits, f"graph node not found: {label!r} in {file_part!r}"
    return hits[0]


def find_edge(a, rel, b):
    for e in GRAPH["links"]:
        if e["confidence"] != "EXTRACTED" or e["relation"] != rel:
            continue
        if NODES[e["source"]]["label"].startswith(a) and NODES[e["target"]]["label"].startswith(b):
            return e
    raise AssertionError(f"EXTRACTED edge not found: {a!r} -{rel}-> {b!r}")


def src_href(path, loc):
    m = re.match(r"L(\d+)", loc or "")
    if m and re.search(r"\.(ts|json)$", path):
        return links.source_href(path, m.group(1))
    return links.repo_href(path)


def ev_node(label, file_part=""):
    n = find_node(label, file_part)
    return dict(kind="node", label=n["label"], file=n["source_file"], loc=n.get("source_location") or "",
                href=src_href(n["source_file"], n.get("source_location")), id=n["id"])


def ev_edge(a, rel, b):
    e = find_edge(a, rel, b)
    return dict(kind="edge", a=NODES[e["source"]]["label"], rel=rel, b=NODES[e["target"]]["label"],
                file=e.get("source_file") or "", loc=e.get("source_location") or "",
                href=links.repo_href(e.get("source_file") or ""))


# ------------------------------------------------------------------ wiki lookups
def wiki_term(slug):
    p = ROOT / "wiki/terms" / f"{slug}.md"
    assert p.exists(), f"wiki term missing: {slug}"
    text = p.read_text()
    fm, body = text.split("---", 2)[1], text.split("---", 2)[2]
    name = re.search(r"^term:\s*(.+)$", fm, re.M).group(1).strip()
    lesson = (re.search(r'^lesson:\s*"?(\w+)"?', fm, re.M) or [None, ""])[1]
    status = (re.search(r"^status:\s*(\w+)", fm, re.M) or [None, ""])[1]
    para = next(b for b in re.split(r"\n\s*\n", body) if b.strip() and not b.strip().startswith("#"))
    para = " ".join(para.split())
    sents = re.split(r"(?<=[.!?])\s+", para)
    d = " ".join(sents[:2])
    d = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", d)
    d = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).replace("-", " "), d)
    d = escape(d)
    d = re.sub(r"`([^`]+)`", r"<code>\1</code>", d).replace("**", "")
    return dict(slug=slug, name=name, lesson=lesson, status=status, def_=d,
                href=links.repo_href(f"wiki/terms/{slug}.md"), obs=f"wiki/terms/{slug}")


LINKMODE = wikinotes.LINKMODE


def wiki_tag():
    return wikinotes.data_tag(ROOT, REL)


LESSONS = {
    "0001": ("Trace one request, API vs SDK", "lessons/0001-trace-one-request-api-vs-sdk.html", "wiki/lessons/lesson-0001-trace-one-request.md"),
    "0002": ("Raw HTTP against a mock", "lessons/0002-raw-http-against-a-mock.html", "wiki/lessons/lesson-0002-raw-http-against-a-mock.md"),
    "0003": ("The SDK absorbs the six", "lessons/0003-the-sdk-absorbs-the-six.html", "wiki/lessons/lesson-0003-the-sdk-absorbs-the-six.md"),
    "0004": ("The response becomes a process", "lessons/0004-the-response-becomes-a-process.html", "wiki/lessons/lesson-0004-the-response-becomes-a-process.md"),
    "0005": ("Validate the boundary", "lessons/0005-validate-the-boundary.html", "wiki/lessons/lesson-0005-validate-the-boundary.md"),
}
for k, (_, l, m) in LESSONS.items():
    assert (ROOT / l).exists() and (ROOT / m).exists(), f"lesson {k} files missing"


def lessons(*ks):
    return [dict(n=k, title=LESSONS[k][0], href=links.repo_href(LESSONS[k][1]), map=links.repo_href(LESSONS[k][2]), obs=LESSONS[k][2][:-3]) for k in ks]


LAB_P0 = "hermes-sdk-lab/0"
# ------------------------------------------------------------------ the 15 steps
STEPS = [
    dict(t="The five stage columns", lab="layout",
         what="A band of five stages runs across the top: sources, admit, call, decide and record.",
         where="It spans the top edge. Each column under it holds the boxes of one stage.",
         why="It comes first because all six phase diagrams use the same five columns. A box's column tells its job before you read its name.",
         ev=[], terms=[], les=[]),
    dict(t="Two zones: outside, and your code", lab="lesson 0001",
         what="A dashed zone on the left holds what the lab does not own. A solid zone holds the lab's client code.",
         where="The dashed zone fills the sources column. The solid zone covers the four stage columns.",
         why="Lesson 0001 splits a model call into API rules and client chores. The zones draw that split before any box exists.",
         ev=[ev_node("API rules on the wire", "lessons/0001"), ev_node("SDK chores without changing API rules", "lessons/0001")],
         terms=["api", "sdk"], les=["0001"]),
    dict(t="The mock server comes first", lab="lab 01",
         what="A source card appears for mock-server.ts, a local stand-in for the Messages API on port 8787.",
         where="It sits in the sources column, top row. Phase 5 puts llama-server in the same slot.",
         why="The lab makes no live API calls, so the stand-in must exist before any client. Lesson 0002 builds it first.",
         ev=[ev_edge("Lab 01 — Raw HTTP against a mock", "references", "Lesson 0002"),
             ev_node("handle()", LAB_P0 + "1-raw-http/src/mock-server.ts")],
         terms=["test-double"], les=["0002"]),
    dict(t="A client that calls with raw fetch", lab="lab 01",
         what="The model client card appears in its lab 01 form: one fetch call, written by hand.",
         where="It sits in the call column, top row. The admit column stays empty, because no task spec exists until lab 06.",
         why="A hand-written request shows every API rule with nothing hidden. Each later lab changes this one card.",
         ev=[ev_node("main()", LAB_P0 + "1-raw-http/src/client.ts"), ev_node("MessageResponse", LAB_P0 + "1-raw-http/src/client.ts")],
         terms=["request-and-response-shape"], les=["0001", "0002"]),
    dict(t="The wire between them", lab="lab 01",
         what="An arrow joins the mock to the client, labelled POST /v1/messages. The legend gets its first entry.",
         where="It runs along the top row and crosses from the outside zone into client code.",
         why="The arrow can only appear once both ends exist. The client reads ANTHROPIC_BASE_URL to choose its target. The arrow points inward, the way the reply travels.",
         ev=[ev_edge("Base-URL seam", "references", "Mock Messages API"), ev_node("Configurable base URL", "lessons/0002")],
         terms=["base-url"], les=["0002"]),
    dict(t="Six responsibilities, all by hand", lab="lab 01",
         what="Six hollow markers appear under the client. They stand for endpoint, key, version header, body shape, errors and cancellation.",
         where="They sit under the client card, because each one is a line of client code.",
         why="Lab 01 breaks the request six ways, and each break fails in view. A hollow marker means your own code does the work.",
         ev=[ev_edge("Lesson 0002 — Run the Raw Request", "references", "Six model-call responsibilities")],
         terms=["cancellation", "request-and-response-shape"], les=["0001", "0002"]),
    dict(t="The SDK takes over the chores", lab="lab 02",
         what="The client card changes to the Anthropic SDK. All six markers fill.",
         where="The card keeps its slot. The mock card does not change at all.",
         why="Lab 02 sends the same request through the SDK. The body is the same 102 bytes, so the mock cannot tell the two clients apart.",
         ev=[ev_edge("Lab 01 — Raw HTTP against a mock", "references", "Lab 02 — Official SDK"),
             ev_edge("Configurable base URL", "rationale_for", "Lab 02 — Official SDK"),
             ev_node("client", LAB_P0 + "2-model-client-sdk/src/client.ts")],
         terms=["sdk", "api-client", "request-options", "declaration-file"], les=["0003"]),
    dict(t="Retries, measured", lab="lab 02",
         what="Three requests travel the wire. Each one gets a 429 with retry-after: 5.",
         where="The requests run along the wire. The fifth marker pulses, because retry is now SDK work.",
         why="It follows the SDK swap, because only the SDK obeys retry-after. It waited 10.1 seconds over three attempts, then threw one RateLimitError.",
         ev=[ev_node("Typed errors, retry-after and exponential backoff", "lessons/0003"),
             ev_node("SDK retry, timeout and user-abort behavior", LAB_P0 + "2-model-client-sdk/README.md")],
         terms=["retry-with-backoff", "typed-error"], les=["0003"]),
    dict(t="The reply becomes a stream", lab="lab 03",
         what="The wire starts to move. The mock now answers with server-sent events, and the client uses MessageStream.",
         where="The wire and both card subtitles change. No card is added.",
         why="Lab 03 adds one field, stream: true. Thirteen events cross in about 1.4 seconds. Put together, they equal the lab 02 reply.",
         ev=[ev_edge("Lab 03 — Streaming and cancellation", "references", "Mock Messages API"),
             ev_edge("Lesson 0003 — The SDK Absorbs", "references", "Lab 03"),
             ev_node("Server-sent events on one held-open response", "lessons/0004"),
             ev_node("streamMessage()", LAB_P0 + "1-raw-http/src/mock-server.ts")],
         terms=["server-sent-events", "async-iterator", "delta", "message-stream"], les=["0004"]),
    dict(t="Abort in the middle", lab="lab 03",
         what="A cut appears on the wire at 700 ms. The client keeps 41 of 164 characters.",
         where="The cut lands on the moving wire, between two events.",
         why="It needs the stream from step 9, because cancellation now has a target inside one reply. The last six deltas are never sent, so they are never billed. Step S6 (budget enforcement) relies on this later.",
         ev=[ev_edge("Mid-stream abort retains partial", "rationale_for", "Spec-driven call cap"),
             ev_node("partC_abortMidStream()", LAB_P0 + "3-streaming-and-cancellation/src/client.ts")],
         terms=["cancellation"], les=["0004"]),
    dict(t="A healthy 200 with a wrong body", lab="lab 04",
         what="A dashed path runs from the client to a ledger that reads \"1142\". It disappears at the next step.",
         where="It crosses the empty decide and record columns, because no box stands there to stop it.",
         why="The defect has to be seen before its fix. Lab 04's drift reply breaks the types, and the as assertion checks nothing. The ledger adds 11 + \"42\".",
         ev=[ev_edge("SDK response types remain assertions", "references", "Type erasure and response type assertion"),
             ev_edge("Lesson 0005 — Validate the Boundary", "references", "Type erasure and response type assertion"),
             ev_node("partA_theAssertion()", LAB_P0 + "4-validate-the-boundary/src/client.ts")],
         terms=["type-assertion", "type-erasure"], les=["0001", "0005"]),
    dict(t="MessageSchema, the focal box", lab="lab 04",
         what="The MessageSchema card appears in the accent colour. The legend names it as the focal box.",
         where="It sits in the decide column, top row, where the dashed path crossed.",
         why="The parse decides whether a reply may go further. The SDK never takes this check over, so it is the focus of Phase 0.",
         ev=[ev_edge("Runtime validation at model-data boundaries", "references", "Lab 04 — Checked boundary parse"),
             ev_edge("Lab 04 — Checked boundary parse", "references", "Lesson 0005"),
             ev_node("MessageSchema", LAB_P0 + "4-validate-the-boundary/src/client.ts")],
         terms=["zod-schema", "runtime-validation"], les=["0005"]),
    dict(t="The reply goes through the schema", lab="lab 04",
         what="An accent arrow labelled REPLY joins the client to MessageSchema.",
         where="It runs between the call and decide columns.",
         why="It needs both cards in place. Every reply now passes through safeParse before typed code sees it. Accent arrows mark lines that touch the focal box.",
         ev=[ev_node("partB_theParse()", LAB_P0 + "4-validate-the-boundary/src/client.ts"),
             ev_node("JSON boundary between serialized bytes", "lessons/0005")],
         terms=["json-boundary", "safe-parse"], les=["0005"]),
    dict(t="Proof or refusal, as data", lab="lab 04",
         what="Two outcomes appear under the schema: a typed Message, or issues with a path per problem.",
         where="They hang under MessageSchema, in the decide column.",
         why="The parse needs a reply before it has a result. The drift reply gave two issues, at stop_reason and usage.output_tokens. On success the type comes from the schema through z.infer.",
         ev=[ev_edge("Provider failures translated into domain data", "references", "Zod safeParse with issue paths"),
             ev_node("Message", LAB_P0 + "4-validate-the-boundary/src/client.ts"),
             ev_node("partC_theInversion()", LAB_P0 + "4-validate-the-boundary/src/client.ts"),
             ev_node("Schema inference with z.infer", "lessons/0005")],
         terms=["safe-parse", "discriminated-union", "schema-inference"], les=["0005"]),
    dict(t="What Phase 1 fills in", lab="labs 05–07",
         what="Dotted outlines appear for TaskSpec, the supervisor loop, TracePort and a bar for Zod boundary schemas.",
         where="They take the admit column, the loop bar, the record column and a bar under the loop.",
         why="They come last because Phase 0 builds none of them. Lab 05 turns the client card into the ModelGateway port. MessageSchema's rule then covers every boundary.",
         ev=[ev_edge("Lesson 0001 — Trace One Request", "references", "Lab 05 — SDK behind a Hermes-owned port"),
             ev_edge("Lesson 0003 — The SDK Absorbs", "references", "Lab 05")],
         terms=["runtime-validation"], les=["0005"]),
]

SUMMARY = [
    "Phase 0 covers labs 01 to 04. It builds one model call and checks its reply. Nothing runs in a loop yet.",
    "Lab 01 sends a hand-written fetch request to a local mock of the Messages API. Lab 02 sends the same bytes through the Anthropic SDK. "
    "The SDK takes over six chores, such as headers, retries and cancellation. Lab 03 asks for a stream. "
    "One reply now arrives as many events, and an abort can stop it halfway.",
    "Lab 04 shows that a 200 response can carry a wrong body. The SDK's types never check bytes. "
    "A Zod schema therefore parses each reply where it enters the code. "
    "MessageSchema is the focal box, because the application keeps this check in every phase.",
    "Most columns stay empty. Phase 1 fills them with a task spec, a loop, a gate and a trace.",
]

# ------------------------------------------------------------------ card information
PIPS = [
    ("1", "Endpoint", "The path POST /v1/messages, joined to the base URL.", ["base-url"]),
    ("2", "API key", "The x-api-key header. The mock answers 401 without it. The SDK reads the key from apiKey or the environment.", ["api"]),
    ("3", "Version header", "The anthropic-version header. The mock answers 400 without it. The SDK adds it on every request.", ["api"]),
    ("4", "Body shape", "The fields model, max_tokens and messages. Lab 01 finds a typo at runtime. Lab 02 finds it at compile time.", ["request-and-response-shape"]),
    ("5", "Errors and retries", "Typed errors per status family, and retries that obey retry-after. Step 8 measures them.", ["typed-error", "retry-with-backoff"]),
    ("6", "Cancellation", "An AbortSignal passed to the transport. Step 10 uses it to stop a stream halfway.", ["cancellation"]),
]

INFO = {
    "band": dict(t="Stage band", kind="frame", step=1,
                 role="It fixes the five columns that all six phase diagrams share. In Phase 0 only sources, call and decide hold boxes.",
                 ev=[], terms=[], les=[]),
    "zone-out": dict(t="Outside the lab", kind="zone", step=2,
                     role="It holds services the lab talks to but does not own. In Phase 0 that is the mock server. In Phase 2 an MCP server joins it.",
                     ev=STEPS[1]["ev"], terms=["api"], les=["0001"]),
    "zone-client": dict(t="Client code · hermes-sdk-lab", kind="zone", step=2,
                        role="It holds the code each lab writes, one client.ts per lab in folders 01 to 04. Phase 1 renames it the Hermes loop.",
                        ev=STEPS[1]["ev"], terms=["sdk"], les=["0001"]),
    "mock": dict(t="Mock server", kind="source card", step=3,
                 role="It answers as the Messages API would. It checks the key, the version header and the body, then returns a canned reply. "
                      "Scenario headers make it fail on purpose: a rate limit for lab 02 and a drifted body for lab 04.",
                 ev=STEPS[2]["ev"] + [STEPS[8]["ev"][3]], terms=["test-double", "base-url", "server-sent-events"], les=["0002", "0004"]),
    "client": dict(t="Model client", kind="card", step=4,
                   role="It makes the model call, and it changes form in every lab. Lab 01 uses raw fetch, lab 02 the SDK, and lab 03 a stream. "
                        "Lab 04 goes back to fetch and adds the parse. Lab 05 wraps the call in the ModelGateway port.",
                   ev=STEPS[3]["ev"] + [STEPS[6]["ev"][2], ev_node("partB_helper()", LAB_P0 + "3-streaming-and-cancellation/src/client.ts")],
                   terms=["sdk", "api-client", "request-options", "message-stream"], les=["0001", "0002", "0003", "0004"]),
    "wire": dict(t="The wire", kind="edge", step=5,
                 role="It carries the request out and the reply in. The base URL is configuration, so the same client can aim at the mock or the real API. "
                      "From step 9 it carries an event stream.",
                 ev=STEPS[4]["ev"], terms=["base-url", "server-sent-events"], les=["0002", "0004"]),
    "schema": dict(t="MessageSchema", kind="focal card", step=12,
                   role="It parses every reply at the JSON boundary. It returns a typed Message, or a list of issues. "
                        "It is the focal box because the SDK never does this check. Step S1 (the envelope is parsed) reuses the rule.",
                   ev=STEPS[11]["ev"] + STEPS[12]["ev"][:1], terms=["zod-schema", "runtime-validation", "json-boundary", "safe-parse"], les=["0005"]),
    "reply": dict(t="REPLY edge", kind="edge", step=13,
                  role="It carries the parsed JSON, still typed as unknown, into MessageSchema. It is drawn in the accent colour because it touches the focal box.",
                  ev=STEPS[12]["ev"], terms=["json-boundary", "type-erasure"], les=["0005"]),
    "outcomes": dict(t="Two outcomes", kind="annotation", step=14,
                     role="It shows both results of safeParse. A pass gives a Message whose type comes from the schema. A fail gives issues, each with a path.",
                     ev=STEPS[13]["ev"], terms=["safe-parse", "discriminated-union", "schema-inference"], les=["0005"]),
    "drift": dict(t="The drift path", kind="temporary path", step=11,
                  role="It shows a drifted reply passing an as assertion and reaching a ledger. The run spent 53 tokens, but the ledger reads \"1142\". "
                       "It disappears when MessageSchema takes its place.",
                  ev=STEPS[10]["ev"], terms=["type-assertion", "type-erasure", "json-boundary"], les=["0005"]),
    "retry": dict(t="Three attempts", kind="temporary marks", step=8,
                  role="Three requests, each answered with a 429 and retry-after: 5. The SDK waited, retried twice, then threw RateLimitError.",
                  ev=STEPS[7]["ev"], terms=["retry-with-backoff", "typed-error"], les=["0003"]),
    "abort": dict(t="Abort at 700 ms", kind="temporary mark", step=10,
                  role="controller.abort() stops the stream. The SDK throws APIUserAbortError and does not retry. The mock sent two of eight deltas.",
                  ev=STEPS[9]["ev"], terms=["cancellation", "delta"], les=["0004"]),
    "g-spec": dict(t="TaskSpec (Phase 1)", kind="outline", step=15,
                   role="Lab 06 adds a task spec that TaskSpecSchema parses before any model call. It applies Phase 0's parse rule to the job's input.",
                   ev=STEPS[14]["ev"], terms=["zod-schema"], les=["0005"]),
    "g-loop": dict(t="Supervisor loop (Phase 1)", kind="outline", step=15,
                   role="Lab 07's runTask drives every step under step bounds. Phase 0 has no loop, so this bar stays empty.",
                   ev=STEPS[14]["ev"], terms=[], les=[]),
    "g-trace": dict(t="TracePort (Phase 1)", kind="outline", step=15,
                    role="Lab 07 records each step as JSON Lines events. It fills the record column, where the drifted ledger appeared in step 11.",
                    ev=STEPS[14]["ev"], terms=[], les=[]),
    "g-zod": dict(t="Zod boundary schemas (Phase 1)", kind="outline", step=15,
                  role="In Phase 1, Zod parses the spec, the model reply and the trace lines. MessageSchema's single check becomes a rule over the whole loop.",
                  ev=STEPS[14]["ev"], terms=["runtime-validation", "zod-schema"], les=["0005"]),
    "lg-data": dict(t="Legend · data passes", kind="legend", step=5,
                    role="A grey arrow means data moves in the arrow's direction. It arrives with the wire, the first arrow drawn.", ev=[], terms=[], les=[]),
    "lg-hand": dict(t="Legend · written by hand", kind="legend", step=6,
                    role="A hollow marker is a responsibility your own code performs. All six are hollow in lab 01.", ev=[], terms=[], les=["0002"]),
    "lg-sdk": dict(t="Legend · done by the SDK", kind="legend", step=7,
                   role="A filled marker is a responsibility the SDK performs for you. All six fill in lab 02.", ev=[], terms=["sdk"], les=["0003"]),
    "lg-stream": dict(t="Legend · streamed", kind="legend", step=9,
                      role="A moving line carries many events on one held-open response.", ev=[], terms=["server-sent-events"], les=["0004"]),
    "lg-focal": dict(t="Legend · focal box", kind="legend", step=12,
                     role="The accent card is the one idea this phase adds that every later phase keeps.", ev=[], terms=[], les=[]),
    "lg-accent": dict(t="Legend · touches the focal box", kind="legend", step=13,
                      role="An accent arrow starts or ends at the focal box.", ev=[], terms=[], les=[]),
    "lg-later": dict(t="Legend · arrives later", kind="legend", step=15,
                     role="A dotted outline marks a slot a later phase fills. Nothing in Phase 0 runs there.", ev=[], terms=[], les=[]),
}
for i, (num, name, text, terms) in enumerate(PIPS):
    INFO[f"pip{num}"] = dict(t=f"Responsibility {num} · {name}", kind="marker", step=6,
                             role=text + " Hollow in lab 01, filled from lab 02.",
                             ev=STEPS[5]["ev"], terms=terms, les=["0001", "0002", "0003"])

# ------------------------------------------------------------------ SVG
def g(key, frm, to=None, info=None, cls="", extra=""):
    a = f' data-from="{frm}"' + (f' data-to="{to}"' if to else "") + (f' data-info="{info}"' if info else "")
    return f'<g class="el {cls}"{a}{extra}>', "</g>"


def card(x, y, w, h, role, name, s1, s2, focal=False):
    fill, stroke, tcol = ("rgba(191,69,32,.08)", "var(--accent)", "var(--accent)") if focal else ("#fff", "rgba(45,49,66,.25)", "var(--ink)")
    rw = len(role) * 4.6 + 10
    return (f'<rect class="hit" x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{1.2 if focal else 1}"/>'
            f'<rect x="{x + 8:.0f}" y="{y + 6}" width="{rw:.0f}" height="12" rx="2" fill="none" stroke="{stroke if focal else "var(--muted)"}" stroke-width=".8"/>'
            f'<text class="role" x="{x + 8 + rw / 2:.0f}" y="{y + 15}" text-anchor="middle" fill="{stroke if focal else "var(--muted)"}">{role}</text>'
            f'<text class="name" x="{x + w / 2:.0f}" y="{y + 36}" text-anchor="middle" fill="{tcol}">{escape(name)}</text>'
            + (f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 48}" text-anchor="middle">{escape(s1)}</text>' if s1 else "")
            + (f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 58}" text-anchor="middle">{escape(s2)}</text>' if s2 else ""))


def ghost(x, y, w, h, name, sub):
    return (f'<rect class="hit" x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="6" fill="rgba(245,245,245,.6)" stroke="var(--muted)" '
            f'stroke-width=".9" stroke-dasharray="1.5,3"/>'
            f'<text class="ghost-n" x="{x + w / 2:.0f}" y="{y + h / 2 - 1:.0f}" text-anchor="middle">{escape(name)}</text>'
            f'<text class="sub" x="{x + w / 2:.0f}" y="{y + h / 2 + 11:.0f}" text-anchor="middle">{escape(sub)}</text>')


def sub_variants(x, y, w, variants):
    out = []
    for frm, to, s1, s2 in variants:
        o, c = g(None, frm, to, cls="txt")
        out.append(o + f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 48}" text-anchor="middle">{escape(s1)}</text>'
                   f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 58}" text-anchor="middle">{escape(s2)}</text>' + c)
    return "".join(out)


def label(x, y, text, color="var(--muted)", anchor="middle"):
    tw = len(text) * MONO_8
    x0 = x - tw / 2 if anchor == "middle" else x
    return (f'<rect x="{x0 - 3:.0f}" y="{y - 8}" width="{tw + 6:.0f}" height="11" fill="var(--paper)"/>'
            f'<text class="arrow-label" x="{x:.0f}" y="{y}" text-anchor="{anchor}" fill="{color}">{escape(text)}</text>')


def build_svg():
    o = [f'<svg id="dia" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="p0t p0d">',
         '<title id="p0t">Phase 0 · a client and a schema, no loop yet</title>',
         '<desc id="p0d">High-level diagram of labs 01 to 04, built in 15 steps: a mock server, a model client that changes form in each lab, '
         'six responsibilities, and MessageSchema, which parses every reply.</desc>',
         '<defs>'
         '<marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
         '<marker id="ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
         '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern>'
         '<path id="reqpath" d="M404 136 H184"/>'
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots)" opacity=".55"/>']

    # 1 · band
    s, e = g("band", 1, info="band", cls="pop")
    o.append(s)
    for i, name in enumerate(CHEV):
        x0, x1 = XB[i], XB[i + 1]
        if i == 0:
            pts = f"{x0},4 {x1 - 12},4 {x1},18 {x1 - 12},32 {x0},32"
        elif i == len(CHEV) - 1:
            pts = f"{x0},4 {XB[5]},4 {XB[5]},32 {x0},32 {x0 + 12},18"
        else:
            pts = f"{x0},4 {x1 - 12},4 {x1},18 {x1 - 12},32 {x0},32 {x0 + 12},18"
        o.append(f'<polygon class="hit" points="{pts}" fill="{BAND[i % 2]}" style="--d:{i * 90}ms"/>'
                 f'<text class="band" x="{cx(i):.0f}" y="21" text-anchor="middle">{name}</text>')
    o.append(e)

    # 2 · zones
    s, e = g("zone-out", 2, info="zone-out")
    o.append(s + '<rect class="hit" x="4" y="40" width="184" height="336" rx="6" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.20)" '
             'stroke-width=".8" stroke-dasharray="6,3"/><text class="eyebrow-t" x="16" y="58">OUTSIDE THE LAB</text>' + e)
    s, e = g("zone-client", 2, info="zone-client")
    o.append(s + '<rect class="hit" x="196" y="40" width="768" height="336" rx="8" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.18)" '
             'stroke-width="1.2"/><text class="eyebrow-t" x="212" y="370">CLIENT CODE · hermes-sdk-lab</text>' + e)

    # 15 · ghosts (under everything else in the zone)
    for key, args in [("g-loop", (208, 52, 744, 44, "Supervisor loop", "runTask · lab 07")),
                      ("g-spec", (nx(1), ROWS[1], NW, NH, "TaskSpec", "TaskSpecSchema · lab 06")),
                      ("g-trace", (nx(4), ROWS[0], NW, NH, "TracePort", "JSON Lines events · lab 07")),
                      ("g-zod", (4, 388, 960, 40, "Zod boundary schemas", "spec · model reply · trace lines · Phase 1"))]:
        s, e = g(key, 15, info=key, cls="pop")
        o.append(s + ghost(*args) + e)

    # 5 / 9 · wire
    s, e = g("wire", 5, info="wire", cls="draw")
    o.append(s + f'<path class="hit-line" d="M184 136 H404" stroke="transparent" stroke-width="14" fill="none"/>'
             f'<path class="ln" pathLength="1" d="M184 136 H404" fill="none" stroke="var(--muted)" stroke-width="1" marker-end="url(#ar)"/>' + e)
    s, e = g(None, 9, cls="flow")
    o.append(s + '<path d="M184 136 H398" fill="none" stroke="var(--ink)" stroke-width="2" stroke-dasharray="2,7" class="flowline"/>' + e)
    s, e = g(None, 5, 8, cls="txt")
    o.append(s + label(294, 129, "POST /v1/messages") + e)
    s, e = g(None, 9, cls="txt")
    o.append(s + label(294, 129, "stream: true · SSE") + e)

    # 3 · mock
    s, e = g("mock", 3, info="mock", cls="pop")
    o.append(s + card(SRC_X, ROWS[0], SRC_W, NH, "EXT", "Mock server", "", "") + e)
    o.append(sub_variants(SRC_X, ROWS[0], SRC_W, [(3, 8, "mock-server.ts · lab 01", "HTTP · JSON · :8787"),
                                                   (9, None, "mock-server.ts · lab 01", "HTTP · server-sent events")]))

    # 4 · client
    s, e = g("client", 4, info="client", cls="pop")
    o.append(s + card(nx(2), ROWS[0], NW, NH, "CLIENT", "Model client", "", "") + e)
    o.append(sub_variants(nx(2), ROWS[0], NW, [(4, 6, "raw fetch · client.ts", "written by hand · lab 01"),
                                               (7, 8, "@anthropic-ai/sdk", "messages.create · lab 02"),
                                               (9, 10, "messages.stream", "MessageStream · lab 03"),
                                               (11, 11, "raw fetch · as Message", "no check · lab 04"),
                                               (12, None, "fetch → Anthropic SDK", "streamed events · labs 01–04")]))

    # 6 / 7 · pips
    for i, (num, name, _, _) in enumerate(PIPS):
        px = cx(2) + (i - 2.5) * 24
        s, e = g(f"pip{num}", 6, info=f"pip{num}", cls="pop pip", extra=f' data-cls="7:filled" style="--d:{i * 80}ms"')
        o.append(s + f'<circle class="hit" cx="{px:.0f}" cy="200" r="8"/>'
                 f'<text class="pipn" x="{px:.0f}" y="203" text-anchor="middle">{num}</text>' + e)
    s, e = g(None, 6, cls="txt")
    o.append(s + f'<text class="eyebrow-t" x="{cx(2):.0f}" y="222" text-anchor="middle">SIX RESPONSIBILITIES</text>' + e)

    # 8 · retry (temporary)
    s, e = g("retry", 8, 8, info="retry", cls="tmp")
    o.append(s + "".join(f'<circle r="3.5" fill="var(--ink)" opacity="0"><animateMotion begin="indefinite" dur="0.9s" fill="freeze" '
                         f'data-delay="{k * 1100}"><mpath href="#reqpath"/></animateMotion>'
                         f'<set attributeName="opacity" to="1" begin="indefinite" data-delay="{k * 1100}"/></circle>' for k in range(3))
             + label(294, 152, "3 attempts · 429 · retry-after: 5")
             + label(SRC_X + 4, 112, "x-mock-scenario: rate-limit", anchor="start")
             + label(cx(2), 112, "10.1 s → RateLimitError") + e)

    # 10 · abort (temporary)
    s, e = g("abort", 10, 10, info="abort", cls="tmp")
    o.append(s + '<rect x="276" y="124" width="22" height="24" fill="var(--paper)"/>'
                 '<path d="M280 146 L288 126 M288 146 L296 126" stroke="var(--ink)" stroke-width="1.6"/>'
             + label(294, 160, "abort · 700 ms") + label(294, 172, "41 of 164 chars kept") + e)

    # 11 · drift (temporary)
    s, e = g("drift", 11, 11, info="drift", cls="tmp draw")
    o.append(s + label(SRC_X + 4, 112, "x-mock-scenario: drift", anchor="start")
             + '<path class="ln" pathLength="1" d="M556 152 H788" fill="none" stroke="var(--muted)" stroke-width="1" stroke-dasharray="5,4" marker-end="url(#ar)"/>'
             + label(672, 145, "as Message · checks nothing")
             + f'<rect class="hit" x="{nx(4):.0f}" y="{ROWS[0]}" width="{NW}" height="{NH}" rx="6" fill="#fff" stroke="var(--ink)" stroke-dasharray="3,3"/>'
             f'<text class="name" x="{cx(4):.0f}" y="{ROWS[0] + 22}" text-anchor="middle">ledger</text>'
             f'<text class="sub" x="{cx(4):.0f}" y="{ROWS[0] + 38}" text-anchor="middle">11 + "42" = "1142"</text>'
             f'<text class="sub" x="{cx(4):.0f}" y="{ROWS[0] + 50}" text-anchor="middle">over 1000? true · spent 53</text>' + e)

    # 12 · schema
    s, e = g("schema", 12, info="schema", cls="pop")
    o.append(s + card(nx(3), ROWS[0], NW, NH, "PARSE", "MessageSchema", "Zod parse of the reply", "lab 04", focal=True) + e)

    # 13 · reply edge
    s, e = g("reply", 13, info="reply", cls="draw")
    o.append(s + f'<path class="hit-line" d="M{nx(2) + NW:.0f} 152 H{nx(3):.0f}" stroke="transparent" stroke-width="14" fill="none"/>'
             f'<path class="ln" pathLength="1" d="M{nx(2) + NW:.0f} 152 H{nx(3):.0f}" fill="none" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>'
             + label(cx(2) + NW / 2 + 20, 145, "REPLY", "var(--accent)") + e)

    # 14 · outcomes
    s, e = g("outcomes", 14, info="outcomes", cls="pop")
    ox, oy = nx(3), 200
    o.append(s + f'<path d="M{cx(3) - 30:.0f} 184 V{oy}" stroke="var(--accent)" stroke-width="1" fill="none"/>'
             f'<path d="M{cx(3) + 30:.0f} 184 V{oy}" stroke="var(--accent)" stroke-width="1" fill="none"/>'
             f'<rect class="hit" x="{ox:.0f}" y="{oy}" width="{NW}" height="56" rx="5" fill="#fff" stroke="rgba(191,69,32,.45)" stroke-width=".8"/>'
             f'<text class="sub strong" x="{ox + 8:.0f}" y="{oy + 14}">success → typed Message</text>'
             f'<text class="sub" x="{ox + 8:.0f}" y="{oy + 25}">z.infer&lt;typeof MessageSchema&gt;</text>'
             f'<text class="sub strong" x="{ox + 8:.0f}" y="{oy + 40}">failure → error.issues</text>'
             f'<text class="sub" x="{ox + 8:.0f}" y="{oy + 51}">2 issues, each with a path</text>' + e)

    # legend: fixed slots, each appears at its step
    o.append('<line x1="4" y1="440" x2="964" y2="440" stroke="rgba(45,49,66,.12)"/><text class="eyebrow-t" x="4" y="462">LEGEND</text>')
    slots = [
        ("lg-data", 5, 72, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--muted)" marker-end="url(#ar)"/>', "data passes"),
        ("lg-hand", 6, 236, 462, '<circle cx="8" cy="-3" r="6" class="pipc"/>', "written by hand"),
        ("lg-sdk", 7, 400, 462, '<circle cx="8" cy="-3" r="6" class="pipc fill"/>', "done by the SDK"),
        ("lg-stream", 9, 564, 462, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--ink)" stroke-width="2" stroke-dasharray="2,7" class="flowline"/>', "streamed: many events"),
        ("lg-focal", 12, 72, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>', "focal: MessageSchema"),
        ("lg-accent", 13, 236, 484, '<line x1="0" y1="-3" x2="28" y2="-3" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#ara)"/>', "touches the focal box"),
        ("lg-later", 15, 400, 484, '<rect x="0" y="-9" width="20" height="10" rx="2" fill="none" stroke="var(--muted)" stroke-dasharray="1.5,3"/>', "arrives in a later phase"),
    ]
    for key, step, x, y, icon, text in slots:
        s, e = g(key, step, info=key, cls="pop legend-item")
        o.append(s + f'<rect class="hit" x="{x - 4}" y="{y - 13}" width="{40 + len(text) * 4.9:.0f}" height="18" fill="transparent"/>'
                 f'<g transform="translate({x} {y})">{icon}</g><text class="legend" x="{x + 36}" y="{y}">{text}</text>' + e)
    o.append("</svg>")
    return "\n".join(o)


# ------------------------------------------------------------------ page
def term_data(slugs):
    return [wiki_term(s) for s in slugs]


def data_blob():
    steps = []
    for i, st in enumerate(STEPS, 1):
        steps.append(dict(n=i, t=st["t"], lab=st["lab"], what=st["what"], where=st["where"], why=st["why"],
                          ev=st["ev"], terms=term_data(st["terms"]), les=lessons(*st["les"])))
    info = {k: dict(t=v["t"], kind=v["kind"], step=v["step"], role=v["role"], ev=v["ev"],
                    terms=term_data(v["terms"]), les=lessons(*v["les"])) for k, v in INFO.items()}
    all_terms = sorted({s for st in STEPS for s in st["terms"]} | {s for v in INFO.values() for s in v["terms"]})
    return dict(steps=steps, info=info, summary=SUMMARY, glossary=term_data(all_terms),
                lessons=lessons("0001", "0002", "0003", "0004", "0005"))


CSS = """*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#f5f5f5;--ink:#2d3142;--muted:#4f5d75;--soft:#5a6580;--rule:rgba(45,49,66,.12);--accent:#bf4520;--link:#2e5aa8;
--sans:'Geist',system-ui,sans-serif;--serif:'Instrument Serif',serif;--mono:'Geist Mono',ui-monospace,monospace}
html,body{height:100%}
body{font-family:var(--sans);background:var(--paper);color:var(--ink)}
.app{display:grid;grid-template-columns:minmax(0,1fr) 400px;height:100vh}
main{padding:1.6rem 1.8rem 1rem;overflow:auto;display:flex;flex-direction:column;gap:.8rem}
.eyebrow{font:500 .66rem var(--mono);letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
h1{font:400 1.9rem/1.15 var(--serif);letter-spacing:-.02em}
.lede{max-width:80ch;line-height:1.5;font-size:.92rem;color:var(--soft)}
.stage{background:var(--paper);border:1px solid var(--rule);border-radius:8px;padding:.6rem}
.stage svg{display:block;width:100%;height:auto}
.controls{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap}
.controls button{font:500 .78rem var(--mono);border:1px solid rgba(45,49,66,.25);background:#fff;color:var(--ink);border-radius:5px;padding:.35rem .7rem;cursor:pointer}
.controls button:hover{border-color:var(--ink)}
.controls button.primary{background:var(--ink);color:var(--paper);border-color:var(--ink);min-width:5.5rem}
.counter{font:500 .78rem var(--mono);color:var(--muted);margin-left:.4rem}
.ticks{display:grid;grid-template-columns:repeat(15,1fr);gap:3px;flex:1;min-width:260px}
.ticks button{height:22px;padding:0;font:500 .62rem var(--mono);color:var(--muted);background:#fff;border:1px solid var(--rule);border-radius:3px;cursor:pointer}
.ticks button.done{background:rgba(45,49,66,.10);color:var(--ink)}
.ticks button.cur{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.caption{font-size:.88rem;line-height:1.5;min-height:2.6em;max-width:90ch}
.caption b{font-weight:600}
aside{border-left:1px solid var(--rule);background:#fafafa;display:grid;grid-template-rows:minmax(0,1fr) minmax(0,1.15fr);height:100vh}
.box{overflow:auto;padding:1.1rem 1.2rem}
.box+.box{border-top:1px solid var(--rule)}
.box h2{font:400 1.3rem/1.2 var(--serif);margin:.15rem 0 .5rem}
.box h3{font:500 .62rem var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin:1rem 0 .4rem}
.box p{font-size:.86rem;line-height:1.55;margin-bottom:.55rem}
.box .kind{font:500 .62rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
.back{font:500 .7rem var(--mono);background:none;border:none;color:var(--link);cursor:pointer;padding:0;margin-bottom:.4rem}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
code{font-family:var(--mono);font-size:.84em}
.terms{display:flex;flex-direction:column;gap:.45rem}
.term{font-size:.8rem;line-height:1.45;border-left:2px solid rgba(46,90,168,.35);padding-left:.55rem}
.term a{font-weight:600}
.term .meta{font:400 .66rem var(--mono);color:var(--muted);margin-left:.3rem}
.ev{font-size:.75rem;line-height:1.45;color:var(--soft);margin:.2rem 0;list-style:none}
.ev li{margin:.25rem 0;padding-left:.9rem;text-indent:-.9rem}
.ev .rel{font:500 .66rem var(--mono);color:var(--muted)}
.ev .src{font:400 .66rem var(--mono)}
.les{font-size:.8rem;line-height:1.6}
ol.steps{list-style:none}
ol.steps li{border-bottom:1px solid var(--rule);padding:.45rem 0}
ol.steps li>button{all:unset;cursor:pointer;display:flex;gap:.6rem;align-items:baseline;width:100%}
ol.steps .n{font:600 .68rem var(--mono);color:var(--muted);min-width:1.6rem}
ol.steps .tt{font-size:.86rem}
ol.steps .lb{font:400 .64rem var(--mono);color:var(--muted);margin-left:auto;white-space:nowrap}
ol.steps li.future .tt{color:var(--muted)}
ol.steps li.cur .n,ol.steps li.cur .tt{color:var(--accent);font-weight:600}
ol.steps .detail{display:none;padding:.5rem 0 .2rem 2.2rem}
ol.steps li.cur .detail{display:block}
.detail dt{font:500 .6rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-top:.45rem}
.detail dd{font-size:.82rem;line-height:1.5}
.linkmode{font:400 .66rem var(--mono);color:var(--muted);display:flex;gap:.4rem;align-items:center}
.linkmode select{font:inherit}
footer{font-size:.76rem;line-height:1.55;color:var(--muted);border-top:1px solid var(--rule);padding-top:.7rem;max-width:100ch}
/* svg */
svg .name{font:600 11px var(--sans)}
svg .sub{font:400 7.5px var(--mono);fill:var(--muted)}
svg .sub.strong{fill:var(--ink);font-weight:600}
svg .role{font:600 7px var(--mono);letter-spacing:.08em}
svg .band{font:500 7px var(--mono);letter-spacing:.14em;fill:#f5f5f5;pointer-events:none}
svg .arrow-label{font:500 8px var(--mono);letter-spacing:.06em}
svg .eyebrow-t{font:500 8px var(--mono);letter-spacing:.16em;fill:var(--muted)}
svg .legend{font:400 9px var(--sans);fill:var(--muted)}
svg .ghost-n{font:500 10px var(--sans);fill:var(--muted)}
svg .pipn{font:600 8px var(--mono);fill:var(--ink);pointer-events:none}
svg .pip circle,svg .pipc{fill:#fff;stroke:var(--ink);stroke-width:1.1;transition:fill .5s}
svg .pip.filled circle,svg .pipc.fill{fill:var(--ink)}
svg .pip.filled .pipn{fill:var(--paper)}
svg .pip.pulse circle{animation:pulse 1.1s ease-in-out 3}
@keyframes pulse{50%{stroke-width:3;stroke:var(--accent)}}
.el{opacity:0;pointer-events:none;transition:opacity .45s ease,transform .45s ease}
.el.on{opacity:1;pointer-events:auto}
.el.pop{transform-box:fill-box;transform-origin:center;transform:translateY(6px)}
.el.pop.on{transform:none;transition-delay:var(--d,0ms)}
.el.draw .ln{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .9s ease}
.el.draw.on .ln{stroke-dashoffset:0}
.el.draw .ln[stroke-dasharray="5,4"]{stroke-dasharray:5,4;stroke-dashoffset:0}
.flowline{animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-18}}
.el.new .hit{animation:glow 1.6s ease-out 1}
@keyframes glow{0%{filter:drop-shadow(0 0 0 rgba(191,69,32,0))}30%{filter:drop-shadow(0 0 6px rgba(191,69,32,.55))}100%{filter:drop-shadow(0 0 0 rgba(191,69,32,0))}}
[data-info].on{cursor:pointer}
[data-info].on:hover .hit{filter:brightness(.97) drop-shadow(0 1px 3px rgba(45,49,66,.25))}
.el.sel .hit{stroke:var(--link)!important;stroke-width:2!important}
.el.sel .hit-line{stroke:rgba(46,90,168,.25)!important}
@media (prefers-reduced-motion:reduce){.el,.el.draw .ln{transition:none}.flowline,.el.new .hit,.pip.pulse circle{animation:none}}
@media (max-width:1100px){.app{grid-template-columns:1fr;height:auto}aside{height:auto;border-left:none;border-top:1px solid var(--rule);grid-template-rows:auto auto}main{overflow:visible}}""" + wikinotes.CSS

JS = r"""
const D = JSON.parse(document.getElementById('data').textContent);
const N = D.steps.length;
let cur = 0, timer = null, sel = null, linkMode = 'page';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const els = $$('#dia .el');

function termsHTML(ts){
  if(!ts.length) return '';
  return '<h3>Wiki terms</h3><div class="terms">' + ts.map(t =>
    `<div class="term">${wikiA(t.obs, t.name, 'wiki/terms/' + t.slug + '.md')}` +
    `<span class="meta">lesson ${t.lesson} · ${t.status}</span><br>${t.def_}</div>`).join('') + '</div>';
}
function lesHTML(ls){
  if(!ls.length) return '';
  return '<h3>Lessons and lesson maps</h3><div class="les">' + ls.map(l =>
    `<a href="${l.href}" target="_blank">Lesson ${l.n} · ${l.title}</a> · ${wikiA(l.obs, 'map')}`).join('<br>') + '</div>';
}
function evHTML(ev){
  if(!ev.length) return '';
  return '<h3>Graph evidence · EXTRACTED only</h3><ul class="ev">' + ev.map(e => e.kind === 'edge'
    ? `<li>${esc(e.a)} <span class="rel">─${e.rel}→</span> ${esc(e.b)}<br><a class="src" href="${e.href}" target="_blank">${esc(e.file)}${e.loc ? ' · ' + esc(e.loc) : ''}</a></li>`
    : `<li><code>${esc(e.label)}</code><br><a class="src" href="${e.href}" target="_blank">${esc(e.file)}${e.loc ? ' · ' + esc(e.loc) : ''}</a></li>`).join('') + '</ul>';
}
function esc(s){ return s.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }

function renderSummary(){
  $('#top').innerHTML = '<p class="eyebrow">One-minute summary</p><h2>Phase 0 · a client and a schema, no loop yet</h2>' +
    D.summary.map(p => `<p>${p}</p>`).join('') +
    '<p style="color:var(--muted);font-size:.8rem">Select any card, marker, edge or legend item for its role in this phase.</p>' +
    lesHTML(D.lessons) +
    '<h3>All wiki terms on this diagram</h3><div class="les">' +
    D.glossary.map(t => wikiA(t.obs, t.name, t.def_.replace(/<[^>]+>/g,'').replace(/"/g,'&quot;'))).join(' · ') + '</div>';
}
function renderInfo(key){
  const i = D.info[key];
  $('#top').innerHTML = '<button class="back" onclick="select(null)">← one-minute summary</button>' +
    `<p class="kind">${i.kind} · appears at step ${i.step}</p><h2>${i.t}</h2>` +
    `<h3>Role in Phase 0</h3><p>${i.role}</p>` +
    `<h3>Why it appears at step ${i.step}</h3><p>${D.steps[i.step-1].why}</p>` +
    evHTML(i.ev) + termsHTML(i.terms) + lesHTML(i.les);
  $('#top').scrollTop = 0;
}
function select(key){
  sel = key;
  els.forEach(e => e.classList.toggle('sel', !!key && e.dataset.info === key));
  key ? renderInfo(key) : renderSummary();
}
window.select = select;

function renderSteps(){
  $('#steps').innerHTML = D.steps.map(s => `<li data-n="${s.n}"><button onclick="go(${s.n})">` +
    `<span class="n">${String(s.n).padStart(2,'0')}</span><span class="tt">${s.t}</span><span class="lb">${s.lab}</span></button>` +
    `<div class="detail"><dl><dt>What appears</dt><dd>${s.what}</dd><dt>Where, and why there</dt><dd>${s.where}</dd>` +
    `<dt>Why at this step</dt><dd>${s.why}</dd></dl>${evHTML(s.ev)}${termsHTML(s.terms)}${lesHTML(s.les)}</div></li>`).join('');
  $('#ticks').innerHTML = D.steps.map(s => `<button title="${s.t}" onclick="go(${s.n})">${s.n}</button>`).join('');
}

function go(n, fromPlay){
  n = Math.max(0, Math.min(N, n));
  const prev = cur; cur = n;
  if(!fromPlay) stop();
  els.forEach(e => {
    const f = +e.dataset.from, t = e.dataset.to ? +e.dataset.to : Infinity;
    const on = n >= f && n <= t;
    e.classList.toggle('on', on);
    e.classList.toggle('new', on && f === n && n > prev);
    (e.dataset.cls || '').split(' ').filter(Boolean).forEach(rule => {
      const [k, c] = rule.split(':'); e.classList.toggle(c, n >= +k);
    });
    e.classList.remove('pulse');
    if(!on && e.classList.contains('sel')) select(null);
  });
  if(n === 8){
    $$('#dia [data-info="retry"] animateMotion, #dia [data-info="retry"] set').forEach(a =>
      setTimeout(() => { try{ a.beginElement(); }catch(_){} }, +a.dataset.delay + 300));
    const p5 = $('#dia [data-info="pip5"]'); p5 && p5.classList.add('pulse');
  }
  $$('#ticks button').forEach((b, i) => { b.classList.toggle('cur', i + 1 === n); b.classList.toggle('done', i + 1 < n); });
  $$('#steps li').forEach(li => { const k = +li.dataset.n; li.classList.toggle('cur', k === n); li.classList.toggle('future', k > n); });
  const li = $(`#steps li[data-n="${n}"]`); li && li.scrollIntoView({block:'nearest', behavior:'smooth'});
  $('#counter').textContent = `Step ${n} of ${N}`;
  const s = D.steps[n-1];
  $('#caption').innerHTML = s ? `<b>${n} · ${s.t}.</b> ${s.what}` : 'Press play, or step through with the arrow keys. Each step adds one group of symbols.';
}
window.go = go;
function stop(){ clearInterval(timer); timer = null; $('#play').textContent = cur >= N ? '↺ replay' : '▶ play'; }
function play(){
  if(timer){ stop(); return; }
  if(cur >= N) go(0, true);
  $('#play').textContent = '❚❚ pause';
  go(cur + 1, true);
  timer = setInterval(() => { if(cur >= N){ stop(); return; } go(cur + 1, true); }, 4200);
}
$('#play').onclick = play;
$('#prev').onclick = () => go(cur - 1);
$('#next').onclick = () => go(cur + 1);
$('#all').onclick = () => go(N);
document.addEventListener('keydown', e => {
  if(e.target.closest('select')) return;
  if(e.key === 'ArrowRight') go(cur + 1); else if(e.key === 'ArrowLeft') go(cur - 1);
  else if(e.key === ' '){ e.preventDefault(); play(); } else if(e.key === 'Escape') select(null);
});
els.forEach(e => { if(e.dataset.info) e.addEventListener('click', ev => { ev.stopPropagation(); select(e.dataset.info); }); });
$('#linkmode').onchange = e => { linkMode = e.target.value; renderSteps(); go(cur); sel ? renderInfo(sel) : renderSummary(); };
renderSteps(); renderSummary();
const H = new URLSearchParams(location.hash.slice(1));
go(H.has('step') ? +H.get('step') : 0);
if(H.get('sel') && D.info[H.get('sel')]) select(H.get('sel'));
""" + wikinotes.js(REL)


# ------------------------------------------------------------------ terminal dock
# Page assembly only: CSS and JS above stay dock-free, because phases 1 to 5 import them.
REC = Path(__file__).resolve().parent.parent / "recordings" / "p0.json"
# Every run of a lab uses the same command, so each button names the edit instead.
RUN_LABELS = {
    "01a": ("01 · shipped client", None),
    "01-no-key": ("01 · no x-api-key", "the x-api-key header line deleted from src/client.ts"),
    "01-no-version": ("01 · no anthropic-version", "the anthropic-version header line deleted from src/client.ts"),
    "01-no-max-tokens": ("01 · no max_tokens", "the max_tokens line deleted from the body in src/client.ts"),
    "01-mesages": ("01 · mesages typo", "the body key messages renamed to mesages in src/client.ts"),
    "01-rate-limit": ("01 · rate-limit scenario", "header x-mock-scenario: rate-limit added in src/client.ts"),
    "01-abort": ("01 · abort after 100 ms", "the 100 ms controller.abort() line uncommented in src/client.ts"),
    "02a": ("02 · abort and timeout off", "the 100 ms abort and timeout: 200 commented out in src/client.ts"),
    "02-shipped": ("02 · shipped client, aborts", None),
    "02-retry": ("02 · rate limit, default retries", "abort and timeout commented out, the rate-limit header uncommented"),
    "02-no-retry": ("02 · rate limit, maxRetries 0", "as the default-retries run, plus maxRetries: 0 uncommented"),
    "02-timeout": ("02 · timeout 200 ms", "the 100 ms abort commented out, timeout: 200 kept"),
    "03a": ("03 · parts A, B and C", None),
    "04a": ("04 · parts A, B and C", None),
}
# Shown first at its step: the clean SDK call, then the shipped client, which aborts.
RUN_ORDER = ["01a", "01-no-key", "01-no-version", "01-no-max-tokens", "01-mesages", "01-rate-limit", "01-abort",
             "02a", "02-shipped", "02-retry", "02-no-retry", "02-timeout", "03a", "04a"]
# Numbers the page quotes from a lesson map that today's recording does not reproduce.
# The recorded value is pulled from the recording by `pattern` (and `ref`); `needle` must still be on the page.
DIFFS = [
    dict(step=3, run="01a", what="Mock port", needle="on port 8787",
         lesson="mock-server.ts localhost:8787", src="0002",
         pattern=r"listening on http://localhost:(\d+)",
         fmt="port {0}, chosen by the recorder"),
    dict(step=7, run="02a", what="Lab 02's request body", needle="the same 102 bytes",
         lesson="the SDK's body is byte-for-byte the raw client's 102 bytes", src="0003",
         pattern=r"(?:input_tokens=|^Usage: )(\d+)",
         ref=("01a", r"input_tokens=(\d+)"),
         fmt="input_tokens={0}; lab 01's run at step {2}: input_tokens={1}"),
    dict(step=8, run="02-retry", what="Client silence before the RateLimitError", needle="It waited 10.1 seconds",
         lesson="10.1 seconds of client silence", src="0003",
         pattern=r"^Rate limit error: 429", since=["client", r"^POST /v1/messages\s+\("],
         fmt="{0} s from client start, {1} s from the first request"),
]
for _d in DIFFS:
    _d["map"] = lessons(_d["src"])[0]["map"]


def load_rec():
    rec = dock.load(REC)
    byid = {r["id"]: r for r in rec["runs"]}
    assert set(byid) == set(RUN_ORDER) == set(RUN_LABELS), "recording runs and RUN_LABELS differ"
    rec["runs"] = [byid[i] for i in RUN_ORDER]
    for r in rec["runs"]:
        assert bool(r["edits"]) == bool(RUN_LABELS[r["id"]][1]), f"{r['id']}: edits and label disagree"
        r["prep"] = RUN_LABELS[r["id"]][1]
    return rec


HANDOFF_P0 = [  # (source, regex on the recorded line, from lane, to lane, label template)
    ("mock", r"^POST /v1/messages\s+\((\S+)\)", "HRM", "SVC", "request {0}"),
    ("mock", r"^\s+(\S+) → 200 text/event-stream", "SVC", "HRM", "stream opens {0}"),
    ("mock", r'^\s+(\S+) ⋯ content_block_delta "(.*)"$', "SVC", "HRM", "delta “{1}”"),
    ("mock", r"^\s+(\S+) ⋯ message_delta \(stop_reason=(\w+)\)", "SVC", "HRM", "stream ends {0} · {1}"),
    ("mock", r"^\s+(\S+) → 200 stop_reason=(\w+)", "SVC", "HRM", "reply {0} · {1}"),
    ("mock", r"^\s+(\S+) → 200 DRIFTED", "SVC", "HRM", "drifted reply {0}"),
    ("mock", r"^\s+(\S+) → ([45]\d\d) (\w+)", "SVC", "HRM", "{0} · {1} {2}"),
    ("mock", r"^\s+(\S+) → client aborted", "HRM", "SVC", "abort {0}"),
    ("client", r"^Validation failed with issues: (\d+)", "HRM", "HRM", "MessageSchema refuses the reply · {0} issues"),
    ("client", r"^ledger — tokens spent this run: (\d+)", "HRM", "HRM", "ledger reads {0}"),
]

VIEWS = dict(
    labs=["01", "02", "03", "04"],
    lab_dirs=["01-raw-http", "02-model-client-sdk", "03-streaming-and-cancellation", "04-validate-the-boundary"],
    lab_first_lesson={"01": "0002", "02": "0003", "03": "0004", "04": "0005"}, last_lesson="0005",
    done_grep="^stop$",            # 6bb5580, the first commit that holds lab 04 and lesson 0005
    class_per_lab=True, module_date_by_path=True,   # four separate labs that share file names
    class_columns=[["01 · mock-server.ts"], ["01 · client.ts"], ["04 · client.ts"]],
    phase_i=0,
    flow_cards={"HRM3": "client", "SVC4": "mock", "HRM5": "schema"},
    flow_arrow_cards={("HRM3", "SVC4"): "wire", ("SVC4", "HRM5"): "reply"},
    old_flow=[],
    flow_label_right={("SVC4", "HRM5")},
    handoff=HANDOFF_P0,
    lanename={"OPR": "operator", "HRM": "client code", "SVC": "mock", "RDR": "reader"},
    lane_heads={"HRM": ["CLIENT", "CODE"], "SVC": ["MOCK", "SERVER"]},   # Phase 0 has no Hermes code or model yet
    phase="Phase 0",
)


def page():
    data = json.dumps(data_blob(), ensure_ascii=False).replace("</", "<\\/")
    svg = build_svg()
    rec = load_rec()
    diffs = dock.resolve_diffs(rec, DIFFS, svg + data)
    runs_blob = dock.blob(rec, len(STEPS), diffs, labels={k: v[0] for k, v in RUN_LABELS.items()})
    dockdata = dock.data_tag(runs_blob)
    vsvgs, viewdata, vs = views.build(STEPS, INFO, runs_blob, VIEWS)
    left = ", ".join(f'<code>{x["label"]}</code> in lab {x["lab"]} (lesson {x["lesson"]})' for x in vs["left_out"]) or "none"
    have = [int(k) for k, v in runs_blob["bystep"].items() if v]
    assert have == list(range(have[0], have[-1] + 1)), f"steps with runs are not contiguous: {have}"
    rec_steps = f"{have[0]} to {have[-1]}"
    cedges = (f'with {vs["cedges"]} EXTRACTED edges between them' if vs["cedges"] else
              "No EXTRACTED edge of the graph joins two of them")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Phase 0, built step by step · Hermes lab high-level diagram</title>
<meta name="claude:search" content="Animated high-level diagram of Phase 0 of the Hermes SDK lab, built in 15 steps, with a one-minute summary, a step list, selectable cards, Graphify evidence and wiki links.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}{dock.CSS}{views.CSS}{embed.CSS}
</style>
</head>
<body class="jv">
<div class="app">
<main>
<div><p class="eyebrow">High-level · Labs 01–04 · built in {len(STEPS)} steps</p>
<h1>Phase 0 · a client and a schema, no loop yet</h1>
<p class="lede">The diagram builds in the order the labs did. Each step adds or changes one group of symbols. A legend entry appears with its first symbol. At steps with a recorded run, the dock under the diagram replays the real output of that run.</p></div>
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
<p>Layout follows <code>highlevel-generator/highlevel.py</code>, Phase 0. This version adds the six responsibility markers, the two parse outcomes, and dotted Phase 1 outlines. Steps 8, 10 and 11 show temporary marks that disappear at the next step.</p>
<p>Evidence comes from <code>graphify-out/graph.json</code> at the repo root. Only EXTRACTED edges are cited, and the build fails if one is missing. Term definitions are read from <code>wiki/terms/</code> when the page is built. Measured numbers come from the lesson maps for lessons 0003 to 0005. Code links open in VS Code at the cited line. Generator: <code>highlevel-generator/animated_p0.py</code>.</p>
<p>The dock replays output that <code>recorder/record_p0.py</code> captured on {rec["meta"]["recorded_at"][:10]}, at commit <code>{rec["meta"]["git_head"]}</code>. Each run used a copy of <code>hermes-sdk-lab</code> and a fresh mock on port {rec["meta"]["mock_port"]}, not 8787. Steps {rec_steps} have runs. A run that breaks the request edits <code>src/client.ts</code> in the copy, and its first terminal line names the edit. Lines keep their recorded timing. The path of the copy is shown as <code>hermes-sdk-lab</code>.</p>
<p>Yellow lines hold a value that a lesson map or lab README expects. Red lines hold a value that differs from the lesson, and a note above the terminals gives both. The mock counts input tokens from the length of the messages it receives, so equal bodies give equal counts.</p>
<p>The tabs above the diagram switch to three more views on the same steps. The class view draws {vs["classes"]} types from the graph{" " + cedges if vs["cedges"] else ". " + cedges}. Each lab is a separate copy, so each lab's declaration gets its own box. A type appears at the first step that cites it, or else at the first step of the lesson whose commit first declared it. Types declared after Phase 0 are left out: {left}.</p>
<p>The module view shows {vs["modules"]} modules and packages with the imports at commit <code>{vs["done"]["commit"]}</code>, the first commit that holds lab 04 and lesson 0005. That commit still has <code>cilent2.ts</code>, a second client file in lab 02 that a later commit deleted.</p>
<p>The data-flow view takes its nodes from <code>dataflow-generator/dataflow.py</code>. Each node appears with the high-level card it matches. Green arrows on its right replay the recorded run. Each arrow comes from one recorded line, matched by a pattern in <code>HANDOFF_P0</code> in this generator. The recording yields {vs["handoffs"]} such handoffs.</p>
{LINKMODE}
</footer>
</main>
<aside>
<section class="box" id="top"></section>
<section class="box"><p class="eyebrow">Step by step</p><h2>How the diagram is built</h2><ol class="steps" id="steps"></ol></section>
</aside>
</div>
<script type="application/json" id="data">{data}</script>
{wiki_tag()}
{dockdata}
{viewdata}
<script>{JS}{dock.JS}{views.JS}{embed.JS}</script>
</body>
</html>
"""


def narrative_md():
    out = ["# Phase 0, built step by step", "", "## One-minute summary", ""]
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
    Path(sys.argv[1]).write_text(page())
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(narrative_md())
    print("written", sys.argv[1], f"({len(STEPS)} steps, {len(INFO)} selectable items)")
