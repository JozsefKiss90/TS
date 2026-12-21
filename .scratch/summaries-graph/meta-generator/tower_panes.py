"""PROTOTYPE, throwaway: prototype-tower-3d with the real phase-page components in its X, Y and Z panels.

Question it answers: can the panels beside the tower hold the same live components as the Phase 0 frame of
lab-highlevel-meta.html, instead of lists?
  Folded     the panels list the course, as in prototype-tower-3d.
  Open       each panel keeps its count and bar, and below it frames the phase page in embed mode
             (highlevel-generator/embed.py), one component per panel:
               X  dia                       the high-level diagram
               Y  runs                      the terminal dock
               Z  vw-class, vw-mod, vw-flow one view at a time, picked with tabs
             The scene and the three frames share one step and one selection. A step set anywhere reaches
             the others; a selection made in one frame reaches the frames that hold it.
  Every phase page has embed mode. A phase without one would keep the step list in its panels.

Builds on tower3d.py: same scene, same animation; only the panel section of its script is replaced.
Output: ../prototype-tower-panes.html
Usage: python3 tower_panes.py
"""
import progress3d
import tower3d

OUT = progress3d.M.SG / "prototype-tower-panes.html"
EMBED = {n: f"lab-highlevel-p{n}-animated.html" for n in (0, 1, 2, 3, 4, 5)}   # pages built with embed.py

CSS_ADD = """
.body{grid-template-columns:minmax(0,1fr) 560px}
.panels{gap:8px}
body.wide .body{grid-template-columns:minmax(0,1fr) minmax(0,1.1fr)}
.pn:not(.act) .bd{display:none}
.pn.act{border-color:var(--wire)}
.pn h3{cursor:pointer}
.bd{margin-top:6px}
.bd .rows{max-height:var(--fh,360px)}
.bd iframe{display:block;width:100%;height:var(--fh,360px);border:1px solid var(--light);background:#fafafa}
.tabs{display:flex;gap:4px;margin-bottom:4px}
.tabs button{font:11px 'Geist Mono',monospace;border:1px solid var(--light);background:#fff;padding:1px 8px;cursor:pointer}
.tabs button[aria-pressed=true]{background:var(--wire);color:#fff;border-color:var(--wire)}
.sel{font:11px 'Geist Mono',monospace;color:var(--mid);font-weight:400}
"""

PANELS_JS = r"""// ---- panels: counts on top; for a phase whose page has embed mode, the page's own component below
const EMBED = __EMBED__;
const VIEWS = [['vw-class', 'classes'], ['vw-mod', 'modules'], ['vw-flow', 'data flow']];
const frames = {};                                // component -> {win, ready}
let built = null, zTab = {}, sel = null, act = 'x', wide = false;   // one panel open at a time
const vs = p => p.views.reduce((a, v) => a + Object.keys(v.steps).length, 0);
const vr = p => p.views.reduce((a, v) => a + Object.keys(v.steps).filter(s => +s <= cur[p.n]).length, 0);
const rr = p => p.runs.filter(r => r.steps[0] <= cur[p.n]).length;
function hl() { ['x', 'y', 'z'].forEach(k => svg.classList.toggle('hl-' + k, open !== null && g > .5 && act === k)); }   // the open panel's axis
function send(m, except) { for (const k in frames) if (k !== except && frames[k].ready) frames[k].win.postMessage(Object.assign({hermes: 'ctl'}, m), '*'); }
function head(id, ax, name, n, of, value) {
  const box = document.getElementById(id), on = box.dataset.ax === act;
  box.classList.toggle('act', on);
  let hd = box.querySelector('.hd');
  if (!hd) { box.innerHTML = '<div class="hd"></div><div class="bd"></div>'; hd = box.querySelector('.hd'); }
  hd.innerHTML = '<h3 role="button" tabindex="0" aria-expanded="' + on + '"><span class="a">' + ax + '</span>' + name +
    (on ? '<button aria-pressed="' + wide + '">' + (wide ? 'narrow' : 'enlarge') + '</button>' : '') + '</h3>' +
    '<p class="pv">' + (value || n + ' of ' + of) + '</p><div class="pb"><i style="width:' + (of ? 100 * n / of : 0) + '%"></i></div>';
  const h3 = hd.querySelector('h3');
  h3.onclick = e => {
    if (e.target.closest('button')) { wide = !wide; document.body.classList.toggle('wide', wide); }
    else act = box.dataset.ax;
    panels(); fit();
  };
  h3.onkeydown = e => { if (e.key === 'Enter' && !e.target.closest('button')) { act = box.dataset.ax; panels(); fit(); } };
  return box.querySelector('.bd');
}
function rows(bd, list) {
  bd.innerHTML = '<div class="rows">' + list.map(r => '<div data-a="' + r.a + '">' + (r.d ? '<span class="d ' + r.d + '"></span>' : '') +
    '<span class="m">' + r.m + '</span><span class="t">' + r.t + '</span><span class="m">' + (r.v || '') + '</span></div>').join('') + '</div>';
  bd.querySelectorAll('[data-a]').forEach(r => r.onclick = () => { const [k, v] = r.dataset.a.split(':'); k === 'o' ? openPhase(+v) : setStep(+v); });
}
function frame(bd, p, comp) {                    // the phase page in embed mode, showing one component
  const f = document.createElement('iframe');
  f.title = 'Phase ' + p.n + ' · ' + comp;
  f.src = EMBED[p.n] + '#embed=' + comp + '&step=' + cur[p.n] + (sel ? '&sel=' + encodeURIComponent(sel) : '');
  bd.append(f); frames[comp] = {win: f.contentWindow, ready: false};
}
function zFrame(bd, p) {
  const have = VIEWS.filter(([k]) => p.views.some(v => v.k === k));
  const k = zTab[p.n] && have.some(h => h[0] === zTab[p.n]) ? zTab[p.n] : have[0][0];
  VIEWS.forEach(([c]) => delete frames[c]);
  bd.innerHTML = '<div class="tabs">' + have.map(([c, l]) => '<button data-z="' + c + '" aria-pressed="' + (c === k) + '">' + l + '</button>').join('') + '</div>';
  bd.querySelectorAll('[data-z]').forEach(b => b.onclick = () => { zTab[p.n] = b.dataset.z; zFrame(bd, p); fit(); });
  frame(bd, p, k);
}
function pickNode(s, comp) {                     // a scene node opens its own component, as a lane node does on the navigation page
  if (open === null || !EMBED[open]) { setStep(s); return; }
  stopPlay();
  act = comp === 'dia' ? 'x' : comp === 'runs' ? 'y' : 'z';
  if (act === 'z') zTab[open] = comp;
  setStep(s);
  if (act === 'z' && !frames[comp]) { zFrame(document.querySelector('#pz .bd'), PH[open]); fit(); }
}
function panels() {
  const inP = open !== null && g > .5, key = inP ? 'p' + open : 'course';
  document.body.classList.toggle('is-open', inP);
  if (key !== built) { Object.keys(frames).forEach(k => delete frames[k]); document.querySelectorAll('.pn .bd').forEach(b => b.innerHTML = ''); }
  if (!inP) {
    const wr = PH.filter(p => p.runs.length), wv = PH.filter(p => p.views.length);
    const row = (p, n, of) => ({a: 'o:' + p.n, m: 'P' + p.n, t: p.name, v: of ? n + '/' + of : 'none yet'});
    rows(head('px', 'X', 'High-level · course', PH.reduce((a, p) => a + cur[p.n], 0), PH.reduce((a, p) => a + p.n0, 0)), PH.map(p => row(p, cur[p.n], p.n0)));
    rows(head('py', 'Y', 'Terminal · course', wr.reduce((a, p) => a + rr(p), 0), wr.reduce((a, p) => a + p.runs.length, 0)), PH.map(p => row(p, rr(p), p.runs.length)));
    rows(head('pz', 'Z', 'Views · course', wv.reduce((a, p) => a + vr(p), 0), wv.reduce((a, p) => a + vs(p), 0)), PH.map(p => row(p, vr(p), vs(p))));
    document.getElementById('crumb').textContent = 'COURSE · ' + PH.reduce((a, p) => a + p.n0, 0) + ' STEPS';
  } else {
    const p = PH[open], c = cur[p.n], s = c ? p.steps[c - 1] : null, live = !!EMBED[p.n], fresh = key !== built;
    const bx = head('px', 'X', 'High-level diagram · phase ' + p.n, c, p.n0);
    const by = head('py', 'Y', 'Terminal · phase ' + p.n, rr(p), p.runs.length, p.runs.length ? null : 'no recordings yet');
    const bz = head('pz', 'Z', 'Views · phase ' + p.n, vr(p), vs(p), p.views.length ? null : 'no views yet');
    if (live) { if (fresh) { frame(bx, p, 'dia'); if (p.runs.length) frame(by, p, 'runs'); if (p.views.length) zFrame(bz, p); } }
    else rows(bx, p.steps.map((s, i) => ({a: 's:' + (i + 1), d: state(p, i + 1), m: String(i + 1), t: s.t, v: s.lesson || ''})));
    document.getElementById('crumb').textContent = 'PHASE ' + p.n + ' · ' + p.name.toUpperCase();
    document.getElementById('now').innerHTML = 'step ' + c + '/' + p.n0 + (s ? ' · ' + s.t : '') + (live ? ' <span class="sel">· focus: ' + (sel || 'none') + '</span>' : '');
  }
  built = key; hl(); fit();
  if (!anim) history.replaceState(null, '', '#' + (open !== null ? 'open=' + open + '&' : '') + 'steps=' + cur.join('.'));
}
function fit() {                                  // the open panel fills the column down to the bottom of the scene
  const h = document.querySelector('.scene').getBoundingClientRect().height;
  const heads = [...document.querySelectorAll('.pn')].reduce((a, o) => a + o.querySelector('.hd').offsetHeight + 26, 0);
  const tabs = document.querySelector('.pn.act .tabs'), fh = h - heads - 24 - (tabs ? tabs.offsetHeight + 4 : 0);
  document.querySelector('.panels').style.setProperty('--fh', Math.max(wide ? 640 : 320, fh) + 'px');
}
new ResizeObserver(fit).observe(document.querySelector('.scene'));
window.addEventListener('message', e => {
  const m = e.data;
  if (!m || m.hermes !== 'state') return;
  const k = Object.keys(frames).find(c => frames[c].win === e.source);
  if (!k) return;
  if (m.ready) { frames[k].ready = true; frames[k].win.postMessage({hermes: 'ctl', step: cur[open], sel}, '*'); return; }
  if (typeof m.step === 'number') { stopPlay(); setStep(m.step, k); }
  if ('sel' in m && m.sel !== sel) { sel = m.sel; send({sel}, k); panels(); }
});

"""


def build():
    css = tower3d.CSS + CSS_ADD
    js = tower3d.JS
    a, b = js.index("// ---- panels"), js.index("// ---- the animation")
    js = js[:a] + PANELS_JS.replace("__EMBED__", str({k: v for k, v in EMBED.items()}).replace("'", '"')) + js[b:]
    old = "function setStep(s) { if (open === null) return; cur[open] = clamp(s, 0, PH[open].n0); draw(); panels(); }"
    assert js.count(old) == 1
    js = js.replace(old, "function setStep(s, from) {\n  if (open === null) return; cur[open] = clamp(s, 0, PH[open].n0); draw(); panels();\n"
                         "  send({step: cur[open]}, from);               // the framed components follow the scene\n}")
    keep = tower3d.CSS, tower3d.JS
    tower3d.CSS, tower3d.JS = css, js
    try:
        html = tower3d.page(progress3d.data())
    finally:
        tower3d.CSS, tower3d.JS = keep
    swaps = [
        ("<title>PROTOTYPE · Course tower, one scene</title>", "<title>PROTOTYPE · Course tower with live panels</title>"),
        ("<h1>The course as a stack of phase graphs</h1>", "<h1>The course tower, with the phase page in its panels</h1>"),
        ('<p class="lede">Each phase is the 3D graph of the progress prototype, folded into one master node. The six nodes stand on top of each other. Click a node and its phase unfolds. The other phases move apart, X stretches out, Z slides out, then Y rises. Click the node again to fold it back.</p>',
         '<p class="lede">Open any phase on the tower. Each panel then holds one component of that phase page, the same components as the Phase 0 frame of the navigation page. X holds the high-level diagram, Y the terminal, and Z one view at a time. One panel is open at a time, and its axis is marked in the scene. A step set in the scene or in any panel reaches all of them. A node in the scene also opens its own panel, and a node on a Z rail opens that view.</p>'),
        ("<footer><p>Built by <code>meta-generator/tower3d.py</code>.",
         "<footer><p>Built by <code>meta-generator/tower_panes.py</code> on top of <code>meta-generator/tower3d.py</code>. Each panel frames the phase page in embed mode."),
        ("<p>All six phases have recorded runs and views. Phase 5 records its offline runs only, because its live runs need the GPU.</p>",
         "<p>All six phase pages have embed mode. Phase 5 records its offline runs only, because its live runs need the GPU.</p>"),
    ]
    for x, y in swaps:
        assert html.count(x) == 1, x[:50]
        html = html.replace(x, y)
    return html


def main():
    OUT.write_text(build())
    print("written", OUT)


if __name__ == "__main__":
    main()
