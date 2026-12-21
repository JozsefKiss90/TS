"""WIREFRAME, throwaway: the two views of the course tower, with the spine as one asset in both.

Question it answers: can one spine carry both the course structure and the steps of one phase,
with no fade between them, and with the X, Y and Z panels to its right?
  View 1  structure   the upright spine; one segment per phase, sized by step count, filled to the step reached
  View 2  phase open  the same spine; the open segment grows along X and the others shrink to one line each,
                      in the same order. The coordinate parts attach to the open segment:
                        X  step nodes on the spine, lesson bands and labels beside it
                        Y  runs grow to the right from each step
                        Z  view rails stand behind the spine, offset down and to the left
                      plus the current-step line across all three axes and an in-scene legend.
  Opening a phase changes segment lengths only. Nothing fades.

Data: progress3d.data() (ROADMAP.md, animated_pN.STEPS, the phase pages, recordings/).
Output: ../wireframe-tower.html

Usage: python3 wire_tower.py
"""
import json

import progress3d

OUT = progress3d.M.SG / "wireframe-tower.html"

CSS = """
:root{--ink:#333;--mid:#888;--light:#bbb;--fill:#eee;--bg:#fafafa;--accent:#c8501e}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font:14px/1.45 Geist,system-ui,sans-serif;padding:24px 28px 40px}
main{max-width:1220px;margin:0 auto}
.tag{display:inline-block;font:600 10px 'Geist Mono',monospace;letter-spacing:.14em;color:var(--accent);border:1px dashed var(--accent);padding:2px 6px}
h1{font:600 24px Geist,sans-serif;margin:8px 0 4px}
.lede{max-width:92ch;color:#555;margin-bottom:18px}
.view{border:1.5px dashed var(--light);background:#fff;margin-bottom:22px}
.vhead{display:flex;gap:12px;align-items:center;padding:8px 14px;border-bottom:1px dashed var(--light);font:600 12px 'Geist Mono',monospace;letter-spacing:.06em}
.vhead .k{background:var(--ink);color:#fff;padding:1px 7px}
.vhead button{font:11px 'Geist Mono',monospace;border:1px solid var(--light);background:#fff;padding:2px 8px;cursor:pointer}
.vhead .sp{flex:1}
.vbody{display:grid;grid-template-columns:780px 1fr}
.scene{border-right:1px dashed var(--light);overflow-x:auto}
.scene svg{display:block;min-width:780px}
.panels{padding:12px;display:flex;flex-direction:column;gap:10px;min-width:0}
.pn{border:1.5px solid var(--light);padding:8px 10px}
.pn.big{border-color:var(--ink)}
.pn.small .pv,.pn.small .rows,.pn.small .bar{display:none}
.pn h3{font:600 12px 'Geist Mono',monospace;display:flex;gap:8px;align-items:center}
.pn h3 .ax{border:1.5px solid var(--ink);padding:0 5px}
.pn h3 button{margin-left:auto;font:11px 'Geist Mono',monospace;border:1px solid var(--light);background:#fff;padding:0 6px;cursor:pointer}
.pv{font:12px 'Geist Mono',monospace;color:var(--mid);margin:3px 0}
.bar{height:6px;background:var(--fill)}.bar i{display:block;height:100%;background:#666}
.rows{margin-top:6px;font-size:12px;max-height:132px;overflow:auto}
.pn.big .rows{max-height:470px}
.rows div{display:flex;gap:8px;padding:2px 0;border-top:1px dotted var(--light);cursor:pointer}
.rows div:hover{background:var(--fill)}
.rows .m{font:11px 'Geist Mono',monospace;color:var(--mid);white-space:nowrap}
.rows .t{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rows .d{width:8px;height:8px;border-radius:50%;border:1.5px solid #666;margin-top:4px;flex:none}
.rows .d.done{background:#666}.rows .d.cur{background:var(--accent);border-color:var(--accent)}
.notes{border-top:1px dashed var(--light);padding:10px 14px;display:grid;grid-template-columns:1fr 1fr;gap:4px 24px;font-size:13px;color:#555}
.notes b{display:inline-block;width:18px;height:18px;border-radius:50%;background:var(--accent);color:#fff;font:600 11px/18px 'Geist Mono',monospace;text-align:center;margin-right:6px}
svg text{font-family:'Geist Mono',monospace}
.ax-line{stroke:var(--ink);stroke-width:1.2}
.seg rect{stroke:#666;stroke-width:1}
.seg{cursor:pointer}.seg:hover rect.shell{stroke:var(--accent);stroke-width:2}
.seg.open rect.shell{stroke:var(--accent);stroke-width:2}
.lbl1{font:600 12px Geist,sans-serif;fill:var(--ink)}
.lbl2{font-size:10px;fill:var(--mid)}
.lbl2.on{fill:var(--accent)}
.small{font-size:9px;fill:var(--mid)}
.axl{font-size:10px;font-weight:600;fill:var(--ink);letter-spacing:.06em}
.node{cursor:pointer}
.node circle{fill:#fff;stroke:#555;stroke-width:1.3}
.node.done circle{fill:#555}.node.cur circle{fill:var(--accent);stroke:var(--accent)}
.node text{font-size:8px;text-anchor:middle;fill:#fff;pointer-events:none}.node.ahead text{fill:#555}
.stem{stroke:#555;stroke-width:1.5}.stem.ahead{stroke:var(--light);stroke-dasharray:3 2}
.rail{stroke:var(--light);stroke-width:1.2}
.band{fill:var(--light)}.band.cur{fill:var(--accent)}
.curline{stroke:var(--accent);stroke-width:1.2;stroke-dasharray:5 3;fill:none}
.legend rect.box{fill:#fff;stroke:var(--light);stroke-dasharray:4 3}
.callout circle{fill:var(--accent)}.callout text{fill:#fff;font-size:10px;font-weight:600;text-anchor:middle}
footer{color:var(--mid);font-size:12px}footer p{margin-top:4px;max-width:100ch}
"""

JS = r"""
const D = __DATA__, PH = D.phases, NS = 'http://www.w3.org/2000/svg';
const X0 = 250, TOP = 60, BOT = 556, GAP = 6, MIN = 24, GAPA = 34, YS = 20;
const NT = PH.reduce((a, p) => a + p.steps.length, 0);
let cur = [15, 8, 0, 0, 0, 0], open = 0;
const H0 = new URLSearchParams(location.hash.slice(1));
if (H0.has('steps')) H0.get('steps').split('.').forEach((v, i) => { if (PH[i]) cur[i] = Math.max(0, Math.min(PH[i].steps.length, +v || 0)); });
if (H0.has('open') && PH[+H0.get('open')]) open = +H0.get('open');
PH.forEach(p => { p.N = p.steps.length; p.at = {}; p.runs.forEach(r => r.steps.forEach(s => p.at[s] = (p.at[s] || 0) + 1)); });
const st = (p, s) => s < cur[p.n] ? 'done' : s === cur[p.n] ? 'cur' : 'ahead';

// ---- layout: one spine, phase 0 at the base. Only segment lengths and gaps differ between the views.
function layout(view) {
  const out = []; let y = BOT;
  const oi = view === 2 ? open : -1;
  const gaps = PH.slice(1).reduce((a, p, i) => a + (view === 2 && (i + 1 === oi || i === oi) ? GAPA : GAP), 0);
  const avail = BOT - TOP - gaps;
  PH.forEach((p, i) => {
    const len = view === 1 ? avail * p.N / NT : (i === oi ? avail - MIN * 5 : MIN);
    if (i) y -= view === 2 && (i === oi || i - 1 === oi) ? GAPA : GAP;
    out.push({p, yb: y, yt: y - len, len}); y -= len;
  });
  return out;
}
function mk(tag, a, parent) { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); parent.appendChild(e); return e; }
function tx(parent, x, y, s, cls, anchor) { const t = mk('text', {x, y, class: cls || '', 'text-anchor': anchor || 'start'}, parent); t.textContent = s; return t; }
function callout(g, x, y, n) { const c = mk('g', {class: 'callout'}, g); mk('circle', {cx: x, cy: y, r: 9}, c); tx(c, x, y + 3.5, n); }

function spine(g, L, view) {
  mk('line', {x1: X0, y1: BOT + 18, x2: X0, y2: TOP - 26, class: 'ax-line', 'marker-end': 'url(#arr' + view + ')'}, g);
  tx(g, X0, TOP - 32, 'X · STEPS', 'axl', 'middle');
  L.forEach(({p, yb, yt, len}) => {
    const isOpen = view === 2 && p.n === open;
    const sg = mk('g', {class: 'seg' + (isOpen ? ' open' : ''), role: 'button', tabindex: 0, 'aria-label': 'Open phase ' + p.n + ', ' + p.name}, g);
    const fh = len * cur[p.n] / p.N;
    mk('rect', {x: X0 - 8, y: yt, width: 16, height: len, fill: '#fff', class: 'shell'}, sg);
    if (fh) mk('rect', {x: X0 - 8, y: yb - fh, width: 16, height: fh, fill: '#9a9a9a'}, sg);
    if (!isOpen) {
      const ym = (yb + yt) / 2;
      if (view === 1) {
        mk('rect', {x: X0 + 20, y: ym - 15, width: 14, height: 14, fill: 'none', stroke: '#999'}, sg);
        tx(sg, X0 + 40, ym - 4, 'Phase ' + p.n + ' · ' + p.name, 'lbl1');
        tx(sg, X0 + 40, ym + 10, cur[p.n] + '/' + p.N + ' steps · ' + p.lessons.length + ' lessons · ' +
          (p.runs.length ? p.runs.length + ' runs' : 'no runs') + ' · ' + (p.views.length ? p.views.length + ' views' : 'no views'), 'lbl2');
      } else tx(sg, X0 + 20, ym + 4, 'P' + p.n + ' · ' + p.name + ' · ' + cur[p.n] + '/' + p.N, 'lbl2');
    }
    const go = () => { open = p.n; render(); };
    sg.addEventListener('click', go);
    sg.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
}

function view1() {
  const svg = document.getElementById('sv1'); svg.innerHTML = '';
  defs(svg, 1);
  const g = mk('g', {}, svg), L = layout(1);
  spine(g, L, 1);
  const lg = mk('g', {class: 'legend'}, g);
  mk('rect', {x: 16, y: 16, width: 216, height: 58, class: 'box'}, lg);
  tx(lg, 26, 34, 'LEGEND', 'axl');
  mk('rect', {x: 26, y: 44, width: 10, height: 18, fill: '#fff', stroke: '#666'}, lg); mk('rect', {x: 26, y: 53, width: 10, height: 9, fill: '#9a9a9a'}, lg);
  tx(lg, 44, 57, 'segment, filled to step reached', 'small');
  callout(g, X0 - 28, L[3].yt + 12, 1);
  callout(g, X0 - 28, L[0].yb - 10, 2);
  callout(g, X0 + 24, L[2].yt - 2, 3);
}

function view2() {
  const svg = document.getElementById('sv2'); svg.innerHTML = '';
  defs(svg, 2);
  const g = mk('g', {}, svg), L = layout(2), A = L.find(l => l.p.n === open), p = A.p, n = p.N, c = cur[p.n];
  const pitch = A.len / n, ys = s => A.yb - (s - .5) * pitch;
  const maxY = Math.max(3, ...Object.values(p.at));
  const yx = X0 + 22, lx = yx + maxY * YS + 34, ZX = -34, ZY = 12;
  // Z: view rails behind the spine, offset down and to the left
  ['classes', 'modules', 'data flow'].forEach((lab, i) => {
    const k = i + 1, v = p.views.find(v => v.label === lab);
    mk('line', {x1: X0 + ZX * k, y1: A.yt + ZY * k, x2: X0 + ZX * k, y2: A.yb + ZY * k, class: 'rail', 'stroke-dasharray': v ? '' : '2 3'}, g);
    tx(g, X0 + ZX * k, A.yt + ZY * k - 8 - (v ? 0 : 10), lab, 'small', 'middle');   // names at the top, staggered by depth
    if (!v) tx(g, X0 + ZX * k, A.yt + ZY * k - 8, 'none yet', 'small', 'middle');
  });
  mk('line', {x1: X0, y1: A.yb, x2: X0 + ZX * 4.2, y2: A.yb + ZY * 4.2, class: 'ax-line', 'marker-end': 'url(#arr2)'}, g);
  tx(g, X0 + ZX * 4.2 - 6, A.yb + ZY * 4.2 + 4, 'Z · VIEWS', 'axl', 'end');
  // Y axis under the open segment
  mk('line', {x1: yx, y1: A.yb + 12, x2: yx + maxY * YS + 14, y2: A.yb + 12, class: 'ax-line', 'marker-end': 'url(#arr2)'}, g);
  for (let k = 1; k <= maxY; k++) tx(g, yx + k * YS, A.yb + 24, String(k), 'small', 'middle');
  tx(g, yx + maxY * YS + 20, A.yb + 16, 'Y · RUNS' + (p.runs.length ? '' : ' · none yet'), 'axl');
  // current-step line across Z, X and Y
  if (c) mk('polyline', {points: [X0 + ZX * 3, ys(c) + ZY * 3, X0, ys(c), yx + maxY * YS + 8, ys(c)].join(' '), class: 'curline'}, g);
  spine(g, L, 2);
  // X: lesson bands beside the spine, labels in one column
  let a = 1;
  for (let s = 2; s <= n + 1; s++) {
    if (s > n || p.steps[s - 1].lesson !== p.steps[a - 1].lesson) {
      const les = p.steps[a - 1].lesson, on = c && les && p.steps[c - 1].lesson === les;
      if (les) {
        mk('rect', {x: X0 + 11, y: ys(s - 1) - pitch / 2 + 1, width: 4, height: (s - a) * pitch - 2, class: 'band' + (on ? ' cur' : '')}, g);
        const ym = (ys(a) + ys(s - 1)) / 2, t = D.titles[les] || '';
        mk('line', {x1: lx - 8, y1: ym, x2: lx - 3, y2: ym, stroke: '#bbb'}, g);
        tx(g, lx, ym + 3, les + ' ' + (t.length > 34 ? t.slice(0, 33) + '…' : t), 'lbl2' + (on ? ' on' : ''));
      }
      a = s;
    }
  }
  // Y: runs to the right of each step
  Object.entries(p.at).forEach(([s, k]) => {
    s = +s;
    mk('line', {x1: yx, y1: ys(s), x2: yx + k * YS, y2: ys(s), class: 'stem ' + st(p, s)}, g);
    node(g, yx + k * YS, ys(s), s, String(k), 'Terminal · step ' + s + ' · ' + k + ' runs');
  });
  // Z: view change nodes
  p.views.forEach((v, i) => Object.keys(v.steps).forEach(s => node(g, X0 + ZX * (i + 1), ys(+s) + ZY * (i + 1), +s, '', v.label + ' · step ' + s, 4)));
  // X: step nodes on the spine, step numbers on the left
  for (let s = 1; s <= n; s++) {
    node(g, X0, ys(s), s, '', 'Step ' + s + ' · ' + p.steps[s - 1].t, 4.5);
    if (pitch >= 14 || s % 2) tx(g, X0 - 12, ys(s) + 3, String(s), 'small', 'end');
  }
  // legend in the scene
  const lg = mk('g', {class: 'legend'}, g);
  mk('rect', {x: 16, y: 16, width: 196, height: 118, class: 'box'}, lg);
  tx(lg, 26, 34, 'LEGEND', 'axl');
  [['done', 'passed'], ['cur', 'current step'], ['ahead', 'ahead']].forEach(([k, lab], i) => {
    const q = mk('g', {class: 'node ' + k}, lg); mk('circle', {cx: 31, cy: 47 + i * 15, r: 4.5}, q); tx(lg, 44, 50 + i * 15, lab, 'small');
  });
  mk('line', {x1: 26, y1: 92, x2: 38, y2: 92, class: 'curline'}, lg); tx(lg, 44, 95, 'current step, all axes', 'small');
  tx(lg, 26, 116, 'X ↑ steps  Y → runs  Z ↙ views', 'small');
  callout(g, X0 - 28, A.yt - 14, 1);
  callout(g, lx - 18, A.yt + 2, 2);
  callout(g, yx + maxY * YS + 34, A.yb + 34, 3);
  callout(g, X0 + ZX * 3 - 16, A.yt + ZY * 3, 4);
  if (c) callout(g, yx + maxY * YS + 22, ys(c), 5);
  callout(g, 212, 128, 6);
  document.getElementById('v2name').textContent = 'PHASE ' + p.n + ' OPEN · ' + p.name.toUpperCase();
}
function node(g, x, y, s, label, tip, r) {
  const p = PH[open], q = mk('g', {class: 'node ' + st(p, s), role: 'button', tabindex: 0, 'aria-label': tip}, g);
  mk('title', {}, q).textContent = tip;
  mk('circle', {cx: x, cy: y, r: label ? 7 : r}, q);
  if (label) tx(q, x, y + 3, label);
  q.addEventListener('click', ev => { ev.stopPropagation(); cur[open] = s; render(); });
}
function defs(svg, v) {
  mk('title', {}, svg).textContent = v === 1 ? 'Course structure on one spine' : 'One phase open on the same spine';
  const d = mk('defs', {}, svg), m = mk('marker', {id: 'arr' + v, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse'}, d);
  mk('path', {d: 'M0 0L10 5L0 10z', fill: '#333'}, m);
}

// ---- panels to the right
const vs = p => p.views.reduce((a, v) => a + Object.keys(v.steps).length, 0);
const vr = p => p.views.reduce((a, v) => a + Object.keys(v.steps).filter(s => +s <= cur[p.n]).length, 0);
const rr = p => p.runs.filter(r => r.steps[0] <= cur[p.n]).length;
function panel(id, ax, name, n, of, value, rows) {
  const el = document.getElementById(id), big = el.classList.contains('big');
  el.innerHTML = '<h3><span class="ax">' + ax + '</span>' + name + '<button aria-expanded="' + big + '">' + (big ? 'shrink' : 'enlarge') + '</button></h3>' +
    '<p class="pv">' + (value || n + ' of ' + of) + '</p><div class="bar"><i style="width:' + (of ? 100 * n / of : 0) + '%"></i></div>' +
    '<div class="rows">' + rows.map(r => '<div data-a="' + r.a + '">' + (r.d ? '<span class="d ' + r.d + '"></span>' : '') +
      '<span class="m">' + r.m + '</span><span class="t">' + r.t + '</span><span class="m">' + (r.v || '') + '</span></div>').join('') + '</div>';
  el.querySelector('button').onclick = () => {
    const col = el.parentElement;
    col.querySelectorAll('.pn').forEach(o => o.classList.remove('big', 'small'));
    if (!big) col.querySelectorAll('.pn').forEach(o => o.classList.add(o === el ? 'big' : 'small'));
    render();
  };
  el.querySelectorAll('[data-a]').forEach(r => r.onclick = () => {
    const [k, v] = r.dataset.a.split(':'); if (k === 'o') open = +v; else cur[open] = +v; render();
  });
}
function panels1() {
  const sx = PH.reduce((a, p) => a + cur[p.n], 0), wr = PH.filter(p => p.runs.length), wv = PH.filter(p => p.views.length);
  const row = (p, n, of, none) => ({a: 'o:' + p.n, m: 'P' + p.n, t: p.name, v: of ? n + '/' + of : none});
  panel('p1x', 'X', 'High-level · course', sx, NT, null, PH.map(p => row(p, cur[p.n], p.N)));
  panel('p1y', 'Y', 'Terminal · course', wr.reduce((a, p) => a + rr(p), 0), wr.reduce((a, p) => a + p.runs.length, 0), null, PH.map(p => row(p, rr(p), p.runs.length, 'none yet')));
  panel('p1z', 'Z', 'Views · course', wv.reduce((a, p) => a + vr(p), 0), wv.reduce((a, p) => a + vs(p), 0), null, PH.map(p => row(p, vr(p), vs(p), 'none yet')));
}
function panels2() {
  const p = PH[open];
  panel('p2x', 'X', 'High-level · phase ' + p.n, cur[p.n], p.N, null, p.steps.map((s, i) => ({a: 's:' + (i + 1), d: st(p, i + 1), m: String(i + 1), t: s.t, v: s.lesson || ''})));
  panel('p2y', 'Y', 'Terminal · phase ' + p.n, rr(p), p.runs.length, p.runs.length ? null : 'no recordings yet',
    p.runs.map(r => ({a: 's:' + r.steps[0], d: r.steps[0] <= cur[p.n] ? 'done' : 'ahead', m: r.id, t: '', v: 'step ' + r.steps.join(', ')})));
  panel('p2z', 'Z', 'Views · phase ' + p.n, vr(p), vs(p), p.views.length ? null : 'no views yet',
    p.views.flatMap(v => Object.entries(v.steps).map(([s, k]) => ({a: 's:' + s, d: st(p, +s), m: 'step ' + s, t: v.label, v: k + ' new'}))));
}
function render() {
  view1(); view2(); panels1(); panels2();
  history.replaceState(null, '', '#open=' + open + '&steps=' + cur.join('.'));
}
document.getElementById('prev').onclick = () => { cur[open] = Math.max(0, cur[open] - 1); render(); };
document.getElementById('next').onclick = () => { cur[open] = Math.min(PH[open].N, cur[open] + 1); render(); };
render();
"""

NOTES1 = [
    "The spine: one column, one segment per phase, phase 0 at the base. Length follows the step count.",
    "The fill rises to the step reached in that phase.",
    "Each label names the phase and counts its lessons, runs and views. Click a segment to open it in view 2.",
    "The panels count across the course. Enlarge one to list every phase.",
]
NOTES2 = [
    "The same spine. The open segment grows along X. The others shrink to one line each and keep their order.",
    "Lesson bands run beside the steps. Their labels stand in one column.",
    "Y: runs grow to the right from each step, one unit per run.",
    "Z: view rails stand behind the spine, offset down and to the left.",
    "The dashed line marks the current step on all three axes.",
    "The legend sits in the scene. A newly opened phase changes segment lengths only. Nothing fades.",
]


def page(d):
    notes = lambda ns: "".join(f"<p><b>{i}</b>{t}</p>" for i, t in enumerate(ns, 1))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WIREFRAME · Course tower, two views</title>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;600&family=Geist+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main>
<span class="tag">WIREFRAME · THROWAWAY</span>
<h1>Course tower: two views on one spine</h1>
<p class="lede">Both views draw the same spine in the same place. View 1 shows the phases. View 2 opens one phase on that spine and adds its steps, runs and views. The X, Y and Z panels stand to the right in both views.</p>
<section class="view"><div class="vhead"><span class="k">VIEW 1</span><span>STRUCTURE · 6 PHASES · {sum(len(p["steps"]) for p in d["phases"])} STEPS</span></div>
<div class="vbody"><div class="scene"><svg id="sv1" viewBox="0 0 780 640" width="780" height="640" role="group" aria-label="Course structure on one spine"></svg></div>
<div class="panels"><div class="pn" id="p1x"></div><div class="pn" id="p1y"></div><div class="pn" id="p1z"></div></div></div>
<div class="notes">{notes(NOTES1)}</div></section>
<section class="view"><div class="vhead"><span class="k">VIEW 2</span><span id="v2name"></span><span class="sp"></span><button id="prev" aria-label="previous step">◀ step</button><button id="next" aria-label="next step">step ▶</button></div>
<div class="vbody"><div class="scene"><svg id="sv2" viewBox="0 0 780 640" width="780" height="640" role="group" aria-label="One phase open on the same spine"></svg></div>
<div class="panels"><div class="pn" id="p2x"></div><div class="pn" id="p2y"></div><div class="pn" id="p2z"></div></div></div>
<div class="notes">{notes(NOTES2)}</div></section>
<footer><p>Built by <code>meta-generator/wire_tower.py</code> from the same data as <code>prototype-progress-3d.html</code>. The progress shown is a sample: phase 0 at step 15, phase 1 at step 8.</p>
<p>Phases 2 to 5 have no recorded runs or views yet, so their Y and Z axes stay empty.</p></footer>
</main><script>{JS.replace("__DATA__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/"))}</script></body></html>"""


def main():
    OUT.write_text(page(progress3d.data()))
    print("written", OUT)


if __name__ == "__main__":
    main()
