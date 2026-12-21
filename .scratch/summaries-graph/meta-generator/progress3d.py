"""PROTOTYPE, throwaway: the course as one 3D scene, from the phase tower down to the steps of one phase.

Question it answers: can one scene replace the exploded course view, the step map and the progress grid?
  Tower frame   the X axis stands upright; each phase is one segment of it, sized by its step count.
                A segment is filled up to the step reached in that phase. Only segments show here.
  Phase frame   opening a segment turns it down into the X rail of that phase. Then, out of the rail:
                  X  high-level diagram   the phase's steps, under lesson bands
                  Y  terminal             a stem at each step with recorded runs, one unit per run
                  Z  views                rails in depth for classes, modules and data flow
  One animation parameter e (0 = tower, 1 = phase) drives the turn, so both frames are one scene.
  The X, Y and Z panels under the scene read the frame they are in; each can be hidden or enlarged.

Data: ROADMAP.md (phases, lessons), animated_pN.STEPS, the phase pages (view svgs), recordings/pN.json.
Phases without recordings or views get empty Y or Z axes, and the scene says so.
Output: ../prototype-progress-3d.html (one file, no network except Google Fonts).

Usage: python3 progress3d.py
"""
import importlib
import json
import sys

import meta_nav as M

sys.path.insert(0, str(M.SG / "highlevel-generator"))
OUT = M.SG / "prototype-progress-3d.html"
VIEWS = [("vw-class", "classes", "class"), ("vw-mod", "modules", "module"), ("vw-flow", "data flow", "flow")]


def phase_data(p, titles):
    mod = importlib.import_module(f"animated_p{p['n']}")
    own = {l["n"] for l in p["lessons"]}
    steps, lesson = [], None
    skip = getattr(mod, "VIEWS", {}).get("timeline_skip", 0)   # recap steps cite a lesson only as a pointer
    for i, s in enumerate(mod.STEPS, 1):
        mine = [l for l in s["les"] if l in own] if i > skip else []   # a step may cite an earlier phase's lesson
        if mine:
            lesson = max([lesson or "", *mine])       # the latest lesson cited so far, so bands never step back
        steps.append(dict(t=s["t"], lesson=lesson))
    st = M.page_state(p)
    runs = []
    rec = M.SG / "recordings" / f"p{p['n']}.json"
    if st["runs"]:
        runs = [dict(id=r["id"], steps=sorted(r["steps"])) for r in json.loads(rec.read_text())["runs"]]
    views = []
    for k, label, ic in VIEWS:
        if st["views"][k]:
            views.append(dict(k=k, label=label, steps={str(s): c for s, c in sorted(M.svg_steps(st["src"], k).items())}))
    return dict(n=p["n"], name=p["name"], icon=M.PHASE_ICON[p["n"]], steps=steps, runs=runs, views=views,
                lessons=[dict(n=l["n"], title=titles[l["n"]]) for l in p["lessons"]])


def data():
    phases = M.read_roadmap()
    titles = {l["n"]: l["title"] for p in phases for l in p["lessons"]}
    return dict(phases=[phase_data(p, titles) for p in phases], titles=titles,
                icons={k: M.ICONS[k] for k in M.PHASE_ICON + ["page", "runs", "class", "module", "flow"]})


CSS = """
:root{--paper:#f5f5f5;--ink:#2d3142;--muted:#6b7080;--soft:#9a9eab;--rule:#d9d9de;--accent:#bf4520;--accent-tint:#f6e3da;--link:#2f5d8a}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--paper);color:var(--ink);font:15px/1.5 Geist,system-ui,sans-serif;padding:28px 32px 40px}
main{max-width:1240px;margin:0 auto}
.proto{display:inline-block;font:600 10px 'Geist Mono',monospace;letter-spacing:.14em;color:var(--accent);border:1px solid var(--accent);border-radius:3px;padding:2px 6px}
.eyebrow{font:500 11px 'Geist Mono',monospace;letter-spacing:.12em;color:var(--muted);text-transform:uppercase;margin-left:8px}
h1{font:400 36px/1.15 'Instrument Serif',Georgia,serif;margin:8px 0}
.lede{max-width:88ch;margin-bottom:16px}
.panel{background:#fff;border:1px solid var(--rule);border-radius:6px;padding:14px 16px}
.ctl{display:flex;gap:8px;align-items:center;flex-wrap:wrap;min-height:30px;margin-bottom:8px}
button{font:12px 'Geist Mono',monospace;border:1px solid var(--rule);background:#fff;color:var(--ink);padding:4px 10px;border-radius:4px;cursor:pointer}
button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
button:disabled{opacity:.4;cursor:default}
.ctl input[type=range]{accent-color:var(--accent)}
.ctl label{font:11px 'Geist Mono',monospace;color:var(--muted);display:flex;gap:6px;align-items:center}
.crumb{font:600 12px 'Geist Mono',monospace;letter-spacing:.06em;display:flex;gap:6px;align-items:center}
.crumb .sep{color:var(--soft)}
.now{font-size:14px}.now .m{font:12px 'Geist Mono',monospace;color:var(--muted)}
body:not(.in-phase) .phase-only{display:none!important}body.in-phase .tower-only{display:none!important}
.stage{position:relative;overflow-x:auto}
svg#p3{display:block;min-width:1180px;cursor:grab;touch-action:none}
svg#p3.drag{cursor:grabbing}
.grid{stroke:var(--rule);stroke-width:1}
.axis{stroke:var(--ink);stroke-width:1.4}
svg.hl-x .axis.ax-x,svg.hl-y .axis.ax-y,svg.hl-z .axis.ax-z{stroke:var(--accent);stroke-width:3}
.axl{font:600 11px 'Geist Mono',monospace;letter-spacing:.08em;fill:var(--ink)}
.axs{font:500 10px 'Geist Mono',monospace;letter-spacing:.06em;fill:var(--muted)}
.note{font:500 10px 'Geist Mono',monospace;letter-spacing:.06em;fill:var(--soft)}
.rail{stroke:var(--soft);stroke-width:2;fill:none}
.stem{stroke:var(--ink);stroke-width:2}
.stem.ahead{stroke:var(--soft);stroke-dasharray:3 3}
.tick{fill:var(--soft)}
.plane{fill:rgba(191,69,32,.07);stroke:var(--accent);stroke-width:1;stroke-dasharray:4 3}
.band{stroke:var(--soft);stroke-width:6}
.band.cur{stroke:var(--accent)}
.bandl{font:600 10px 'Geist Mono',monospace;fill:var(--muted)}
.bandl.cur{fill:var(--accent)}
.seg{cursor:pointer;outline:none}
.seg polygon{stroke:#fff;stroke-width:.6;stroke-linejoin:round}
.seg:hover polygon,.seg:focus-visible polygon{stroke:var(--accent);stroke-width:1.6}
.segl{cursor:pointer}
.segl .t1{font:600 13px Geist,sans-serif;fill:var(--ink)}
.segl .t2{font:500 10px 'Geist Mono',monospace;fill:var(--muted);letter-spacing:.04em}
.segl:hover .t1{fill:var(--accent)}
.segl .ic{color:var(--ink)}
.node{cursor:pointer}
.node circle{fill:#fff;stroke:var(--ink);stroke-width:1.5}
.node.done circle{fill:var(--ink)}
.node.cur circle{fill:var(--accent);stroke:var(--accent)}
.node text{font:600 9px 'Geist Mono',monospace;text-anchor:middle;fill:var(--ink);pointer-events:none}
.node.done text,.node.cur text{fill:#fff}
.node:hover circle{stroke:var(--link);stroke-width:3}
.legend{display:flex;gap:18px;flex-wrap:wrap;margin-top:6px;font:500 10px 'Geist Mono',monospace;letter-spacing:.08em;color:var(--muted)}
.legend span{display:flex;gap:6px;align-items:center}
.legend i{width:12px;height:12px;border-radius:50%;border:1.5px solid var(--ink);display:inline-block}
.legend i.done{background:var(--ink)}.legend i.cur{background:var(--accent);border-color:var(--accent)}
.legend i.seg{border-radius:2px;background:linear-gradient(90deg,var(--ink) 50%,#fff 50%)}
.legend i.plane{border-radius:2px;border:1px dashed var(--accent);background:rgba(191,69,32,.07)}
.pbar{display:flex;gap:8px;align-items:center;margin-top:14px;font:500 10px 'Geist Mono',monospace;letter-spacing:.08em;color:var(--muted)}
.meters{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:8px}
.meter{border:1px solid var(--rule);border-radius:6px;padding:10px 12px;min-width:0}
.meter[hidden]{display:none}
.meter.big{grid-column:1/-1;order:-1;border-color:var(--ink)}
.meter h3{font:600 13px Geist,sans-serif;display:flex;gap:8px;align-items:center}
.meter h3 .ax{font:600 11px 'Geist Mono',monospace;border:1px solid var(--ink);border-radius:3px;padding:0 5px}
.meter h3 button{margin-left:auto;padding:1px 8px;font-size:11px}
.meter .v{font:500 12px 'Geist Mono',monospace;color:var(--muted);margin:4px 0 6px}
.meter .bar{height:8px;background:var(--paper);border-radius:4px;overflow:hidden}
.meter .bar i{display:block;height:100%;background:var(--ink);transition:width .2s}
.meter .sub{font:11px 'Geist Mono',monospace;color:var(--muted);margin-top:6px}
.meter .detail{display:none;margin-top:10px;max-height:320px;overflow:auto}
.meter.big .detail{display:block}
.detail table{width:auto;min-width:60%;border-collapse:collapse;font-size:13px}
.detail td{padding:4px 8px;border-top:1px solid var(--rule);vertical-align:top}
.detail td.m{font:12px 'Geist Mono',monospace;color:var(--muted);white-space:nowrap}
.detail tr.go{cursor:pointer}.detail tr.go:hover td{background:var(--paper)}
.detail .dot{display:inline-block;width:9px;height:9px;border-radius:50%;border:1.5px solid var(--ink)}
.detail .dot.done{background:var(--ink)}.detail .dot.cur{background:var(--accent);border-color:var(--accent)}
.detail .mini{display:inline-block;width:120px;height:6px;background:var(--paper);border-radius:3px;overflow:hidden;vertical-align:middle}
.detail .mini i{display:block;height:100%;background:var(--ink)}
.chip{display:inline-block;font:11px 'Geist Mono',monospace;border:1px solid var(--rule);border-radius:3px;padding:0 5px;margin:1px 2px}
.chip.done{background:var(--ink);color:#fff;border-color:var(--ink)}.chip.cur{background:var(--accent);color:#fff;border-color:var(--accent)}
footer{margin-top:18px;color:var(--muted);font-size:13px}
footer p{max-width:100ch;margin-top:6px}
"""

JS = r"""
const D = __DATA__;
const PH = D.phases, NS = 'http://www.w3.org/2000/svg';
const svg = document.getElementById('p3');
__SCENE__
const W = 1180, H = 640;
const HT = 500, GAPT = 14;                                // tower height and gap between segments
const NT = PH.reduce((a, p) => a + p.steps.length, 0);
const KT = (HT - GAPT * (PH.length - 1)) / NT;            // px per step in the tower
let base = -HT / 2; PH.forEach(p => { p.u0 = base; p.u1 = base + p.steps.length * KT; base = p.u1 + GAPT; });
let cur = PH.map(() => 0), f = null, e = 0, yaw = -32, pitch = 20, timer = null, anim = null;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const fin = () => clamp((e - .55) / .45), fout = () => 1 - clamp(e / .45);

// ---- projection: world px (wx right, wy up, wz toward the viewer) -> screen
function P(w) {
  const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180;
  const rx = w[0] * Math.cos(a) - w[2] * Math.sin(a), rz = w[0] * Math.sin(a) + w[2] * Math.cos(a);
  const cy = lerp(330, 380, e);
  return [W / 2 + 40 + rx, cy - w[1] * Math.cos(b) + rz * Math.sin(b), rz * Math.cos(b) + w[1] * Math.sin(b)];
}
// ---- the focused phase: local (x step, y runs, z view) -> world, turning from upright (e=0) to flat (e=1)
function frameOf(p) {
  const ee = p === f ? e : 0, a = (1 - ee) * Math.PI / 2;
  const cT = (p.u0 + p.u1) / 2, spread = p === f ? 0 : e * 1.6 * (cT - (f ? (f.u0 + f.u1) / 2 : 0));
  return {ee, d: [Math.cos(a), Math.sin(a), 0], nr: [-Math.sin(a), Math.cos(a), 0],
          c: [0, lerp(cT + spread, 0, ee), 0], s: lerp(KT, p.XS, ee)};
}
function Wp(p, x, y, z, F) {
  F = F || frameOf(p); const k = (x - (p.n0 + 1) / 2) * F.s, h = y * YS * F.ee, dz = (z - 1.5) * ZS * F.ee;
  return [F.c[0] + F.d[0] * k + F.nr[0] * h, F.c[1] + F.d[1] * k + F.nr[1] * h, dz];
}
function shade(c1, c2, t) {
  const h = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  const a = h(c1), b = h(c2); return 'rgb(' + a.map((v, i) => Math.round(lerp(v, b[i], t))).join(',') + ')';
}
// ---- a prism along the axis from local x0 to x1, half-width hw; filled = ink, else paper
function prism(p, F, x0, x1, hw, filled, g) {
  const A = Wp(p, x0, 0, 1.5, F), B = Wp(p, x1, 0, 1.5, F);
  const zc = Wp(p, x0, 0, 0, F)[2];                       // the rail sits on the high-level row
  A[2] = B[2] = zc;
  const n1 = F.nr, n2 = [0, 0, 1], C = [];
  for (const P0 of [A, B]) for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]])
    C.push([P0[0] + (n1[0] * i) * hw, P0[1] + (n1[1] * i) * hw, P0[2] + j * hw]);
  const faces = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 1, 2, 3], [4, 5, 6, 7]];
  const light = [-.35, .8, .5];
  const out = faces.map(fc => {
    const q = fc.map(i => C[i]), u = q[1].map((v, i) => v - q[0][i]), v = q[3].map((w, i) => w - q[0][i]);
    let nn = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const len = Math.hypot(...nn) || 1; nn = nn.map(x => x / len);
    const lit = Math.abs(nn[0] * light[0] + nn[1] * light[1] + nn[2] * light[2]);
    const pr = q.map(P); return {pr, depth: pr.reduce((a, x) => a + x[2], 0) / 4, lit};
  }).sort((a, b) => a.depth - b.depth);
  out.forEach(o => el('polygon', {points: o.pr.map(x => x[0].toFixed(1) + ',' + x[1].toFixed(1)).join(' '),
    fill: filled ? shade('#1f2230', '#4a5068', o.lit) : shade('#d4d6dd', '#ffffff', o.lit)}, g));
  return (P(A)[2] + P(B)[2]) / 2;
}
function segment(p) {
  const F = frameOf(p), op = p === f ? 1 : fout();
  if (op <= .01) return;
  const g = el('g', {class: 'seg', opacity: op, role: 'button', tabindex: p === f && e > .5 ? -1 : 0,
    'aria-label': 'Open phase ' + p.n + ', ' + p.name + ', step ' + cur[p.n] + ' of ' + p.n0}, svg);
  el('title', {}, g).textContent = 'Phase ' + p.n + ' · ' + p.name;
  const hw = lerp(14, 3, F.ee), c = cur[p.n];
  let d = 0;
  if (c > 0) d = prism(p, F, .5, Math.min(c, p.n0) + .5, hw, true, g);
  if (c < p.n0) d = prism(p, F, c + .5, p.n0 + .5, hw, false, g);
  if (p !== f || e < .5) { g.addEventListener('click', () => openPhase(p.n)); g.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); openPhase(p.n); } }); }
  const open = p === f && e > .5;                         // the open phase's rail lies under its nodes
  if (open) g.style.pointerEvents = 'none';
  push(open ? -1e6 : d, g);
  // tower label: icon, name, counts
  const lo = p === f ? fout() : op;
  if (lo > .01) {
    const lg = el('g', {class: 'segl', opacity: lo}, svg), a = P([0, (F.c[1]), 0]);
    const x = a[0] + 46, y = a[1];
    const ic = el('g', {class: 'ic', transform: `translate(${x},${y - 15}) scale(.75)`, fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, lg);
    ic.innerHTML = D.icons[p.icon];
    const t1 = el('text', {x: x + 26, y: y - 2, class: 't1'}, lg); t1.textContent = 'Phase ' + p.n + ' · ' + p.name;
    const t2 = el('text', {x: x + 26, y: y + 12, class: 't2'}, lg);
    t2.textContent = c + ' of ' + p.n0 + ' steps · ' + p.lessons.length + ' lessons · ' +
      (p.runs.length ? p.runs.length + ' runs' : 'no runs') + ' · ' + (p.views.length ? p.views.length + ' views' : 'no views');
    lg.addEventListener('click', () => openPhase(p.n));
    push(1e6, lg);
  }
}
function draw() {
  svg.innerHTML = ''; items = []; layer = svg;
  el('title', {id: 'p3-title'}).textContent = 'The course as a tower of phases, opening into steps';
  el('desc', {id: 'p3-desc'}).textContent = 'Six phase segments stand on an upright X axis. An open phase lies flat, with runs on Y and views on Z.';
  const to = fout();
  if (to > .01) {                                         // the upright X axis of the tower
    line([0, -HT / 2 - 24, 0], [0, HT / 2 + 30, 0], 'axis ax-x', to);
    text([0, HT / 2 + 36, 0], 'X · STEPS, PHASE BY PHASE', 'axl', 0, -4, 'middle', to);
    text([0, -HT / 2 - 30, 0], 'COURSE START', 'axs', 0, 14, 'middle', to);
  }
  PH.forEach(p => segment(p));
  if (f) phaseScene(f);
  items.sort((a, b) => a.depth - b.depth).forEach(it => svg.appendChild(it.node));
}

// ---- panels
const $ = id => document.getElementById(id);
function setMeter(id, n, of, v, sub, detail) {
  const m = $(id);
  m.querySelector('.v').textContent = v != null ? v : n + ' of ' + of;
  m.querySelector('.bar i').style.width = (of ? 100 * n / of : 0) + '%';
  m.querySelector('.sub').textContent = sub;
  m.querySelector('.detail').innerHTML = detail;
}
const dot = st => '<span class="dot ' + st + '"></span>';
const runsReached = p => p.runs.filter(r => r.steps[0] <= cur[p.n]).length;
const viewsReached = p => p.views.reduce((a, v) => a + Object.keys(v.steps).filter(s => +s <= cur[p.n]).length, 0);
const viewsTotal = p => p.views.reduce((a, v) => a + Object.keys(v.steps).length, 0);
const mini = (n, of) => '<span class="mini"><i style="width:' + (of ? 100 * n / of : 0) + '%"></i></span>';
function meters() {
  const inPhase = f && e > .5;
  document.body.classList.toggle('in-phase', !!inPhase);
  if (!inPhase) {
    const sx = PH.reduce((a, p) => a + cur[p.n], 0), rp = PH.filter(p => p.runs.length), vp = PH.filter(p => p.views.length);
    const ry = rp.reduce((a, p) => a + runsReached(p), 0), rt = rp.reduce((a, p) => a + p.runs.length, 0);
    const vz = vp.reduce((a, p) => a + viewsReached(p), 0), vt = vp.reduce((a, p) => a + viewsTotal(p), 0);
    const row = (p, n, of, none) => '<tr class="go" data-open="' + p.n + '"><td class="m">P' + p.n + '</td><td>' + p.name +
      '</td><td class="m">' + (of ? n + ' of ' + of + ' ' + mini(n, of) : none) + '</td></tr>';
    setMeter('m-x', sx, NT, null, 'steps reached in all six phases', '<table>' + PH.map(p => row(p, cur[p.n], p.n0)).join('') + '</table>');
    setMeter('m-y', ry, rt, null, 'runs reached, in the ' + rp.length + ' phases with recordings',
      '<table>' + PH.map(p => row(p, runsReached(p), p.runs.length, 'no recordings yet')).join('') + '</table>');
    setMeter('m-z', vz, vt, null, 'view changes reached, in the ' + vp.length + ' phases with views',
      '<table>' + PH.map(p => row(p, viewsReached(p), viewsTotal(p), 'no views yet')).join('') + '</table>');
    $('crumb').innerHTML = '<span>COURSE · 6 PHASES · ' + NT + ' STEPS</span>';
  } else {
    const p = f, c = cur[p.n];
    setMeter('m-x', c, p.n0, null, 'steps reached, the current step included',
      '<table>' + p.steps.map((s, i) => '<tr class="go" data-step="' + (i + 1) + '"><td>' + dot(state(p, i + 1)) + '</td><td class="m">' + (i + 1) +
        '</td><td>' + s.t + '</td><td class="m">' + (s.lesson || '') + '</td></tr>').join('') + '</table>');
    if (p.runs.length) setMeter('m-y', runsReached(p), p.runs.length, null, 'runs reached, each at its first step',
      '<table>' + p.runs.map(r => '<tr class="go" data-step="' + r.steps[0] + '"><td>' + dot(state(p, r.steps[0]) === 'ahead' ? 'ahead' : 'done') +
        '</td><td class="m">' + r.id + '</td><td class="m">step ' + r.steps.join(', ') + '</td></tr>').join('') + '</table>');
    else setMeter('m-y', 0, 0, 'no recordings yet', 'this phase has no recorded runs', '');
    if (p.views.length) setMeter('m-z', viewsReached(p), viewsTotal(p), null,
      'changes reached: ' + p.views.map(v => v.label + ' ' + Object.keys(v.steps).filter(s => +s <= c).length + '/' + Object.keys(v.steps).length).join(' · '),
      '<table>' + p.views.map(v => '<tr><td>' + v.label + '</td><td>' + Object.entries(v.steps).map(([s, k]) =>
        '<span class="chip go ' + state(p, +s) + '" data-step="' + s + '" title="' + k + ' new">' + s + '</span>').join('') + '</td></tr>').join('') + '</table>');
    else setMeter('m-z', 0, 0, 'no views yet', 'this phase has no class, module or flow views', '');
    const s = c ? p.steps[c - 1] : null;
    $('crumb').innerHTML = '<button id="back" aria-label="back to the course tower">▲ course</button><span class="sep">/</span><span>PHASE ' + p.n + ' · ' + p.name.toUpperCase() + '</span>';
    $('back').onclick = closePhase;
    $('now').innerHTML = '<span class="m">Step ' + c + ' of ' + p.n0 + '</span> <b>' + (s ? s.t : 'Nothing drawn yet') + '</b> <span class="m">' +
      (s && s.lesson ? '· lesson ' + s.lesson + ', ' + D.titles[s.lesson] : '') + '</span>';
    $('step').max = p.n0; $('step').value = c;
  }
  $('yaw').value = yaw; $('pitch').value = pitch;
  if (!anim) history.replaceState(null, '', '#' + (f && e > .5 ? 'phase=' + f.n + '&' : '') + 'steps=' + cur.join('.') + '&yaw=' + yaw + '&pitch=' + pitch);
}
document.querySelector('.meters').addEventListener('click', ev => {
  const t = ev.target.closest('[data-open],[data-step]');
  if (!t) return;
  if (t.dataset.open != null) openPhase(+t.dataset.open); else setStep(+t.dataset.step);
});
document.querySelectorAll('.meter').forEach(m => {
  const ax = m.dataset.ax, b = m.querySelector('.grow');
  b.onclick = () => {
    const big = !m.classList.contains('big');
    document.querySelectorAll('.meter').forEach(o => { o.classList.remove('big'); o.querySelector('.grow').textContent = 'enlarge'; o.querySelector('.grow').setAttribute('aria-expanded', 'false'); });
    if (big) { m.classList.add('big'); b.textContent = 'shrink'; b.setAttribute('aria-expanded', 'true'); }
    hl();
  };
  m.addEventListener('mouseenter', () => hl(ax)); m.addEventListener('mouseleave', () => hl());
});
document.querySelectorAll('[data-show]').forEach(b => b.onclick = () => {
  const on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on);
  const m = $('m-' + b.dataset.show); m.hidden = !on; if (!on) m.classList.remove('big'); hl();
});
function hl(ax) {
  const big = document.querySelector('.meter.big');
  ['x', 'y', 'z'].forEach(k => svg.classList.toggle('hl-' + k, (ax || (big && big.dataset.ax)) === k));
}

// ---- frames and the transition
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function animate(to, done) {
  if (anim) cancelAnimationFrame(anim.id);
  const from = e, t0 = performance.now(), dur = reduce ? 0 : 1200;
  const tick = now => {
    const t = dur ? clamp((now - t0) / dur) : 1; e = lerp(from, to, ease(t)); draw();
    if (t < 1) anim.id = requestAnimationFrame(tick); else { anim = null; if (done) done(); draw(); meters(); }
  };
  anim = {id: requestAnimationFrame(tick)};
}
function openPhase(n) { stopPlay(); if (f && f.n !== n && e > 0) { closePhase(() => openPhase(n)); return; } f = PH[n]; meters(); animate(1); }
function closePhase(then) { stopPlay(); animate(0, () => { f = null; meters(); if (typeof then === 'function') then(); }); }
function setStep(n) { if (!f) return; cur[f.n] = clamp(n, 0, f.n0); draw(); meters(); }
function stopPlay() { clearInterval(timer); timer = null; $('play').textContent = '▶ play'; }
$('prev').onclick = () => { stopPlay(); setStep(cur[f.n] - 1); };
$('next').onclick = () => { stopPlay(); setStep(cur[f.n] + 1); };
$('play').onclick = ev => {
  if (timer) { stopPlay(); return; }
  ev.target.textContent = '❚ pause'; if (cur[f.n] >= f.n0) setStep(0);
  timer = setInterval(() => { if (cur[f.n] >= f.n0) { stopPlay(); return; } setStep(cur[f.n] + 1); }, 1400);
};
$('step').oninput = ev => { stopPlay(); setStep(+ev.target.value); };
$('yaw').oninput = ev => { yaw = +ev.target.value; draw(); meters(); };
$('pitch').oninput = ev => { pitch = +ev.target.value; draw(); meters(); };
$('reset').onclick = () => { yaw = -32; pitch = 20; draw(); meters(); };
document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && f) closePhase(); });
let drag = null;
svg.addEventListener('pointerdown', ev => { if (ev.target.closest('.node,.seg,.segl')) return; drag = [ev.clientX, ev.clientY, yaw, pitch]; svg.classList.add('drag'); svg.setPointerCapture(ev.pointerId); });
svg.addEventListener('pointermove', ev => {
  if (!drag) return;
  yaw = Math.round(clamp(drag[2] + (ev.clientX - drag[0]) / 4, -80, 80));
  pitch = Math.round(clamp(drag[3] + (ev.clientY - drag[1]) / 4, 10, 80));
  draw(); meters();
});
svg.addEventListener('pointerup', () => { drag = null; svg.classList.remove('drag'); });
const H0 = new URLSearchParams(location.hash.slice(1));
if (H0.has('steps')) H0.get('steps').split('.').forEach((v, i) => { if (PH[i]) cur[i] = clamp(+v || 0, 0, PH[i].n0); });
if (H0.has('yaw')) yaw = clamp(+H0.get('yaw'), -80, 80);
if (H0.has('pitch')) pitch = clamp(+H0.get('pitch'), 10, 80);
if (H0.has('phase') && PH[+H0.get('phase')]) { f = PH[+H0.get('phase')]; e = 1; }
draw(); meters();
"""

SCENE_JS = r"""
// ---- the open phase: shared with tower3d.py, so both pages draw the same graph
const YS = 30, ZS = 84;                                   // px per run, px per view rail
PH.forEach(p => {
  p.n0 = p.steps.length; p.XS = Math.min(58, 860 / p.n0);
  p.runsAt = {}; p.runs.forEach(r => r.steps.forEach(s => p.runsAt[s] = (p.runsAt[s] || 0) + 1));
  p.maxy = Math.max(3, ...Object.values(p.runsAt)) + 1;
});
function el(tag, attrs, parent) {
  const n = document.createElementNS(NS, tag);
  for (const k in attrs) n.setAttribute(k, attrs[k]);
  (parent || layer).appendChild(n); return n;
}
let layer = svg, items = [];
function push(depth, node) { items.push({depth, node}); return node; }
function line(a, b, cls, op = 1) { const p = P(a), q = P(b); return el('line', {x1: p[0], y1: p[1], x2: q[0], y2: q[1], class: cls, opacity: op}); }
function text(w, s, cls, dx = 0, dy = 0, anchor = 'start', op = 1, parent) {
  const p = P(w); let x = p[0] + dx;
  if (anchor === 'start' && x + s.length * 7.5 > W - 8) { x = W - 8; anchor = 'end'; }
  if (anchor === 'end' && x - s.length * 7.5 < 8) { x = 8; anchor = 'start'; }
  const t = el('text', {x, y: p[1] + dy, class: cls, 'text-anchor': anchor, opacity: op}, parent); t.textContent = s; return t;
}
const state = (p, s) => s < cur[p.n] ? 'done' : s === cur[p.n] ? 'cur' : 'ahead';
function nodeAt(p, F, x, y, z, s, label, tip, op, comp) {   // comp: the phase-page component this node stands for
  const q = P(Wp(p, x, y, z, F));
  const g = el('g', {class: 'node ' + state(p, s), tabindex: 0, role: 'button', 'aria-label': tip, opacity: op}, svg);
  el('title', {}, g).textContent = tip;
  el('circle', {cx: q[0], cy: q[1], r: label ? 9 : 7}, g);
  if (label) { const t = el('text', {x: q[0], y: q[1] + 3.5}, g); t.textContent = label; }
  const pick = () => typeof pickNode === 'function' ? pickNode(s, comp) : setStep(s);   // a page with panels opens comp
  g.addEventListener('click', pick);
  g.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pick(); } });
  push(q[2], g);
}
function phaseScene(p) {
  const F = frameOf(p), o = fin(), n = p.n0, my = p.maxy, c = cur[p.n];
  const G = F.grow || {x: 1, y: 1, z: 1};                 // how far each axis has grown out; the tower animates it
  if (o <= .01 || G.x <= 0) return;
  const g = el('g', {opacity: o}, svg); layer = g;
  for (let z = 0; z <= 3; z++) line(Wp(p, .5, 0, z, F), Wp(p, n + .5, 0, z, F), 'grid');
  for (let s = 1; s <= n; s++) line(Wp(p, s, 0, 0, F), Wp(p, s, 0, 3, F), 'grid');
  line(Wp(p, 0, 0, 0, F), Wp(p, n + 1.2, 0, 0, F), 'axis ax-x');
  line(Wp(p, 0, 0, 0, F), Wp(p, 0, my + .6, 0, F), 'axis ax-y');
  line(Wp(p, 0, 0, 0, F), Wp(p, 0, 0, 3.7, F), 'axis ax-z');
  text(Wp(p, n + 1.3, 0, 0, F), 'X · HIGH-LEVEL STEPS', 'axl', 6, 4);
  if (G.y > .15) text(Wp(p, 0, my + .8, 0, F), 'Y · TERMINAL RUNS', 'axl', -4, -4, 'middle');
  if (G.z > .15) text(Wp(p, 0, 0, 3.85, F), 'Z · VIEWS', 'axl', -6, 4, 'end');
  text(Wp(p, 0, 0, 0, F), 'HIGH-LEVEL', 'axs', -12, 4, 'end');
  if (G.z > .5) ['classes', 'modules', 'data flow'].forEach((lab, i) => {
    const has = p.views.some(v => v.label === lab);
    text(Wp(p, 0, 0, i + 1, F), lab.toUpperCase() + (has ? '' : ' · NO VIEW YET'), has ? 'axs' : 'note', -12, 4, 'end');
  });
  if (YS * G.y >= 12) for (let y = 1; y < my; y++) text(Wp(p, 0, y, 0, F), String(y), 'axs', -8, 3, 'end');
  if (!p.runs.length && G.y > .15) text(Wp(p, 0, my + .8, 0, F), 'NO RECORDED RUNS YET', 'note', -4, 10, 'middle');
  let a = 1;                                              // lesson bands behind the rail
  for (let s = 2; s <= n + 1; s++) {
    if (s > n || p.steps[s - 1].lesson !== p.steps[a - 1].lesson) {
      const les = p.steps[a - 1].lesson, on = c && les && p.steps[c - 1].lesson === les;
      if (les) {
        line(Wp(p, a - .42, 0, -.9, F), Wp(p, s - 1 + .42, 0, -.9, F), 'band' + (on ? ' cur' : ''));
        if (G.x >= 1 || (s - 1 - a + .84) * p.XS * G.x > les.length * 7 + 6)   // a label shows once its band is wide enough
          text(Wp(p, (a + s - 1) / 2, 0, -.9, F), les, 'bandl' + (on ? ' cur' : ''), 0, -8, 'middle');
      }
      a = s;
    }
  }
  if (c) {
    const q = [[c, 0, -.3], [c, 0, 3.3], [c, my, 3.3], [c, my, -.3]].map(w => P(Wp(p, ...w, F)));
    el('polygon', {points: q.map(x => x[0] + ',' + x[1]).join(' '), class: 'plane'});
  }
  p.views.forEach((v, i) => {
    const ss = Object.keys(v.steps).map(Number);
    if (ss.length) line(Wp(p, Math.min(...ss), 0, i + 1, F), Wp(p, Math.max(...ss), 0, i + 1, F), 'rail');
  });
  layer = svg;
  for (let s = 1; s <= n; s++) nodeAt(p, F, s, 0, 0, s, '', 'High-level diagram · step ' + s + ' · ' + p.steps[s - 1].t, o, 'dia');
  p.views.forEach((v, i) => Object.entries(v.steps).forEach(([s, k]) =>
    nodeAt(p, F, +s, 0, i + 1, +s, '', v.label + ' · step ' + s + ' · ' + k + ' new element' + (k > 1 ? 's' : ''), o, v.k)));
  Object.entries(p.runsAt).forEach(([s, k]) => {
    s = +s;
    const sg = el('g', {opacity: o}, svg); layer = sg;
    line(Wp(p, s, 0, 0, F), Wp(p, s, k, 0, F), 'stem ' + state(p, s));
    for (let y = 1; y < k; y++) { const q = P(Wp(p, s, y, 0, F)); el('circle', {cx: q[0], cy: q[1], r: 2.2, class: 'tick'}); }
    layer = svg; push(P(Wp(p, s, k / 2, 0, F))[2] - 1, sg);
    nodeAt(p, F, s, k, 0, s, String(k), 'Terminal · step ' + s + ' · ' + k + ' recorded run' + (k > 1 ? 's' : ''), o, 'runs');
  });
}
"""


def page(d):
    meter = lambda ax, ic, name: (
        f'<div class="meter" id="m-{ax.lower()}" data-ax="{ax.lower()}"><h3><span class="ax">{ax}</span>{M.icon_html(ic)} {name}'
        f'<button class="grow" aria-expanded="false">enlarge</button></h3>'
        f'<p class="v"></p><div class="bar"><i></i></div><p class="sub"></p><div class="detail"></div></div>')
    nsteps = sum(len(p["steps"]) for p in d["phases"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PROTOTYPE · The course in one scene</title>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Instrument+Serif&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main>
<span class="proto">PROTOTYPE · THROWAWAY</span><span class="eyebrow">Hermes lab · course · progress</span>
<h1>The course in one scene</h1>
<p class="lede">The X axis stands upright as a tower of six phases, {nsteps} steps in all. Each segment fills up to the step reached in that phase. Open a segment and it turns down into the X rail of that phase. Runs then rise on Y and views spread on Z.</p>
<section class="panel">
<div class="ctl"><span class="crumb" id="crumb"></span></div>
<div class="ctl phase-only"><button id="prev" aria-label="previous step">◀</button><button id="play">▶ play</button><button id="next" aria-label="next step">▶</button>
<input type="range" id="step" min="0" max="15" value="0" aria-label="step"><span class="now" id="now"></span></div>
<div class="ctl"><label>turn <input type="range" id="yaw" min="-80" max="80"></label><label>tilt <input type="range" id="pitch" min="10" max="80"></label><button id="reset">reset view</button>
<span class="tower-only legend" style="margin:0 0 0 12px"><span><i class="seg"></i>SEGMENT FILLED UP TO THE STEP REACHED</span></span></div>
<div class="stage"><svg id="p3" viewBox="0 0 1180 640" width="1180" height="640" role="group" aria-labelledby="p3-title p3-desc"></svg></div>
<div class="legend phase-only"><span><i class="done"></i>PASSED</span><span><i class="cur"></i>CURRENT STEP</span><span><i></i>AHEAD</span><span><i class="plane"></i>CURRENT STEP PLANE</span></div>
<div class="pbar">PANELS <button data-show="x" aria-pressed="true">X high-level</button><button data-show="y" aria-pressed="true">Y terminal</button><button data-show="z" aria-pressed="true">Z views</button></div>
<div class="meters">
{meter("X", "page", "High-level diagram")}
{meter("Y", "runs", "Terminal")}
{meter("Z", "class", "Views")}
</div></section>
<footer>
<p>Built by <code>meta-generator/progress3d.py</code> from <code>ROADMAP.md</code>, the steps in each <code>animated_pN.py</code>, the view elements on each phase page, and <code>recordings/</code>.</p>
<p>All six phases have recorded runs and views. Phase 5 records its offline runs only, because its live runs need the GPU.</p>
<p>A segment's length follows its step count. A step's lesson is the latest lesson of that phase cited up to that step. Progress lives in the URL and is not stored.</p>
</footer></main>
<script>{JS.replace("__SCENE__", SCENE_JS).replace("__DATA__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/"))}</script>
</body></html>"""


def main():
    d = data()
    OUT.write_text(page(d))
    for p in d["phases"]:
        print(f"P{p['n']}  steps {len(p['steps']):>2}  runs {len(p['runs']):>2}  views {len(p['views'])}  lessons {len(p['lessons'])}")
    print("written", OUT)


if __name__ == "__main__":
    main()
