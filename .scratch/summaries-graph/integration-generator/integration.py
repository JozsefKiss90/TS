"""Six DP-integration diagrams, one per phase: what plugs into the Hermes loop, over what wire.

Layout follows diagram-design references/type-dp-integration.md section 2, with one
documented deviation: the zone is sized for 5 side rows (col_h = 416) so the
evidence bar can sit level with side row 4 and stay inside the zone.
Usage: python3 integration.py <out.html>
"""
import sys
from html import escape

W = 1200
COL_TOP, COL_NH, STRIDE = 92, 64, 88
LEFT_X, RIGHT_X, SIDE_W = 40, 1000, 160
ZONE_X, ZONE_W, ZONE_Y = 260, 696, 72
COL_H = 5 * STRIDE - 24                     # deviation: 5 rows, see docstring
ZONE_BOTTOM = ZONE_Y + COL_H
PAD = 16
BAR_X, BAR_W = ZONE_X + PAD, ZONE_W - 2 * PAD
BAR_R = BAR_X + BAR_W                       # 940
ROW_TOP, ROW_H = COL_TOP + STRIDE - 4, 72   # 176
TOP_BAR = (ROW_TOP - 16 - 56, 56)           # focal bar: y 104..160
EVD_BAR = (388 - 22, 44)                    # cy 388, level with side row 4
FOOT_TOP = ZONE_BOTTOM + 52
FOOT_H, FOOT_GAP = 56, 8
RED, SLATE = "#b85450", "#5a7d9a"


def side_y(k): return COL_TOP + k * STRIDE
def side_cy(k): return side_y(k) + COL_NH // 2


PHASES = [
    dict(n=0, labs="Labs 01–04", zone="CLIENT CODE",
         h="Phase 0 · one client, one wire, one schema",
         cap="Client code talks to one service, the lab 01 mock, over HTTP with streamed events. "
             "MessageSchema is still a box inside the client, not yet a rule for every boundary.",
         note="Lab 01 writes the request by hand. Labs 02 and 03 move it into the Anthropic SDK and add streaming.",
         top=None,
         row=[dict(name="Client", sub="fetch → Anthropic SDK · labs 01–03", role="CLIENT", focal=True),
              dict(name="MessageSchema", sub="Zod parse of the reply · lab 04", role="PARSE", focal=True)],
         internal=[(0, 1, "BODY")], row_gap=184,
         evd=None,
         sources=[(1, dict(name="Mock server", sub="mock-server.ts · lab 01"), "row0", "HTTP SSE")],
         consumers=[(1, dict(name="Terminal", sub="parsed message or issues"), "row_last", "MESSAGE")],
         footers=[]),
    dict(n=1, labs="Labs 05–08", zone="HERMES LOOP",
         h="Phase 1 · the loop reaches the world through ports",
         cap="The loop calls the model through ModelGateway and writes every decision through TracePort. "
             "The spec plugs into the loop, the operator answers its asks, and Zod parses every input.",
         note="Lab 08 adds recorded fixtures, so the whole loop runs with no network.",
         top=dict(name="Supervisor loop", sub="runTask · bounds, gate, approval · lab 07", role="LOOP"),
         row=[dict(name="ModelGateway", sub="port · fake and SDK adapters · lab 05", role="PORT"),
              dict(name="TracePort", sub="port · JSON Lines events · lab 07", role="PORT", focal=True)],
         evd=None,
         sources=[(0, dict(name="Task specs", sub="tasks/*.json"), "top", "JSON"),
                  (1, dict(name="Model service", sub="lab 01 mock · fake"), "row0", "HTTP"),
                  (2, dict(name="Recorded fixtures", sub="replay JSON · lab 08"), "row0", "REPLAY")],
         consumers=[(0, dict(name="Operator", sub="terminal approver"), "top", "ASK"),
                    (1, dict(name="Trace files", sub="traces/*.jsonl"), "row_last", "JSONL")],
         footers=[dict(name="Zod boundary schemas", sub="TaskSpec · model reply · trace lines", label="PARSE",
                       color=RED)]),
    dict(n=2, labs="Labs 09–11", zone="HERMES LOOP",
         h="Phase 2 · evidence plugs in over stdio",
         cap="An MCP server joins the sources. The loop reads it through a fourth port, EvidencePort, whose "
             "adapter is an MCP client over stdio. The pack goes into the first model call.",
         note="Labs 09 and 10 build and test the server. Lab 11 adds the port and the context pack.",
         top=dict(name="Supervisor loop", sub="runTask · admits the context pack · lab 11", role="LOOP"),
         row=[dict(name="ModelGateway", sub="port · fake and SDK adapters · lab 05", role="PORT"),
              dict(name="TracePort", sub="port · JSON Lines events · lab 07", role="PORT", focal=True)],
         evd=dict(name="EvidencePort", sub="McpEvidenceAdapter · MCP client · lab 11", role="PORT", color=SLATE),
         sources=[(0, dict(name="Task specs", sub="tasks/*.json"), "top", "JSON"),
                  (1, dict(name="Model service", sub="lab 01 mock · fake"), "row0", "HTTP"),
                  (2, dict(name="Recorded fixtures", sub="replay JSON · lab 08"), "row0", "REPLAY"),
                  (3, dict(name="MCP evidence server", sub="search_evidence · labs 09–10"), "evd", "STDIO")],
         consumers=[(0, dict(name="Operator", sub="terminal approver"), "top", "ASK"),
                    (1, dict(name="Trace files", sub="traces/*.jsonl"), "row_last", "JSONL")],
         footers=[dict(name="Zod boundary schemas", sub="+ evidence bundle · context pack", label="PARSE",
                       color=RED)]),
    dict(n=3, labs="Labs 12–13", zone="HERMES LOOP",
         h="Phase 3 · a checkpoint port lets the operator answer later",
         cap="The loop becomes runGraph walking a workflow graph. CheckpointPort saves the job after every step, "
             "so the operator answers a parked job from a queue in another process.",
         note="Lab 13 ran the graph on LangGraph.js behind the same runGraph signature. ADR 0001 kept lab 12's interpreter.",
         top=dict(name="Workflow graph", sub="runGraph · park and resume · lab 12", role="LOOP"),
         row=[dict(name="ModelGateway", sub="port · lab 05", role="PORT"),
              dict(name="CheckpointPort", sub="port · checkpoint files · lab 12", role="PORT", color=SLATE),
              dict(name="TracePort", sub="port · JSON Lines · lab 07", role="PORT", focal=True)],
         evd=dict(name="EvidencePort", sub="McpEvidenceAdapter · MCP client · lab 11", role="PORT"),
         sources=[(0, dict(name="Task specs", sub="tasks/*.json"), "top", "JSON"),
                  (1, dict(name="Model service", sub="lab 01 mock · fake"), "row0", "HTTP"),
                  (2, dict(name="Recorded fixtures", sub="replay JSON · lab 08"), "row0", "REPLAY"),
                  (3, dict(name="MCP evidence server", sub="search_evidence · labs 09–10"), "evd", "STDIO")],
         consumers=[(0, dict(name="Operator", sub="parked-job queue"), "top", "QUEUE"),
                    (1, dict(name="Trace files", sub="traces/*.jsonl"), "row_last", "JSONL")],
         footers=[dict(name="Zod boundary schemas", sub="+ workflow graph · checkpoint", label="PARSE",
                       color=RED)]),
    dict(n=4, labs="Labs 14–16", zone="HERMES LOOP",
         h="Phase 4 · landed artifacts and a gate over the whole loop",
         cap="Every finished trace lands as artifact.json, a second output beside the trace. A benchmark gate "
             "now judges any loop that plugs into the bench, whatever runs inside it.",
         note="Lab 15 exports runs as OpenTelemetry spans offline. ADR 0002 keeps the trace as the record.",
         top=dict(name="Workflow graph", sub="runGraph · park and resume · lab 12", role="LOOP"),
         row=[dict(name="ModelGateway", sub="port · lab 05", role="PORT"),
              dict(name="CheckpointPort", sub="port · checkpoint files · lab 12", role="PORT"),
              dict(name="TracePort", sub="port · lands via runAndLand · lab 14", role="PORT", focal=True)],
         evd=dict(name="EvidencePort", sub="McpEvidenceAdapter · MCP client · lab 11", role="PORT"),
         sources=[(0, dict(name="Task specs", sub="tasks/ · golden tasks"), "top", "JSON"),
                  (1, dict(name="Model service", sub="lab 01 mock · fake"), "row0", "HTTP"),
                  (2, dict(name="Recorded fixtures", sub="replay JSON · lab 08"), "row0", "REPLAY"),
                  (3, dict(name="MCP evidence server", sub="search_evidence · labs 09–10"), "evd", "STDIO")],
         consumers=[(0, dict(name="Operator", sub="parked-job queue"), "top", "QUEUE"),
                    (1, dict(name="Trace files", sub="traces/*.jsonl"), "row_last", "JSONL"),
                    (2, dict(name="Landed artifacts", sub="artifacts/<run>/"), "row_last", "LAND")],
         footers=[dict(name="Zod boundary schemas", sub="+ artifact · golden tasks", label="PARSE", color=RED),
                  dict(name="Benchmark gate", sub="benchmark-v1 · scorecard · ADR 0003", label="GATE",
                       color=SLATE)]),
    dict(n=5, labs="Labs 17–18", zone="HERMES LOOP",
         h="Phase 5 · a live model behind the same port",
         cap="The model service becomes llama-server on the local GPU, reached through a new adapter behind "
             "the unchanged ModelGateway port. Live runs pass their own gate.",
         note="Lab 18 plugged an Agent SDK in as the whole loop. ADR 0006 kept every job in lab 12's loop.",
         top=dict(name="Workflow graph", sub="runGraph · park and resume · lab 12", role="LOOP"),
         row=[dict(name="ModelGateway", sub="port · OpenAICompatGateway · lab 17", role="PORT"),
              dict(name="CheckpointPort", sub="port · checkpoint files · lab 12", role="PORT"),
              dict(name="TracePort", sub="port · lands via runAndLand · lab 14", role="PORT", focal=True)],
         evd=dict(name="EvidencePort", sub="McpEvidenceAdapter · MCP client · lab 11", role="PORT"),
         sources=[(0, dict(name="Task specs", sub="tasks/ · golden tasks"), "top", "JSON"),
                  (1, dict(name="llama-server", sub="local Qwen · GPU", color=SLATE), "row0", "HTTP SSE"),
                  (2, dict(name="Recorded fixtures", sub="labs 08 and 17"), "row0", "REPLAY"),
                  (3, dict(name="MCP evidence server", sub="search_evidence · labs 09–10"), "evd", "STDIO")],
         consumers=[(0, dict(name="Operator", sub="parked-job queue"), "top", "QUEUE"),
                    (1, dict(name="Trace files", sub="traces/*.jsonl"), "row_last", "JSONL"),
                    (2, dict(name="Landed artifacts", sub="artifacts/<run>/"), "row_last", "LAND")],
         footers=[dict(name="Zod boundary schemas", sub="+ OpenAI-compatible reply · recording", label="PARSE",
                       color=RED),
                  dict(name="Benchmark gate", sub="benchmark-v1 · live baseline · ADRs 0003, 0005", label="GATE")]),
]

MONO_8 = 4.85  # px per char, 8px Geist Mono


def rgba(hexc, a):
    h = hexc.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def svg(ph, warn):
    n = ph["n"]
    slug = f"lab-integration-p{n}"
    o, conn, labels = [], [], []
    focal_top = ph["top"] is not None
    # platform geometry
    rown = len(ph["row"])
    gap = ph.get("row_gap", 16)
    node_w = (BAR_W - (rown - 1) * gap) / rown
    rects = {}
    if ph["top"]:
        rects["top"] = (BAR_X, TOP_BAR[0], BAR_W, TOP_BAR[1])
    for j, nd in enumerate(ph["row"]):
        rects[f"row{j}"] = (BAR_X + j * (node_w + gap), ROW_TOP, node_w, ROW_H)
    rects["row_last"] = rects[f"row{rown - 1}"]
    if ph["evd"]:
        rects["evd"] = (BAR_X, EVD_BAR[0], BAR_W, EVD_BAR[1])
    focal_keys = {"top"} if focal_top else set()
    focal_keys |= {f"row{j}" for j, nd in enumerate(ph["row"]) if nd.get("focal")}
    if rects["row_last"] == rects.get(f"row{rown - 1}") and ph["row"][-1].get("focal"):
        focal_keys.add("row_last")
    n_focal = (1 if focal_top else 0) + sum(1 for nd in ph["row"] if nd.get("focal"))
    if n_focal != 2:
        warn.append(f"P{n}: {n_focal} focal components, the type needs exactly 2")
    n_footer = len(ph["footers"])
    foot_bottom = FOOT_TOP + FOOT_H if n_footer else FOOT_TOP - FOOT_GAP
    foot_w = (W - 80 - (n_footer - 1) * FOOT_GAP) / max(n_footer, 1)

    def foot_rect(k):
        return (40 + k * (foot_w + FOOT_GAP), FOOT_TOP, foot_w, FOOT_H)
    H = max(600, foot_bottom + 84)
    legend_y = H - 52

    def style(target_key, label):
        if target_key in focal_keys:
            return "var(--accent)", "1.4", "", f"url(#arrow-focal-{n})", "var(--accent)"
        return "var(--muted)", "1.2", "", f"url(#arrow-{n})", "var(--muted)"

    def label_at(x, y, text, color, anchor="middle"):
        tw = len(text) * MONO_8
        x0 = x - tw / 2 if anchor == "middle" else (x if anchor == "start" else x - tw)
        labels.append(f'<rect x="{x0 - 3:.0f}" y="{y - 8}" width="{tw + 6:.0f}" height="11" fill="var(--paper)"/>'
                      f'<text class="arrow-label" x="{x:.0f}" y="{y}" text-anchor="{anchor}" fill="{color}">{text}</text>')

    # sources -> platform
    for k, node, target, lab in ph["sources"]:
        tx, ty, tw, th = rects[target]
        sy, sx = side_cy(k), LEFT_X + SIDE_W
        stroke, width, dash, mk, lc = style(target, lab)
        if ty <= sy <= ty + th:
            conn.append(f'<path d="M{sx} {sy} H{tx}" fill="none" stroke="{stroke}" stroke-width="{width}" marker-end="{mk}"/>')
            label_at((sx + tx) / 2, sy - 7, lab, lc)
        else:  # come up from below through the corridor into the lower part of the target
            ey = ty + th - 20
            cxr = 248
            conn.append(f'<path d="M{sx} {sy} H{cxr - 8} Q{cxr} {sy} {cxr} {sy - 8} V{ey + 8} Q{cxr} {ey} {cxr + 8} {ey} H{tx}" '
                        f'fill="none" stroke="{stroke}" stroke-width="{width}" marker-end="{mk}"/>')
            label_at((sx + cxr - 8) / 2, sy - 7, lab, lc)
    # platform -> consumers
    for k, node, source, lab in ph["consumers"]:
        sx_, sy_, sw, sh = rects[source]
        ex, cy = sx_ + sw, side_cy(k)
        stroke, width, dash, mk, lc = style(source, lab)
        if sy_ <= cy <= sy_ + sh:
            conn.append(f'<path d="M{ex:.0f} {cy} H{RIGHT_X}" fill="none" stroke="{stroke}" stroke-width="{width}" marker-end="{mk}"/>')
            label_at((ZONE_X + ZONE_W + RIGHT_X) / 2, cy - 7, lab, lc)
        else:
            oy = sy_ + sh - 20
            cxr = 972
            conn.append(f'<path d="M{ex:.0f} {oy} H{cxr - 8} Q{cxr} {oy} {cxr} {oy + 8} V{cy - 8} Q{cxr} {cy} {cxr + 8} {cy} H{RIGHT_X}" '
                        f'fill="none" stroke="{stroke}" stroke-width="{width}" marker-end="{mk}"/>')
            label_at(cxr + 6, (oy + cy) // 2 + 3, lab, lc, anchor="start")
    # internal row edges (adjacent only)
    for a, b, lab in ph.get("internal", []):
        ax, ay, aw, ah = rects[f"row{a}"]
        bx = rects[f"row{b}"][0]
        assert b == a + 1
        y = ay + ah // 2
        foc = f"row{a}" in focal_keys or f"row{b}" in focal_keys
        stroke, mk = ("var(--accent)", f"url(#arrow-focal-{n})") if foc else ("var(--muted)", f"url(#arrow-{n})")
        conn.append(f'<path d="M{ax + aw:.0f} {y} H{bx:.0f}" fill="none" stroke="{stroke}" stroke-width="1.4" marker-end="{mk}"/>')
        label_at((ax + aw + bx) / 2, y - 7, lab, stroke)
    # loop bar -> each row node: trigger drop
    if ph["top"]:
        for j in range(rown):
            x, y, w, h = rects[f"row{j}"]
            conn.append(f'<path d="M{x + w / 2:.0f} {TOP_BAR[0] + TOP_BAR[1]} V{y}" fill="none" stroke="var(--muted)" '
                        f'stroke-width="1" stroke-dasharray="4,3" marker-end="url(#arrow-{n})"/>')
    # footer -> zone bottom (auth style)
    zone_cx = ZONE_X + ZONE_W // 2
    for k, f in enumerate(ph["footers"]):
        fx, fy, fw, _ = foot_rect(k)
        ax = fx + fw / 2 if n_footer > 1 else zone_cx
        assert ZONE_X < ax < ZONE_X + ZONE_W
        conn.append(f'<path d="M{ax:.0f} {fy} V{ZONE_BOTTOM}" fill="none" stroke="var(--accent)" stroke-width="1.2" '
                    f'stroke-dasharray="5,4" marker-end="url(#arrow-accent-{n})"/>')
        label_at(ax + 8, ZONE_BOTTOM + 26, f["label"], "var(--accent)", anchor="start")

    # --- emit
    title = ph["h"].split(" · ", 1)[1]
    o.append(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-labelledby="{slug}-title {slug}-desc" style="min-width:{W}px">')
    o.append(f'<title id="{slug}-title">Phase {n} · {escape(title[0].upper() + title[1:])}</title>')
    o.append(f'<desc id="{slug}-desc">Integration diagram of the Hermes lab at the end of phase {n}: which sources '
             f'plug into the loop, which outputs plug out, and the wire each one uses.</desc>')
    o.append("<defs>" + "".join(
        f'<marker id="{mid}-{n}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{c}"/></marker>'
        for mid, c in (("arrow", "var(--muted)"), ("arrow-accent", "var(--accent)"), ("arrow-focal", "var(--accent)"))) +
        f'<pattern id="dots-{n}" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="0.8" fill="rgba(45,49,66,.10)"/></pattern></defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="var(--paper)"/><rect width="{W}" height="{H}" fill="url(#dots-{n})" opacity=".55"/>')
    # zone
    o.append(f'<rect x="{ZONE_X}" y="{ZONE_Y}" width="{ZONE_W}" height="{COL_H}" rx="8" fill="rgba(45,49,66,.025)" stroke="rgba(45,49,66,.32)" stroke-dasharray="6,4"/>')
    zl = ph["zone"]
    o.append(f'<rect x="{ZONE_X + 16}" y="{ZONE_Y - 6}" width="{len(zl) * 6.2 + 16:.0f}" height="12" fill="var(--paper)"/>'
             f'<text class="eyebrow-t" x="{ZONE_X + 24}" y="{ZONE_Y + 3}">{zl}</text>')
    o.append('<text class="eyebrow-t" x="40" y="80">SOURCES</text>'
             f'<text class="eyebrow-t" x="{RIGHT_X + SIDE_W}" y="80" text-anchor="end">CONSUMERS</text>')
    o.extend(conn)
    o.extend(labels)

    def box(x, y, w, h, nd, focal, bar=False):
        c = nd.get("color")
        if focal:
            fill, stroke, sw, tcol, rcol = "rgba(191,69,32,.08)", "var(--accent)", "1.4", "var(--ink)", "var(--accent)"
        elif c:
            fill, stroke, sw, tcol, rcol = rgba(c, .06), rgba(c, .35), ".8" if bar else "1", c, rgba(c, .85)
        elif bar:
            fill, stroke, sw, tcol, rcol = "rgba(45,49,66,.05)", "rgba(45,49,66,.32)", ".8", "var(--ink)", "var(--muted)"
        else:
            fill, stroke, sw, tcol, rcol = "#fff", "rgba(45,49,66,.32)", "1", "var(--ink)", "var(--muted)"
        s = (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="6" fill="var(--paper)"/>'
             f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        if nd.get("role"):
            rw = len(nd["role"]) * 4.6 + 10
            s += (f'<rect x="{x + w - rw - 8:.0f}" y="{y + 8}" width="{rw:.0f}" height="12" rx="2" fill="none" stroke="{rcol}" stroke-width=".8"/>'
                  f'<text class="role" x="{x + w - rw / 2 - 8:.0f}" y="{y + 17}" text-anchor="middle" fill="{rcol}">{nd["role"]}</text>')
        if bar:
            s += (f'<text class="name" x="{x + 16:.0f}" y="{y + h / 2 + 4:.0f}" fill="{tcol}">{escape(nd["name"])}</text>'
                  f'<text class="sub" x="{x + 32 + len(nd["name"]) * 6.2:.0f}" y="{y + h / 2 + 4:.0f}">{escape(nd["sub"])}</text>')
        else:
            s += (f'<text class="name" x="{x + w / 2:.0f}" y="{y + h / 2 - 2:.0f}" text-anchor="middle" fill="{tcol}">{escape(nd["name"])}</text>'
                  f'<text class="sub" x="{x + w / 2:.0f}" y="{y + h / 2 + 12:.0f}" text-anchor="middle">{escape(nd["sub"])}</text>')
            if len(nd["sub"]) * 4.3 > w - 12:
                warn.append(f"P{n}: '{nd['sub']}' overflows {nd['name']}")
        return s

    if ph["top"]:
        o.append(box(*rects["top"], ph["top"], True, bar=True))
    for j, nd in enumerate(ph["row"]):
        o.append(box(*rects[f"row{j}"], nd, nd.get("focal", False)))
    if ph["evd"]:
        o.append(box(*rects["evd"], ph["evd"], False, bar=True))
    for k, nd, *_ in ph["sources"]:
        o.append(box(LEFT_X, side_y(k), SIDE_W, COL_NH, nd, False))
    for k, nd, *_ in ph["consumers"]:
        o.append(box(RIGHT_X, side_y(k), SIDE_W, COL_NH, nd, False))
    for k, f in enumerate(ph["footers"]):
        o.append(box(*foot_rect(k), f, False, bar=True))
    # legend
    items = [("var(--accent)", "1.4", "", "touches the loop or the trace (focal)"),
             ("var(--muted)", "1.2", "", "plugs into a port"),
             ("var(--muted)", "1", "4,3", "loop calls the port")]
    if ph["footers"]:
        items.append(("var(--accent)", "1.2", "5,4", "applies to the whole loop"))
    if not ph["top"]:
        items = [("var(--accent)", "1.4", "", "touches the client or its schema (focal)")]
    o.append(f'<line x1="40" y1="{legend_y - 18}" x2="{W - 40}" y2="{legend_y - 18}" stroke="rgba(45,49,66,.12)"/>'
             f'<text class="eyebrow-t" x="40" y="{legend_y - 4}">LEGEND</text>')
    lx = 110
    for col, wdt, dash, text in items:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        mk = "arrow-focal" if "accent" in col else "arrow"
        o.append(f'<line x1="{lx}" y1="{legend_y - 7}" x2="{lx + 28}" y2="{legend_y - 7}" stroke="{col}" stroke-width="{wdt}"{d} marker-end="url(#{mk}-{n})"/>'
                 f'<text class="legend" x="{lx + 36}" y="{legend_y - 4}">{text}</text>')
        lx += 36 + len(text) * 4.7 + 28
    colors = []
    if any(f.get("color") == RED for f in ph["footers"]):
        colors.append((RED, "boundary concern"))
    if any(x.get("color") == SLATE for x in [ph.get("evd") or {}] + ph["row"] + [s[1] for s in ph["sources"]] + ph["footers"]):
        colors.append((SLATE, "new or replaced in this phase"))
    lx = 110
    for c, text in colors:
        o.append(f'<rect x="{lx}" y="{legend_y + 8}" width="20" height="10" rx="2" fill="{rgba(c, .06)}" stroke="{rgba(c, .35)}"/>'
                 f'<text class="legend" x="{lx + 28}" y="{legend_y + 17}">{text}</text>')
        lx += 28 + len(text) * 4.7 + 28
    o.append(f'<rect x="{lx}" y="{legend_y + 8}" width="20" height="10" rx="2" fill="rgba(191,69,32,.08)" stroke="var(--accent)"/>'
             f'<text class="legend" x="{lx + 28}" y="{legend_y + 17}">focal: {"the loop and the trace port" if ph["top"] else "the client and its schema"}</text>')
    o.append("</svg>")
    return "\n".join(o)


CSS = """*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#f5f5f5;--ink:#2d3142;--muted:#4f5d75;--soft:#5a6580;--rule:rgba(45,49,66,.12);--accent:#bf4520;--link:#2e5aa8;--sans:'Geist',system-ui,sans-serif;--serif:'Instrument Serif',serif;--mono:'Geist Mono',ui-monospace,monospace}
body{font-family:var(--sans);background:var(--paper);color:var(--ink);padding:3rem 2rem}
.frame{max-width:1240px;margin:0 auto}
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
svg .arrow-label{font:500 8px var(--mono);letter-spacing:.06em}
svg .eyebrow-t{font:500 8px var(--mono);letter-spacing:.16em;fill:var(--muted)}
svg .legend{font:400 9px var(--sans);fill:var(--muted)}
footer{border-top:1px solid var(--rule);padding-top:1.5rem;margin-top:3rem;font-size:.85rem;line-height:1.6;color:var(--muted);max-width:84ch}
footer p+p{margin-top:.6rem}"""


def page():
    warn, parts, rows = [], [], []
    for ph in PHASES:
        ports = [nd["name"] for nd in ph["row"] if nd.get("role") == "PORT"] + ([ph["evd"]["name"]] if ph["evd"] else [])
        rows.append(f'<tr><td>{ph["n"]}</td><td>{ph["labs"][5:]}</td>'
                    f'<td>{", ".join(ports) or "none"}</td>'
                    f'<td>{len(ph["sources"])}</td><td>{len(ph["consumers"])}</td>'
                    f'<td>{", ".join(f["name"] for f in ph["footers"]) or "none"}</td></tr>')
        parts.append(f'<section><p class="eyebrow">Integration · {ph["labs"]}</p><h2>{escape(ph["h"])}</h2>'
                     f'<p class="cap">{ph["cap"]}</p><p class="note">{ph["note"]}</p>'
                     f'<div class="scroll">{svg(ph, warn)}</div></section>')
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>What plugs into the Hermes loop, phase 0 to phase 5 · integration diagrams</title>
<meta name="claude:search" content="Six hub-and-spoke integration diagrams, one per phase of a TypeScript teaching lab, showing which sources plug into the Hermes loop's ports, which outputs plug out, and the wire protocol of each connection.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">Integration · Hermes SDK lab · phases 0–5</p>
<h1>What plugs into the loop, phase 0 to phase 5</h1>
<p class="lede">Each diagram puts the outside world on two sides of the loop: sources on the left, consumers on the right, with the wire each one uses. In the middle, the loop reaches every outside service through a port. Ports appear one or two per phase, and the loop above them is rewritten once, in phase 3.</p>
<table><thead><tr><th>Phase</th><th>Labs</th><th>Ports</th><th>Sources</th><th>Consumers</th><th>Rules over the whole loop</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
{chr(10).join(parts)}
<footer>
<p><strong>Reading a diagram.</strong> The dashed zone is the Hermes code. The bar at its top is the loop, the boxes under it are its ports, and dashed grey drops mean the loop calls that port. Full-width bars under the zone apply to the whole loop, not to one box. Every wire carries its protocol or file format.</p>
<p><strong>Simplifications.</strong> The model service is drawn as a source because the diagram follows replies in, not requests out. The operator's verdict returns along the same wire as the ask. ApprovalPort, TaskSpec admission and the context pack sit inside the loop bar rather than in boxes of their own. Lab 15's OpenTelemetry export is not drawn, because it reads finished traces offline.</p>
<p><strong>Sources and checks.</strong> Read from <code>hermes-sdk-lab/*/src</code>, <code>ROADMAP.md</code> and ADRs 0001, 0002, 0003, 0005 and 0006, at commit <code>9b3768c</code>. Layout follows diagram-design's DP integration type, with three departures from its defaults: a taller zone, so the evidence bar sits level with its source; a wider gap between phase 0's two boxes, to fit the wire label; and two footer bars side by side instead of stacked, so neither bar's line runs through the other. Checked with its <code>self_check.py</code> and <code>verify_geometry.py</code>.</p>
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
