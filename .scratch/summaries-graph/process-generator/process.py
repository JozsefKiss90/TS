"""Six process diagrams, one per phase, on one shared 12-step grid.

Layout follows diagram-design references/type-process.md section 2 exactly.
Usage: python3 process.py <out.html>
"""
import sys
from html import escape

LANES = [("OPR", ["OPERATOR"]), ("HRM", ["HERMES", "CODE"]), ("MDL", ["MODEL"]),
         ("EVD", ["EVIDENCE"]), ("DSK", ["DISK"]), ("BEN", ["BENCH"])]
LANE_IX = {k: i for i, (k, _) in enumerate(LANES)}
STEPS = ["ADMIT", "SEARCH", "PACK", "CALL", "PARSE", "GATE", "PARK", "APPROVE", "TOOL", "RECORD", "LAND", "GRADE"]
SIX = {s: i for i, s in enumerate(STEPS)}
CHIPS = {"LS": ("--ls", "spec or call"), "DB": ("--db", "records"), "FL": ("--fl", "file on disk"),
         "TB": ("--tb", "scorecard"), "WB": ("--wb", "wire bytes")}
CHANGED = "#5a7d9a"

LABEL_W, SLOT, PAD, HEAD, LANE_H, NW, NH = 140, 112, 28, 36, 80, 100, 64
W = LABEL_W + len(STEPS) * SLOT + PAD


def cx(j): return LABEL_W + 8 + j * SLOT + NW // 2
def ytop(k): return HEAD + k * LANE_H
def ymid(k): return ytop(k) + LANE_H // 2
def ny(k): return ytop(k) + (LANE_H - NH) // 2


def N(step, lane, title, sub, tool, cin, cout, changed=False):
    return dict(step=step, lane=lane, title=title, sub=sub, tool=tool, cin=cin, cout=cout, changed=changed)


# Node catalogue. Each phase lists its nodes in job order.
ADMIT = N("ADMIT", "HRM", "Admit the spec", "JSON → TaskSpec", "TaskSpecSchema · 06", None, "LS")
SEARCH = N("SEARCH", "EVD", "Answer a search", "query → bundle", "MCP registerTool · 09", "LS", "DB")
PACK = N("PACK", "HRM", "Admit the pack", "bundles → pack", "admitContextPack · 11", "DB", "LS")
CALL0 = N("CALL", "MDL", "Mock streams", "request → SSE frames", "mock-server.ts · 01", None, "WB")
CALL = N("CALL", "MDL", "Model replies", "call → reply", "ModelGateway · 05", "LS", "WB")
CALL5 = N("CALL", "MDL", "Local model", "call → recorded reply", "OpenAICompatGateway", "LS", "WB")
PARSE0 = N("PARSE", "HRM", "Parse the reply", "bytes → Message", "MessageSchema · 04", "WB", None)
PARSE1 = N("PARSE", "HRM", "Read tool_use", "reply → tool call", "runTask · 07", "WB", "LS")
PARSE3 = N("PARSE", "HRM", "Read tool_use", "reply → tool call", "runGraph · 12", "WB", "LS")
GATE = N("GATE", "HRM", "Gate the call", "call → auto or hold", "gateToolCall · 07", "LS", "LS")
PARK = N("PARK", "DSK", "Park the job", "state → checkpoint", "CheckpointPort · 12", "LS", "FL")
APPROVE1 = N("APPROVE", "OPR", "Answer the ask", "held call → verdict", "ApprovalPort · 07", "LS", "LS")
APPROVE3 = N("APPROVE", "OPR", "Answer the queue", "checkpoint → verdict", "answerParked · 12", "FL", "FL")
TOOL = N("TOOL", "HRM", "Run the tool", "call → tool_result", "tools.ts · 07", "LS", "DB")
RECORD = N("RECORD", "DSK", "Append the trace", "events → JSONL", "TracePort · 07", "DB", "FL")
LAND = N("LAND", "DSK", "Land the output", "trace → artifact.json", "landTrace · 14", "FL", "FL")
GRADE4 = N("GRADE", "BEN", "Grade the run", "artifact → scorecard", "GRADERS, gate · 16", "FL", "TB")
GRADE5 = N("GRADE", "BEN", "Gate live runs", "series → verdict", "live gate · ADR 0005", "FL", "TB")

PHASES = [
    dict(n=0, changed=set(), labs="Labs 01–04", h="Phase 0 · two boxes: a call and a check",
         cap="The job is one HTTP exchange. The mock streams a reply, and Zod parses it before anything reads it.",
         note="Labs 02 and 03 change how the call is made (SDK, streaming, cancellation), not where it sits.",
         nodes=[CALL0, PARSE0], focal="PARSE"),
    dict(n=1, changed={"CALL", "PARSE"}, labs="Labs 05–08", h="Phase 1 · the spec, the gate, the operator and the trace",
         cap="The call moves behind the ModelGateway port. A TaskSpec is admitted first, and a held tool call "
             "waits for the operator before it runs. Every step is appended to the trace.",
         note="Lab 08 runs this whole row offline, with fakes and recorded fixtures.",
         nodes=[ADMIT, CALL, PARSE1, GATE, APPROVE1, TOOL, RECORD], focal="GATE"),
    dict(n=2, changed=set(), labs="Labs 09–11", h="Phase 2 · evidence arrives before the first call",
         cap="An MCP server answers the spec's evidence queries. Hermes admits the bundles as one context pack, "
             "and the pack goes into the first model call.",
         note="Labs 09 and 10 build and test the server. Lab 11 wires it into the loop.",
         nodes=[ADMIT, SEARCH, PACK, CALL, PARSE1, GATE, APPROVE1, TOOL, RECORD], focal="PACK"),
    dict(n=3, changed={"PARSE", "APPROVE"}, labs="Labs 12–13", h="Phase 3 · a held job is parked on disk",
         cap="The loop becomes a workflow graph walked by runGraph. A held call now parks the job in a checkpoint "
             "file, and the operator answers from the queue in a later process.",
         note="Lab 13 ran the same graph on LangGraph.js. ADR 0001 kept lab 12's interpreter.",
         nodes=[ADMIT, SEARCH, PACK, CALL, PARSE3, GATE, PARK, APPROVE3, TOOL, RECORD], focal="PARK"),
    dict(n=4, changed=set(), labs="Labs 14–16", h="Phase 4 · every run lands and is graded",
         cap="A finished trace lands as artifact.json. The bench grades the artifact, and the regression gate "
             "compares the scorecard with the frozen baseline.",
         note="Lab 15 exports the same run as OpenTelemetry spans. ADR 0002 keeps the trace as the record.",
         nodes=[ADMIT, SEARCH, PACK, CALL, PARSE3, GATE, PARK, APPROVE3, TOOL, RECORD, LAND, GRADE4],
         focal="GRADE"),
    dict(n=5, changed={"CALL", "GRADE"}, labs="Labs 17–18", h="Phase 5 · the same row with a live model",
         cap="A local model replaces the fake behind the same port, and its replies are recorded for replay. "
             "Live series pass through their own gate. No other box changes.",
         note="Lab 18 ran the loop through an Agent SDK. ADR 0006 keeps all seven jobs in lab 12's loop.",
         nodes=[ADMIT, SEARCH, PACK, CALL5, PARSE3, GATE, PARK, APPROVE3, TOOL, RECORD, LAND, GRADE5],
         focal="CALL"),
]

SANS_W, MONO_W = 5.0, 3.95  # px per char at 9px sans semibold and 6.5px mono


def svg(ph, warn):
    slug = f"lab-process-p{ph['n']}"
    nodes = [dict(x, changed=x["step"] in ph["changed"]) for x in ph["nodes"]]
    nodes[0]["cin"] = None
    nodes[-1]["cout"] = None
    used_chips = sorted({c for nd in nodes for c in (nd["cin"], nd["cout"]) if c},
                        key=list(CHIPS).index)
    has_color = any(nd["changed"] for nd in nodes)
    legend_h = 100 if has_color else 80
    H = HEAD + len(LANES) * LANE_H + legend_h
    focal_j = SIX[ph["focal"]]
    o = []
    title = ph["h"].split(" · ", 1)[1]
    title = title[0].upper() + title[1:]
    o.append(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-labelledby="{slug}-title {slug}-desc" style="min-width:{W}px">')
    o.append(f'<title id="{slug}-title">Phase {ph["n"]} · {escape(title)}</title>')
    o.append(f'<desc id="{slug}-desc">Process diagram of one Hermes job at the end of phase {ph["n"]}: '
             f'{len(nodes)} stages across operator, Hermes code, model, evidence server, disk and bench.</desc>')
    o.append('<defs><pattern id="dots-%s" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="var(--dot)"/></pattern>'
             '<marker id="arrow-%s" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0,8 3,0 6" fill="var(--muted)"/></marker>'
             '<marker id="arrow-accent-%s" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0,8 3,0 6" fill="var(--accent)"/></marker></defs>'
             % (ph["n"], ph["n"], ph["n"]))
    o.append(f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots-{ph["n"]})" opacity=".55"/>')
    for k in range(0, len(LANES), 2):
        o.append(f'<rect class="lane" x="{LABEL_W}" y="{ytop(k)}" width="{W - LABEL_W}" height="{LANE_H}"/>')
    legend_top = HEAD + len(LANES) * LANE_H
    o.append('<g class="rule" stroke-width=".8">' + "".join(
        f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in [ytop(k) for k in range(len(LANES))] + [legend_top]) + "</g>")
    o.append(f'<line class="label-rule" x1="{LABEL_W}" y1="{HEAD}" x2="{LABEL_W}" y2="{legend_top}"/>')
    o.append('<g class="actor" text-anchor="middle">')
    for k, (_, name) in enumerate(LANES):
        if len(name) == 1:
            o.append(f'<text x="70" y="{ymid(k) + 4}">{name[0]}</text>')
        else:
            o.append(f'<text x="70" y="{ymid(k) - 4}">{name[0]}</text><text x="70" y="{ymid(k) + 8}">{name[1]}</text>')
    o.append("</g>")
    # step header
    o.append('<g text-anchor="middle">')
    active = {SIX[nd["step"]] for nd in nodes}
    for j, lab in enumerate(STEPS):
        num = str(j + 1)
        cw = 20 if len(num) > 1 else 16
        x = cx(j)
        if j == focal_j:
            o.append(f'<rect x="{x - cw // 2}" y="8" width="{cw}" height="16" rx="8" fill="rgba(191,69,32,.20)"/>'
                     f'<text x="{x}" y="19" fill="var(--accent)" font-size="7" font-weight="600" class="mono">{num}</text>'
                     f'<text x="{x}" y="32" fill="var(--accent)" font-size="6" font-weight="500" letter-spacing=".12em" class="mono">{lab}</text>')
        else:
            op = "" if j in active else ' opacity=".45"'
            o.append(f'<g{op}><rect class="step-chip" x="{x - cw // 2}" y="8" width="{cw}" height="16" rx="8"/>'
                     f'<text class="step-num" x="{x}" y="19">{num}</text><text class="step-label" x="{x}" y="32">{lab}</text></g>')
    o.append("</g>")
    # connectors
    for a, b in zip(nodes, nodes[1:]):
        ja, jb = SIX[a["step"]], SIX[b["step"]]
        ka, kb = LANE_IX[a["lane"]], LANE_IX[b["lane"]]
        assert jb > ja, (a["step"], b["step"])
        foc = a["step"] == ph["focal"] or b["step"] == ph["focal"]
        cls = "connector focal" if foc else "connector"
        mk = f"url(#arrow-accent-{ph['n']})" if foc else f"url(#arrow-{ph['n']})"
        sx, sy = cx(ja) + NW // 2, ymid(ka)
        dx = cx(jb)
        if ka == kb:
            o.append(f'<line class="{cls}" x1="{sx}" y1="{sy}" x2="{dx - NW // 2}" y2="{sy}" marker-end="{mk}"/>')
        elif kb > ka:
            o.append(f'<path class="{cls}" d="M{sx} {sy} H{dx - 8} Q{dx} {sy} {dx} {sy + 8} V{ny(kb)}" marker-end="{mk}"/>')
        else:
            o.append(f'<path class="{cls}" d="M{sx} {sy} H{dx - 8} Q{dx} {sy} {dx} {sy - 8} V{ny(kb) + NH}" marker-end="{mk}"/>')
        # the horizontal run must cross only empty cells of the source lane
        for nd in nodes:
            if LANE_IX[nd["lane"]] == ka and ja < SIX[nd["step"]] < jb:
                warn.append(f"P{ph['n']}: {a['step']}→{b['step']} runs through {nd['step']}")
            if ka != kb and SIX[nd["step"]] == jb and nd is not b:
                warn.append(f"P{ph['n']}: column {b['step']} holds two nodes")
    # nodes
    o.append('<g text-anchor="middle">')
    for nd in nodes:
        j, k = SIX[nd["step"]], LANE_IX[nd["lane"]]
        x, y, c = cx(j) - NW // 2, ny(k), cx(j)
        foc = nd["step"] == ph["focal"]
        for field, w, lim in (("title", SANS_W, 92), ("sub", MONO_W, 92), ("tool", MONO_W, 92)):
            if len(nd[field]) * w > lim:
                warn.append(f"P{ph['n']}: {nd['step']} {field} '{nd[field]}' ~{len(nd[field]) * w:.0f}px")
        if foc:
            box = f'<rect class="node focal" x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6"/>'
            role = f'<rect class="role focal" x="{x + 4}" y="{y + 4}" width="20" height="10" rx="2"/><text class="role-text focal" x="{x + 14}" y="{y + 12}">{nd["lane"]}</text>'
            tfill = ""
        elif nd["changed"]:
            box = f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="rgba(90,125,154,.06)" stroke="rgba(90,125,154,.55)"/>'
            role = f'<rect x="{x + 4}" y="{y + 4}" width="20" height="10" rx="2" fill="rgba(90,125,154,.18)"/><text class="role-text" x="{x + 14}" y="{y + 12}" fill="{CHANGED}">{nd["lane"]}</text>'
            tfill = f' fill="{CHANGED}"'
        else:
            box = f'<rect class="node" x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6"/>'
            role = f'<rect class="role" x="{x + 4}" y="{y + 4}" width="20" height="10" rx="2"/><text class="role-text" x="{x + 14}" y="{y + 12}">{nd["lane"]}</text>'
            tfill = ""
        chips = ""
        for code, cxp in ((nd["cin"], x + 4), (nd["cout"], x + 80)):
            if code:
                chips += (f'<rect x="{cxp}" y="{y + 54}" width="16" height="8" rx="2" fill="var({CHIPS[code][0]})"/>'
                          f'<text class="data-text" x="{cxp + 8}" y="{y + 60}">{code}</text>')
        o.append(f'<g><rect class="node-mask" x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6"/>{box}{role}'
                 f'<text class="node-title" x="{c}" y="{y + 26}"{tfill}>{escape(nd["title"])}</text>'
                 f'<text class="node-sub" x="{c}" y="{y + 40}">{escape(nd["sub"])}</text>'
                 f'<text class="node-tool" x="{c}" y="{y + 52}">{escape(nd["tool"])}</text>{chips}</g>')
    o.append("</g>")
    # legend
    rows = [legend_top + 16, legend_top + 37, legend_top + 58, legend_top + 79]
    o.append(f'<g><text class="legend-key" x="144" y="{rows[0]}">STEPS</text>'
             f'<text class="legend-text" x="232" y="{rows[0]}">{len(active)} of 12 columns used · faded numbers are stages this phase does not have yet</text>')
    o.append(f'<text class="legend-key" x="144" y="{rows[1]}">DATA TYPE</text>')
    x = 232
    for code in used_chips:
        o.append(f'<rect x="{x}" y="{rows[1] - 7}" width="16" height="8" rx="2" fill="var({CHIPS[code][0]})"/>'
                 f'<text class="data-text" x="{x + 8}" y="{rows[1] - 1}" text-anchor="middle">{code}</text>'
                 f'<text class="legend-text" x="{x + 24}" y="{rows[1]}">{CHIPS[code][1]}</text>')
        x += 24 + int(len(CHIPS[code][1]) * 4.6) + 28
    o.append(f'<text class="legend-key" x="{x + 12}" y="{rows[1]}">LEFT IN · RIGHT OUT</text>')
    r = 2
    if has_color:
        o.append(f'<text class="legend-key" x="144" y="{rows[2]}">CONCERN</text>'
                 f'<rect x="232" y="{rows[2] - 8}" width="20" height="10" rx="2" fill="rgba(90,125,154,.18)" stroke="rgba(90,125,154,.55)"/>'
                 f'<text class="legend-text" x="260" y="{rows[2]}">stage kept, but its code changed in this phase</text>')
        r = 3
    o.append(f'<text class="legend-key" x="144" y="{rows[r]}">FLOW</text>'
             f'<line x1="232" y1="{rows[r] - 4}" x2="260" y2="{rows[r] - 4}" stroke="var(--accent)" stroke-width="1.2" marker-end="url(#arrow-accent-{ph["n"]})"/>'
             f'<text class="legend-text" x="272" y="{rows[r]}">into or out of the orange stage, the one this phase is about</text>'
             f'<line x1="532" y1="{rows[r] - 4}" x2="560" y2="{rows[r] - 4}" stroke="var(--muted)" marker-end="url(#arrow-{ph["n"]})"/>'
             f'<text class="legend-text" x="572" y="{rows[r]}">next stage of the same job</text></g>')
    o.append("</svg>")
    return "\n".join(o)


CSS = """*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#f5f5f5;--ink:#2d3142;--muted:#4f5d75;--soft:#5a6580;--accent:#bf4520;--accent-tint:rgba(191,69,32,.08);--rule:rgba(45,49,66,.12);--label-rule:rgba(45,49,66,.20);--lane:rgba(45,49,66,.018);--node:#fff;--node-stroke:rgba(45,49,66,.25);--chip:rgba(45,49,66,.12);--dot:rgba(45,49,66,.10);--db:#5e7a9b;--ls:#7c8f6f;--fl:#9c6b50;--tb:#b8915a;--wb:#6e6479;--sans:'Geist',system-ui,sans-serif;--serif:'Instrument Serif',serif;--mono:'Geist Mono',ui-monospace,monospace}
body{font-family:var(--sans);background:var(--paper);color:var(--ink);padding:3rem 2rem}
.frame{max-width:1560px;margin:0 auto}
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
svg text{font-family:var(--sans)}.mono{font-family:var(--mono)}.lane{fill:var(--lane)}.rule{stroke:var(--rule)}.label-rule{stroke:var(--label-rule)}.actor{fill:var(--muted);font:500 8px var(--mono);letter-spacing:.08em}.step-label{fill:var(--muted);font:500 6px var(--mono);letter-spacing:.12em}.step-chip{fill:var(--chip)}.step-num{fill:var(--ink);font:600 7px var(--mono)}.connector{fill:none;stroke:var(--muted);stroke-width:1}.connector.focal{stroke:var(--accent);stroke-width:1.2}.node-mask{fill:var(--paper)}.node{fill:var(--node);stroke:var(--node-stroke)}.node.focal{fill:var(--accent-tint);stroke:var(--accent);stroke-width:1.2}.role{fill:rgba(45,49,66,.10)}.role.focal{fill:rgba(191,69,32,.25)}.role-text{fill:var(--ink);font:600 6px var(--mono)}.role-text.focal{fill:var(--accent)}.node-title{fill:var(--ink);font:600 9px var(--sans)}.node-sub{fill:var(--muted);font:6.5px var(--mono)}.node-tool{fill:var(--soft);font:6.5px var(--mono)}.data-text{fill:white;font:700 5px var(--mono)}.legend-key{fill:var(--muted);font:500 7px var(--mono);letter-spacing:.12em}.legend-text{fill:var(--muted);font:8px var(--sans)}
footer{border-top:1px solid var(--rule);padding-top:1.5rem;margin-top:3rem;font-size:.85rem;line-height:1.6;color:var(--muted);max-width:84ch}
footer p+p{margin-top:.6rem}"""

ADDED = {0: "CALL, PARSE", 1: "ADMIT, GATE, APPROVE, TOOL, RECORD", 2: "SEARCH, PACK", 3: "PARK", 4: "LAND, GRADE", 5: "none"}


def page():
    warn, parts = [], []
    prev = set()
    rows = []
    for ph in PHASES:
        steps = [nd["step"] for nd in ph["nodes"]]
        changed = ", ".join(nd["step"] for nd in ph["nodes"] if nd["step"] in ph["changed"]) or "none"
        rows.append(f'<tr><td>{ph["n"]}</td><td>{ph["labs"][5:]}</td><td>{len(steps)} of 12</td>'
                    f'<td>{ADDED[ph["n"]]}</td><td>{changed}</td></tr>')
        assert set(ADDED[ph["n"]].replace("none", "").replace(" ", "").split(",")) - {""} == set(steps) - prev, ph["n"]
        prev = set(steps)
        parts.append(f'<section><p class="eyebrow">Process · {ph["labs"]}</p><h2>{escape(ph["h"])}</h2>'
                     f'<p class="cap">{ph["cap"]}</p><p class="note">{ph["note"]}</p>'
                     f'<div class="scroll">{svg(ph, warn)}</div></section>')
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hermes lab job stages, phase 0 to phase 5 · process diagrams</title>
<meta name="claude:search" content="Six process diagrams, one per phase of a TypeScript teaching lab, showing which stages a Hermes job has, who runs each stage, and what data enters and leaves it. Also called swimlane process maps.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">Process · Hermes SDK lab · phases 0–5</p>
<h1>Which stages a job has, phase 0 to phase 5</h1>
<p class="lede">All six diagrams use the same twelve stage columns and the same six lanes. A box appears in the phase whose labs add that stage. Phase 0 has two boxes, and phase 4 fills all twelve. Phase 5 adds no stage. It changes the code inside two of them.</p>
<table><thead><tr><th>Phase</th><th>Labs</th><th>Stages</th><th>Stages added</th><th>Stages whose code changed</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
{chr(10).join(parts)}
<footer>
<p><strong>Reading a diagram.</strong> Columns are stages of one job, left to right. Lanes say who runs the stage, and the badge in each box repeats the lane. Each box gives the stage's input and output, then the code that runs it with its lab number. The chips at the bottom of a box show the data type that enters (left) and leaves (right).</p>
<p><strong>Simplifications.</strong> The trace is written at every stage from phase 1 on, but only its closing write is drawn. Stages that loop, such as a second model call after a tool result, are drawn once. The order follows a held tool call. A call that needs no approval skips PARK and APPROVE.</p>
<p><strong>Sources.</strong> Read from <code>hermes-sdk-lab/*/src</code>, <code>ROADMAP.md</code> and ADRs 0001, 0002, 0005 and 0006, at commit <code>e49f2b4</code>. Layout follows diagram-design's process type. Checked with its <code>self_check.py</code> and <code>verify_geometry.py</code>.</p>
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
