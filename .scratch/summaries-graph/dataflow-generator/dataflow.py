"""Six data-flow diagrams, one per phase, on one shared 4-lane x 6-step grid.

Layout follows diagram-design references/type-data-flow.md section 2.
Each phase has exactly one labelled accent handoff: the payload that phase
first sends into a new role.  Usage: python3 dataflow.py <out.html>
"""
import sys
from html import escape

LANES = [("OPR", ["OPERATOR", ""]), ("HRM", ["HERMES", "CODE"]), ("SVC", ["MODEL &", "EVIDENCE"]),
         ("RDR", ["READERS", "& BENCH"])]
LIX = {k: i for i, (k, _) in enumerate(LANES)}
STEPS = ["SPECIFY", "GROUND", "PREPARE", "GENERATE", "DECIDE", "FINISH"]
CHIPS = {"LS": ("--ls", "spec or call"), "DB": ("--db", "records"), "FL": ("--fl", "file on disk"),
         "TB": ("--tb", "scorecard"), "WB": ("--wb", "wire bytes")}
SLATE = "#5a7d9a"

LABEL_W, SLOT, PAD, HEAD, LANE_H, NW, NH = 140, 112, 28, 36, 80, 100, 64
W = LABEL_W + len(STEPS) * SLOT + PAD


def cx(j): return LABEL_W + j * SLOT + SLOT // 2
def ytop(k): return HEAD + k * LANE_H
def ymid(k): return ytop(k) + LANE_H // 2
def ny(k): return ytop(k) + 8


def N(key, title, sub, tool, cin, cout):
    lane, step = key[:3], int(key[3]) - 1
    return dict(key=key, lane=lane, step=step, title=title, sub=sub, tool=tool, cin=cin, cout=cout)


OPR1 = N("OPR1", "Write the spec", "task → JSON file", "tasks/*.json", None, "LS")
RDR1 = N("RDR1", "Pick a golden task", "task file → spec", "admitGoldenTasks · 16", None, "LS")
HRM1 = N("HRM1", "Admit the spec", "JSON → TaskSpec", "TaskSpecSchema · 06", "LS", "LS")
SVC2 = N("SVC2", "Answer a search", "query → bundle", "MCP registerTool · 09", "LS", "DB")
HRM3_0 = N("HRM3", "Build the request", "prompt → body", "client.ts · 01–03", None, "WB")
HRM3 = N("HRM3", "Admit the pack", "bundles → pack", "admitContextPack · 11", "DB", "LS")
SVC4_0 = N("SVC4", "Mock replies", "request → SSE", "mock-server.ts · 01", "WB", "WB")
SVC4 = N("SVC4", "Model replies", "call → reply", "ModelGateway · 05", "LS", "WB")
SVC4_5 = N("SVC4", "Local model", "call → recorded reply", "OpenAICompatGateway", "LS", "WB")
HRM5_0 = N("HRM5", "Parse the reply", "bytes → Message", "MessageSchema · 04", "WB", None)
HRM5 = N("HRM5", "Gate the call", "reply → auto or hold", "gateToolCall · 07", "WB", "LS")
HRM5_3 = N("HRM5", "Gate and park", "held call → checkpoint", "runGraph · 12", "WB", "FL")
OPR5 = N("OPR5", "Answer the ask", "held call → verdict", "ApprovalPort · 07", "LS", "LS")
OPR5_3 = N("OPR5", "Answer the queue", "checkpoint → verdict", "answerParked · 12", "FL", "FL")
HRM6 = N("HRM6", "Run and record", "tool_result → trace", "tools.ts, TracePort", "LS", "FL")
HRM6_3 = N("HRM6", "Resume the job", "checkpoint → trace", "resumeJob · 12", "FL", "FL")
HRM6_4 = N("HRM6", "Land the run", "trace → artifact.json", "runAndLand · 14", "FL", "FL")
RDR6 = N("RDR6", "Read the trace", "JSONL → story", "read-trace.ts · 07", "FL", None)
RDR6_4 = N("RDR6", "Grade the artifact", "artifact → scorecard", "GRADERS, gate · 16", "FL", "TB")
RDR6_5 = N("RDR6", "Gate live series", "series → verdict", "live gate · ADR 0005", "FL", "TB")

# arrows: (from key, to key, style, label)
PHASES = [
    dict(n=0, labs="Labs 01–04", h="Phase 0 · the reply body is the first payload checked",
         cap="The only payloads are one request and one reply. The reply body crosses from the mock to the client, "
             "and MessageSchema checks it on arrival.",
         note="Labs 02 and 03 change how the request is sent (SDK, streaming), not which payloads exist.",
         nodes=[HRM3_0, SVC4_0, HRM5_0], changed=set(),
         arrows=[("HRM3", "SVC4", "muted", None), ("SVC4", "HRM5", "accent", "REPLY BODY")]),
    dict(n=1, labs="Labs 05–08", h="Phase 1 · the trace leaves the run",
         cap="The operator writes the spec, and the operator answers a held call. Hermes appends every step to a "
             "trace file. A reader diagnoses the run from that file alone.",
         note="Lab 08 replays this whole row offline from recorded fixtures.",
         nodes=[OPR1, HRM1, SVC4, HRM5, OPR5, HRM6, RDR6], changed={"SVC4"},
         arrows=[("OPR1", "HRM1", "trigger", None), ("HRM1", "SVC4", "muted", None), ("SVC4", "HRM5", "muted", None),
                 ("HRM5", "OPR5", "muted", None), ("OPR5", "HRM6", "muted", None),
                 ("HRM6", "RDR6", "accent", "TRACE FILE")]),
    dict(n=2, labs="Labs 09–11", h="Phase 2 · an evidence bundle enters before the first call",
         cap="An MCP server answers the spec's evidence queries with typed bundles. Hermes admits them as one "
             "context pack, and the pack goes into the first model call.",
         note="Labs 09 and 10 build and test the server. Lab 11 wires it into the loop.",
         nodes=[OPR1, HRM1, SVC2, HRM3, SVC4, HRM5, OPR5, HRM6, RDR6], changed=set(),
         arrows=[("OPR1", "HRM1", "trigger", None), ("HRM1", "SVC2", "muted", None),
                 ("SVC2", "HRM3", "accent", "BUNDLE"), ("HRM3", "SVC4", "muted", None),
                 ("SVC4", "HRM5", "muted", None), ("HRM5", "OPR5", "muted", None), ("OPR5", "HRM6", "muted", None),
                 ("HRM6", "RDR6", "link", None)]),
    dict(n=3, labs="Labs 12–13", h="Phase 3 · the checkpoint carries the verdict",
         cap="A held call parks the job in a checkpoint file. The operator writes a verdict into that file, and "
             "a later process resumes the job from it.",
         note="Lab 13 ran the same graph on LangGraph.js. ADR 0001 kept lab 12's interpreter.",
         nodes=[OPR1, HRM1, SVC2, HRM3, SVC4, HRM5_3, OPR5_3, HRM6_3, RDR6], changed={"HRM5", "OPR5"},
         arrows=[("OPR1", "HRM1", "trigger", None), ("HRM1", "SVC2", "muted", None), ("SVC2", "HRM3", "muted", None),
                 ("HRM3", "SVC4", "muted", None), ("SVC4", "HRM5", "muted", None), ("HRM5", "OPR5", "muted", None),
                 ("OPR5", "HRM6", "accent", "CHECKPOINT"), ("HRM6", "RDR6", "link", None)]),
    dict(n=4, labs="Labs 14–16", h="Phase 4 · the bench reads only the landed artifact",
         cap="The bench supplies the spec from a golden task. A finished run lands as artifact.json, and the "
             "graders read that file, not the live run.",
         note="Lab 15 exports the same run as OpenTelemetry spans. ADR 0002 keeps the trace as the record.",
         nodes=[RDR1, HRM1, SVC2, HRM3, SVC4, HRM5_3, OPR5_3, HRM6_4, RDR6_4], changed={"HRM6"},
         arrows=[("RDR1", "HRM1", "trigger", None), ("HRM1", "SVC2", "muted", None), ("SVC2", "HRM3", "muted", None),
                 ("HRM3", "SVC4", "muted", None), ("SVC4", "HRM5", "muted", None), ("HRM5", "OPR5", "muted", None),
                 ("OPR5", "HRM6", "muted", None), ("HRM6", "RDR6", "accent", "ARTIFACT")]),
    dict(n=5, labs="Labs 17–18", h="Phase 5 · a live reply enters the same loop",
         cap="A local model replaces the fake behind the same port. Its live reply enters the unchanged gate, "
             "and live series pass through their own gate.",
         note="Lab 18 ran the loop through an Agent SDK. ADR 0006 keeps all seven jobs in lab 12's loop.",
         nodes=[RDR1, HRM1, SVC2, HRM3, SVC4_5, HRM5_3, OPR5_3, HRM6_4, RDR6_5], changed={"SVC4", "RDR6"},
         arrows=[("RDR1", "HRM1", "trigger", None), ("HRM1", "SVC2", "muted", None), ("SVC2", "HRM3", "muted", None),
                 ("HRM3", "SVC4", "muted", None), ("SVC4", "HRM5", "accent", "LIVE REPLY"),
                 ("HRM5", "OPR5", "muted", None), ("OPR5", "HRM6", "muted", None), ("HRM6", "RDR6", "link", None)]),
]

STYLE = {"muted": ("var(--muted)", "1", None, "arr-muted"), "trigger": ("var(--muted)", "1", "4,3", "arr-muted"),
         "accent": ("var(--accent)", "1.2", None, "arr-accent"), "link": ("var(--link)", "1", None, "arr-link")}
FLOW_TEXT = {"muted": "data handoff", "trigger": "starts the job", "accent": "the payload this phase adds",
             "link": "read by a person or the bench"}
SANS_W, MONO_W = 5.0, 3.95


def svg(ph, warn):
    n = ph["n"]
    slug = f"lab-dataflow-p{n}"
    nodes = {nd["key"]: nd for nd in ph["nodes"]}
    occupied = {(nd["lane"], nd["step"]) for nd in ph["nodes"]}
    focal_arrow = [a for a in ph["arrows"] if a[2] == "accent"]
    assert len(focal_arrow) == 1
    focal = nodes[focal_arrow[0][1]]
    has_color = bool(ph["changed"])
    legend_h = 100 if has_color else 80
    H = HEAD + len(LANES) * LANE_H + legend_h
    legend_top = HEAD + len(LANES) * LANE_H
    m = lambda name: f"url(#{name}-{n})"
    o = []
    title = ph["h"].split(" · ", 1)[1]
    o.append(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-labelledby="{slug}-title {slug}-desc" style="min-width:{W}px">')
    o.append(f'<title id="{slug}-title">Phase {n} · {escape(title[0].upper() + title[1:])}</title>')
    o.append(f'<desc id="{slug}-desc">Data-flow diagram of one Hermes job at the end of phase {n}: which payloads '
             f'pass between the operator, Hermes code, the model and evidence services, and readers.</desc>')
    o.append(f'<defs><pattern id="dots-{n}" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern>'
             + "".join(f'<marker id="{mid}-{n}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="{col}"/></marker>'
                       for mid, col in (("arr-muted", "var(--muted)"), ("arr-accent", "var(--accent)"), ("arr-link", "var(--link)")))
             + "</defs>")
    o.append(f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots-{n})" opacity=".55"/>')
    for k in range(0, len(LANES), 2):
        o.append(f'<rect x="{LABEL_W}" y="{ytop(k)}" width="{W - LABEL_W}" height="{LANE_H}" fill="rgba(45,49,66,.018)"/>')
    o.append("".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="rgba(45,49,66,.12)" stroke-width=".8"/>'
                     for y in [ytop(k) for k in range(len(LANES))] + [legend_top]))
    o.append(f'<line x1="{LABEL_W}" y1="{HEAD}" x2="{LABEL_W}" y2="{legend_top}" stroke="rgba(45,49,66,.12)" stroke-width=".8"/>')
    for k, (_, name) in enumerate(LANES):
        if name[1]:
            o.append(f'<text class="lane-label" x="70" y="{ymid(k) - 4}">{escape(name[0])}</text><text class="lane-label" x="70" y="{ymid(k) + 8}">{escape(name[1])}</text>')
        else:
            o.append(f'<text class="lane-label" x="70" y="{ymid(k) + 3}">{escape(name[0])}</text>')
    active = {nd["step"] for nd in ph["nodes"]}
    for j, lab in enumerate(STEPS):
        x = cx(j)
        if j == focal["step"]:
            o.append(f'<rect x="{x - 16}" y="6" width="32" height="16" rx="8" fill="rgba(191,69,32,.20)"/>'
                     f'<text class="step-number" x="{x}" y="17" fill="var(--accent)" style="fill:var(--accent)">0{j + 1}</text>'
                     f'<text class="step-label" x="{x}" y="31" style="fill:var(--accent)">{lab}</text>')
        else:
            op = "" if j in active else ' opacity=".45"'
            o.append(f'<g{op}><rect x="{x - 16}" y="6" width="32" height="16" rx="8" fill="rgba(45,49,66,.12)"/>'
                     f'<text class="step-number" x="{x}" y="17">0{j + 1}</text><text class="step-label" x="{x}" y="31">{lab}</text></g>')
    # arrows (before nodes)
    label_svg = ""
    for fk, tk, style, label in ph["arrows"]:
        a, b = nodes[fk], nodes[tk]
        ka, kb, ja, jb = LIX[a["lane"]], LIX[b["lane"]], a["step"], b["step"]
        stroke, width, dash, marker = STYLE[style]
        attrs = f'fill="none" stroke="{stroke}" stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + f' marker-end="{m(marker)}"'
        if ja == jb:  # same step, cross lane: straight vertical between node edges
            x = cx(ja)
            y1, y2 = (ny(ka) + NH, ny(kb)) if kb > ka else (ny(ka), ny(kb) + NH)
            for k in range(min(ka, kb) + 1, max(ka, kb)):
                if (LANES[k][0], ja) in occupied:
                    warn.append(f"P{n}: {fk}→{tk} passes a node")
            o.append(f'<path d="M{x} {y1} V{y2}" {attrs}/>')
            vx, vy1, vy2 = x, y1, y2
        elif ka == kb:
            assert jb == ja + 1, (fk, tk)
            o.append(f'<path d="M{cx(ja) + NW // 2} {ymid(ka)} H{cx(jb) - NW // 2}" {attrs}/>')
            vx = None
        else:
            assert jb > ja
            for j in range(ja + 1, jb + 1):
                if (a["lane"], j) in occupied:
                    warn.append(f"P{n}: {fk}→{tk} horizontal run hits a node at step {j + 1}")
            for k in range(min(ka, kb) + 1, max(ka, kb)):
                if (LANES[k][0], jb) in occupied:
                    warn.append(f"P{n}: {fk}→{tk} vertical run hits a node in lane {LANES[k][0]}")
            sx, sy, dx = cx(ja) + NW // 2, ymid(ka), cx(jb)
            if kb > ka:
                o.append(f'<path d="M{sx} {sy} H{dx - 8} Q{dx} {sy} {dx} {sy + 8} V{ny(kb)}" {attrs}/>')
                vx, vy1, vy2 = dx, sy + 8, ny(kb)
            else:
                o.append(f'<path d="M{sx} {sy} H{dx - 8} Q{dx} {sy} {dx} {sy - 8} V{ny(kb) + NH}" {attrs}/>')
                vx, vy1, vy2 = dx, sy - 8, ny(kb) + NH
        if label:
            assert vx is not None
            ly = (vy1 + vy2) // 2 + 3
            tw = int(len(label) * 4.3) + 2
            lx = vx + 8
            label_svg += (f'<rect x="{lx - 2}" y="{ly - 7}" width="{tw + 4}" height="10" fill="var(--paper)"/>'
                          f'<text class="flow-label" x="{lx}" y="{ly}">{escape(label)}</text>')
    o.append(label_svg)
    # nodes
    for nd in ph["nodes"]:
        k, j = LIX[nd["lane"]], nd["step"]
        x, y, c = cx(j) - NW // 2, ny(k), cx(j)
        for field, w in (("title", SANS_W), ("sub", MONO_W), ("tool", MONO_W)):
            if len(nd[field]) * w > 92:
                warn.append(f"P{n}: {nd['key']} {field} '{nd[field]}' ~{len(nd[field]) * w:.0f}px")
        if nd is focal:
            box = f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="rgba(191,69,32,.08)" stroke="var(--accent)" stroke-width="1.2"/>'
            chip = f'<rect x="{x + 4}" y="{y + 4}" width="18" height="10" rx="3" fill="rgba(191,69,32,.25)"/><text class="role-text" x="{x + 13}" y="{y + 11}" style="fill:var(--accent)">{nd["lane"]}</text>'
            tf = ""
        elif nd["key"] in ph["changed"]:
            box = f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="rgba(90,125,154,.06)" stroke="rgba(90,125,154,.55)"/>'
            chip = f'<rect x="{x + 4}" y="{y + 4}" width="18" height="10" rx="3" fill="rgba(90,125,154,.18)"/><text class="role-text" x="{x + 13}" y="{y + 11}" style="fill:{SLATE}">{nd["lane"]}</text>'
            tf = f' style="fill:{SLATE}"'
        else:
            box = f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="#fff" stroke="rgba(45,49,66,.25)"/>'
            chip = f'<rect x="{x + 4}" y="{y + 4}" width="18" height="10" rx="3" fill="rgba(45,49,66,.10)"/><text class="role-text" x="{x + 13}" y="{y + 11}">{nd["lane"]}</text>'
            tf = ""
        chips = ""
        for code, px in ((nd["cin"], x + 4), (nd["cout"], x + 80)):
            if code:
                chips += (f'<rect x="{px}" y="{y + 54}" width="16" height="8" rx="3" fill="var({CHIPS[code][0]})"/>'
                          f'<text class="chip-text" x="{px + 8}" y="{y + 60}">{code}</text>')
        o.append(f'<g><rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="var(--paper)"/>{box}{chip}'
                 f'<text class="node-title" x="{c}" y="{y + 23}"{tf}>{escape(nd["title"])}</text>'
                 f'<text class="node-sub" x="{c}" y="{y + 35}">{escape(nd["sub"])}</text>'
                 f'<text class="node-tool" x="{c}" y="{y + 47}">{escape(nd["tool"])}</text>{chips}</g>')
    # legend
    rows = [legend_top + 16, legend_top + 37, legend_top + 58, legend_top + 79]
    o.append(f'<text class="legend-label" x="132" y="{rows[0] + 3}">STEPS</text>')
    x = 160
    for j, lab in enumerate(STEPS):
        foc = j == focal["step"]
        fill = "rgba(191,69,32,.20)" if foc else "rgba(45,49,66,.12)"
        tstyle = ' style="fill:var(--accent)"' if foc else ""
        o.append(f'<rect x="{x}" y="{rows[0] - 6}" width="24" height="12" rx="6" fill="{fill}"/>'
                 f'<text class="step-number" x="{x + 12}" y="{rows[0] + 2}"{tstyle}>0{j + 1}</text>'
                 f'<text class="legend-text" x="{x + 30}" y="{rows[0] + 3}"{tstyle}>{lab.capitalize()}</text>')
        x += 30 + int(len(lab) * 4.2) + 22
    used = [c for c in CHIPS if any(c in (nd["cin"], nd["cout"]) for nd in ph["nodes"])]
    o.append(f'<text class="legend-label" x="132" y="{rows[1] + 3}">DATA TYPE</text>')
    x = 160
    for code in used:
        o.append(f'<rect x="{x}" y="{rows[1] - 4}" width="16" height="8" rx="3" fill="var({CHIPS[code][0]})"/>'
                 f'<text class="chip-text" x="{x + 8}" y="{rows[1] + 2}">{code}</text>'
                 f'<text class="legend-text" x="{x + 22}" y="{rows[1] + 3}">{CHIPS[code][1]}</text>')
        x += 22 + int(len(CHIPS[code][1]) * 3.9) + 20
    o.append(f'<text class="legend-text" x="{x + 4}" y="{rows[1] + 3}" style="fill:var(--soft)">left chip = input · right chip = output</text>')
    r = 2
    if has_color:
        o.append(f'<text class="legend-label" x="132" y="{rows[2] + 3}">CONCERN</text>'
                 f'<rect x="160" y="{rows[2] - 5}" width="18" height="10" rx="3" fill="rgba(90,125,154,.18)" stroke="rgba(90,125,154,.55)"/>'
                 f'<text class="legend-text" x="184" y="{rows[2] + 3}">same box, new code this phase</text>'
                 f'<rect x="320" y="{rows[2] - 5}" width="18" height="10" rx="3" fill="rgba(191,69,32,.25)" stroke="var(--accent)"/>'
                 f'<text class="legend-text" x="344" y="{rows[2] + 3}">receives the payload this phase adds</text>')
        r = 3
    o.append(f'<text class="legend-label" x="132" y="{rows[r] + 3}">FLOW</text>')
    x = 160
    for style in ("muted", "trigger", "link", "accent"):
        if not any(a[2] == style for a in ph["arrows"]):
            continue
        stroke, width, dash, marker = STYLE[style]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<line x1="{x}" y1="{rows[r]}" x2="{x + 24}" y2="{rows[r]}" stroke="{stroke}" stroke-width="{width}"{d} marker-end="{m(marker)}"/>'
                 f'<text class="legend-text" x="{x + 32}" y="{rows[r] + 3}">{FLOW_TEXT[style]}</text>')
        x += 32 + int(len(FLOW_TEXT[style]) * 3.9) + 24
    o.append("</svg>")
    return "\n".join(o)


CSS = """*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#f5f5f5;--ink:#2d3142;--muted:#4f5d75;--soft:#5a6580;--rule:rgba(45,49,66,.12);--accent:#bf4520;--link:#2e5aa8;--db:#5e7a9b;--ls:#7c8f6f;--fl:#9c6b50;--tb:#b8915a;--wb:#6e6479;--sans:'Geist',system-ui,sans-serif;--serif:'Instrument Serif',serif;--mono:'Geist Mono',ui-monospace,monospace}
body{font-family:var(--sans);background:var(--paper);color:var(--ink);padding:3rem 2rem}
.frame{max-width:1120px;margin:0 auto}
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
.step-number,.step-label,.lane-label,.role-text,.chip-text,.legend-label{font-family:var(--mono);text-anchor:middle}
.step-number{fill:var(--ink);font-size:7px;font-weight:600}
.step-label{fill:var(--muted);font-size:7px;font-weight:500;letter-spacing:.12em}
.lane-label{fill:var(--muted);font-size:8px;font-weight:500;letter-spacing:.14em}
.role-text{fill:var(--ink);font-size:6px;font-weight:600}
.node-title{fill:var(--ink);font:600 9px var(--sans);text-anchor:middle}
.node-sub{fill:var(--muted);font:400 6.5px var(--mono);text-anchor:middle}
.node-tool{fill:var(--soft);font:400 6.5px var(--mono);text-anchor:middle}
.chip-text{fill:#fff;font-size:5px;font-weight:700}
.flow-label{fill:var(--accent);font:600 6.5px var(--mono);letter-spacing:.04em}
.legend-label{fill:var(--muted);font-size:7px;font-weight:500;letter-spacing:.12em;text-anchor:end}
.legend-text{fill:var(--muted);font:400 7px var(--sans)}
footer{border-top:1px solid var(--rule);padding-top:1.5rem;margin-top:3rem;font-size:.85rem;line-height:1.6;color:var(--muted);max-width:84ch}
footer p+p{margin-top:.6rem}"""


def page():
    warn, parts, rows = [], [], []
    for ph in PHASES:
        acc = [a for a in ph["arrows"] if a[2] == "accent"][0]
        nodes = {nd["key"]: nd for nd in ph["nodes"]}
        frm, to = nodes[acc[0]], nodes[acc[1]]
        lane_name = {k: " ".join(x for x in v if x) for k, v in LANES}
        rows.append(f'<tr><td>{ph["n"]}</td><td>{ph["labs"][5:]}</td><td>{acc[3].capitalize()}</td>'
                    f'<td>{lane_name[frm["lane"]].capitalize()} → {lane_name[to["lane"]].capitalize()}</td>'
                    f'<td>{escape(to["title"])}</td><td>{len(ph["nodes"])}</td></tr>')
        parts.append(f'<section><p class="eyebrow">Data flow · {ph["labs"]}</p><h2>{escape(ph["h"])}</h2>'
                     f'<p class="cap">{ph["cap"]}</p><p class="note">{ph["note"]}</p>'
                     f'<div class="scroll">{svg(ph, warn)}</div></section>')
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hermes lab payloads, phase 0 to phase 5 · data-flow diagrams</title>
<meta name="claude:search" content="Six data-flow diagrams, one per phase of a TypeScript teaching lab, showing which payloads pass between the operator, Hermes code, model and evidence services, and readers, and which payload each phase adds.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">Data flow · Hermes SDK lab · phases 0–5</p>
<h1>Which payload each phase adds, phase 0 to phase 5</h1>
<p class="lede">All six diagrams use the same four roles and six steps. Each phase adds one payload that crosses into a new role, drawn as the one labelled orange arrow. The box it enters is outlined in orange.</p>
<table><thead><tr><th>Phase</th><th>Labs</th><th>Payload added</th><th>From → to</th><th>Received by</th><th>Boxes</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
{chr(10).join(parts)}
<footer>
<p><strong>Reading a diagram.</strong> Lanes are roles, and the badge in each box repeats the lane. Each box gives what goes in and out, then the code that does it with its lab number. Chips show the data type entering (left) and leaving (right). A faded step number marks a step that phase does not use yet.</p>
<p><strong>Simplifications.</strong> Each diagram follows one job with one held tool call. Repeated model calls are drawn once. The trace is written at every step from phase 1 on, but only its final write is drawn. The verdict's return to the waiting run in phases 1 and 2 is part of the same box chain, not a separate arrow.</p>
<p><strong>Sources.</strong> Read from <code>hermes-sdk-lab/*/src</code>, <code>ROADMAP.md</code> and ADRs 0001, 0002, 0005 and 0006, at commit <code>0dd521d</code>. Layout follows diagram-design's data-flow type. Checked with its <code>self_check.py</code> and <code>verify_geometry.py</code>.</p>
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
