"""Build the meta navigation page for the six animated lab phase pages.

Output: ../lab-highlevel-meta.html

Panels, all generated from repo data (nothing typed by hand except labels and icons):
  1. Course structure (exploded axonometric, collapsible): six phase slabs, Phase 0 at the bottom, labs as
     tiles on each top face. Selecting a slab selects that phase everywhere on the page.
  2. Quick access (git graph, phases 1-5): the phase page, its terminal runs and its lessons on the main lane;
     the classes, modules and data-flow views as branches. Each commit is a link.
  3. Progress (unit grid, collapsible): a placeholder; the unit and the count are not decided yet.
  4. Phase frame. Phases 1-5: a list of links. Phase 0 (BENCH_PHASE): one frame that holds
     - a step map: one lane per component, one column per step under lesson bands, a node where the
       component changes. Lane buttons open and close panes; nodes, step numbers and bands set the step.
     - the open panes: the Phase 0 page in embed mode (highlevel-generator/embed.py), one component each,
       all on the same step and the same focus.

Sources:
  ROADMAP.md                         phase names, lessons per phase, labs per phase (first phase that lists a lab)
  ../lab-highlevel-pN-animated.html  which views a page has; for Phase 0, the step each view element appears at
  ../recordings/pN.json              terminal runs per step
  highlevel-generator/animated_p0.py the Phase 0 steps, their lessons and the dock's run order
Phase 6 is gated and has no page, so it is left out.

Usage: python3 meta_nav.py
"""
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SG = HERE.parent                                     # .scratch/summaries-graph
ROOT = SG.parents[1]                                 # /home/jozsef/Code/TS
OUT = SG / "lab-highlevel-meta.html"
REL_ROOT = "../../"                                  # from SG to the repo root
sys.path.insert(0, str(SG / "highlevel-generator"))
import animated_p0 as P0  # noqa: E402  (Phase 0 steps for the step map)
BENCH_PHASE = 0                                      # the phase whose frame holds the step map and the panes

ARTIFACTS = {
    0: "https://claude.ai/artifact/9mjzEfQyvvTkZpXsxiUGxK",
    1: "https://claude.ai/artifact/Fu6eFPwQtUEvbMMYSJvgbD",
    2: "https://claude.ai/artifact/6nB4jz3agsSHs2UawAfrAh",
    3: "https://claude.ai/artifact/WuopUNKrDnoLfYoW7u1vV9",
    4: "https://claude.ai/artifact/SLysuW4EF38j1iSj4B6gvD",
    5: "https://claude.ai/artifact/T84oUpoV1y2tJcaR8ZFo6N",
}

# Lucide icons (ISC licence) via Iconify, stroke only.
ICONS = {
    "plug": '<path d="M12 22v-5m3-9V2m2 6a1 1 0 0 1 1 1v4a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1zM9 8V2"/>',
    "repeat": '<path d="m17 2l4 4l-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14M7 22l-4-4l4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/>',
    "network": '<rect width="6" height="6" x="16" y="16" rx="1"/><rect width="6" height="6" x="2" y="16" rx="1"/><rect width="6" height="6" x="9" y="2" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3m-7-4V8"/>',
    "workflow": '<rect width="8" height="8" x="3" y="3" rx="2"/><path d="M7 11v4a2 2 0 0 0 2 2h4"/><rect width="8" height="8" x="13" y="13" rx="2"/>',
    "gauge": '<path d="m12 14l4-4M3.34 19a10 10 0 1 1 17.32 0"/>',
    "cpu": '<path d="M12 20v2m0-20v2m5 16v2m0-20v2M2 12h2m-2 5h2M2 7h2m16 5h2m-2 5h2M20 7h2M7 20v2M7 2v2"/><rect width="16" height="16" x="4" y="4" rx="2"/><rect width="8" height="8" x="8" y="8" rx="1"/>',
    "page": '<rect width="18" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/>',
    "class": '<path d="M8 3H7a2 2 0 0 0-2 2v5a2 2 0 0 1-2 2a2 2 0 0 1 2 2v5c0 1.1.9 2 2 2h1m8 0h1a2 2 0 0 0 2-2v-5c0-1.1.9-2 2-2a2 2 0 0 1-2-2V5a2 2 0 0 0-2-2h-1"/>',
    "module": '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73zm1 .27V12"/><path d="M3.29 7L12 12l8.71-5M7.5 4.27l9 5.15"/>',
    "flow": '<path d="m16 3l4 4l-4 4m4-4H4m4 14l-4-4l4-4m-4 4h16"/>',
    "runs": '<path d="m7 11l2-2l-2-2m4 6h4"/><rect width="18" height="18" x="3" y="3" rx="2"/>',
    "lesson": '<path d="M12 5v16m8.001-2A2 2 0 0 0 22 17V5a2 2 0 0 0-1.999-2L16 3.002A5 5 0 0 0 12 5a5 5 0 0 0-4-2H4a2 2 0 0 0-2 2v12a2 2 0 0 0 1.999 2H8a5 5 0 0 1 4 2a5 5 0 0 1 4-2z"/>',
}
PHASE_ICON = ["plug", "repeat", "network", "workflow", "gauge", "cpu"]
esc = html.escape


def icon(name, x, y, size=16, cls="ic"):
    s = size / 24
    return (f'<g class="{cls}" transform="translate({x:g},{y:g}) scale({s:g})" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</g>')


def icon_html(name, size=16):
    return (f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


# ------------------------------------------------------------------ data
def read_roadmap():
    text = (ROOT / "ROADMAP.md").read_text()
    phases, cur, seen_labs = [], None, set()
    for line in text.splitlines():
        m = re.match(r"^## Phase (\d) — ([^—*]+?)\s*—", line)
        if m:
            cur = None
            n = int(m.group(1))
            if n <= 5:
                cur = dict(n=n, name=m.group(2).strip(), lessons=[], labs=[])
                phases.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"^\| (\d{4}) \| \[([^\]]+)\]\((lessons/[^)]+)\) \| ([^|]*)\|", line)
        if m:
            num, title, href, labcol = m.groups()
            cur["lessons"].append(dict(n=num, title=title, href=href))
            for lab in re.findall(r"`(\d\d)-([a-z0-9-]+)`", labcol):
                if lab[0] not in seen_labs:
                    seen_labs.add(lab[0])
                    cur["labs"].append(dict(n=lab[0], dir=f"{lab[0]}-{lab[1]}"))
    assert [p["n"] for p in phases] == [0, 1, 2, 3, 4, 5], [p["n"] for p in phases]
    for p in phases:
        assert p["lessons"], f"phase {p['n']} has no lessons in ROADMAP.md"
        assert p["labs"], f"phase {p['n']} has no labs in ROADMAP.md"
        for l in p["lessons"]:
            assert (ROOT / l["href"]).exists(), l["href"]
    return phases


def page_state(p):
    n = p["n"]
    page = SG / f"lab-highlevel-p{n}-animated.html"
    assert page.exists(), page
    src = page.read_text()
    views = {v: f'id="{v}"' in src for v in ("vw-class", "vw-mod", "vw-flow")}
    rec = SG / "recordings" / f"p{n}.json"
    runs = None
    if rec.exists() and 'id="dock"' in src:
        data = json.loads(rec.read_text())
        first = min(((min(r["steps"]), r["id"]) for r in data["runs"]), default=None)
        if first:
            runs = dict(count=len(data["runs"]), step=first[0], run=first[1])
    return dict(file=page.name, views=views, runs=runs, src=src)


# ------------------------------------------------------------------ panel 1: exploded axonometric
OX = 136
W_FP, D_FP, T = 160, 96, 16             # footprint and slab thickness, model units
TOP_H = (W_FP + D_FP) // 2              # 128
GAP = max(TOP_H // 2, 3 * T)            # 64: k = 0.5
PITCH = T + GAP                         # 80 between level bottoms
EX_W = 640


def iso(x, y, z, ox, oy):
    return ox + x - y, oy + (x + y) / 2 - z


def pts(ps):
    return " ".join(f"{x:g},{y:g}" for x, y in ps)


def prism(x0, y0, x1, y1, z, t, ox, oy, cls):
    """Box prism: top face, left face (the y1 side, lit), right face (the x1 side, shade)."""
    P = lambda x, y, zz: iso(x, y, zz, ox, oy)
    top = [P(x0, y0, z + t), P(x1, y0, z + t), P(x1, y1, z + t), P(x0, y1, z + t)]
    left = [P(x0, y1, z + t), P(x1, y1, z + t), P(x1, y1, z), P(x0, y1, z)]
    right = [P(x1, y0, z + t), P(x1, y1, z + t), P(x1, y1, z), P(x1, y0, z)]
    sil = [P(x0, y0, z + t), P(x1, y0, z + t), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z), P(x0, y1, z + t)]
    d_sil = "M" + " L".join(f"{x:g},{y:g}" for x, y in sil) + " Z"
    a, b, c, d = P(x0, y1, z + t), P(x1, y1, z + t), P(x1, y0, z + t), P(x1, y1, z)
    rim = f"M{a[0]:g},{a[1]:g} L{b[0]:g},{b[1]:g} L{c[0]:g},{c[1]:g} M{b[0]:g},{b[1]:g} L{d[0]:g},{d[1]:g}"
    return (f'<path data-role="silhouette" class="{cls} base" d="{d_sil}"/>'
            f'<polygon class="{cls} top" points="{pts(top)}"/>'
            f'<polygon class="{cls} left" points="{pts(left)}"/>'
            f'<polygon class="{cls} right" points="{pts(right)}"/>'
            f'<path class="sil" d="{d_sil}"/><path class="rim" d="{rim}"/>')


def exploded_svg(phases):
    top_z = 5 * PITCH + T
    oy = 48 + top_z                      # back corner of the top slab lands at y=48
    ox = OX
    h = oy + TOP_H + 40
    label_x = ox + W_FP + 64
    out = [f'<svg class="ex" viewBox="0 0 {EX_W} {h}" width="{EX_W}" height="{h}" role="group" '
           f'aria-labelledby="meta-ex-title meta-ex-desc">',
           '<title id="meta-ex-title">The course, phase by phase</title>',
           '<desc id="meta-ex-desc">Six phase slabs stacked from Phase 0 at the bottom to Phase 5 on top. '
           'Each slab carries its labs as tiles. Selecting a slab selects that phase.</desc>',
           f'<g data-exploded data-origin="{ox} {oy}" data-gap="{GAP}">']
    for x, y in ((0, D_FP), (W_FP, 0)):
        bx, by = iso(x, y, 0, ox, oy)
        tx, ty = iso(x, y, 5 * PITCH, ox, oy)
        out.append(f'<line data-role="trace" class="trace" x1="{bx:g}" y1="{by:g}" x2="{tx:g}" y2="{ty:g}"/>')
    for p in phases:
        n, z = p["n"], p["n"] * PITCH
        labs = p["labs"]
        tiles = []
        tw, tg = 24, 6
        x_start = W_FP - 10 - len(labs) * tw - (len(labs) - 1) * tg
        for i, lab in enumerate(labs):
            tx0 = x_start + i * (tw + tg)
            ty0 = D_FP - 8 - tw
            cx, cy = iso(tx0 + tw / 2, ty0 + tw / 2, z + T + 6, ox, oy)
            tiles.append(f'<g class="tile" data-lab="{lab["n"]}"><title>lab {lab["dir"]}</title>'
                         + prism(tx0, ty0, tx0 + tw, ty0 + tw, z + T, 6, ox, oy, "tf")
                         + f'<text class="tl" x="{cx:g}" y="{cy + 3:g}">{lab["n"]}</text></g>')
        rx, ry = iso(W_FP, 0, z + T / 2, ox, oy)
        name = f"Phase {n}"
        lab_span = labs[0]["n"] if len(labs) == 1 else f'{labs[0]["n"]}–{labs[-1]["n"]}'
        sub = re.sub(r"\s*\(.*\)$", "", p["name"])
        les = f'lessons {p["lessons"][0]["n"]}–{p["lessons"][-1]["n"]}'
        span = f'labs {lab_span} · {les}'
        out.append(
            f'<g class="part" data-part="p{n}" data-phase="{n}" data-name="{name}" '
            f'data-rect="0 0 {W_FP} {D_FP} 0" data-z="{z}" data-t="{T}" data-level="{n}" '
            f'tabindex="0" role="button" aria-label="Phase {n}, {esc(p["name"])}, {les}">'
            + prism(0, 0, W_FP, D_FP, z, T, ox, oy, "f") + "".join(tiles)
            + f'<g data-role="label"><circle class="dot" cx="{rx:g}" cy="{ry:g}" r="2"/>'
              f'<line data-role="leader" class="leader" x1="{rx + 6:g}" y1="{ry:g}" x2="{label_x - 12}" y2="{ry:g}"/>'
            + icon(PHASE_ICON[n], label_x, ry - 22, 16, "ic pic")
            + f'<text data-role="name" class="pn" x="{label_x + 22}" y="{ry - 9:g}">{name}</text>'
              f'<text class="ps" x="{label_x}" y="{ry + 8:g}">{esc(sub.upper())}</text>'
              f'<text class="ps" x="{label_x}" y="{ry + 21:g}">{esc(span.upper())}</text></g></g>')
    out.append("</g></svg>")
    return "\n".join(out)


# ------------------------------------------------------------------ panel 2: git graph per phase (phases 1-5)
GG_W = 900
LANE_X = 24
COL0 = 196
LANES = [("classes", "class"), ("main", "page"), ("modules", "module"), ("data flow", "flow")]
LANE_Y = [96, 192, 288, 384]
GG_H = 468


def gg_svg(p, st):
    n = p["n"]
    les = p["lessons"]
    max_col = 3 + len(les) - 1
    pitch = min(120, (GG_W - 40 - COL0) // max_col // 4 * 4)
    cx = lambda c: COL0 + c * pitch
    yC, yM, yD, yF = LANE_Y
    page = st["file"]
    out = [f'<svg class="gg" data-gg="{n}" viewBox="0 0 {GG_W} {GG_H}" width="{GG_W}" height="{GG_H}" role="group" '
           f'aria-labelledby="meta-gg{n}-title meta-gg{n}-desc">',
           f'<title id="meta-gg{n}-title">Phase {n} page, its views and its lessons</title>',
           f'<desc id="meta-gg{n}-desc">The main lane holds the Phase {n} page, its terminal runs and '
           f'{len(les)} lessons. Branch lanes open the classes, modules and data-flow views.</desc>']
    for (name, ic), y in zip(LANES, LANE_Y):
        out.append(icon(ic, LANE_X, y - 8, 16, "ic lic") + f'<text class="lane" x="{LANE_X + 24}" y="{y + 4}">{name.upper()}</text>')
    out.append(f'<path class="rail" d="M{cx(0)},{yM} H{cx(max_col)}"/>')
    view_ok = st["views"]
    br = [("vw-class", f"M{cx(0)},{yM} V{yC} H{cx(1)}"), ("vw-mod", f"M{cx(0)},{yM} V{yD} H{cx(1)}"),
          ("vw-flow", f"M{cx(2)},{yM} V{yF} H{cx(3)}")]
    for v, d in br:
        out.append(f'<path class="rail{"" if view_ok[v] else " off"}" d="{d}"/>')

    def commit(x, y, href, label, kind, built, sub="", focal=False, lab_above=True, title=""):
        cls = "cm" + (" focal" if focal else "") + ("" if built else " off")
        dot = (f'<circle class="ring" cx="{x}" cy="{y}" r="12"/>' if focal else "") + f'<circle class="dot" cx="{x}" cy="{y}" r="8"/>'
        ty = y - 20 if lab_above else y + 30
        txt = f'<text class="cl" x="{x}" y="{ty}">{esc(label)}</text>' if label else ""
        if sub:
            txt += f'<text class="cs" x="{x}" y="{ty - 14}">{esc(sub)}</text>'
        t = f"<title>{esc(title or label)}{'' if built else ' (not built yet)'}</title>"
        if built and href:
            return f'<a class="{cls}" data-kind="{kind}" data-href="{esc(href)}" href="{esc(href)}">{t}{dot}{txt}</a>'
        return f'<g class="{cls}" data-kind="{kind}">{t}{dot}{txt}</g>'

    r = st["runs"]
    out.append(commit(cx(0), yM, page, "PAGE", "page", True, focal=True, title=f"Phase {n} page, high-level diagram"))
    out.append(commit(cx(2), yM, f'{page}#step={r["step"]}&run={r["run"]}' if r else None, "RUNS", "runs", bool(r),
                      sub=f'{r["count"]} recorded' if r else "none yet", title="terminal runs"))
    out.append(commit(cx(1), yC, f"{page}#view=vw-class", "", "view", view_ok["vw-class"], title="classes and types view"))
    out.append(commit(cx(1), yD, f"{page}#view=vw-mod", "", "view", view_ok["vw-mod"], title="modules and imports view"))
    out.append(commit(cx(3), yF, f"{page}#view=vw-flow", "", "view", view_ok["vw-flow"], title="data flow view"))
    for i, l in enumerate(les):
        out.append(commit(cx(3 + i), yM, REL_ROOT + l["href"], l["n"], "lesson", True, lab_above=(i % 2 == 0),
                          title=f'Lesson {l["n"]}, {l["title"]}'))
    ly = GG_H - 28
    out.append(f'<line class="lrule" x1="{LANE_X}" y1="{ly - 20}" x2="{GG_W - 24}" y2="{ly - 20}"/>')
    x = LANE_X
    for kind, t in (("focal", "PHASE PAGE"), ("", "VIEW, RUNS OR LESSON"), ("off", "NOT BUILT YET")):
        ring = f'<circle class="ring" cx="{x + 8}" cy="{ly}" r="9"/>' if kind == "focal" else ""
        out.append(f'<g class="cm {kind}">{ring}<circle class="dot" cx="{x + 8}" cy="{ly}" r="6"/></g>'
                   f'<text class="lg" x="{x + 24}" y="{ly + 4}">{t}</text>')
        x += 40 + len(t) * 8
    out.append("</svg>")
    return "\n".join(out)


def detail_html(p, st):
    n, page = p["n"], st["file"]
    v, r = st["views"], st["runs"]

    def li(ic, href, text, sub, ok=True):
        body = f'{icon_html(ic)}<span class="t">{esc(text)}</span><span class="s">{esc(sub)}</span>'
        if ok:
            return f'<li><a data-href="{esc(href)}" href="{esc(href)}">{body}</a></li>'
        return f'<li class="off">{body}</li>'

    views = [li("page", page, "High-level diagram", "the page"),
             li("runs", f'{page}#step={r["step"]}&run={r["run"]}' if r else "", "Terminal runs",
                f'{r["count"]} recorded runs' if r else "not built yet", bool(r)),
             li("class", f"{page}#view=vw-class", "Classes and types", "view" if v["vw-class"] else "not built yet", v["vw-class"]),
             li("module", f"{page}#view=vw-mod", "Modules and imports", "view" if v["vw-mod"] else "not built yet", v["vw-mod"]),
             li("flow", f"{page}#view=vw-flow", "Data flow", "view" if v["vw-flow"] else "not built yet", v["vw-flow"])]
    lessons = [f'<li><a href="{esc(REL_ROOT + l["href"])}">{icon_html("lesson")}<span class="t">{l["n"]}</span>'
               f'<span class="s">{esc(l["title"])}</span></a></li>' for l in p["lessons"]]
    labs = ", ".join(l["dir"] for l in p["labs"])
    return (f'<div class="links"><h3>{icon_html(PHASE_ICON[n], 18)} Phase {n} · {esc(p["name"])}</h3>'
            f'<p class="labs">Labs: {esc(labs)}</p><div class="cols"><div><h4>Views</h4><ul>{"".join(views)}</ul></div>'
            f'<div><h4>Lessons</h4><ul>{"".join(lessons)}</ul></div></div></div>')


# ------------------------------------------------------------------ panel 4 (Phase 0): step map and panes
COMPS = [("dia", "page", "High-level diagram"), ("runs", "runs", "Terminal runs"),
         ("vw-class", "class", "Classes and types"), ("vw-mod", "module", "Modules and imports"),
         ("vw-flow", "flow", "Data flow")]


def svg_steps(src, vid):
    """Steps at which elements of one svg on the phase page appear, with how many appear."""
    i = src.find(f'id="{vid}"')
    assert i > 0, vid
    seg = src[src.rfind("<svg", 0, i):src.find("</svg>", i)]
    return Counter(int(x) for x in re.findall(r'data-from="(\d+)"', seg))


def bench_data(p, st):
    """Steps, lessons, lanes and play delays for the Phase 0 frame."""
    steps, lesson = [], None
    for s in P0.STEPS:
        if s["les"]:
            lesson = max(s["les"])                       # the current lesson is the latest one the step cites
        steps.append(dict(t=s["t"], lesson=lesson))
    titles = {l["n"]: l["title"] for l in p["lessons"]}
    first = {}
    for i, s in enumerate(steps, 1):
        if s["lesson"] and s["lesson"] not in first:
            first[s["lesson"]] = i
    assert set(titles) == set(first), f"lessons and steps differ: {set(titles) ^ set(first)}"
    rec = json.loads((SG / "recordings" / f"p{p['n']}.json").read_text())
    dur = {r["id"]: r["duration_ms"] for r in rec["runs"]}
    runs_at = Counter(s for r in rec["runs"] for s in r["steps"])
    delay = {}
    for i in range(1, len(steps) + 1):                   # as the page's dock: first run in RUN_ORDER, plus 1.8 s
        rid = next((r["id"] for r in sorted(rec["runs"], key=lambda r: P0.RUN_ORDER.index(r["id"])) if i in r["steps"]), None)
        delay[i] = max(4200, dur[rid] + 1800) if rid else 4200
    src = st["src"]
    lanes = {"dia": svg_steps(src, "dia"), "runs": runs_at, "vw-class": svg_steps(src, "vw-class"),
             "vw-mod": svg_steps(src, "vw-mod"), "vw-flow": svg_steps(src, "vw-flow")}
    assert set(lanes["dia"]) == set(range(1, len(steps) + 1)), "every step should change the diagram"
    return dict(phase=p["n"], page=st["file"], n=len(steps), steps=steps, n_runs=len(rec["runs"]),
                lessons={k: dict(title=titles[k], step=first[k]) for k in titles}, delay=delay,
                comps={k: dict(label=lab) for k, _, lab in COMPS},
                lanes={k: {str(s): c for s, c in sorted(v.items())} for k, v in lanes.items()})


MAP_W, LBL_W = 1480, 232
STEP_X0 = LBL_W + 24
BAND_Y, CHIP_Y, LANE_Y0, LANE_P = 8, 64, 108, 40


def map_svg(bd):
    n = bd["n"]
    col = (MAP_W - 24 - STEP_X0) // n // 4 * 4
    cx = lambda s: STEP_X0 + (s - 0.5) * col
    lane_y = lambda i: LANE_Y0 + i * LANE_P
    bottom = lane_y(len(COMPS) - 1) + 20
    leg_y = bottom + 36
    H = leg_y + 24
    out = [f'<svg class="smap" viewBox="0 0 {MAP_W} {H}" width="{MAP_W}" height="{H}" role="group" '
           'aria-labelledby="meta-smap-title meta-smap-desc">',
           f'<title id="meta-smap-title">Phase {bd["phase"]} step by step</title>',
           f'<desc id="meta-smap-desc">{n} steps under their lessons. Each component has a lane, and a node marks a step '
           'where that component changes. Lane buttons open and close panes. Nodes, step numbers and lessons set the step.</desc>']
    # column guides and the current-step cursor, under everything
    for s in range(1, n + 1):
        out.append(f'<line class="guide" x1="{cx(s):g}" y1="{CHIP_Y + 14}" x2="{cx(s):g}" y2="{bottom}"/>')
    out.append(f'<rect id="smap-cursor" class="cursor" x="{cx(1) - col / 2 + 2:g}" y="{BAND_Y + 34}" '
               f'width="{col - 4}" height="{bottom - BAND_Y - 30}" rx="6"/>')
    # lesson bands
    bands, start = [], 1
    for s in range(2, n + 2):
        if s > n or bd["steps"][s - 1]["lesson"] != bd["steps"][start - 1]["lesson"]:
            bands.append((start, s - 1, bd["steps"][start - 1]["lesson"]))
            start = s
    for a, b, les in bands:
        x0, w = cx(a) - col / 2 + 2, (b - a + 1) * col - 4
        if les:
            t = bd["lessons"][les]["title"]
            label = f"{les} · {t}" if len(t) * 7 + 50 < w else les
            out.append(f'<g class="band" data-go="{bd["lessons"][les]["step"]}" data-les="{les}" role="button" tabindex="0" '
                       f'aria-label="Lesson {les}, {esc(t)}: go to step {bd["lessons"][les]["step"]}">'
                       f'<title>Lesson {les}, {esc(t)}</title>'
                       f'<rect x="{x0:g}" y="{BAND_Y}" width="{w:g}" height="28" rx="4"/>'
                       + icon("lesson", x0 + 8, BAND_Y + 7, 14, "ic")
                       + f'<text x="{x0 + 28:g}" y="{BAND_Y + 18}">{esc(label)}</text></g>')
        else:
            out.append(f'<g class="band none"><rect x="{x0:g}" y="{BAND_Y}" width="{w:g}" height="28" rx="4"/>'
                       f'<text x="{x0 + 8:g}" y="{BAND_Y + 18}">LAYOUT</text></g>')
    # step numbers
    for s in range(1, n + 1):
        t = bd["steps"][s - 1]["t"]
        out.append(f'<g class="chip" data-go="{s}" data-step="{s}" role="button" tabindex="0" aria-label="Step {s}, {esc(t)}">'
                   f'<title>Step {s} · {esc(t)}</title><circle cx="{cx(s):g}" cy="{CHIP_Y}" r="12"/>'
                   f'<text x="{cx(s):g}" y="{CHIP_Y + 4}">{s}</text></g>')
    # lanes
    for i, (k, ic, lab) in enumerate(COMPS):
        y = lane_y(i)
        lane = bd["lanes"][k]
        st = sorted(int(s) for s in lane)
        sub = (f"{bd['n_runs']} runs at {len(st)} steps" if k == "runs" else
               "changes at every step" if len(st) == n else f"changes at {len(st)} steps")
        g = [f'<g class="lane" data-lane="{k}">',
             f'<g class="lbtn" data-toggle="{k}" role="button" tabindex="0" aria-label="{esc(lab)}: open or close its pane">'
             f'<title>{esc(lab)}: open or close its pane</title>'
             f'<rect x="12" y="{y - 16}" width="{LBL_W - 12}" height="32" rx="6"/>'
             + icon(ic, 22, y - 8, 16, "ic")
             + f'<text class="ln" x="46" y="{y - 1}">{esc(lab)}</text>'
               f'<text class="ls" x="46" y="{y + 11}">{esc(sub.upper())}</text>'
               f'<circle class="pip" cx="{LBL_W - 14}" cy="{y}" r="4"/></g>']
        if st:
            g.append(f'<path class="rail" d="M{cx(st[0]):g},{y} H{cx(st[-1]):g}"/>')
        for s in st:
            c = lane[str(s)]
            what = f"{c} recorded run{'s' if c > 1 else ''}" if k == "runs" else f"{c} new element{'s' if c > 1 else ''}"
            g.append(f'<g class="node" data-go="{s}" data-step="{s}" role="button" tabindex="0" '
                     f'aria-label="{esc(lab)}, step {s}: {what}"><title>{esc(lab)} · step {s} · {what}</title>'
                     f'<circle cx="{cx(s):g}" cy="{y}" r="9"/>'
                     + (f'<text x="{cx(s):g}" y="{y + 3.5:g}">{c}</text>' if k == "runs" else "") + '</g>')
        g.append("</g>")
        out.append("".join(g))
    # legend: active and inactive
    out.append(f'<line class="lrule" x1="12" y1="{leg_y - 18}" x2="{MAP_W - 12}" y2="{leg_y - 18}"/>')
    x = 12
    out.append(f'<text class="lgh" x="{x}" y="{leg_y + 4}">ACTIVE</text>')
    x += 64
    items = [("lbtn on", "OPEN PANE"), ("node cur", "CURRENT STEP"), ("node done", "STEP PASSED"),
             (None, "INACTIVE"), ("lbtn", "CLOSED PANE"), ("node", "STEP AHEAD"), ("node closed", "IN A CLOSED PANE")]
    for cls, t in items:
        if cls is None:
            x += 24
            out.append(f'<text class="lgh" x="{x}" y="{leg_y + 4}">{t}</text>')
            x += 80
            continue
        if cls.startswith("lbtn"):
            out.append(f'<g class="lg-{cls.replace(" ", "-")}"><rect x="{x}" y="{leg_y - 8}" width="28" height="16" rx="4"/></g>')
            x += 36
        else:
            out.append(f'<g class="lg-{cls.replace(" ", "-")}"><circle cx="{x + 8}" cy="{leg_y}" r="7"/></g>')
            x += 22
        out.append(f'<text class="lg" x="{x}" y="{leg_y + 4}">{t}</text>')
        x += len(t) * 7 + 28
    out.append("</svg>")
    return "\n".join(out)


def bench_html(p, st, bd):
    n = p["n"]
    return (f'<section class="detail bench" data-detail="{n}">'
            f'<div class="fhead"><h3>{icon_html(PHASE_ICON[n], 18)} Phase {n} · {esc(p["name"])}</h3>'
            '<div class="ctl"><button data-b="prev" aria-label="previous step">◀</button>'
            '<button data-b="play">▶ play</button><button data-b="next" aria-label="next step">▶</button>'
            '<span class="scope-t"><span id="b-count"></span> <b id="b-title"></b> <span id="b-les"></span></span></div>'
            '<p class="focus">Focus <code id="b-sel">none</code> <button data-b="clear">clear</button></p></div>'
            f'<div class="scroll mapwrap">{map_svg(bd)}</div>'
            '<div class="panes" id="b-panes" data-n="0"></div>'
            '<p class="bench-note">Every open pane shows the same step and the same focus. '
            'Select something in one pane and the others follow, where they hold it.</p>'
            f'<div class="static">{detail_html(p, st)}</div></section>')


# ------------------------------------------------------------------ panel 3: unit grid placeholder
def unit_grid_svg():
    x0, y0, c, g = 24, 24, 20, 4
    cells = []
    for i in range(100):
        r, k = divmod(i, 10)
        cells.append(f'<rect data-unit-cell="empty" data-unit-index="{i}" x="{x0 + k * (c + g)}" y="{y0 + r * (c + g)}" '
                     f'width="{c}" height="{c}" rx="2" fill="#e4e4e4"/>')
    return ('<svg class="ug" viewBox="0 0 284 284" width="284" height="284" role="img" aria-labelledby="meta-ug-title meta-ug-desc">'
            '<title id="meta-ug-title">Course progress, placeholder</title>'
            '<desc id="meta-ug-desc">An empty ten by ten grid. The unit of progress is not chosen yet.</desc>'
            + "".join(cells) + "</svg>")


# ------------------------------------------------------------------ page
CSS = """
:root{--paper:#f5f5f5;--paper-2:#ececec;--ink:#2d3142;--muted:#6b7080;--soft:#9a9eab;--rule:#d9d9de;--accent:#bf4520;--accent-tint:#f6e3da;--link:#2f5d8a;--link-tint:#e8eff6}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--paper);color:var(--ink);font:15px/1.5 Geist,system-ui,sans-serif;padding:28px 32px 48px;overflow-anchor:none}
header,.top,.frame,footer{max-width:1600px;margin-left:auto;margin-right:auto}
.eyebrow{font:500 11px/1 'Geist Mono',ui-monospace,monospace;letter-spacing:.12em;color:var(--muted);text-transform:uppercase}
h1{font:400 40px/1.1 'Instrument Serif',Georgia,serif;margin:8px 0 8px}
.lede{max-width:84ch}
.bar{display:flex;gap:12px;align-items:center;margin:12px 0 20px;font:12px 'Geist Mono',monospace;color:var(--muted)}
button{font:12px 'Geist Mono',monospace;border:1px solid var(--rule);background:#fff;color:var(--ink);padding:4px 10px;border-radius:4px;cursor:pointer}
.bar button[aria-pressed=true]{border-color:var(--ink);background:var(--ink);color:#fff}
.top{display:grid;grid-template-columns:auto 1fr;gap:20px;align-items:start;margin-bottom:20px}
.right{display:flex;flex-direction:column;gap:20px;min-width:0}
.panel{background:#fff;border:1px solid var(--rule);border-radius:6px;padding:14px 16px;min-width:0}
.phead{display:flex;gap:10px;align-items:center;min-height:24px}
.phead h2{font:500 11px/1 'Geist Mono',monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);display:flex;gap:8px;align-items:center}
.fold-btn{padding:0 6px;line-height:20px;font-size:11px}
.panel.folded .pbody{display:none}
.chips{display:none;gap:6px;margin-left:8px}
.panel.folded .chips{display:flex}
.chips button{display:flex;gap:5px;align-items:center}
.chips button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);background:var(--accent-tint)}
.pbody{margin-top:10px}
.scroll{overflow-x:auto}
svg.ex{min-width:640px;display:block}
svg.gg{min-width:900px;display:block}
.f.base,.tf.base{fill:#fff;stroke:none}
.f.top{fill:#fff}.f.left{fill:rgba(45,49,66,.07)}.f.right{fill:rgba(45,49,66,.15)}
.tf.top{fill:#fff}.tf.left{fill:rgba(45,49,66,.10)}.tf.right{fill:rgba(45,49,66,.20)}
.sil{fill:none;stroke:var(--ink);stroke-width:1.2}
.rim{fill:none;stroke:rgba(45,49,66,.55);stroke-width:.8}
.tile .sil{stroke-width:.8}
.tl{font:600 9px 'Geist Mono',monospace;text-anchor:middle;fill:var(--ink)}
.trace{stroke:rgba(45,49,66,.30);stroke-width:.8;stroke-dasharray:4 3}
.leader{stroke:rgba(45,49,66,.40);stroke-width:.8}
.part .dot{fill:var(--ink)}
.pn{font:600 16px Geist,sans-serif;fill:var(--ink)}
.ps{font:500 10px 'Geist Mono',monospace;letter-spacing:.08em;fill:var(--muted)}
.pic{color:var(--ink)}
.part{cursor:pointer;outline:none}
.part:hover .pn,.part:focus-visible .pn{text-decoration:underline}
.part:focus-visible>.sil{stroke-width:2.4}
.part.sel>.f.top{fill:rgba(191,69,32,.10)}.part.sel>.f.left{fill:rgba(191,69,32,.20)}.part.sel>.f.right{fill:rgba(191,69,32,.32)}
.part.sel .dot{fill:var(--accent)}.part.sel .leader{stroke:var(--accent)}.part.sel .ps{fill:var(--accent)}.part.sel .pic{color:var(--accent)}
.lane{font:500 11px 'Geist Mono',monospace;letter-spacing:.08em;fill:var(--muted)}
.lic{color:var(--muted)}
.rail{fill:none;stroke:var(--soft);stroke-width:2;stroke-linejoin:round}
.rail.off{stroke-dasharray:5 4;stroke:var(--rule)}
.cm .dot{fill:var(--ink)}
.cm .ring{fill:none;stroke:var(--accent);stroke-width:1.5}
.cm.focal .dot{fill:var(--accent)}
.cm.off .dot{fill:#fff;stroke:var(--soft);stroke-width:1.5;stroke-dasharray:3 2}
.cl{font:600 11px 'Geist Mono',monospace;text-anchor:middle;fill:var(--ink);letter-spacing:.04em}
.cs{font:500 10px 'Geist Mono',monospace;text-anchor:middle;fill:var(--muted)}
.cm.off .cl{fill:var(--soft)}
a.cm:hover .dot,a.cm:focus-visible .dot{stroke:var(--link);stroke-width:3}
a.cm:hover .cl{fill:var(--link)}
.lrule{stroke:var(--rule)}
.lg{font:500 10px 'Geist Mono',monospace;letter-spacing:.08em;fill:var(--muted)}
.lgh{font:600 10px 'Geist Mono',monospace;letter-spacing:.1em;fill:var(--ink)}
.links h3,.fhead h3{font:600 16px Geist,sans-serif;display:flex;gap:8px;align-items:center}
.labs{font:12px 'Geist Mono',monospace;color:var(--muted);margin:4px 0 12px}
.cols{display:grid;grid-template-columns:1fr 1.4fr;gap:24px}
.links h4{font:500 11px 'Geist Mono',monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}
.links ul{list-style:none}
.links li a,.links li.off{display:grid;grid-template-columns:20px auto 1fr;gap:8px;align-items:center;padding:4px 6px;border-radius:4px;color:var(--ink);text-decoration:none}
.links li a:hover{background:var(--paper)}
.links li.off{color:var(--soft)}
.links .t{font-weight:600}.links .s{color:var(--muted);font-size:13px}
.links li.off .s{color:var(--soft)}
.detail+.detail{margin-top:24px}
.ug-wrap{display:flex;gap:20px;align-items:center}
.ug-wrap p{max-width:46ch;color:var(--muted)}
footer{margin-top:24px;color:var(--muted);font-size:13px}
footer p{max-width:100ch;margin-top:6px}
.gg-item h3{font:500 11px 'Geist Mono',monospace;color:var(--muted);letter-spacing:.1em;margin:4px 0}
.js .gg-item:not(.on),.js .detail:not(.on){display:none}
.js .gg-item h3{display:none}
body.on-bench .qa{display:none}
/* the Phase 0 frame */
.fhead{display:flex;align-items:center;gap:20px;flex-wrap:wrap;margin-bottom:8px}
.ctl{display:flex;gap:6px;align-items:center;flex:1;min-width:0}
.scope-t{font-size:14px;margin-left:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.scope-t #b-count,.scope-t #b-les{font:12px 'Geist Mono',monospace;color:var(--muted)}
.focus{font:12px 'Geist Mono',monospace;color:var(--muted)}.focus code{color:var(--ink)}
svg.smap{min-width:1480px;display:block}
.smap .guide{stroke:var(--rule);stroke-width:1;stroke-dasharray:2 4}
.smap .cursor{fill:var(--accent-tint);transition:x .2s}
.smap .band rect{fill:var(--paper);stroke:var(--rule)}
.smap .band text{font:600 11px 'Geist Mono',monospace;fill:var(--ink);letter-spacing:.04em}
.smap .band .ic{color:var(--muted)}
.smap .band.none text{fill:var(--soft);font-weight:500}
.smap .band.cur rect{fill:var(--accent-tint);stroke:var(--accent)}
.smap .band.cur .ic,.smap .band.cur text{color:var(--accent);fill:var(--accent)}
.smap .chip circle{fill:#fff;stroke:var(--soft)}
.smap .chip text{font:600 10px 'Geist Mono',monospace;text-anchor:middle;fill:var(--ink)}
.smap .chip.done circle{fill:var(--ink);stroke:var(--ink)}.smap .chip.done text{fill:#fff}
.smap .chip.cur circle{fill:var(--accent);stroke:var(--accent)}.smap .chip.cur text{fill:#fff}
.smap .lbtn rect{fill:#fff;stroke:var(--soft);stroke-dasharray:4 3}
.smap .lbtn .ic{color:var(--muted)}
.smap .lbtn .ln{font:600 13px Geist,sans-serif;fill:var(--muted)}
.smap .lbtn .ls{font:500 9px 'Geist Mono',monospace;letter-spacing:.06em;fill:var(--soft)}
.smap .lbtn .pip{fill:#fff;stroke:var(--soft)}
.smap .lane.open .lbtn rect{fill:var(--link-tint);stroke:var(--link);stroke-dasharray:none}
.smap .lane.open .lbtn .ic{color:var(--link)}
.smap .lane.open .lbtn .ln{fill:var(--ink)}
.smap .lane.open .lbtn .ls{fill:var(--muted)}
.smap .lane.open .lbtn .pip{fill:var(--link);stroke:var(--link)}
.smap .rail{stroke:var(--rule);stroke-dasharray:4 3}
.smap .lane.open .rail{stroke:var(--soft);stroke-dasharray:none}
.smap .node circle{fill:#fff;stroke:var(--soft);stroke-width:1.5}
.smap .node text{font:600 9px 'Geist Mono',monospace;text-anchor:middle;fill:var(--soft)}
.smap .lane.open .node circle{stroke:var(--ink)}
.smap .lane.open .node text{fill:var(--ink)}
.smap .lane.open .node.done circle{fill:var(--ink)}
.smap .lane.open .node.done text{fill:#fff}
.smap .lane.open .node.cur circle{fill:var(--accent);stroke:var(--accent)}
.smap .lane.open .node.cur text{fill:#fff}
.smap .lane:not(.open) .node.cur circle{stroke:var(--accent);stroke-dasharray:3 2}
.smap [role=button]{cursor:pointer;outline:none;pointer-events:bounding-box}
.smap .node:hover circle,.smap .node:focus-visible circle,.smap .chip:hover circle,.smap .chip:focus-visible circle{stroke:var(--link);stroke-width:3}
.smap .lbtn:hover rect,.smap .lbtn:focus-visible rect,.smap .band:hover rect,.smap .band:focus-visible rect{stroke:var(--link);stroke-width:2}
.smap .lg-lbtn-on rect{fill:var(--link-tint);stroke:var(--link)}
.smap .lg-lbtn rect{fill:#fff;stroke:var(--soft);stroke-dasharray:4 3}
.smap .lg-node-cur circle{fill:var(--accent)}
.smap .lg-node-done circle{fill:var(--ink)}
.smap .lg-node circle{fill:#fff;stroke:var(--ink);stroke-width:1.5}
.smap .lg-node-closed circle{fill:#fff;stroke:var(--soft);stroke-width:1.5}
.mapwrap{border-bottom:1px solid var(--rule);padding-bottom:10px;margin-bottom:12px}
.panes{display:grid;gap:12px;grid-template-columns:repeat(6,minmax(0,1fr));--h:520px}
.pane{border:1px solid var(--rule);border-radius:6px;overflow:hidden;background:var(--paper);grid-column:span 6}
.panes[data-n="2"] .pane{grid-column:span 3}
.panes[data-n="3"] .pane{grid-column:span 2}
.panes[data-n="4"] .pane{grid-column:span 3}
.panes[data-n="5"] .pane:nth-child(-n+2){grid-column:span 3}
.panes[data-n="5"] .pane:nth-child(n+3){grid-column:span 2}
.panes[data-n="1"]{--h:720px}.panes[data-n="2"]{--h:620px}.panes[data-n="3"]{--h:560px}
.pane.flash{outline:2px solid var(--link)}
.pane header{display:flex;align-items:center;gap:8px;padding:6px 10px;background:#fff;border-bottom:1px solid var(--rule);font:600 13px Geist,sans-serif}
.pane header .ic{color:var(--link)}
.pane header .sp{flex:1}
.pane header button{padding:1px 8px}
.pane iframe{display:block;width:100%;height:var(--h);border:0;background:var(--paper)}
.bench-note{font-size:13px;color:var(--muted);margin-top:10px}
.js .bench .static{display:none}
.bench:not(.live) .fhead .ctl,.bench:not(.live) .focus,.bench:not(.live) .mapwrap,.bench:not(.live) .bench-note{display:none}
@media print{.js .gg-item,.js .detail{display:block!important}.bar{display:none}.panel.folded .pbody{display:block}}
@media (max-width:1100px){.top{grid-template-columns:1fr}}
"""

BENCH_JS = r"""
const BENCH = window.BENCH = __BENCH__;
const bench = document.querySelector('section.bench');
const panesEl = document.getElementById('b-panes');
const P = params();
let bStep = Math.max(0, Math.min(BENCH.n, Number(P.get('step') || 0)));
let bSel = P.get('sel') || null;
let bOpen = (P.get('open') ?? Object.keys(BENCH.comps).join(',')).split(',').filter(k => BENCH.comps[k]);
let bTimer = null;
const frames = {};
const order = Object.keys(BENCH.comps);
function benchHash() {
  return 'step=' + bStep + '&open=' + order.filter(k => frames[k] || (!bench.classList.contains('live') && bOpen.includes(k))).join(',') +
    (bSel ? '&sel=' + encodeURIComponent(bSel) : '');
}
function send(m, except) {
  for (const k in frames) if (k !== except && frames[k].ready) frames[k].win.postMessage(Object.assign({hermes: 'ctl'}, m), '*');
}
function paneEl(k) {
  const c = BENCH.comps[k];
  const el = document.createElement('div');
  el.className = 'pane'; el.dataset.pane = k;
  const ic = document.querySelector('.smap .lane[data-lane="' + k + '"] .lbtn .ic');
  el.innerHTML = '<header><svg class="ic" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ic.innerHTML + '</svg><span>' + c.label +
    '</span><span class="sp"></span><button data-p="close" aria-label="close ' + c.label + '">×</button></header>';
  const f = document.createElement('iframe');
  f.title = c.label;
  f.src = BENCH.page + '#embed=' + k + '&step=' + bStep + (bSel ? '&sel=' + encodeURIComponent(bSel) : '');
  el.append(f);
  el.querySelector('[data-p="close"]').onclick = () => closePane(k);
  return el;
}
function openPane(k) {
  if (frames[k]) {
    frames[k].el.classList.add('flash'); setTimeout(() => frames[k] && frames[k].el.classList.remove('flash'), 700);
    return;
  }
  const el = paneEl(k);
  const after = [...panesEl.children].find(p => order.indexOf(p.dataset.pane) > order.indexOf(k));
  panesEl.insertBefore(el, after || null);
  frames[k] = {el, win: el.querySelector('iframe').contentWindow, ready: false};
  renderScope();
}
function closePane(k) {
  if (frames[k]) { frames[k].el.remove(); delete frames[k]; }
  renderScope();
}
function setStep(n, from) {
  n = Math.max(0, Math.min(BENCH.n, n));
  if (n === bStep) return;
  bStep = n; send({step: n}, from); renderScope();
}
function setSel(k, from) {
  if (k === bSel) return;
  bSel = k; send({sel: k}, from); renderScope();
}
function stopPlay() { clearTimeout(bTimer); bTimer = null; bench.querySelector('[data-b="play"]').textContent = '▶ play'; }
function playNext() {
  if (bStep >= BENCH.n) { stopPlay(); return; }
  setStep(bStep + 1);
  bTimer = setTimeout(playNext, BENCH.delay[bStep] || 4200);
}
function renderScope() {
  const s = bStep ? BENCH.steps[bStep - 1] : null;
  document.getElementById('b-count').textContent = 'Step ' + bStep + ' of ' + BENCH.n;
  document.getElementById('b-title').textContent = s ? s.t : 'Nothing drawn yet';
  document.getElementById('b-les').textContent = s && s.lesson ? '· lesson ' + s.lesson + ', ' + BENCH.lessons[s.lesson].title : '';
  document.getElementById('b-sel').textContent = bSel || 'none';
  panesEl.dataset.n = Object.keys(frames).length;
  document.querySelectorAll('.smap .lane').forEach(g => g.classList.toggle('open', !!frames[g.dataset.lane]));
  document.querySelectorAll('.smap .lbtn').forEach(b => b.setAttribute('aria-pressed', !!frames[b.dataset.toggle]));
  document.querySelectorAll('.smap [data-step]').forEach(g => {
    const k = Number(g.dataset.step);
    g.classList.toggle('done', k < bStep); g.classList.toggle('cur', k === bStep);
  });
  const cl = s && s.lesson;
  document.querySelectorAll('.smap .band[data-les]').forEach(g => g.classList.toggle('cur', g.dataset.les === cl));
  const c = document.getElementById('smap-cursor'), first = document.querySelector('.smap .chip[data-step="1"] circle');
  if (bStep) {
    const col = Number(document.querySelector('.smap .chip[data-step="2"] circle').getAttribute('cx')) - Number(first.getAttribute('cx'));
    c.style.display = ''; c.setAttribute('transform', 'translate(' + (bStep - 1) * col + ',0)');
  } else c.style.display = 'none';
  if (phase === BENCH.phase) writeHash();
}
function benchPhase() {
  if (phase !== BENCH.phase) return;
  if (!bench.classList.contains('live')) {                 // first visit: open the panes the hash names
    bench.classList.add('live');
    bOpen.forEach(k => openPane(k));
  }
  renderScope();
}
window.addEventListener('message', e => {
  const m = e.data;
  if (!m || m.hermes !== 'state') return;
  const f = frames[m.comp];
  if (!f || e.source !== f.win) return;
  if (m.ready) { f.ready = true; f.win.postMessage({hermes: 'ctl', step: bStep, sel: bSel}, '*'); return; }
  if (typeof m.step === 'number') { stopPlay(); setStep(m.step, m.comp); }
  if ('sel' in m) setSel(m.sel, m.comp);
});
bench.querySelector('[data-b="prev"]').onclick = () => { stopPlay(); setStep(bStep - 1); };
bench.querySelector('[data-b="next"]').onclick = () => { stopPlay(); setStep(bStep + 1); };
bench.querySelector('[data-b="play"]').onclick = e => {
  if (bTimer) { stopPlay(); return; }
  e.target.textContent = '❚ pause';
  if (bStep >= BENCH.n) setStep(0);
  playNext();
};
bench.querySelector('[data-b="clear"]').onclick = () => setSel(null);
function onActivate(el, fn) {
  el.addEventListener('click', fn);
  el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn(); } });
}
document.querySelectorAll('.smap .lbtn').forEach(b => onActivate(b, () => frames[b.dataset.toggle] ? closePane(b.dataset.toggle) : openPane(b.dataset.toggle)));
document.querySelectorAll('.smap [data-go]').forEach(g => onActivate(g, () => {
  stopPlay();
  const lane = g.closest('.lane');
  if (lane && !frames[lane.dataset.lane]) openPane(lane.dataset.lane);
  setStep(Number(g.dataset.go));
}));
"""

JS = r"""
document.documentElement.classList.add('js');
const ART = __ART__;
const params = () => new URLSearchParams(location.hash.slice(1));
let phase = Number(params().get('phase') ?? 0);
if (!(phase >= 0 && phase <= 5)) phase = 0;
let mode = params().get('links') || (location.protocol === 'file:' ? 'local' : 'artifact');
let fold = (params().get('fold') || '').split(',').filter(Boolean);
function href(local) {
  if (mode === 'local') return local;
  const m = local.match(/^lab-highlevel-p(\d)-animated\.html(#.*)?$/);
  return m ? ART[m[1]] + (m[2] || '') : local;          // lessons stay local: they are not artifacts
}
function writeHash() {
  let h = '#phase=' + phase + '&links=' + mode + (fold.length ? '&fold=' + fold.join(',') : '');
  if (window.BENCH && phase === BENCH.phase) h += '&' + benchHash();
  history.replaceState(null, '', h);
}
function apply() {
  document.querySelectorAll('.part').forEach(g => {
    const on = Number(g.dataset.phase) === phase;
    g.classList.toggle('sel', on); g.setAttribute('aria-pressed', on);
  });
  document.querySelectorAll('.chips button').forEach(b => b.setAttribute('aria-pressed', Number(b.dataset.chip) === phase));
  document.querySelectorAll('.gg-item,.detail').forEach(e =>
    e.classList.toggle('on', Number(e.dataset.ggItem ?? e.dataset.detail) === phase));
  document.body.classList.toggle('on-bench', !!window.BENCH && phase === BENCH.phase);
  document.querySelectorAll('[data-href]').forEach(a => {
    const h = href(a.dataset.href);
    a.setAttribute('href', h);
    if (h.startsWith('http')) a.setAttribute('target', '_blank'); else a.removeAttribute('target');
  });
  document.querySelectorAll('.bar button').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === mode));
  document.querySelectorAll('.panel[data-fold]').forEach(p => {
    const f = fold.includes(p.dataset.fold);
    p.classList.toggle('folded', f);
    p.querySelector('.fold-btn').setAttribute('aria-expanded', !f);
    p.querySelector('.fold-btn').textContent = f ? '▸' : '▾';
  });
  writeHash();
  if (typeof benchPhase === 'function') benchPhase();
}
function pickPhase(n) { phase = n; apply(); }
document.querySelectorAll('.part').forEach(g => {
  g.addEventListener('click', () => pickPhase(Number(g.dataset.phase)));
  g.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pickPhase(Number(g.dataset.phase)); }
    if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
      e.preventDefault();
      pickPhase(Math.max(0, Math.min(5, phase + (e.key === 'ArrowUp' ? 1 : -1))));
      document.querySelector('.part[data-phase="' + phase + '"]').focus({preventScroll: true});
    }
  });
});
document.querySelectorAll('.chips button').forEach(b => b.addEventListener('click', () => pickPhase(Number(b.dataset.chip))));
document.querySelectorAll('.panel[data-fold] .fold-btn').forEach(b => b.addEventListener('click', () => {
  const k = b.closest('.panel').dataset.fold;
  fold = fold.includes(k) ? fold.filter(x => x !== k) : fold.concat(k);
  apply();
}));
document.querySelectorAll('.bar button').forEach(b => b.addEventListener('click', () => { mode = b.dataset.mode; apply(); }));
__BENCHJS__
apply();
"""


def page(phases):
    states = [page_state(p) for p in phases]
    built = sum(1 for s in states if s["views"]["vw-class"])
    bp, bst = phases[BENCH_PHASE], states[BENCH_PHASE]
    bd = bench_data(bp, bst)
    gg = "".join(f'<div class="gg-item scroll" data-gg-item="{p["n"]}"><h3>PHASE {p["n"]}</h3>{gg_svg(p, s)}</div>'
                 for p, s in zip(phases, states) if p["n"] != BENCH_PHASE)
    det = "".join(bench_html(p, s, bd) if p["n"] == BENCH_PHASE else
                  f'<section class="detail" data-detail="{p["n"]}">{detail_html(p, s)}</section>'
                  for p, s in zip(phases, states))
    chips = "".join(f'<button data-chip="{p["n"]}" aria-label="Phase {p["n"]}">{icon_html(PHASE_ICON[p["n"]], 14)}P{p["n"]}</button>'
                    for p in phases)
    n_les = sum(len(p["lessons"]) for p in phases)
    n_labs = sum(len(p["labs"]) for p in phases)
    art = json.dumps({str(k): v for k, v in ARTIFACTS.items()})
    bench_json = json.dumps(bd, ensure_ascii=False).replace("</", "<\\/")
    fold_btn = '<button class="fold-btn" aria-expanded="true" aria-label="fold or unfold">▾</button>'
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hermes lab phase pages · navigation</title>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Instrument+Serif&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header>
<div class="eyebrow">Hermes lab · phases 0 to 5 · navigation</div>
<h1>Six phase pages, one map</h1>
<p class="lede">Pick a phase on the stack. Phase 0 opens as one frame: a map of its steps on top, and every component of the phase page in panes below. The other phases list links to their pages.</p>
<div class="bar"><span>Links open</span><button data-mode="local">local files</button><button data-mode="artifact">claude.ai artifacts</button></div>
</header>
<div class="top">
<section class="panel" data-fold="structure"><div class="phead">{fold_btn}<h2>{icon_html("page", 14)} Course structure</h2><div class="chips">{chips}</div></div>
<div class="pbody scroll">{exploded_svg(phases)}</div></section>
<div class="right">
<section class="panel qa"><div class="phead"><h2>{icon_html("flow", 14)} Quick access</h2></div><div class="pbody">{gg}</div></section>
<section class="panel" data-fold="progress"><div class="phead">{fold_btn}<h2>{icon_html("gauge", 14)} Progress</h2></div>
<div class="pbody ug-wrap">{unit_grid_svg()}<p>Placeholder. Progress tracking comes later, and its unit is not chosen yet. The grid shows no count until then.</p></div></section>
</div>
</div>
<section class="panel frame">{det}</section>
<footer>
<p>Built from ROADMAP.md, the six phase pages and the terminal recordings: {n_les} lessons, {n_labs} labs, views on {built} of 6 pages. A hollow dot in a link graph marks a view that does not exist yet.</p>
<p>In the Phase 0 map, a node marks a step where that component changes: new elements in a diagram or view, or recorded runs. The current lesson at a step is the latest lesson the step cites. Each pane is the Phase 0 page in embed mode.</p>
<p>Lesson links always open the local lesson files, because the lessons are not artifacts. Artifact links keep the part after the # sign. Nobody has checked that the artifact viewer passes it on to the page.</p>
<p>The stack has six parts, one more than the exploded-view limit of five. Icons are from Lucide.</p>
</footer>
<script>{JS.replace("__ART__", art).replace("__BENCHJS__", BENCH_JS.replace("__BENCH__", bench_json))}</script>
</body></html>"""


def main():
    phases = read_roadmap()
    OUT.write_text(page(phases))
    for p in phases:
        st = page_state(p)
        print(f'P{p["n"]} {p["name"]:<40} lessons {len(p["lessons"]):>2}  labs {",".join(l["n"] for l in p["labs"]):<12} '
              f'views {"".join("x" if v else "." for v in st["views"].values())}  runs {st["runs"]}')
    print("written", OUT)


if __name__ == "__main__":
    main()
