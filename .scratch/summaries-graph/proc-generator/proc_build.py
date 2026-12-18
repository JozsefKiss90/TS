"""Procedure chart renderer (AFMAN 38-102 symbols), one chart per file.

Adapted from diagram-design's scripts/build-procedure-chart-examples.py: the same
marks, header, flow, handoff, take-off, artifact key and legend markup. Here the
model is per chart, column widths come from the label text, handoffs may run
left, and a check prints text overlaps and line crossings.

charts.py declares the six Hermes procedures and writes the pages.
"""
import html
from dataclasses import dataclass, field

HEADER_Y, COLUMN_TOP, COLUMN_LABEL_Y, ROW_TOP, ROW_H = 40, 64, 84, 96, 68
PERSONNEL_R, PAPER_HALF, PERSONNEL_X = 11, 10, 92
CHART_DATE, ANALYST = "2026-12-18", "Claude"
P = {"paper": "#f5f5f5", "ink": "#2d3142", "muted": "#4f5d75", "soft": "#5a6580", "accent": "#bf4520",
     "fill": "#ffffff", "accent_tint": "rgba(191,69,32,0.08)", "band": "rgba(45,49,66,0.03)",
     "rule": "rgba(45,49,66,0.12)", "dots": "rgba(45,49,66,0.10)"}
SANS, MONO = "'Geist', sans-serif", "'Geist Mono', monospace"
SANS_W, MONO_W = 5.5, 4.9  # estimated px per character: 10px Geist, 8px Geist Mono
DISPOSITION_WORD = {"file": "filed", "destroy": "destroyed", "move": "moved out"}
LEGEND_NAMES = {"origination": "Origination", "operation": "Operation", "move": "Move", "delay": "Delay",
                "file": "File", "inspection": "Inspection", "information-take-off": "Information take-off",
                "destroy": "Destroy", "item-change": "Item change"}


def cy(step):
    return ROW_TOP + ROW_H * (step - 1) + ROW_H // 2


def esc(s):
    return html.escape(s, quote=True)


@dataclass
class Col:
    id: str
    label: str
    x0: int = 0
    x1: int = 0


@dataclass
class Art:
    id: str
    name: str
    source: str
    disposition: str
    offset: int


@dataclass
class Act:
    id: str
    step: int
    track: str
    symbol: str
    name: str
    column: str
    artifact: str | None = None
    target: str | None = None
    accent: bool = False


@dataclass
class Chart:
    phase: int
    root: str
    name: str
    title: str
    desc: str
    cols: list
    arts: list
    handoff_y: dict = field(default_factory=dict)  # handoff number -> px added below the row line

    def __post_init__(self):
        self.acts = []
        self.col = {c.id: c for c in self.cols}
        self.art = {f"{self.root}-{a.id}": a for a in self.arts}
        self.findings = []

    def staff(self, step, symbol, name, role):
        self.acts.append(Act(f"{self.root}-{len(self.acts) + 1:02d}", step, "personnel", symbol, name, role))

    def paper(self, step, symbol, name, column, artifact, target=None, accent=False):
        self.acts.append(Act(f"{self.root}-{len(self.acts) + 1:02d}", step, "paperwork", symbol, name, column,
                             f"{self.root}-{artifact}", f"{self.root}-{target}" if target else None, accent))

    # ------------------------------------------------------------ layout
    def layout(self):
        self.extra = getattr(self, "extra", {})
        for _ in range(6):
            self._layout()
            short = False
            for hid, a, b in self.handoffs():
                text = f"{hid} {self.col[a.column].label} → {self.col[b.column].label}"
                need = 8 + int(len(text) * MONO_W) + 32 - abs(self.sx(b) - self.sx(a))
                if need > 0:
                    left = min((self.col[a.column], self.col[b.column]), key=lambda c: c.x0)
                    self.extra[left.id] = self.extra.get(left.id, 0) + -(-need // 8) * 8
                    short = True
            if not short:
                return

    def _layout(self):
        staff = [a for a in self.acts if a.track == "personnel"]
        need = max([len(a.name) * SANS_W for a in staff]
                   + [len(f"{self.col[a.column].label.lower()} · {a.id}") * MONO_W for a in staff])
        self.personnel_x1 = int(-(-(PERSONNEL_X + 22 + need + 16) // 8) * 8)
        x = self.personnel_x1
        for c in self.cols:
            right = len(c.label) * 6.5 + 24
            for a in self.acts:
                if a.track == "paperwork" and a.column == c.id:
                    off = self.art[a.artifact].offset
                    w = max(len(a.name) * SANS_W, len(a.id) * MONO_W,
                            len(f"To {a.target}") * MONO_W if a.target else 0)
                    right = max(right, off + 20 + w + 16)
            c.x0, c.x1 = x, x + int(-(-right // 8) * 8) + self.extra.get(c.id, 0)
            x = c.x1
        self.width = x + 24

    def sx(self, a):
        return PERSONNEL_X if a.track == "personnel" else self.col[a.column].x0 + self.art[a.artifact].offset

    @staticmethod
    def half(a):
        return PERSONNEL_R + 1 if a.track == "personnel" else PAPER_HALF

    def line(self, art_key):
        return [a for a in self.acts if a.artifact == art_key]

    def handoffs(self):
        pairs = []
        for key in self.art:
            ln = self.line(key)
            pairs += [(a, b) for a, b in zip(ln, ln[1:]) if a.column != b.column]
        pairs.sort(key=lambda p: (p[0].step, self.sx(p[0])))
        return [(f"{self.root}-H{i + 1}", a, b) for i, (a, b) in enumerate(pairs)]

    def flows(self):
        staff = [a for a in self.acts if a.track == "personnel"]
        pairs = list(zip(staff, staff[1:]))
        for key in self.art:
            ln = self.line(key)
            pairs += [(a, b) for a, b in zip(ln, ln[1:]) if a.column == b.column]
        return pairs

    @staticmethod
    def mark(symbol, x, y, track, stroke, fill):
        common = f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"'
        open_common = f'fill="none" stroke="{stroke}" stroke-width="1.4"'
        if symbol == "operation":
            r = PERSONNEL_R if track == "personnel" else 9
            return f'<circle data-role="mark" cx="{x}" cy="{y}" r="{r}" {common}/>'
        if symbol == "origination":
            return f'<rect data-role="mark" x="{x - 8}" y="{y - 8}" width="16" height="16" {common}/>'
        if symbol == "inspection":
            s = PERSONNEL_R if track == "personnel" else 10
            return f'<polygon data-role="mark" points="{x},{y - s} {x + s},{y} {x},{y + s} {x - s},{y}" {common}/>'
        if symbol == "move":
            s = PERSONNEL_R if track == "personnel" else 10
            w = s // 2
            return (f'<polygon data-role="mark" points="{x - w},{y - s} {x + w},{y - s} {x + w},{y - 1} '
                    f'{x + s},{y - 1} {x},{y + s} {x - s},{y - 1} {x - w},{y - 1}" {common}/>')
        if symbol == "delay":
            return f'<path data-role="mark" d="M {x - 8},{y - 9} H {x} A 9,9 0 0,1 {x},{y + 9} H {x - 8} Z" {common}/>'
        if symbol == "file":
            return f'<polygon data-role="mark" points="{x - 10},{y - 9} {x + 10},{y - 9} {x},{y + 9}" {common}/>'
        if symbol == "information-take-off":
            return f'<path data-role="mark" d="M {x - 6},{y - 8} L {x + 6},{y} L {x - 6},{y + 8}" {open_common}/>'
        if symbol == "destroy":
            return (f'<path data-role="mark" d="M {x - 8},{y - 8} L {x + 8},{y + 8} M {x + 8},{y - 8} '
                    f'L {x - 8},{y + 8}" {open_common}/>')
        if symbol == "item-change":
            return f'<path data-role="mark" d="M {x - 9},{y - 3} H {x + 9} M {x - 9},{y + 3} H {x + 9}" {open_common}/>'
        raise ValueError(symbol)

    # ------------------------------------------------------------ svg
    def svg(self):
        self.layout()
        slug = f"lab-procedure-p{self.phase}"
        steps = max(a.step for a in self.acts)
        rows_bottom = ROW_TOP + ROW_H * steps
        key_top = rows_bottom + 16
        legend_top = key_top + 20 + 14 * len(self.arts) + 10
        height = legend_top + 52
        W = self.width
        self.boxes, self.segs = [], []
        o = []
        w = o.append
        w(f'<svg viewBox="0 0 {W} {height}" xmlns="http://www.w3.org/2000/svg" role="img" '
          f'aria-labelledby="{slug}-title {slug}-desc" data-diagram="procedure-chart" style="min-width:{W}px">')
        w(f'<title id="{slug}-title">{esc(self.title)}</title>')
        w(f'<desc id="{slug}-desc">{esc(self.desc)}</desc>')
        w('<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
          f'<circle cx="1" cy="1" r="0.9" fill="{P["dots"]}"/></pattern>'
          '<marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
          f'<polygon points="0 0, 8 3, 0 6" fill="{P["muted"]}"/></marker></defs>')
        w(f'<rect width="100%" height="100%" fill="{P["paper"]}"/>')
        w('<rect width="100%" height="100%" fill="url(#dots)" opacity="0.55"/>')

        w('<g data-role="columns">')
        allcols = [Col("personnel", "Personnel", 64, self.personnel_x1)] + self.cols
        for i, c in enumerate(allcols):
            kind = "personnel" if i == 0 else "element"
            fill = P["band"] if i % 2 == 0 else "none"
            w(f'<rect data-proc-column="{kind}" data-proc-column-id="{c.id}" data-proc-column-label="{esc(c.label)}" '
              f'x="{c.x0}" y="{COLUMN_TOP}" width="{c.x1 - c.x0}" height="{rows_bottom - COLUMN_TOP}" fill="{fill}"/>')
            w(f'<text x="{c.x0 + 12}" y="{COLUMN_LABEL_Y}" fill="{P["muted"]}" font-size="8" font-family="{MONO}" '
              f'letter-spacing="0.18em">{esc(c.label.upper())}</text>')
        for c in allcols[1:]:
            w(f'<line x1="{c.x0}" y1="{COLUMN_TOP}" x2="{c.x0}" y2="{rows_bottom}" stroke="{P["rule"]}" stroke-width="0.8"/>')
        w(f'<line x1="24" y1="{ROW_TOP}" x2="{allcols[-1].x1}" y2="{ROW_TOP}" stroke="{P["rule"]}" stroke-width="0.8"/>')
        for s in range(1, steps + 1):
            w(f'<text x="44" y="{cy(s) + 3}" fill="{P["soft"]}" font-size="9" font-family="{MONO}" '
              f'text-anchor="middle">{s:02d}</text>')
        w('</g>')

        w(f'<g data-proc-kind="procedure" data-block-id="{self.root}" data-block-name="{esc(self.name)}" '
          f'data-proc-date="{CHART_DATE}" data-proc-analyst="{ANALYST}">')
        w(f'<text x="24" y="{HEADER_Y}" fill="{P["ink"]}" font-size="11" font-weight="600" font-family="{SANS}">'
          f'{esc(self.name)}</text>')
        w(f'<text data-proc-label="header" x="{W - 24}" y="{HEADER_Y}" fill="{P["muted"]}" font-size="8" '
          f'font-family="{MONO}" text-anchor="end" letter-spacing="0.06em">{self.root} · charted {CHART_DATE} · '
          f'analyst {ANALYST}</text>')
        w('</g>')

        w('<g data-role="flow">')
        for a, b in self.flows():
            x = self.sx(a)
            y1, y2 = cy(a.step) + self.half(a), cy(b.step) - self.half(b)
            art = f' data-proc-artifact="{a.artifact}"' if a.artifact else ""
            w(f'<line data-proc-connector="flow" data-from="{a.id}" data-to="{b.id}"{art} x1="{x}" y1="{y1}" '
              f'x2="{x}" y2="{y2}" stroke="{P["muted"]}" stroke-width="1.2" data-proc-connector-id="flow:{a.id}:{b.id}"/>')
            self.segs.append((f"flow {a.id}", (x, y1), (x, y2)))
        w('</g>')

        w('<g data-role="handoffs">')
        labels = []
        for hid, a, b in self.handoffs():
            x1, x2 = self.sx(a), self.sx(b)
            yt = cy(a.step) + ROW_H // 2 + self.handoff_y.get(int(hid.rsplit("H", 1)[1]), 0)
            y1, y2 = cy(a.step) + self.half(a), cy(b.step) - self.half(b)
            sg = 1 if x2 > x1 else -1
            d = (f"M {x1},{y1} V {yt - 8} Q {x1},{yt} {x1 + 8 * sg},{yt} H {x2 - 8 * sg} "
                 f"Q {x2},{yt} {x2},{yt + 8} V {y2}")
            w(f'<path data-proc-connector="handoff" data-proc-connector-id="{hid}" data-from="{a.id}" data-to="{b.id}" '
              f'data-proc-artifact="{a.artifact}" d="{d}" fill="none" stroke="{P["muted"]}" stroke-width="1.2" '
              f'marker-end="url(#arrow)"/>')
            self.segs += [(hid, (x1, y1), (x1, yt)), (hid, (x1, yt), (x2, yt)), (hid, (x2, yt), (x2, y2))]
            text = f"{hid} {self.col[a.column].label} → {self.col[b.column].label}"
            tw = 8 + int(len(text) * MONO_W)
            if sg > 0:
                tx, anchor = x2 - 16, "end"
                rx = tx - tw + 4
            else:
                tx, anchor = x2 + 16, "start"
                rx = tx - 4
            if abs(x2 - x1) < tw + 28:
                self.findings.append(f"{hid}: label {tw}px does not fit a {abs(x2 - x1)}px run")
            labels.append(f'<g data-proc-label-for="{hid}"><rect x="{rx}" y="{yt - 18}" width="{tw}" height="12" '
                          f'rx="2" fill="{P["paper"]}"/><text x="{tx}" y="{yt - 9}" fill="{P["muted"]}" font-size="8" '
                          f'font-family="{MONO}" text-anchor="{anchor}">{esc(text)}</text></g>')
            self.boxes.append((f"label {hid}", rx, yt - 18, rx + tw, yt - 6))
        o.extend(labels)
        w('</g>')

        w('<g data-role="take-offs">')
        for a in self.acts:
            if a.target is None:
                continue
            b = min((b for b in self.acts if b.artifact == a.target and b.step in (a.step, a.step + 1)),
                    key=lambda b: b.step)
            x, y, bx = self.sx(a), cy(a.step), self.sx(b)
            by = cy(b.step) - self.half(b)
            bend = y - 26 if b.step == a.step else y + 31
            d = f"M {x + 6},{y} H {x + 14} V {bend} H {bx} V {by}"
            w(f'<path data-proc-connector="information-take-off" data-proc-connector-id="take-off:{a.id}:{b.id}" '
              f'data-from="{a.id}" data-to="{b.id}" data-proc-artifact="{b.artifact}" d="{d}" fill="none" '
              f'stroke="{P["muted"]}" stroke-width="1.2" marker-end="url(#arrow)"/>')
            n = f"take-off {a.id}"
            self.segs += [(n, (x + 14, y), (x + 14, bend)), (n, (x + 14, bend), (bx, bend)), (n, (bx, bend), (bx, by))]
        w('</g>')

        w('<g data-role="activities">')
        for a in self.acts:
            x, y = self.sx(a), cy(a.step)
            stroke = P["accent"] if a.accent else (P["ink"] if a.track == "personnel" else P["muted"])
            fill = P["accent_tint"] if a.accent else P["fill"]
            attrs = [f'data-proc-symbol="{a.symbol}"', f'data-proc-track="{a.track}"', f'data-block-id="{a.id}"',
                     f'data-block-parent="{self.root}"', f'data-block-name="{esc(a.name)}"',
                     f'data-proc-step="{a.step}"', f'data-proc-at="{x} {y}"']
            if a.track == "personnel":
                attrs.append(f'data-proc-role="{a.column}"')
            else:
                attrs += [f'data-proc-column="{a.column}"', f'data-proc-artifact="{a.artifact}"']
            if a.target:
                attrs.append(f'data-proc-target-artifact="{a.target}"')
            w(f'<g {" ".join(attrs)}>')
            w(self.mark(a.symbol, x, y, a.track, stroke, fill))
            tx = x + self.half(a) + 10
            w(f'<text data-proc-label="comment" x="{tx}" y="{y + 1}" fill="{P["ink"]}" font-size="10" '
              f'font-family="{SANS}">{esc(a.name)}</text>')
            meta_fill = P["accent"] if a.accent else P["muted"]
            rolename = self.col[a.column].label.lower()
            role = f'<tspan data-proc-label="role">{esc(rolename)}</tspan> · ' if a.track == "personnel" else ""
            w(f'<text x="{tx}" y="{y + 13}" fill="{meta_fill}" font-size="8" font-family="{MONO}">{role}'
              f'<tspan data-proc-label="meta">{a.id}</tspan></text>')
            meta_len = len((f"{rolename} · " if a.track == "personnel" else "") + a.id) * MONO_W
            bottom = y + 15
            if a.target:
                w(f'<text data-proc-label="target" x="{tx}" y="{y + 26}" fill="{meta_fill}" font-size="8" '
                  f'font-family="{MONO}">To {a.target}</text>')
                bottom = y + 28
            self.boxes.append((f"text {a.id}", tx, y - 8, tx + max(len(a.name) * SANS_W, meta_len), bottom))
            w('</g>')
        w('</g>')

        w('<g data-role="artifacts">')
        w(f'<text x="24" y="{key_top + 4}" fill="{P["muted"]}" font-size="8" font-family="{MONO}" '
          f'letter-spacing="0.18em">ARTIFACTS</text>')
        for i, (key, art) in enumerate(self.art.items()):
            y = key_top + 20 + 14 * i
            text = (f"{key} {art.name} · 1 copy · source {art.source} · "
                    f"{DISPOSITION_WORD[art.disposition]}")
            w(f'<g data-proc-kind="artifact" data-block-id="{key}" data-block-parent="{self.root}" '
              f'data-block-name="{esc(art.name)}" data-proc-copies="1" data-proc-source="{art.source}" '
              f'data-proc-disposition="{art.disposition}"><text data-proc-label="artifact" x="24" y="{y}" '
              f'fill="{P["ink"]}" font-size="9" font-family="{MONO}">{esc(text)}</text></g>')
        w('</g>')

        used = [s for s in LEGEND_NAMES if s in {a.symbol for a in self.acts}]
        w('<g data-role="legend">')
        w(f'<line x1="24" y1="{legend_top}" x2="{W - 24}" y2="{legend_top}" stroke="{P["rule"]}" stroke-width="0.8"/>')
        w(f'<text x="24" y="{legend_top + 16}" fill="{P["muted"]}" font-size="8" font-family="{MONO}" '
          f'letter-spacing="0.18em">LEGEND · AFMAN 38-102 FIG. 11.4</text>')
        w(f'<text x="{W - 24}" y="{legend_top + 16}" fill="{P["muted"]}" font-size="8" font-family="{MONO}" '
          f'text-anchor="end">personnel track: operation, inspection, move · diamond = inspection, never a decision</text>')
        pitch = min(150, (W - 48) // max(1, len(used)))
        for i, s in enumerate(used):
            x, y = 36 + i * pitch, legend_top + 36
            w(f'<g data-proc-legend="{s}" data-proc-at="{x} {y}">{self.mark(s, x, y, "paperwork", P["muted"], P["fill"])}'
              f'<text x="{x + 18}" y="{y + 3}" fill="{P["muted"]}" font-size="9" font-family="{SANS}">'
              f'{LEGEND_NAMES[s]}</text></g>')
        w('</g>')
        w('</svg>')
        self.check()
        return "\n".join(o)

    def check(self):
        bs = self.boxes
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                a, b = bs[i], bs[j]
                if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                    self.findings.append(f"text overlap: {a[0]} / {b[0]}")
        for name, x0, y0, x1, y1 in bs:
            for sname, p, q in self.segs:
                if name.startswith("label") and sname == name[6:]:
                    continue
                lx0, lx1 = sorted((p[0], q[0]))
                ly0, ly1 = sorted((p[1], q[1]))
                if lx0 <= x1 and x0 <= lx1 and ly0 <= y1 and y0 <= ly1:
                    self.findings.append(f"line through text: {sname} / {name}")
        s = self.segs
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                (n1, a1, b1), (n2, a2, b2) = s[i], s[j]
                if n1 == n2:
                    continue
                if a1[1] == b1[1] and a2[0] == b2[0]:
                    h, v = (a1, b1), (a2, b2)
                elif a2[1] == b2[1] and a1[0] == b1[0]:
                    h, v = (a2, b2), (a1, b1)
                else:
                    if a1[1] == b1[1] == a2[1] == b2[1] and max(min(a1[0], b1[0]), min(a2[0], b2[0])) < \
                            min(max(a1[0], b1[0]), max(a2[0], b2[0])):
                        self.findings.append(f"collinear: {n1} / {n2}")
                    if a1[0] == b1[0] == a2[0] == b2[0] and max(min(a1[1], b1[1]), min(a2[1], b2[1])) < \
                            min(max(a1[1], b1[1]), max(a2[1], b2[1])):
                        self.findings.append(f"collinear: {n1} / {n2}")
                    continue
                hx0, hx1 = sorted((h[0][0], h[1][0]))
                vy0, vy1 = sorted((v[0][1], v[1][1]))
                if hx0 < v[0][0] < hx1 and vy0 < h[0][1] < vy1:
                    self.findings.append(f"crossing: {n1} / {n2} at ({v[0][0]},{h[0][1]})")
