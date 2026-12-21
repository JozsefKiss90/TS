"""PROTOTYPE, throwaway wireframe: one scene, one frame, two states of the course.

Question it answers: can the course structure be a stack of the 3D phase graphs of prototype-progress-3d,
each folded into one master node, with an opened phase growing its axes out of that node?
  Structure  six phase graphs stacked on top of each other, each folded into its master node (its origin).
             The column of master nodes is the spine.
  Open       one phase unfolds from its master node, in stages driven by one parameter g (0 to 1):
               room  the phases above move up and the phases below move down
               X     the step rail stretches out of the master node, carrying its nodes with it
               Z     the view rows slide out in depth
               Y     the run stems rise
             Closing runs the same stages backwards. Nothing fades: things move, grow or shrink.
  Panels X, Y, Z stand to the right in the same frame. They count the course, or the open phase.

The open phase is drawn by progress3d.SCENE_JS, the same code that draws the open phase of
prototype-progress-3d.html, at the same scale. This file supplies only the frame: the master node is the
origin, and each axis is scaled by how far it has grown.

Data: progress3d.data(). Output: ../prototype-tower-3d.html
Usage: python3 tower3d.py
"""
import json
import re

import progress3d

OUT = progress3d.M.SG / "prototype-tower-3d.html"

# The open phase uses the progress prototype's own palette and scene classes, copied from its CSS.
_P3 = progress3d.CSS
SCENE_VARS = re.search(r":root\{([^}]*)\}", _P3).group(1)
SCENE_CSS = "\n".join(l for l in _P3.splitlines() if re.match(
    r"(\.grid|\.axis|svg\.hl-x|\.axl|\.axs|\.note|\.rail|\.stem|\.tick|\.plane|\.band|\.node)", l))

CSS = """
:root{--wire:#333;--mid:#888;--light:#cfcfcf;--fill:#eee;--hot:#c8501e}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fafafa;color:var(--wire);font:14px/1.45 Geist,system-ui,sans-serif;padding:24px 28px}
main{max-width:1520px;margin:0 auto}
.tag{font:600 10px 'Geist Mono',monospace;letter-spacing:.14em;color:var(--hot);border:1px dashed var(--hot);padding:2px 6px}
h1{font:600 22px Geist,sans-serif;margin:8px 0 4px}
.lede{max-width:92ch;color:#555;margin-bottom:14px}
.frame{border:1.5px solid var(--light);background:#fff}
.bar{display:flex;gap:8px;align-items:center;padding:8px 12px;border-bottom:1px solid var(--light);font:600 12px 'Geist Mono',monospace;min-height:44px}
.bar button{font:11px 'Geist Mono',monospace;border:1px solid var(--light);background:#fff;padding:3px 9px;cursor:pointer}
.bar .sp{flex:1}.bar .m{font-weight:400;color:var(--mid)}
.bar .open-only{display:none}body.is-open .bar .open-only{display:inline-flex}
.body{display:grid;grid-template-columns:minmax(0,1fr) 300px}
.scene{border-right:1px solid var(--light);min-width:0}
#sc{__VARS__}
svg{display:block;width:100%;height:auto;cursor:grab;touch-action:none}svg.drag{cursor:grabbing}
svg text{font-family:'Geist Mono',monospace}
svg line,svg polygon{pointer-events:none}
.spine{stroke:var(--mid);stroke-width:1.5}
#sc .axl,#sc .axs,#sc .note,#sc .bandl,.master .l1,.master .l2,.spl{paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}
.spl{font:600 11px 'Geist Mono',monospace;letter-spacing:.08em;fill:var(--wire)}
.master{cursor:pointer}.master circle{fill:#fff;stroke:var(--wire);stroke-width:1.6}
.master text.k{font-size:11px;font-weight:600;text-anchor:middle;fill:var(--wire);pointer-events:none}
.master.open circle{stroke:var(--hot);stroke-width:2.5}
.master:hover circle,.master:focus-visible circle{stroke:var(--hot)}
.master .l1{font:600 12px Geist,sans-serif;fill:var(--wire)}.master .l2{font-size:10px;fill:var(--mid)}
.legend{display:flex;gap:18px;flex-wrap:wrap;padding:6px 12px 10px;font:500 10px 'Geist Mono',monospace;letter-spacing:.08em;color:var(--mid)}
.legend span{display:flex;gap:6px;align-items:center}
.legend i{width:12px;height:12px;border-radius:50%;border:1.5px solid #2d3142;display:inline-block}
.legend i.m{width:14px;height:14px;border-color:var(--wire)}
.legend i.done{background:#2d3142}.legend i.cur{background:#bf4520;border-color:#bf4520}
.legend i.plane{border-radius:2px;border:1px dashed #bf4520;background:rgba(191,69,32,.07)}
.panels{padding:12px;display:flex;flex-direction:column;gap:10px;min-width:0}
.pn{border:1.5px solid var(--light);padding:8px 10px}.pn.big{border-color:var(--wire)}
.pn.small .pv,.pn.small .rows,.pn.small .pb{display:none}
.pn h3{font:600 12px 'Geist Mono',monospace;display:flex;gap:8px;align-items:center}
.pn h3 .a{border:1.5px solid var(--wire);padding:0 5px}
.pn h3 button{margin-left:auto;font:11px 'Geist Mono',monospace;border:1px solid var(--light);background:#fff;padding:0 6px;cursor:pointer}
.pv{font:12px 'Geist Mono',monospace;color:var(--mid);margin:3px 0}
.pb{height:5px;background:var(--fill)}.pb i{display:block;height:100%;background:#666}
.rows{margin-top:6px;font-size:12px;max-height:120px;overflow:auto}.pn.big .rows{max-height:520px}
.rows div{display:flex;gap:8px;padding:2px 0;border-top:1px dotted var(--light);cursor:pointer}
.rows div:hover{background:var(--fill)}
.rows .m{font:11px 'Geist Mono',monospace;color:var(--mid);white-space:nowrap}
.rows .t{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rows .d{width:8px;height:8px;border-radius:50%;border:1.5px solid #666;margin-top:4px;flex:none}
.rows .d.done{background:#666}.rows .d.cur{background:var(--hot);border-color:var(--hot)}
footer{color:var(--mid);font-size:12px;margin-top:10px}footer p{margin-top:4px;max-width:100ch}
"""

JS = r"""
const D = __DATA__, PH = D.phases, NS = 'http://www.w3.org/2000/svg';
const svg = document.getElementById('sc');
const W = 1180, FL = 52, DOWN = 80, DUR = 1600;
const OX = -455, OZ = -126;                     // the spine: where the progress prototype puts the origin of its axes
__SCENE__
PH.forEach(p => { p.up = Math.max(0, (p.maxy + .8) * YS + 56 - FL); });   // room above an open phase for its Y axis and label
let cur = [15, 8, 0, 0, 0, 0], open = null, g = 0, yaw = -32, pitch = 20, anim = null, timer = null, S = null, CY = 0, H = 700;
const H0 = new URLSearchParams(location.hash.slice(1));
if (H0.has('steps')) H0.get('steps').split('.').forEach((v, i) => { if (PH[i]) cur[i] = Math.max(0, Math.min(PH[i].n0, +v || 0)); });
if (H0.has('open') && PH[+H0.get('open')]) { open = +H0.get('open'); g = 1; }
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const stage = (a, b) => ease(clamp((g - a) / (b - a)));

// ---- stages of the unfold, all from one parameter g
function stages() { return {gr: stage(0, .25), gx: stage(.15, .55), gz: stage(.45, .75), gy: stage(.65, 1)}; }
function floorY(i) {
  if (open === null) return i * FL;
  return i * FL + (i > open ? PH[open].up * S.gr : 0) - (i < open ? DOWN * S.gr : 0);
}
// ---- projection: the same as the progress prototype's; CY centres the scene vertically
function Praw(w) {
  const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180;
  const rx = w[0] * Math.cos(a) - w[2] * Math.sin(a), rz = w[0] * Math.sin(a) + w[2] * Math.cos(a);
  return [W / 2 + 40 + rx, -w[1] * Math.cos(b) + rz * Math.sin(b), rz * Math.cos(b) + w[1] * Math.sin(b)];
}
function P(w) { const q = Praw(w); return [q[0], q[1] + CY, q[2]]; }
// ---- the frame the shared scene draws in: origin at the master node, each axis scaled by its growth
function frameOf(p) { return {grow: {x: S.gx, y: S.gy, z: S.gz}}; }
function Wp(p, x, y, z) { return [OX + x * p.XS * S.gx, floorY(p.n) + y * YS * S.gy, OZ + z * ZS * S.gz]; }
const fin = () => 1;

function spineTop() { return floorY(5) + 44 + (open === 5 ? PH[5].up * S.gr : 0); }   // stays above an open phase 5
function extent() {                              // top and bottom of everything drawn, before centring
  const ys = [];
  PH.forEach((p, i) => { const q = Praw([OX, floorY(i), OZ]); ys.push(q[1] - 16, q[1] + 16); });
  ys.push(Praw([OX, spineTop(), OZ])[1] - 22);
  if (open !== null && g > 0) {
    const p = PH[open], n = p.n0;
    [[0, p.maxy + .8, 0, -14], [0, 0, 3.85, 10], [n + .5, 0, 3, 10], [n + 1.3, 0, 0, -10], [.5, 0, -.9, -20], [n + .5, 0, -.9, -20]]
      .forEach(([x, y, z, d]) => ys.push(Praw(Wp(p, x, y, z))[1] + d));
    Object.entries(p.runsAt).forEach(([s, k]) => ys.push(Praw(Wp(p, +s, k, 0))[1] - 12));
  }
  return [Math.min(...ys), Math.max(...ys)];
}
function draw() {
  [...svg.children].forEach(c => { if (c.tagName !== 'defs') c.remove(); });
  el('title', {}, svg).textContent = 'The course as a stack of phase graphs';
  S = stages(); items = []; layer = svg;
  const [t, b] = extent(); CY = H / 2 - (t + b) / 2;
  const a0 = P([OX, floorY(0), OZ]), top = P([OX, spineTop(), OZ]);
  el('line', {x1: a0[0], y1: a0[1] + 14, x2: top[0], y2: top[1], class: 'spine', 'marker-end': 'url(#ar)'});
  const sl = el('text', {x: top[0], y: top[1] - 8, class: 'spl', 'text-anchor': 'middle'}); sl.textContent = 'COURSE · 6 PHASES';
  if (open !== null && g > 0) phaseScene(PH[open]);
  items.sort((p, q) => p.depth - q.depth).forEach(it => svg.appendChild(it.node));
  PH.forEach((p, i) => master(p, P([OX, floorY(i), OZ]), i === open && g > 0));
}
function master(p, q, isOpen) {
  const m = el('g', {class: 'master' + (isOpen ? ' open' : ''), role: 'button', tabindex: 0, 'aria-label': (isOpen ? 'Fold' : 'Open') + ' phase ' + p.n + ', ' + p.name}, svg);
  el('title', {}, m).textContent = 'Phase ' + p.n + ' · ' + p.name;
  el('circle', {cx: q[0], cy: q[1], r: isOpen ? 12 - 3 * S.gr : 12}, m);   // the open node shrinks clear of its row label
  const k = el('text', {x: q[0], y: q[1] + 4, class: 'k'}, m); k.textContent = p.n;
  const lift = isOpen ? 62 * S.gr : 0;          // the open node's label rises clear of its HIGH-LEVEL row label
  const nm = p.name.length > 26 ? p.name.slice(0, 25) + '…' : p.name;
  const l1 = el('text', {x: q[0] - 22, y: q[1] - 1 - lift, class: 'l1', 'text-anchor': 'end'}, m); l1.textContent = nm;
  const l2 = el('text', {x: q[0] - 22, y: q[1] + 12 - lift, class: 'l2', 'text-anchor': 'end'}, m); l2.textContent = cur[p.n] + '/' + p.n0 + ' steps';
  const go = () => isOpen ? closePhase() : openPhase(p.n);
  m.addEventListener('click', go);
  m.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
}

// ---- panels
const vs = p => p.views.reduce((a, v) => a + Object.keys(v.steps).length, 0);
const vr = p => p.views.reduce((a, v) => a + Object.keys(v.steps).filter(s => +s <= cur[p.n]).length, 0);
const rr = p => p.runs.filter(r => r.steps[0] <= cur[p.n]).length;
function hl() { const big = document.querySelector('.pn.big'); ['x', 'y', 'z'].forEach(k => svg.classList.toggle('hl-' + k, !!big && big.dataset.ax === k)); }
function panel(id, ax, name, n, of, value, rows) {
  const box = document.getElementById(id), big = box.classList.contains('big');
  box.innerHTML = '<h3><span class="a">' + ax + '</span>' + name + '<button aria-expanded="' + big + '">' + (big ? 'shrink' : 'enlarge') + '</button></h3>' +
    '<p class="pv">' + (value || n + ' of ' + of) + '</p><div class="pb"><i style="width:' + (of ? 100 * n / of : 0) + '%"></i></div>' +
    '<div class="rows">' + rows.map(r => '<div data-a="' + r.a + '">' + (r.d ? '<span class="d ' + r.d + '"></span>' : '') +
      '<span class="m">' + r.m + '</span><span class="t">' + r.t + '</span><span class="m">' + (r.v || '') + '</span></div>').join('') + '</div>';
  box.querySelector('button').onclick = () => {
    document.querySelectorAll('.pn').forEach(o => o.classList.remove('big', 'small'));
    if (!big) document.querySelectorAll('.pn').forEach(o => o.classList.add(o === box ? 'big' : 'small'));
    panels(); hl();
  };
  box.querySelectorAll('[data-a]').forEach(r => r.onclick = () => { const [k, v] = r.dataset.a.split(':'); k === 'o' ? openPhase(+v) : setStep(+v); });
}
function panels() {
  const inP = open !== null && g > .5;
  document.body.classList.toggle('is-open', inP);
  if (!inP) {
    const wr = PH.filter(p => p.runs.length), wv = PH.filter(p => p.views.length);
    const row = (p, n, of) => ({a: 'o:' + p.n, m: 'P' + p.n, t: p.name, v: of ? n + '/' + of : 'none yet'});
    panel('px', 'X', 'Steps · course', PH.reduce((a, p) => a + cur[p.n], 0), PH.reduce((a, p) => a + p.n0, 0), null, PH.map(p => row(p, cur[p.n], p.n0)));
    panel('py', 'Y', 'Runs · course', wr.reduce((a, p) => a + rr(p), 0), wr.reduce((a, p) => a + p.runs.length, 0), null, PH.map(p => row(p, rr(p), p.runs.length)));
    panel('pz', 'Z', 'Views · course', wv.reduce((a, p) => a + vr(p), 0), wv.reduce((a, p) => a + vs(p), 0), null, PH.map(p => row(p, vr(p), vs(p))));
    document.getElementById('crumb').textContent = 'COURSE · ' + PH.reduce((a, p) => a + p.n0, 0) + ' STEPS';
  } else {
    const p = PH[open], c = cur[p.n], s = c ? p.steps[c - 1] : null;
    panel('px', 'X', 'Steps · phase ' + p.n, c, p.n0, null, p.steps.map((s, i) => ({a: 's:' + (i + 1), d: state(p, i + 1), m: String(i + 1), t: s.t, v: s.lesson || ''})));
    panel('py', 'Y', 'Runs · phase ' + p.n, rr(p), p.runs.length, p.runs.length ? null : 'no recordings yet',
      p.runs.map(r => ({a: 's:' + r.steps[0], d: r.steps[0] <= c ? 'done' : 'ahead', m: r.id, t: '', v: 'step ' + r.steps.join(', ')})));
    panel('pz', 'Z', 'Views · phase ' + p.n, vr(p), vs(p), p.views.length ? null : 'no views yet',
      p.views.flatMap(v => Object.entries(v.steps).map(([s, n]) => ({a: 's:' + s, d: state(p, +s), m: 'step ' + s, t: v.label, v: n + ' new'}))));
    document.getElementById('crumb').textContent = 'PHASE ' + p.n + ' · ' + p.name.toUpperCase();
    document.getElementById('now').textContent = 'step ' + c + '/' + p.n0 + (s ? ' · ' + s.t : '');
  }
  if (!anim) history.replaceState(null, '', '#' + (open !== null ? 'open=' + open + '&' : '') + 'steps=' + cur.join('.'));
}

// ---- the animation: one parameter, forward to open, backward to fold
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function animate(to, done) {
  if (anim) cancelAnimationFrame(anim);
  const from = g, t0 = performance.now(), dur = reduce ? 0 : DUR * Math.abs(to - from);
  const tick = now => {
    const t = dur ? clamp((now - t0) / dur) : 1; g = from + (to - from) * t; draw();
    if (t < 1) anim = requestAnimationFrame(tick); else { anim = null; if (done) done(); draw(); panels(); }
  };
  anim = requestAnimationFrame(tick);
}
function openPhase(n) {
  stopPlay();
  if (open === n && g === 1) return;
  if (open !== null && open !== n && g > 0) { animate(0, () => { open = n; animate(1); }); return; }
  open = n; animate(1);
}
function closePhase() { stopPlay(); if (open !== null) animate(0, () => { open = null; }); }
function setStep(s) { if (open === null) return; cur[open] = clamp(s, 0, PH[open].n0); draw(); panels(); }
function stopPlay() { clearInterval(timer); timer = null; document.getElementById('play').textContent = '▶'; }
document.getElementById('close').onclick = closePhase;
document.getElementById('prev').onclick = () => { stopPlay(); setStep(cur[open] - 1); };
document.getElementById('next').onclick = () => { stopPlay(); setStep(cur[open] + 1); };
document.getElementById('play').onclick = e => {
  if (timer) { stopPlay(); return; }
  e.target.textContent = '❚❚'; if (cur[open] >= PH[open].n0) setStep(0);
  timer = setInterval(() => cur[open] >= PH[open].n0 ? stopPlay() : setStep(cur[open] + 1), 1200);
};
document.getElementById('reset').onclick = () => { yaw = -32; pitch = 20; draw(); };
document.addEventListener('keydown', e => { if (e.key === 'Escape') closePhase(); });
let drag = null;
svg.addEventListener('pointerdown', e => { if (e.target.closest('.node,.master')) return; drag = [e.clientX, e.clientY, yaw, pitch]; svg.classList.add('drag'); svg.setPointerCapture(e.pointerId); });
svg.addEventListener('pointermove', e => { if (!drag) return; yaw = Math.round(clamp(drag[2] + (e.clientX - drag[0]) / 4, -80, 80)); pitch = Math.round(clamp(drag[3] + (e.clientY - drag[1]) / 4, 10, 60)); draw(); });
svg.addEventListener('pointerup', () => { drag = null; svg.classList.remove('drag'); });
// ---- frame height: the tallest open phase at the default view, so the frame never changes size
(() => {
  const keep = [open, g]; g = 1; let h = 0;
  PH.forEach((p, i) => { open = i; S = stages(); const [t, b] = extent(); h = Math.max(h, b - t); });
  [open, g] = keep; H = Math.ceil(h + 40);
  svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.setAttribute('height', H);
})();
draw(); panels();
"""


def page(d):
    js = JS.replace("__SCENE__", progress3d.SCENE_JS).replace("__DATA__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/"))
    css = CSS.replace("__VARS__", SCENE_VARS) + SCENE_CSS
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PROTOTYPE · Course tower, one scene</title>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>{css}</style></head><body><main>
<span class="tag">PROTOTYPE · WIREFRAME · THROWAWAY</span>
<h1>The course as a stack of phase graphs</h1>
<p class="lede">Each phase is the 3D graph of the progress prototype, folded into one master node. The six nodes stand on top of each other. Click a node and its phase unfolds. The other phases move apart, X stretches out, Z slides out, then Y rises. Click the node again to fold it back.</p>
<section class="frame">
<div class="bar"><span id="crumb"></span><span class="open-only m" id="now"></span><span class="sp"></span>
<span class="open-only"><button id="prev" aria-label="previous step">◀</button> <button id="play" aria-label="play">▶</button> <button id="next" aria-label="next step">▶|</button> <button id="close">fold</button></span>
<button id="reset">reset view</button></div>
<div class="body"><div class="scene"><svg id="sc" viewBox="0 0 1180 700" width="1180" height="700" role="group" aria-label="The course as a stack of phase graphs">
<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#888"/></marker></defs></svg>
<div class="legend"><span><i class="m"></i>MASTER NODE, ONE PHASE</span><span><i class="done"></i>PASSED</span><span><i class="cur"></i>CURRENT STEP</span><span><i></i>AHEAD</span><span><i class="plane"></i>CURRENT STEP PLANE</span></div></div>
<div class="panels"><div class="pn" id="px" data-ax="x"></div><div class="pn" id="py" data-ax="y"></div><div class="pn" id="pz" data-ax="z"></div></div></div>
</section>
<footer><p>Built by <code>meta-generator/tower3d.py</code>. The open phase is drawn by the same code as the open phase of <code>prototype-progress-3d.html</code>, at the same scale. The progress shown is a sample: phase 0 at step 15, phase 1 at step 8.</p>
<p>All six phases have recorded runs and views. Phase 5 records its offline runs only, because its live runs need the GPU.</p></footer>
</main><script>{js}</script></body></html>"""


def main():
    OUT.write_text(page(progress3d.data()))
    print("written", OUT)


if __name__ == "__main__":
    main()
