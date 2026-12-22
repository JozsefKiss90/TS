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
import re
from pathlib import Path
import phases_page
import progress3d
import tower3d

OUT = progress3d.M.SG / "prototype-tower-panes.html"
EMBED = {n: f"lab-highlevel-p{n}-animated.html" for n in (0, 1, 2, 3, 4, 5)}   # pages built with embed.py

CSS_ADD = """
body{padding:0}main{max-width:none}
.frame{border:0;min-height:100vh}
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

# The Jarvis UI skin (roadmap/.scratch/holographic-galaxy-panel, its page shell, not its galaxy scene): dark violet
# paper, JetBrains Mono, uppercase tracked labels, 1 px rims with a violet tick, square keys. Token values are the
# Jarvis page's [data-theme=dark] set.
JARVIS_FONT = (Path(__file__).parent / "jarvis-mono.css").read_text()
JARVIS_CSS = """
:root{--bg:#08070E;--panel:#0F0D1A;--sunk:#16132A;--line:#2B2746;--soft:#1D1A33;--ink:#ECE9F8;--mute:#8F8AAD;--faint:#3B3659;
--mark:#9D8CFF;--mark-ink:#0D0A1F;--mark-soft:#231D4A;--hi:#AB9EFF;--flare:#FF8A3D;--need:#6E8DFF;
--mono:'JetBrains Mono',ui-monospace,Menlo,monospace;--ease:cubic-bezier(.2,.7,.2,1);
--glow:rgba(157,140,255,.17);--scan:rgba(236,233,248,.025);
--wire:var(--ink);--mid:var(--mute);--light:var(--line);--fill:var(--soft);--hot:var(--mark);color-scheme:dark}
html,body{background:var(--bg);color:var(--ink);font:13px/1.45 var(--mono);font-variant-ligatures:none}
::selection{background:var(--mark);color:var(--mark-ink)}
:focus-visible{outline:2px solid var(--mark);outline-offset:2px}
.frame{background:var(--bg)}
.bar{background:#04070B;border-bottom:0;box-shadow:inset 0 -1px 0 color-mix(in srgb,#A9BACB 45%,transparent);
  font:600 11px/16px var(--mono);letter-spacing:.16em;text-transform:uppercase;color:#D6E0EA;gap:10px}
.bar #crumb{display:flex;align-items:center;gap:8px;white-space:nowrap}
.bar #crumb::before{content:"";width:6px;height:6px;border-radius:50%;background:#DCE6EF;box-shadow:0 0 6px color-mix(in srgb,#A9BACB 70%,transparent)}
.bar .m{color:#8494A4;font-weight:500;letter-spacing:.06em;text-transform:none;font-size:11px;font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar button,.pn h3 button,.tabs button{display:inline-flex;align-items:center;gap:7px;height:26px;padding:0 10px;border:1px solid var(--line);background:transparent;
  font:500 10.5px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--ink);cursor:pointer;
  transition:border-color 160ms var(--ease),color 160ms var(--ease),background-color 160ms var(--ease)}
.bar button:hover,.pn h3 button:hover,.tabs button:hover{border-color:var(--mark);color:var(--mark)}
#close{background:var(--mark);border-color:var(--mark);color:var(--mark-ink)}
#close:hover{background:color-mix(in oklab,var(--mark),var(--ink) 18%);color:var(--mark-ink)}
.scene{border-right:1px solid var(--line);background:radial-gradient(56% 50% at 50% 46%,var(--glow),transparent 72%),repeating-linear-gradient(0deg,var(--scan) 0 1px,transparent 1px 4px)}
#sc{--paper:var(--panel);--ink:#ECE9F8;--muted:#8F8AAD;--soft:#4A4470;--rule:#1D1A33;--accent:#9D8CFF;--accent-tint:#231D4A;--link:#6E8DFF}
svg text{font-family:var(--mono)}
#sc .axl,#sc .axs,#sc .note,#sc .bandl,.master .l1,.master .l2,.spl{stroke:var(--bg)}
.axl,.spl{letter-spacing:.16em}
.spine{stroke:var(--faint)}
#sc .plane{fill:rgba(157,140,255,.08)}
#sc .node circle,#sc .master circle{fill:var(--panel)}
#sc .node.done circle{fill:var(--mute);stroke:var(--mute)}
#sc .node.cur circle{fill:var(--mark);stroke:var(--mark);filter:drop-shadow(0 0 5px var(--mark))}
#sc .node text{font-family:var(--mono)}
#sc .node.done text,#sc .node.cur text{fill:var(--mark-ink)}
#sc{overflow:visible;margin-left:40px;width:calc(100% - 40px)}   /* the phase names run left of the viewBox */
.master .l1{font:600 12px var(--mono);fill:var(--ink)}
.master.open circle{stroke:var(--mark);filter:drop-shadow(0 0 6px var(--mark))}
.legend{font:500 10px/16px var(--mono);letter-spacing:.12em;color:var(--mute)}
.legend i{border-color:var(--mute)}
.legend i.m{border-color:var(--ink)}
.legend i.done{background:var(--mute)}
.legend i.cur{background:var(--mark);border-color:var(--mark);box-shadow:0 0 6px var(--mark)}
.legend i.plane{border-color:var(--mark);background:rgba(157,140,255,.08)}
.panels{background:var(--bg);padding:8px}
.pn{position:relative;background:var(--panel);border:1px solid var(--line);padding:0}
.pn::before{content:"";position:absolute;left:-1px;top:-1px;width:2px;height:20px;background:var(--faint)}
.pn.act{border-color:var(--line)}
.pn.act::before{background:var(--mark)}
.pn .hd{padding:10px 12px 8px 14px}
.pn h3{font:600 11px/16px var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--ink);gap:10px}
.pn h3 .a{border:1px solid var(--line);border-bottom-width:2px;padding:0 5px;font-size:10px;line-height:15px;letter-spacing:0;color:var(--ink)}
.pn.act h3 .a{background:var(--mark);border-color:var(--mark);color:var(--mark-ink)}
.pn h3 button{margin-left:auto;height:22px;padding:0 8px}
.pn h3 button[aria-pressed=true]{color:var(--mark);border-color:var(--mark)}
.pv{font:11px var(--mono);color:var(--mute);font-variant-numeric:tabular-nums;margin:4px 0 6px}
.pb{height:4px;background:var(--soft)}.pb i{background:var(--mark)}
.bd{margin:0;padding:0 12px 12px 14px}
.rows{font-size:11.5px}
.rows div{border-top:1px solid var(--soft);padding:3px 0}
.rows div:hover{background:var(--sunk);color:var(--mark)}
.rows .m{font:11px var(--mono);color:var(--mute)}
.rows .d{border-color:var(--mute)}
.rows .d.done{background:var(--mute)}.rows .d.cur{background:var(--mark);border-color:var(--mark)}
.tabs{gap:0;margin-bottom:6px}
.tabs button{height:24px;color:var(--mute)}
.tabs button+button{border-left:0}
.tabs button[aria-pressed=true]{background:var(--mark);border-color:var(--mark);color:var(--mark-ink)}
.bd iframe{border:1px solid var(--line);background:var(--panel)}
.sel{font:11px var(--mono);color:var(--mute)}
*{scrollbar-width:thin;scrollbar-color:var(--faint) transparent}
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
  f.src = EMBED[p.n] + '#theme=jarvis&embed=' + comp + '&step=' + cur[p.n] + (sel ? '&sel=' + encodeURIComponent(sel) : '');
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
  document.getElementById('to-phases').href = 'lab-highlevel-phases.html#phase=' + (open === null ? 0 : open);   // the phase pages open on this phase
  if (!anim) history.replaceState(null, '', '#' + (open !== null ? 'open=' + open + '&' : '') + 'steps=' + cur.join('.'));
}
function fit() {                                  // the open panel fills the column down to the scene or the window, whichever is lower
  const h = Math.max(document.querySelector('.scene').getBoundingClientRect().height,
                     innerHeight - document.querySelector('.bar').offsetHeight);
  const heads = [...document.querySelectorAll('.pn')].reduce((a, o) => a + o.querySelector('.hd').offsetHeight + 26, 0);
  const tabs = document.querySelector('.pn.act .tabs'), fh = h - heads - 24 - (tabs ? tabs.offsetHeight + 4 : 0);
  document.querySelector('.panels').style.setProperty('--fh', Math.max(wide ? 640 : 320, fh) + 'px');
}
new ResizeObserver(fit).observe(document.querySelector('.scene'));
addEventListener('resize', fit);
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
    css = JARVIS_FONT + tower3d.CSS + CSS_ADD + JARVIS_CSS + phases_page.TOGGLE_CSS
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
        # an empty icon, so the browser does not request favicon.ico and log a 404
        ('<meta charset="utf-8">', '<meta charset="utf-8"><link rel="icon" href="data:,">'),
        # Jarvis skin: the arrow marker carries its colour in the markup
        ('<path d="M0 0L10 5L0 10z" fill="#888"/>', '<path d="M0 0L10 5L0 10z" fill="#8F8AAD"/>'),
        # bottom left: the toggle between this page and the unified phase page
        ('<section class="frame">', '<section class="frame">\n' + phases_page.toggle("tower")),
    ]
    # Diagrams only: no tag, heading, lede or footer. The <title> still marks the page as a prototype.
    for pat in (r'<span class="tag">.*?</span>\n', r"<h1>.*?</h1>\n", r'<p class="lede">.*?</p>\n', r"<footer>.*?</footer>\n"):
        html, k = re.subn(pat, "", html, count=1, flags=re.S)
        assert k == 1, pat
    for x, y in swaps:
        assert html.count(x) == 1, x[:50]
        html = html.replace(x, y)
    return html


def main():
    OUT.write_text(build())
    print("written", OUT)


if __name__ == "__main__":
    main()
