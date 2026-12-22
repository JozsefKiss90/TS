"""Class, module and data-flow views for the animated phase pages, on the page's own step timeline.

Every time a symbol appears is computed, not typed in:
  - class view: graph nodes with _callable_class in the phase's labs. A type appears at the first
    step whose evidence cites it, or else at the first step of the lesson whose commit first
    declared it (git log -G). Types first declared after the phase's last lesson are left out.
  - module view: the imports as they stood at the commit that completed the phase (git show),
    with the deps.py / typeonly.py rules. A module appears at the first step of the lesson whose
    commit added a file of that name to the phase's labs.
  - flow view: the phase's nodes from dataflow-generator/dataflow.py, each timed by the
    high-level card it matches. Recorded runs show as handoffs between lanes; each handoff is
    matched from one recorded line by a pattern in the phase's cfg["handoff"].
Phase-specific settings (labs, columns, handoff patterns, lane names) come in cfg.
Used by animated_p0.py, animated_p1.py and animated_p2.py.
"""
import json
import os
import re
import subprocess
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "dataflow-generator"))
import dataflow as DF  # noqa: E402
sys.path.insert(0, str(HERE))
import links  # noqa: E402  (GitHub when published, VS Code with HL_LINKS=local)

ROOT = links.ROOT
GRAPH = json.loads((ROOT / "graphify-out/graph.json").read_text())


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


def source_link(path, line=1, ref="main"):
    return links.source_href(path, line, ref=ref)


def _lesson(subject, fallback):
    m = re.search(r"[Ll]esson (\d{1,4})", subject)
    return m.group(1).zfill(4) if m else fallback


class Timeline:
    """Maps lessons and evidence citations onto the page's steps."""

    def __init__(self, steps, skip=0):
        """skip: the first steps only recap the previous phase (Phase 2: steps 1-2), so their lesson
        citations do not date this phase's symbols."""
        self.first, self.cited = {}, {}
        for i, st in enumerate(steps, 1):
            if i <= skip:
                continue
            for les in st["les"]:
                self.first.setdefault(les[:4], i)
            for e in st["ev"]:
                for lab in ([e["label"]] if e["kind"] == "node" else [e["a"], e["b"]]):
                    self.cited.setdefault(lab.rstrip("()"), i)

    def step_for(self, lesson, label=None):
        base = self.first[lesson]
        c = self.cited.get(label) if label else None
        return c if c and c >= base else base


# ------------------------------------------------------------------ class view
def class_data(tl, labs, lab_first_lesson, last_lesson, per_lab=False, min_lesson=None):
    """per_lab=False (Phase 1): labs build on each other, so one type name is one box, dated by its
    first declaration in any lab. per_lab=True (Phase 0): each lab is a separate copy, so each
    lab's declaration is its own box, dated within that lab, and boxes group by lab and file."""
    pat = re.compile(r"hermes-sdk-lab/(" + "|".join(labs) + r")-[^/]+/src/([^/]+\.ts)$")
    by_label = {}
    for n in GRAPH["nodes"]:
        m = pat.search(n.get("source_file") or "")
        if m and n.get("_callable_class"):
            key = f'{m.group(1)}:{n["label"]}' if per_lab else n["label"]
            by_label.setdefault(key, []).append((m.group(1), n))
    byid = {n["id"]: n for n in GRAPH["nodes"]}
    out, left_out = {}, []
    for key, ns in by_label.items():
        ns.sort(key=lambda x: x[0])
        first_lab, rep = ns[0][0], ns[-1][1]
        label = rep["label"]
        log = git("log", "--reverse", "--format=%h|%s", "-G", rf"(interface|type|class) {label}\b", "--",
                  *[f"hermes-sdk-lab/{lb}-*/src/*.ts" for lb in ([first_lab] if per_lab else labs)]).splitlines()
        h, subj = log[0].split("|", 1) if log else ("", "")
        les = _lesson(subj, lab_first_lesson[first_lab])
        fb = {"fblab": first_lab} if not re.search(r"[Ll]esson \d", subj) else {}
        if min_lesson and les < min_lesson:   # an earlier phase's type, drawn on that phase's page
            continue
        if les > last_lesson:
            left_out.append(dict(label=label, lesson=les, lab=first_lab))
            continue
        path = rep["source_file"]
        line = int((rep.get("source_location") or "L1")[1:])
        src = (ROOT / path).read_text().splitlines()
        km = re.search(rf"\b(abstract class|class|interface|type)\s+{label}\b", " ".join(src[max(0, line - 2):line + 1]))
        kind = km.group(1) if km else "type"
        members = [byid[lk["target"]]["label"] for lk in GRAPH["links"]
                   if lk["source"] == rep["id"] and lk["relation"] == "method" and lk["target"] in byid][:3]
        fields = list((rep.get("_ts_fields") or rep.get("_ts_property_shape") or {}).keys())[:3]
        base = f"{first_lab} · {Path(path).name}" if per_lab else Path(path).name
        out[key] = dict(label=label, kind=kind, file=path, base=base, line=line, href=source_link(path, line),
                          lesson=les, commit=h, subject=subj[:90], step=tl.step_for(les, label),
                          members=members, fields=fields, ids=[n["id"] for _, n in ns], **fb)
    id2label = {i: k for k, d in out.items() for i in d["ids"]}
    edges = set()
    for lk in GRAPH["links"]:
        if lk.get("confidence") != "EXTRACTED" or lk["relation"] not in ("implements", "references", "extends"):
            continue
        a, b = id2label.get(lk["source"]), id2label.get(lk["target"])
        if a and b and a != b:
            edges.add((a, lk["relation"], b))
    return out, sorted(edges), left_out


def class_svg(classes, edges, columns):
    BW, BH, GAP, PADT = 176, 44, 8, 30
    o, pos = [], {}
    x, height = 10, 0
    for col in columns:
        y = 10
        for base in col:
            items = sorted([(k, c) for k, c in classes.items() if c["base"] == base], key=lambda kc: (kc[1]["step"], kc[1]["label"]))
            if not items:
                continue
            h = PADT + len(items) * (BH + GAP) + 4
            first = min(c["step"] for _, c in items)
            o.append(f'<g class="el pop" data-from="{first}"><rect x="{x}" y="{y}" width="{BW + 16}" height="{h}" rx="6" '
                     f'fill="rgba(45,49,66,.035)" stroke="var(--rule)"/><text class="eyebrow-t" x="{x + 8}" y="{y + 18}">{escape(base)}</text></g>')
            yy = y + PADT
            for k, c in items:
                pos[k] = (x + 8, yy)
                parts = c["members"] or c["fields"]
                sub = " · ".join(parts)
                while len(sub) > 40 and len(parts) > 1:   # a cut line ran past the box: keep whole members only
                    parts = parts[:-1]
                    sub = " · ".join(parts)
                o.append(f'<g class="el pop vi" data-from="{c["step"]}" data-vi="c:{escape(k)}">'
                         f'<rect class="hit" x="{x + 8}" y="{yy}" width="{BW}" height="{BH}" rx="4" fill="#fff" stroke="var(--ink)" stroke-width=".9"/>'
                         f'<text class="role" x="{x + 14}" y="{yy + 12}" fill="var(--muted)">{c["kind"].upper()} · LESSON {c["lesson"]}</text>'
                         f'<text class="name" x="{x + 14}" y="{yy + 26}" style="font-size:10px">{escape(c["label"])}</text>'
                         f'<text class="sub" x="{x + 14}" y="{yy + 38}">{escape(sub[:40])}</text></g>')
                yy += BH + GAP
            y = yy + 14
            height = max(height, y)
        x += BW + 44
    lines = []
    for a, rel, b in edges:
        if a not in pos or b not in pos:
            continue
        (ax, ay), (bx, by) = pos[a], pos[b]
        step = max(classes[a]["step"], classes[b]["step"])
        if ax == bx:   # same column: arc on the right
            x1, y1, x2, y2 = ax + BW, ay + BH / 2, bx + BW, by + BH / 2
            d = f"M{x1} {y1} C{x1 + 30} {y1}, {x2 + 30} {y2}, {x2} {y2}"
        else:
            right = bx > ax
            x1, y1 = (ax + BW, ay + BH / 2) if right else (ax, ay + BH / 2)
            x2, y2 = (bx, by + BH / 2) if right else (bx + BW, by + BH / 2)
            mx = (x1 + x2) / 2
            d = f"M{x1} {y1} C{mx} {y1}, {mx} {y2}, {x2} {y2}"
        dash = ' stroke-dasharray="4,3"' if rel == "implements" else ""
        mk = "varh" if rel == "implements" else "var"
        lines.append(f'<g class="el pop" data-from="{step}"><path d="{d}" fill="none" stroke="var(--muted)" stroke-width=".9" opacity=".7"{dash} marker-end="url(#{mk})">'
                     f'<title>{escape(classes[a]["label"])} {rel} {escape(classes[b]["label"])}</title></path></g>')
    return x, height + 10, "\n".join(lines + o)


# ------------------------------------------------------------------ module view
IMPORT = re.compile(r'(import|export)\s+(type\s+)?([^;]*?)\s*from\s+"([^"]+)"', re.S)
EXPORT = re.compile(r"^export\s+(?:async\s+)?(?:function|class|interface|type|const|abstract class)\s+(\w+)", re.M)


def module_data(tl, lab_dirs, lab_first_lesson, done_grep, date_by_path=False, foreign=False):
    """date_by_path=False (Phase 1): a module is dated by the first commit that added a file of its
    name to any of the phase's labs. date_by_path=True (Phase 0, separate labs that share file
    names): by the first commit that added that exact path. foreign=True (Phase 2): a lab of this
    phase imports a module of an earlier phase's lab; that module is drawn from step 1, marked as
    earlier, and its own imports are not followed."""
    commit, subj = git("log", "-1", "--format=%h|%s", f"--grep={done_grep}").strip().split("|", 1)
    files = [f for d in lab_dirs for f in git("ls-tree", "-r", "--name-only", commit, f"hermes-sdk-lab/{d}/src").split()
             if f.endswith(".ts") and not f.endswith(".test.ts")]
    mods, edges = {}, {}
    for f in files:
        src = git("show", f"{commit}:{f}")
        rel = os.path.relpath(f, "hermes-sdk-lab")
        for m in IMPORT.finditer(src):
            kw, tkw, spec, t = m.groups()
            if t.startswith("node:"):
                continue
            t = os.path.normpath(os.path.join(os.path.dirname(rel), t)).replace(".js", ".ts") if t.startswith(".") else "npm:" + t
            if tkw:
                to = True
            elif kw == "export":
                to = False
            else:
                b = re.search(r"\{(.*)\}", spec, re.S)
                default = re.sub(r"\{.*\}", "", spec, flags=re.S).strip().strip(",").strip()
                to = (not default) and bool(b) and all(x.strip().startswith("type ") for x in b.group(1).split(",") if x.strip())
            edges[(rel, t)] = edges.get((rel, t), True) and to
        where = [f] if date_by_path else [f"hermes-sdk-lab/{lb}-*/src/{Path(f).name}" for lb in lab_first_lesson]
        added = [x for x in git("log", "--reverse", "--diff-filter=A", "--format=@%h|%s", "--name-only", "--",
                                *where).split("\n") if x.strip()]
        h, s = added[0][1:].split("|", 1)
        first_file = next(x for x in added[1:] if not x.startswith("@"))
        lab = re.search(r"hermes-sdk-lab/(\d\d)-", first_file).group(1)
        les = _lesson(s, lab_first_lesson[lab])
        fb = {"fblab": lab} if not re.search(r"[Ll]esson \d", s) else {}
        mods[rel] = dict(id=rel, name=Path(rel).stem, lab=rel[:2], lesson=les, commit=h, subject=s[:90],
                         step=tl.first[les], exports=EXPORT.findall(src)[:6], href=source_link("hermes-sdk-lab/" + rel, ref=commit), **fb)
    for (a, t) in list(edges):
        if t.startswith("npm:") and t not in mods:
            mods[t] = dict(id=t, name=t[4:], lab="npm", lesson="", commit="", subject="", step=99, exports=[], href="")
    for (a, t) in edges:
        if t.startswith("npm:"):
            mods[t]["step"] = min(mods[t]["step"], mods[a]["step"])
    if foreign:
        for (_, t) in edges:
            if t not in mods and not t.startswith("npm:"):
                mods[t] = dict(id=t, name=Path(t).stem, lab=t[:2], lesson="", commit="", subject="", step=1, exports=[],
                               href=source_link("hermes-sdk-lab/" + t, ref=commit), foreign=True)
    missing = {t for (_, t) in edges if t not in mods}
    assert not missing, f"imports point at files absent at {commit}: {missing}"
    return mods, edges, dict(commit=commit, subject=subj)


def module_svg(mods, edges):
    rank = {}

    def r(m):
        if m not in rank:
            rank[m] = 0
            rank[m] = 1 + max([r(t) for (a, t) in edges if a == m] or [-1])
        return rank[m]
    for m in mods:
        r(m)
    rows = {}
    for m in mods:
        rows.setdefault(rank[m], []).append(m)
    BW, BH, RH, W, PER = 132, 40, 76, 1000, 7          # a rank with more than PER modules wraps onto more lines
    top = max(rows)
    pos, o, lines = {}, [], []
    start, ly = {}, 14                                  # the top line of each rank, from the highest rank down
    for rk in range(top, -1, -1):
        start[rk] = ly
        ly += RH * max(1, -(-len(rows.get(rk, [])) // PER))   # an empty rank keeps its line, as before
    for rk, ms in rows.items():
        ms.sort(key=lambda m: (mods[m]["lab"], mods[m]["name"]))
        for c in range(0, len(ms), PER):
            chunk = ms[c:c + PER]
            span = W / len(chunk)
            for i, m in enumerate(chunk):
                pos[m] = (span * i + (span - BW) / 2, start[rk] + (c // PER) * RH)
    for (a, t), typeonly in sorted(edges.items()):
        (ax, ay), (bx, by) = pos[a], pos[t]
        x1, y1, x2, y2 = ax + BW / 2, ay + BH, bx + BW / 2, by
        d = f"M{x1:.0f} {y1} C{x1:.0f} {y1 + 30}, {x2:.0f} {y2 - 30}, {x2:.0f} {y2}"
        step = max(mods[a]["step"], mods[t]["step"])
        dash = ' stroke-dasharray="3,3"' if typeonly else ""
        lines.append(f'<g class="el pop" data-from="{step}"><path d="{d}" fill="none" stroke="var(--muted)" stroke-width=".9" opacity=".6"{dash} marker-end="url(#var)">'
                     f'<title>{escape(a)} imports {escape(t)}{" (types only)" if typeonly else ""}</title></path></g>')
    for m, (x, y) in pos.items():
        d = mods[m]
        npm, old = d["lab"] == "npm", d.get("foreign", False)
        sub = "npm package" if npm else f'lab {d["lab"]} · earlier phase' if old else f'lab {d["lab"]} · lesson {d["lesson"]}'
        stroke_dash = ' stroke-dasharray="2,2"' if npm or old else ""
        fit = f' textLength="{BW - 14}" lengthAdjust="spacingAndGlyphs"' if len(d["name"]) > 21 else ""   # a long package name
        o.append(f'<g class="el pop vi" data-from="{d["step"]}" data-vi="m:{escape(m)}">'
                 f'<rect class="hit" x="{x:.0f}" y="{y}" width="{BW}" height="{BH}" rx="4" fill="{"#eef0f3" if npm else "#fff"}" '
                 f'stroke="var(--ink)" stroke-width=".9"{stroke_dash}/>'
                 f'<text class="name" x="{x + 8:.0f}" y="{y + 17}" style="font-size:10.5px"{fit}>{escape(d["name"])}</text>'
                 f'<text class="sub" x="{x + 8:.0f}" y="{y + 30}">{sub}</text></g>')
    return W, ly, "\n".join(lines + o)


# ------------------------------------------------------------------ flow view
# Phase 1's handoff patterns. Each phase passes its own list as cfg["handoff"]:
HANDOFF_P1 = [  # (source, regex on the recorded line, from lane, to lane, label template)
    ("mock", r"^POST /v1/messages\s+\((\S+)\)", "HRM", "SVC", "request {0}"),
    ("mock", r"^\s+(\S+) ⋯ message_delta \(stop_reason=(\w+)\)", "SVC", "HRM", "reply {0} · {1}"),
    ("mock", r"^\s+(\S+) → 200 stop_reason=(\w+)", "SVC", "HRM", "reply {0} · {1}"),
    ("mock", r"^\s+(\S+) → 200 DRIFTED", "SVC", "HRM", "drifted reply {0}"),
    ("mock", r"^\s+(\S+) → ([45]\d\d) (\w+)", "SVC", "HRM", "{0} · {1} {2}"),
    ("mock", r"^\s+(\S+) → client aborted", "HRM", "SVC", "abort {0}"),
    ("prompt", r"\[y/N\]", "HRM", "OPR", "asks the operator"),
    ("stdin", r"^(\w+)$", "OPR", "HRM", "operator answers {0}"),
    ("client", r"^trace: \S*/([^/]+\.jsonl)$", "HRM", "RDR", "trace file {0}"),
    ("client", r"^Reading \S*/([^/]+\.jsonl) back:", "HRM", "RDR", "reader opens {0}"),
    ("client", r"^rebuilt from the file:", "HRM", "HRM", "run 2 rebuilt from the trace file"),
    ("client", r"^ ✓ tests/(\S+)", "RDR", "RDR", "{0} passed"),
]


def handoffs(run, table):
    out = []
    for t, src, text, _mark, prompt in run["lines"]:
        kind = "prompt" if prompt else src
        for hsrc, pat, a, b, tmpl in table:
            if hsrc != kind:
                continue
            m = re.search(pat, text)
            if m:
                out.append([t, a, b, tmpl.format(*m.groups())])
                break
    return out


def flow_svg(phase_i, node_steps, arrow_steps, old_nodes, overrides, label_right=(), lane_heads=None):
    """label_right: arrows whose label sits right of their vertical segment, below the lane line,
    where the default spot would cross the segment and the target box."""
    ph = DF.PHASES[phase_i]
    LW, SLOT, HEAD, LH, NW, NH = DF.LABEL_W, DF.SLOT, DF.HEAD, DF.LANE_H, DF.NW, DF.NH
    RX0 = LW + 6 * SLOT + 40
    RX1 = RX0 + 320
    W, H = RX1 + 16, HEAD + 4 * LH + 10
    o = []
    for k, (key, lab) in enumerate(DF.LANES):
        lab = (lane_heads or {}).get(key, lab)
        y = HEAD + k * LH
        fill = "rgba(45,49,66,.035)" if k % 2 == 0 else "none"
        o.append(f'<rect x="0" y="{y}" width="{W}" height="{LH}" fill="{fill}"/>'
                 f'<text class="eyebrow-t" x="10" y="{y + LH / 2 - 2}">{lab[0]}</text><text class="eyebrow-t" x="10" y="{y + LH / 2 + 9}">{lab[1]}</text>')
    for j, s in enumerate(DF.STEPS):
        o.append(f'<text class="eyebrow-t" x="{DF.cx(j)}" y="22" text-anchor="middle">{s}</text>')
    o.append(f'<line x1="{RX0 - 16}" y1="10" x2="{RX0 - 16}" y2="{H - 6}" stroke="var(--rule)"/>'
             f'<text class="eyebrow-t" x="{RX0}" y="22">RECORDED RUN · TIME →</text>'
             f'<text class="sub" id="fl-axis" x="{RX1}" y="22" text-anchor="end"></text><g id="fl-run"></g>')
    nodes = {n["key"]: dict(n, **overrides.get(n["key"], {})) for n in ph["nodes"]}

    def box(n, step, to=None, old=False):
        x, y = DF.cx(n["step"]) - NW / 2, DF.ny(DF.LIX[n["lane"]])
        cls = "el pop old" if old else "el pop vi"
        vi = "" if old else f' data-vi="f:{n["key"]}"'
        dto = f' data-to="{to}"' if to else ""
        return (f'<g class="{cls}" data-from="{step}"{dto}{vi}>'
                f'<rect class="hit" x="{x}" y="{y}" width="{NW}" height="{NH}" rx="5" fill="#fff" stroke="var(--ink)" stroke-width=".9"/>'
                f'<text class="name" x="{x + 7}" y="{y + 17}" style="font-size:10px">{escape(n["title"])}</text>'
                f'<text class="sub" x="{x + 7}" y="{y + 31}">{escape(n["sub"])}</text>'
                f'<text class="sub strong" x="{x + 7}" y="{y + 52}">{escape(n["tool"])}</text></g>')
    for n in old_nodes:   # a node, shown at step 1 only, or (node, last step)
        n, to = n if isinstance(n, tuple) else (n, 1)
        o.append(box(n, 1, to, old=True))
    for a, b, style, lab in ph["arrows"]:
        na, nb = nodes[a], nodes[b]
        ax, ay = DF.cx(na["step"]), DF.ymid(DF.LIX[na["lane"]])
        bx, by = DF.cx(nb["step"]), DF.ymid(DF.LIX[nb["lane"]])
        if ax == bx:
            sgn = 1 if by > ay else -1
            d = f"M{ax} {ay + sgn * NH / 2} V{by - sgn * NH / 2}"
        else:
            sx, ex = ax + NW / 2, bx - NW / 2
            mx = (sx + ex) / 2
            d = f"M{sx} {ay} H{mx} V{by} H{ex}"
        stroke = "var(--accent)" if style == "accent" else "var(--muted)"
        dash = ' stroke-dasharray="4,3"' if style == "trigger" else ""
        mk = "vara" if style == "accent" else "var"
        step = arrow_steps.get((a, b), max(node_steps[a], node_steps[b]))
        lx, ly = ((sx + ex) / 2 + 5, (ay + by) / 2 + 3) if (a, b) in label_right and ax != bx else ((ax + bx) / 2 - 20, (ay + by) / 2 - 5)
        lbl = f'<text class="arrow-label" x="{lx}" y="{ly}" fill="var(--accent)">{lab}</text>' if lab else ""
        o.append(f'<g class="el pop" data-from="{step}"><path d="{d}" fill="none" stroke="{stroke}" stroke-width="1.1"{dash} marker-end="url(#{mk})"/>{lbl}</g>')
    for key, n in nodes.items():
        o.append(box(n, node_steps[key]))
    geo = dict(rx0=RX0, rx1=RX1, lanes={k: DF.ymid(i) for i, (k, _) in enumerate(DF.LANES)})
    return W, H, "\n".join(o), geo, nodes


DEFS = ('<defs>'
        '<marker id="var" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--muted)"/></marker>'
        '<marker id="vara" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--accent)"/></marker>'
        '<marker id="varh" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#fff" stroke="var(--muted)"/></marker>'
        '<marker id="vrun" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#2a8a2a"/></marker>'
        '</defs>')


DEFS_SVG = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{DEFS}</svg>'


def svg_wrap(vid, W, H, body):
    return f'<svg class="vw" id="{vid}" viewBox="0 0 {W:.0f} {H:.0f}" role="img">{body}</svg>'


HTML_TABS = """<div class="viewtabs" id="viewtabs">
<button data-view="dia" class="on">high-level</button><button data-view="vw-class">classes and types</button>
<button data-view="vw-mod">modules and imports</button><button data-view="vw-flow">data flow</button></div>"""

HTML_BELOW = '<p class="vcap" id="vcap"></p><div class="fl-log" id="fl-log"></div>'  # flowRun fills the log

CSS = """
.viewtabs{display:flex;gap:.3rem;flex-wrap:wrap;margin-bottom:-.5rem}
.viewtabs button{font:500 .74rem var(--mono);border:1px solid rgba(45,49,66,.25);background:#fff;color:var(--ink);border-radius:4px 4px 0 0;padding:.3rem .7rem;cursor:pointer}
.viewtabs button.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.stage > svg:not(.show){display:none}
.vcap{font:400 .74rem var(--mono);color:var(--muted);min-height:1.2em}
.vcap:empty{display:none}
.vcap b{color:var(--accent);font-weight:600}
.fl-log{font:400 .72rem/1.5 var(--mono);color:var(--soft);max-height:9em;overflow:auto;display:none;border-left:2px solid #2a8a2a;padding-left:.6rem;flex-shrink:0}
.fl-log.show{display:block}
.fl-log span{color:#2a8a2a}
svg .vi.on{cursor:pointer}
svg .vi.on:hover .hit{filter:drop-shadow(0 1px 3px rgba(45,49,66,.25))}
svg .el.vsel .hit{stroke:var(--link)!important;stroke-width:2!important}
svg .hop{animation:hop .35s ease-out}
@keyframes hop{from{opacity:0}to{opacity:1}}
@media (prefers-reduced-motion:reduce){svg .hop{animation:none}}"""

JS = r"""
/* ---- views: classes, modules, data flow on the same steps ---- */
const VD = JSON.parse(document.getElementById('viewdata').textContent);
let view = 'dia', flTimers = [];
const vEls = $$('svg.vw .el');
function setView(v){
  view = v;
  $$('.stage > svg').forEach(s => s.classList.toggle('show', s.id === v));
  $$('#viewtabs button').forEach(b => b.classList.toggle('on', b.dataset.view === v));
  $('#fl-log').classList.toggle('show', v === 'vw-flow');
  viewsStep(cur);
}
function viewsStep(n){
  vEls.forEach(e => {
    const f = +e.dataset.from, t = e.dataset.to ? +e.dataset.to : Infinity, on = n >= f && n <= t;
    e.classList.toggle('on', on); e.classList.toggle('new', on && f === n);
    if(!on) e.classList.remove('vsel');
  });
  const cap = $('#vcap');
  if(view === 'dia'){ cap.innerHTML = ''; return; }
  const key = {'vw-class':'classes','vw-mod':'modules','vw-flow':'flow'}[view], items = Object.values(VD[key]);
  const shown = items.filter(i => i.step <= n), added = items.filter(i => i.step === n);
  const noun = {classes:'types', modules:'modules and packages', flow:'data-flow nodes'}[key];
  cap.innerHTML = `Step ${n}: ${shown.length} of ${items.length} ${noun} on screen.` +
    (added.length ? ` New at this step: <b>${added.map(i => esc(i.label || i.name || i.title)).join(', ')}</b>.` : ' None is new at this step.');
}
function viewInfo(k){
  const kind = k.slice(0, 1), id = k.slice(2);
  $$('svg.vw .el').forEach(e => e.classList.toggle('vsel', e.dataset.vi === k));
  let h = '<button class="back" onclick="select(null)">← one-minute summary</button>';
  if(kind === 'c'){ const c = VD.classes[id];
    h += `<p class="kind">${c.kind} · appears at step ${c.step}</p><h2>${esc(c.label)}</h2>` +
      `<h3>Where it is declared</h3><p><a href="${c.href}">${esc(c.file)} · L${c.line}</a></p>` +
      (c.members.length ? `<h3>Methods</h3><p><code>${c.members.map(esc).join('</code>, <code>')}</code></p>` : '') +
      (c.fields.length ? `<h3>Fields</h3><p><code>${c.fields.map(esc).join('</code>, <code>')}</code></p>` : '') +
      `<h3>Why at step ${c.step}</h3><p>Commit <code>${c.commit}</code> first declared it: “${esc(c.subject)}”. ` +
      (c.fblab ? `That message names no lesson, so the date is lab ${c.fblab}'s first lesson, ${c.lesson}.` : `That dates it to lesson ${c.lesson}.`) +
      (VD.cited[c.label] === c.step ? ` Step ${c.step} is the first step that cites it as evidence.` : ` Step ${c.step} is the first step of that lesson.`) + '</p>';
  } else if(kind === 'm'){ const m = VD.modules[id];
    const imp = VD.medges.filter(e => e[0] === id).map(e => esc(e[1]) + (e[2] ? ' (types only)' : ''));
    const by = VD.medges.filter(e => e[1] === id).map(e => esc(e[0]));
    h += `<p class="kind">module · appears at step ${m.step}</p><h2>${esc(m.name)}</h2>` +
      (m.href ? `<h3>File</h3><p><a href="${m.href}">hermes-sdk-lab/${esc(m.id)}</a></p>` : '<p>An npm package. It appears with the first module that imports it.</p>') +
      (m.exports.length ? `<h3>Exports when ${VD.phase} ended</h3><p><code>${m.exports.map(esc).join('</code>, <code>')}</code></p>` : '') +
      `<h3>Imports</h3><p>${imp.join('<br>') || 'none'}</p><h3>Imported by</h3><p>${by.join('<br>') || 'none'}</p>` +
      (m.commit ? `<h3>Why at step ${m.step}</h3><p>Commit <code>${m.commit}</code> added the file: “${esc(m.subject)}”. ` +
        (m.fblab ? `That message names no lesson, so the date is lab ${m.fblab}'s first lesson, ${m.lesson}. Its first step is ${m.step}.</p>` : `That dates it to lesson ${m.lesson}, whose first step is ${m.step}.</p>`) : '');
  } else { const f = VD.flow[id];
    h += `<p class="kind">data-flow node · appears at step ${f.step}</p><h2>${esc(f.title)}</h2>` +
      `<p>${esc(f.sub)}. Code: <code>${esc(f.tool)}</code>.</p><h3>Why at step ${f.step}</h3><p>It matches the high-level card “${esc(D.info[f.card].t)}”, which appears at step ${f.step}.</p>`;
  }
  $('#top').innerHTML = h; $('#top').scrollTop = 0;
}
$$('svg.vw .vi').forEach(e => e.addEventListener('click', ev => { ev.stopPropagation(); if(e.classList.contains('on')) viewInfo(e.dataset.vi); }));
function flowRun(id){
  flTimers.forEach(clearTimeout); flTimers = [];
  const g = $('#fl-run'), log = $('#fl-log'); g.innerHTML = ''; log.innerHTML = id ? `<div>Handoffs in run ${esc(RD.runs[id].label)}, from its recorded lines:</div>` : '';
  if(!id){ $('#fl-axis').textContent = ''; log.innerHTML = 'No recorded run at this step, so no handoffs to show.'; return; }
  const r = RD.runs[id], hs = VD.hand[id] || [], L = VD.flowgeo, span = Math.max(r.dur, 1);
  $('#fl-axis').textContent = `0 to ${(r.dur / 1000).toFixed(1)} s`;
  if(!hs.length) log.insertAdjacentHTML('beforeend', '<div>No line of this run matches a handoff between lanes.</div>');
  hs.forEach(([t, a, b, label]) => flTimers.push(setTimeout(() => {
    const x = L.rx0 + (L.rx1 - L.rx0) * t / span, y1 = L.lanes[a], y2 = L.lanes[b];
    const el = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    el.setAttribute('class', 'hop');
    const dn = y2 > y1 ? 1 : -1;
    el.innerHTML = a === b
      ? `<circle cx="${x}" cy="${y1}" r="3.5" fill="#2a8a2a"><title>${esc(label)}</title></circle>`
      : `<circle cx="${x}" cy="${y1}" r="2.5" fill="#2a8a2a"/><line x1="${x}" y1="${y1 + 4 * dn}" x2="${x}" y2="${y2 - 6 * dn}" stroke="#2a8a2a" stroke-width="1.4" marker-end="url(#vrun)"/><title>${esc(label)}</title>`;
    g.appendChild(el);
    log.insertAdjacentHTML('beforeend', `<div><span>${(t / 1000).toFixed(2)} s</span> ${VD.lanename[a]} → ${VD.lanename[b]} · ${esc(label)}</div>`);
    log.scrollTop = log.scrollHeight;
  }, t)));
}
const playRunDock = playRun;
playRun = function(id){ playRunDock(id); flowRun(id); };
const dockStepBase = dockStep;
dockStep = function(n){ dockStepBase(n); if(!(RD.bystep[n] || []).length) flowRun(null); };
const goViews = go;
go = function(n, fromPlay){ goViews(n, fromPlay); viewsStep(cur); };
window.go = go;
const selectBase = select;
select = function(k){ $$('svg.vw .el').forEach(e => e.classList.remove('vsel')); selectBase(k); };
window.select = select;
$$('#viewtabs button').forEach(b => b.onclick = () => setView(b.dataset.view));
setView(H.get('view') && $('#' + H.get('view')) ? H.get('view') : 'dia');
dockStep(cur);
if(H.get('run') && RD.runs[H.get('run')]) playRun(H.get('run'));
"""


def build(steps, info, runs_blob, cfg):
    """Returns (svg markup for the three views, data <script> tag, stats for the footer and build log)."""
    tl = Timeline(steps, cfg.get("timeline_skip", 0))
    classes, cedges, left_out = class_data(tl, cfg["labs"], cfg["lab_first_lesson"], cfg["last_lesson"], cfg.get("class_per_lab", False),
                                         cfg.get("class_min_lesson"))
    placed = {c["base"] for c in classes.values()}
    assert placed <= {b for col in cfg["class_columns"] for b in col}, f"class files with no column: {placed}"
    cw, ch, cbody = class_svg(classes, cedges, cfg["class_columns"])
    mods, medges, done = module_data(tl, cfg["lab_dirs"], cfg["lab_first_lesson"], cfg["done_grep"], cfg.get("module_date_by_path", False),
                                     cfg.get("module_foreign", False))
    mw, mh, mbody = module_svg(mods, medges)
    node_steps = {k: info[card]["step"] for k, card in cfg["flow_cards"].items()} | cfg.get("flow_steps", {})
    arrow_steps = {k: info[card]["step"] for k, card in cfg["flow_arrow_cards"].items()}
    fw, fh, fbody, geo, fnodes = flow_svg(cfg["phase_i"], node_steps, arrow_steps, cfg["old_flow"], cfg.get("flow_overrides", {}),
                                          cfg.get("flow_label_right", ()), cfg.get("lane_heads"))
    flow = {k: dict(title=n["title"], sub=n["sub"], tool=n["tool"], step=node_steps[k], card=cfg["flow_cards"][k])
            for k, n in fnodes.items()}
    hand = {rid: handoffs(r, cfg["handoff"]) for rid, r in runs_blob["runs"].items()}
    data = dict(classes=classes, modules=mods, medges=[[a, t, v] for (a, t), v in sorted(medges.items())], flow=flow,
                cited={k: v for k, v in tl.cited.items() if k in {c["label"] for c in classes.values()}}, hand=hand, flowgeo=geo,
                lanename=cfg["lanename"], phase=cfg["phase"])
    svgs = (svg_wrap("vw-class", cw, ch, cbody) + svg_wrap("vw-mod", mw, mh, mbody)
            + svg_wrap("vw-flow", fw, fh, fbody))
    stats = dict(classes=len(classes), cedges=len(cedges), left_out=left_out, modules=len(mods), medges=len(medges),
                 done=done, handoffs=sum(len(v) for v in hand.values()))
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return svgs, f'<script type="application/json" id="viewdata">{blob}</script>', stats
