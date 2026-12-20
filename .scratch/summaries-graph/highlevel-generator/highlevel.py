"""Six high-level diagrams, one per phase: the Hermes lab as one left-to-right pipeline.

Layout follows diagram-design references/type-high-level.md, with departures listed in
the page footer: 64px nodes in three rows, source rows level with cluster rows, the
right strip reserved in every phase, and two short vertical edges inside a column.
Usage: python3 highlevel.py <out.html>
"""
import sys
from html import escape

W, EFF, STRIP_X, STRIP_W = 1000, 964, 972, 28
CHEV = ["SOURCES", "ADMIT", "CALL", "DECIDE", "RECORD"]
XB = [0, 192, 384, 576, 768, 964]
SRC_X, SRC_W = 8, 176                       # source node; zone is x 4, w 184
CL_X, CL_Y, CL_W, CL_H = 196, 40, 768, 336
BAR = (208, 52, 744, 44)
NW, NH = 152, 64
ROWS = [120, 208, 296]
RED, SLATE = "#b85450", "#5a7d9a"
BAND = ["#2d3142", "#3d4460"]
MONO_8 = 4.85


def cx(c): return (XB[c] + XB[c + 1]) / 2
def nx(c): return cx(c) - NW / 2


def rgba(hexc, a):
    h = hexc.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


# Edge geometry, shared by every phase. kind: h = straight, v = vertical, e = elbow up.
EDGES = {
    "model":   dict(kind="h", y=136, x1=SRC_X + SRC_W, x2=nx(2), a="src0", b="mg"),
    "task":    dict(kind="h", y=240, x1=SRC_X + SRC_W, x2=nx(1), a="src1", b="spec"),
    "mcp":     dict(kind="h", y=328, x1=SRC_X + SRC_W, x2=nx(1), a="src2", b="ev"),
    "spec2mg": dict(kind="e", x1=nx(1) + NW, y1=240, xt=376, x2=nx(2), y2=152, a="spec", b="mg"),
    "ev2mg":   dict(kind="e", x1=nx(1) + NW, y1=328, xt=392, x2=nx(2), y2=168, a="ev", b="mg"),
    "mg2gate": dict(kind="h", y=152, x1=nx(2) + NW, x2=nx(3), a="mg", b="gate", label="REPLY"),
    "gate2tp": dict(kind="h", y=152, x1=nx(3) + NW, x2=nx(4), a="gate", b="tp", label="EVENT"),
    "gate2ap": dict(kind="v", x=cx(3), y1=ROWS[0] + NH, y2=ROWS[1], a="gate", b="ap", label="HOLD"),
    "tp2land": dict(kind="v", x=cx(4), y1=ROWS[0] + NH, y2=ROWS[1], a="tp", b="land", label="LAND"),
}
DROPS = {"mg": cx(2), "gate": cx(3), "tp": cx(4)}

N_SPEC = ("spec", 1, 1, "TaskSpec", "TaskSpecSchema · admit", "lab 06", "SPEC")
N_MG = ("mg", 2, 0, "ModelGateway", "port · fake and SDK adapters", "lab 05", "PORT")
N_GATE = ("gate", 3, 0, "gateToolCall", "not_permitted · auto · hold", "lab 07", "GATE")
N_AP = ("ap", 3, 1, "ApprovalPort", "port · operator answers now", "lab 07", "PORT")
N_TP = ("tp", 4, 0, "TracePort", "port · JSON Lines events", "lab 07", "PORT")
N_EV = ("ev", 1, 2, "EvidencePort", "port · McpEvidenceAdapter", "MCP client · lab 11", "PORT")
N_Q = ("ap", 3, 1, "Parked-job queue", "CheckpointPort · answerParked", "lab 12", "QUEUE")
N_LAND = ("land", 4, 1, "landTrace", "artifact.json per run", "runAndLand · lab 14", "LAND")
N_MG5 = ("mg", 2, 0, "ModelGateway", "port · OpenAICompatGateway", "record and replay · lab 17", "PORT")

S_TASK = (1, "Task specs", "tasks/*.json", "JSON files")
S_MODEL = (0, "Model service", "lab 01 mock · fake", "HTTP · fixtures from lab 08")
S_MCP = (2, "MCP server", "search_evidence tool", "stdio · labs 09–10")

ZOD = dict(name="Zod boundary schemas", color=RED, chev="SECURITY")
BENCH = dict(name="Benchmark gate", chev="GOVERNANCE")
CORE_EDGES = ["model", "task", "spec2mg", "mg2gate", "gate2tp", "gate2ap"]

PHASES = [
    dict(n=0, labs="Labs 01–04", zone="CLIENT CODE", focal="schema",
         h="Phase 0 · a client and a schema, no loop yet",
         cap="Client code calls the lab 01 mock over HTTP and parses the reply with MessageSchema. "
             "Nothing runs in a loop yet, so most of the pipeline is still empty.",
         note="Lab 01 writes the request by hand. Labs 02 and 03 move it into the Anthropic SDK and add streaming.",
         bar=None,
         nodes=[("mg", 2, 0, "Model client", "fetch → Anthropic SDK", "streamed events · labs 01–03", "CLIENT"),
                ("schema", 3, 0, "MessageSchema", "Zod parse of the reply", "lab 04", "PARSE")],
         sources=[(0, "Mock server", "mock-server.ts · lab 01", "HTTP · server-sent events")],
         edges=["model", ("mg2schema", dict(kind="h", y=152, x1=nx(2) + NW, x2=nx(3), a="mg", b="schema", label="REPLY"))],
         cross=[]),
    dict(n=1, labs="Labs 05–08", zone="HERMES LOOP", focal="gate",
         h="Phase 1 · a supervisor loop with a gate at its centre",
         cap="runTask drives every step. Zod parses the spec and the model reply. "
             "gateToolCall decides each tool call: refuse it, run it, or hold it for the operator.",
         note="Lab 08 adds recorded fixtures, so the model service can be replayed with no network.",
         bar=dict(name="Supervisor loop", sub="runTask · step bounds · lab 07"),
         nodes=[N_SPEC, N_MG, N_GATE, N_AP, N_TP],
         sources=[S_MODEL, S_TASK],
         edges=CORE_EDGES,
         cross=[dict(ZOD, sub="TaskSpec · model reply · trace lines")]),
    dict(n=2, labs="Labs 09–11", zone="HERMES LOOP", focal="ev",
         h="Phase 2 · evidence enters through a port",
         cap="An MCP server joins the sources. EvidencePort reads it over stdio. "
             "The loop packs the evidence with the spec into the first model call.",
         note="Labs 09 and 10 build and test the server. Lab 11 adds the port and the context pack.",
         bar=dict(name="Supervisor loop", sub="runTask · admits the context pack · lab 11"),
         nodes=[N_SPEC, N_MG, N_GATE, N_AP, N_TP, N_EV],
         sources=[S_MODEL, S_TASK, S_MCP],
         edges=CORE_EDGES + ["mcp", "ev2mg"],
         cross=[dict(ZOD, sub="+ evidence bundle · context pack")]),
    dict(n=3, labs="Labs 12–13", zone="HERMES LOOP", focal="ap",
         h="Phase 3 · the loop becomes a graph that can park a job",
         cap="runGraph replaces runTask and saves a checkpoint after every step. "
             "A held job now parks in a queue, and the operator answers it later from another process.",
         note="Lab 13 ran the same graph on LangGraph.js. ADR 0001 kept lab 12's interpreter.",
         bar=dict(name="Workflow graph", sub="runGraph · step, park, resume · lab 12", color=SLATE),
         nodes=[N_SPEC, N_MG, N_GATE, N_Q, N_TP, N_EV],
         sources=[S_MODEL, S_TASK, S_MCP],
         edges=CORE_EDGES + ["mcp", "ev2mg"],
         cross=[dict(ZOD, sub="+ workflow graph · checkpoint")]),
    dict(n=4, labs="Labs 14–16", zone="HERMES LOOP", focal="land",
         h="Phase 4 · landed runs and a gate over the whole loop",
         cap="landTrace turns each finished trace into artifact.json. "
             "The benchmark gate scores golden tasks against benchmark-v1 and judges any loop that runs them.",
         note="Lab 15 exports runs as OpenTelemetry spans offline. ADR 0002 keeps the trace as the record.",
         bar=dict(name="Workflow graph", sub="runGraph · step, park, resume · lab 12"),
         nodes=[N_SPEC, N_MG, N_GATE, N_Q, N_TP, N_EV, N_LAND],
         sources=[S_MODEL, S_TASK, S_MCP],
         edges=CORE_EDGES + ["mcp", "ev2mg", "tp2land"],
         cross=[dict(ZOD, sub="+ artifact · golden tasks"),
                dict(BENCH, sub="benchmark-v1 · graders · scorecard · lab 16 · ADR 0003", color=SLATE)]),
    dict(n=5, labs="Labs 17–18", zone="HERMES LOOP", focal="mg",
         h="Phase 5 · a local model behind the same port",
         cap="llama-server replaces the mock. A new adapter sits behind the unchanged ModelGateway port, "
             "so nothing else in the loop changes. ADR 0005 sets a separate gate for live runs.",
         note="Lab 18 tried an Agent SDK as the whole loop. ADR 0006 kept every job in lab 12's loop.",
         bar=dict(name="Workflow graph", sub="runGraph · step, park, resume · lab 12"),
         nodes=[N_SPEC, N_MG5, N_GATE, N_Q, N_TP, N_EV, N_LAND],
         sources=[(0, "llama-server", "local Qwen on the GPU", "HTTP · server-sent events"), S_TASK, S_MCP],
         edges=CORE_EDGES + ["mcp", "ev2mg", "tp2land"],
         cross=[dict(ZOD, sub="+ OpenAI-compatible reply · recording"),
                dict(BENCH, sub="benchmark-v1 · live-run gate · ADRs 0003, 0005")]),
]


def svg(ph, warn):
    n = ph["n"]
    slug = f"lab-highlevel-p{n}"
    nodes = {k: (c, r, name, s1, s2, role) for k, c, r, name, s1, s2, role in ph["nodes"]}
    focal = ph["focal"]
    assert focal in nodes, f"P{n}: focal {focal} missing"
    n_cross = len(ph["cross"])
    strip_bot = max(428, 388 + n_cross * 44 - 4)
    H = strip_bot + 56                       # departure: legend needs 56px, not 112
    o, conn, labels = [], [], []

    colored = [x for x in [ph["bar"] or {}] + ph["cross"] if x.get("color")]
    if len(colored) > 2:
        warn.append(f"P{n}: {len(colored)} coloured components, the type allows 2")

    def label_at(x, y, text, color, anchor="middle"):
        tw = len(text) * MONO_8
        x0 = x - tw / 2 if anchor == "middle" else x
        labels.append(f'<rect x="{x0 - 3:.0f}" y="{y - 8}" width="{tw + 6:.0f}" height="11" fill="var(--paper)"/>'
                      f'<text class="arrow-label" x="{x:.0f}" y="{y}" text-anchor="{anchor}" fill="{color}">{text}</text>')

    # connectors first
    edge_list = [(e, EDGES[e]) if isinstance(e, str) else e for e in ph["edges"]]
    for eid, g in edge_list:
        for end in (g["a"], g["b"]):
            if not end.startswith("src"):
                assert end in nodes, f"P{n}: edge {eid} needs node {end}"
        prim = focal in (g["a"], g["b"])
        stroke, sw, mk = ("var(--accent)", "1.2", f"arrow-accent-{n}") if prim else ("var(--muted)", "1", f"arrow-{n}")
        if g["kind"] == "h":
            conn.append(f'<path d="M{g["x1"]:.0f} {g["y"]} H{g["x2"]:.0f}" fill="none" stroke="{stroke}" stroke-width="{sw}" marker-end="url(#{mk})"/>')
            if g.get("label"):
                label_at((g["x1"] + g["x2"]) / 2, g["y"] - 7, g["label"], stroke)
        elif g["kind"] == "v":
            conn.append(f'<path d="M{g["x"]:.0f} {g["y1"]} V{g["y2"]}" fill="none" stroke="{stroke}" stroke-width="{sw}" marker-end="url(#{mk})"/>')
            if g.get("label"):
                label_at(g["x"] + 9, (g["y1"] + g["y2"]) / 2 + 3, g["label"], stroke, anchor="start")
        else:
            x1, y1, xt, x2, y2 = g["x1"], g["y1"], g["xt"], g["x2"], g["y2"]
            conn.append(f'<path d="M{x1:.0f} {y1} H{xt - 8} Q{xt} {y1} {xt} {y1 - 8} V{y2 + 8} Q{xt} {y2} {xt + 8} {y2} H{x2:.0f}" '
                        f'fill="none" stroke="{stroke}" stroke-width="{sw}" marker-end="url(#{mk})"/>')
    if ph["bar"]:
        for k, x in DROPS.items():
            if k in nodes:
                conn.append(f'<path d="M{x:.0f} {BAR[1] + BAR[3]} V{ROWS[0]}" fill="none" stroke="var(--muted)" stroke-width="1" '
                            f'stroke-dasharray="4,3" marker-end="url(#arrow-sm-{n})"/>')

    title = ph["h"].split(" · ", 1)[1]
    o.append(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-labelledby="{slug}-title {slug}-desc" style="min-width:{W}px">')
    o.append(f'<title id="{slug}-title">Phase {n} · {escape(title[0].upper() + title[1:])}</title>')
    o.append(f'<desc id="{slug}-desc">High-level diagram of the Hermes lab at the end of phase {n}: outside sources, '
             f'the boxes that admit, call, decide and record, and the rules that apply to the whole loop.</desc>')
    o.append("<defs>"
             f'<marker id="arrow-{n}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--muted)"/></marker>'
             f'<marker id="arrow-accent-{n}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker>'
             f'<marker id="arrow-sm-{n}" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto"><polygon points="0 0, 6 2.5, 0 5" fill="var(--muted)"/></marker>'
             f'<pattern id="dots-{n}" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern></defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots-{n})" opacity=".55"/>')

    # chevron banner
    for i, name in enumerate(CHEV):
        x0, x1 = XB[i], XB[i + 1]
        if i == 0:
            pts = f"{x0},4 {x1 - 12},4 {x1},18 {x1 - 12},32 {x0},32"
        elif i == len(CHEV) - 1:
            pts = f"{x0},4 {EFF},4 {EFF},32 {x0},32 {x0 + 12},18"
        else:
            pts = f"{x0},4 {x1 - 12},4 {x1},18 {x1 - 12},32 {x0},32 {x0 + 12},18"
        o.append(f'<polygon points="{pts}" fill="{BAND[i % 2]}"/>'
                 f'<text class="band" x="{cx(i):.0f}" y="21" text-anchor="middle">{name}</text>')
    # right strip
    verticals = ([("ORCHESTRATION", None)] if ph["bar"] else []) + [(c["chev"], c.get("color") if c.get("color") == RED else None) for c in ph["cross"]]
    if verticals:
        total = strip_bot - 40
        hs = [int(total / len(verticals)) // 4 * 4] * len(verticals)
        hs[-1] += total - sum(hs)
        y0 = 40
        for i, ((name, col), h) in enumerate(zip(verticals, hs)):
            y1 = y0 + h
            sx, sw2 = STRIP_X, STRIP_W
            top = [(sx, y0), (sx + sw2, y0)] if i == 0 else [(sx, y0), (sx + sw2 / 2, y0 + 12), (sx + sw2, y0)]
            bot = [(sx + sw2, y1), (sx, y1)] if i == len(verticals) - 1 else [(sx + sw2, y1 - 12), (sx + sw2 / 2, y1), (sx, y1 - 12)]
            pts = " ".join(f"{a:.0f},{b:.0f}" for a, b in top + bot)
            o.append(f'<polygon points="{pts}" fill="{col or BAND[i % 2]}"/>'
                     f'<text class="band" x="{sx + sw2 / 2:.0f}" y="{(y0 + y1) / 2:.0f}" text-anchor="middle" dominant-baseline="middle" '
                     f'transform="rotate(-90 {sx + sw2 / 2:.0f} {(y0 + y1) / 2:.0f})">{name}</text>')
            y0 = y1
    # zones
    o.append('<rect x="4" y="40" width="184" height="336" rx="6" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.20)" stroke-width=".8" stroke-dasharray="6,3"/>'
             '<text class="eyebrow-t" x="16" y="58">OUTSIDE HERMES</text>')
    o.append(f'<rect x="{CL_X}" y="{CL_Y}" width="{CL_W}" height="{CL_H}" rx="8" fill="rgba(45,49,66,.02)" stroke="rgba(45,49,66,.18)" stroke-width="1.2"/>'
             f'<text class="eyebrow-t" x="{CL_X + 16}" y="370">{ph["zone"]} · hermes-sdk-lab</text>')
    o.extend(conn)
    o.extend(labels)

    def badge(x, y, text, col):
        rw = len(text) * 4.6 + 10
        return (f'<rect x="{x:.0f}" y="{y}" width="{rw:.0f}" height="12" rx="2" fill="none" stroke="{col}" stroke-width=".8"/>'
                f'<text class="role" x="{x + rw / 2:.0f}" y="{y + 9}" text-anchor="middle" fill="{col}">{text}</text>')

    def box(x, y, w, h, name, s1, s2, role, is_focal=False):
        if is_focal:
            fill, stroke, sw, tcol, rcol = "rgba(191,69,32,.08)", "var(--accent)", "1.2", "var(--accent)", "var(--accent)"
        else:
            fill, stroke, sw, tcol, rcol = "#fff", "rgba(45,49,66,.25)", "1", "var(--ink)", "var(--muted)"
        s = (f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="6" fill="var(--paper)"/>'
             f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
             + badge(x + 8, y + 6, role, rcol) +
             f'<text class="name" x="{x + w / 2:.0f}" y="{y + 36}" text-anchor="middle" fill="{tcol}">{escape(name)}</text>'
             f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 48}" text-anchor="middle">{escape(s1)}</text>'
             f'<text class="sub" x="{x + w / 2:.0f}" y="{y + 58}" text-anchor="middle">{escape(s2)}</text>')
        for t in (s1, s2):
            if len(t) * 4.3 > w - 12:
                warn.append(f"P{n}: '{t}' overflows {name}")
        return s

    def bar(x, y, w, h, comp):
        c = comp.get("color")
        fill, stroke, tcol = (rgba(c, .06), rgba(c, .35), c) if c else ("rgba(45,49,66,.05)", "rgba(45,49,66,.18)", "var(--ink)")
        mid = x + w / 2
        ny, sy = (y + 19, y + 32) if h == 44 else (y + 17, y + 30)
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{4 if h == 44 else 6}" fill="var(--paper)"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{4 if h == 44 else 6}" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>'
                f'<text class="name" x="{mid:.0f}" y="{ny}" text-anchor="middle" fill="{tcol}">{escape(comp["name"])}</text>'
                f'<text class="sub" x="{mid:.0f}" y="{sy}" text-anchor="middle">{escape(comp["sub"])}</text>')

    if ph["bar"]:
        o.append(bar(*BAR, ph["bar"]))
    for k, (c, r, name, s1, s2, role) in nodes.items():
        o.append(box(nx(c), ROWS[r], NW, NH, name, s1, s2, role, k == focal))
    for r, name, s1, s2 in ph["sources"]:
        o.append(box(SRC_X, ROWS[r], SRC_W, NH, name, s1, s2, "EXT"))
    for k, comp in enumerate(ph["cross"]):
        o.append(bar(4, 388 + k * 44, EFF - 4, 40, comp))

    # legend
    ly = strip_bot + 36
    o.append(f'<line x1="4" y1="{ly - 16}" x2="{EFF}" y2="{ly - 16}" stroke="rgba(45,49,66,.12)"/>'
             f'<text class="eyebrow-t" x="4" y="{ly}">LEGEND</text>')
    items = [("var(--accent)", "1.2", "", f"arrow-accent-{n}", "touches the focal box"),
             ("var(--muted)", "1", "", f"arrow-{n}", "data passes")]
    if ph["bar"]:
        items.append(("var(--muted)", "1", "4,3", f"arrow-sm-{n}", "the loop calls it"))
    lx = 72
    for col, wdt, dash, mk, text in items:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<line x1="{lx}" y1="{ly - 3}" x2="{lx + 28}" y2="{ly - 3}" stroke="{col}" stroke-width="{wdt}"{d} marker-end="url(#{mk})"/>'
                 f'<text class="legend" x="{lx + 36}" y="{ly}">{text}</text>')
        lx += 36 + len(text) * 4.7 + 28
    sw_items = [("rgba(191,69,32,.08)", "var(--accent)", f"focal: {nodes[focal][2]}")]
    if any(c.get("color") == RED for c in ph["cross"]):
        sw_items.append((rgba(RED, .06), rgba(RED, .35), "boundary rule"))
    if any(c.get("color") == SLATE for c in colored):
        sw_items.append((rgba(SLATE, .06), rgba(SLATE, .35), "new or changed in this phase"))
    for fill, stroke, text in sw_items:
        o.append(f'<rect x="{lx}" y="{ly - 9}" width="20" height="10" rx="2" fill="{fill}" stroke="{stroke}"/>'
                 f'<text class="legend" x="{lx + 28}" y="{ly}">{text}</text>')
        lx += 28 + len(text) * 4.7 + 28
    if lx > EFF:
        warn.append(f"P{n}: legend runs to x={lx:.0f}")
    o.append("</svg>")
    return "\n".join(o)


CSS = """*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#f5f5f5;--ink:#2d3142;--muted:#4f5d75;--soft:#5a6580;--rule:rgba(45,49,66,.12);--accent:#bf4520;--link:#2e5aa8;--sans:'Geist',system-ui,sans-serif;--serif:'Instrument Serif',serif;--mono:'Geist Mono',ui-monospace,monospace}
body{font-family:var(--sans);background:var(--paper);color:var(--ink);padding:3rem 2rem}
.frame{max-width:1040px;margin:0 auto}
.eyebrow{font:500 .66rem var(--mono);letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-bottom:.5rem}
h1{font:400 clamp(1.6rem,2.4vw + .8rem,2.2rem)/1.15 var(--serif);letter-spacing:-.02em;margin-bottom:.75rem}
section{margin-top:3.5rem}
h2{font:400 1.5rem/1.2 var(--serif);letter-spacing:-.01em;margin:0 0 .5rem}
.lede,.cap{max-width:76ch;line-height:1.55;margin-bottom:.6rem}
.note{max-width:76ch;line-height:1.5;font-size:.9rem;color:var(--muted);font-style:italic}
table{border-collapse:collapse;font-size:.88rem;margin:1.25rem 0 1rem}
th,td{text-align:left;padding:.45rem 1.2rem .45rem 0;border-bottom:1px solid var(--rule);vertical-align:top}
th{font:500 .62rem var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
code{font-family:var(--mono);font-size:.86em}
.scroll{overflow-x:auto;margin-top:1rem}.scroll svg{display:block;width:100%}
svg .name{font:600 11px var(--sans)}
svg .sub{font:400 7.5px var(--mono);fill:var(--muted)}
svg .role{font:600 7px var(--mono);letter-spacing:.08em}
svg .band{font:500 7px var(--mono);letter-spacing:.14em;fill:#f5f5f5}
svg .arrow-label{font:500 8px var(--mono);letter-spacing:.06em}
svg .eyebrow-t{font:500 8px var(--mono);letter-spacing:.16em;fill:var(--muted)}
svg .legend{font:400 9px var(--sans);fill:var(--muted)}
footer{border-top:1px solid var(--rule);padding-top:1.5rem;margin-top:3rem;font-size:.85rem;line-height:1.6;color:var(--muted);max-width:84ch}
footer p+p{margin-top:.6rem}"""


def page():
    warn, parts, rows = [], [], []
    for ph in PHASES:
        names = {k: name for k, c, r, name, *_ in ph["nodes"]}
        rows.append(f'<tr><td>{ph["n"]}</td><td>{ph["labs"][5:]}</td>'
                    f'<td><code>{escape(names[ph["focal"]])}</code></td>'
                    f'<td>{len(ph["nodes"])}</td>'
                    f'<td>{escape(ph["bar"]["name"]) if ph["bar"] else "none"}</td>'
                    f'<td>{", ".join(c["name"] for c in ph["cross"]) or "none"}</td></tr>')
        parts.append(f'<section><p class="eyebrow">High-level · {ph["labs"]}</p><h2>{escape(ph["h"])}</h2>'
                     f'<p class="cap">{ph["cap"]}</p><p class="note">{ph["note"]}</p>'
                     f'<div class="scroll">{svg(ph, warn)}</div></section>')
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Hermes lab as one pipeline, phase 0 to phase 5 · high-level diagrams</title>
<meta name="claude:search" content="Six high-level pipeline diagrams, one per phase of a TypeScript teaching lab, showing the Hermes loop's sources, its admit, call, decide and record stages, and the rules that apply to the whole loop.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">High-level · Hermes SDK lab · phases 0–5</p>
<h1>The Hermes lab as one pipeline, phase 0 to phase 5</h1>
<p class="lede">Each diagram draws the lab from left to right: outside sources, then the boxes that admit, call, decide and record. Bars under the loop apply to all of it. The columns and rows stay fixed, so a box that appears or changes shows what that phase added.</p>
<table><thead><tr><th>Phase</th><th>Labs</th><th>Focal box</th><th>Boxes</th><th>Loop bar</th><th>Rules over the whole loop</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
{chr(10).join(parts)}
<footer>
<p><strong>Reading a diagram.</strong> The dark bands name the pipeline stages, and each box sits under its stage. The bar at the top of the loop drives the boxes its dashed lines reach. Bars under the loop apply to every box, and the right-hand strip names the concern of each bar. Source boxes name the wire or file format they use.</p>
<p><strong>Simplifications.</strong> The operator is not drawn: ApprovalPort and the parked-job queue stand for the person who answers. The context pack from lab 11 sits inside the loop bar. Lab 15's OpenTelemetry export is not drawn, because it reads finished traces offline.</p>
<p><strong>Departures from the type.</strong> Boxes are 64px high, not 80, so three rows fit under the loop bar. Source boxes sit level with the loop rows, so their wires run straight. Rows start under the bar position in phase 0 too, and the right strip stays reserved there, so columns line up across phases. Two short edges, HOLD and LAND, run down inside one column. Wire labels appear only on straight edges inside the loop. The canvas ends 56px under the cross-cutting bars instead of 112px, because the legend is one line.</p>
<p><strong>Sources and checks.</strong> Read from <code>hermes-sdk-lab/*/src</code>, <code>ROADMAP.md</code> and ADRs 0001, 0002, 0003, 0005 and 0006, at commit <code>c426370</code>. Layout follows diagram-design's high-level type. Checked with its <code>self_check.py</code> and <code>verify_geometry.py</code>.</p>
</footer>
</div>
</body>
</html>
"""
    return html, warn


if __name__ == "__main__":
    html, warn = page()
    open(sys.argv[1], "w").write(html)
    for w in warn:
        print("WARN", w)
    print("written", sys.argv[1])
