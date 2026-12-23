"""Embed mode for a phase page: show one component, controlled by the page that frames it.

A phase page opened with #embed=<component> hides its header, controls, tabs, footer and step list,
and shows only that component:
  dia        the high-level diagram          vw-class   classes and types
  runs       the terminal dock               vw-mod     modules and imports
                                             vw-flow    data flow
The side panel (#top) appears under the component only when the selected item belongs to it: a
diagram card in the dia pane, a view element in its own view pane. The focus itself reaches every pane.

Messages (window.postMessage, any origin, because file:// pages have opaque origins):
  parent -> page  {hermes: "ctl", step?: int, sel?: str | null, run?: str}
  page -> parent  {hermes: "state", comp: str, step?: int, sel?: str | null, ready?: true}
The page reports a step or a selection only when its own user made it, not when a ctl message did.

Used by the meta navigation page (meta-generator/meta_nav.py) and the tower prototype
(meta-generator/tower_panes.py). animated_p0.py and animated_p1.py include it; phases 2 to 5 have no views
or runs, so they build unchanged. It wraps go, select and viewInfo after views.JS, the same way
views.JS wraps P0.JS.
"""

CSS = """
body.embed .app{display:block;height:auto}
body.embed main{padding:.5rem .6rem;gap:.5rem;overflow:visible}
body.embed main > div:first-child,body.embed .controls,body.embed #viewtabs,body.embed footer,
body.embed aside > section:not(#top){display:none}
body.embed aside{display:block;height:auto;border:0;border-top:1px solid var(--rule);background:#fafafa}
body.embed:not(.has-sel) aside{display:none}
body.embed #top{overflow:visible}
body.embed[data-embed=runs] .stage,body.embed[data-embed=runs] #vcap,body.embed[data-embed=runs] #fl-log,
body.embed[data-embed=runs] .caption{display:none}
body.embed:not([data-embed=runs]) #dock{display:none}
"""


# The Jarvis theme (roadmap/.scratch/holographic-galaxy-panel, its page shell): every phase page has it by default
# (<body class="jv">), whole or embedded; #theme=light gives the old look. It redraws the page dark: the CSS variables the drawings read,
# and, through attribute selectors, the colours the markup writes as literals (a CSS fill beats a fill attribute).
# Literal map, light -> Jarvis: slate ink -> violet-grey rims, #fff boxes -> sunk panel, slate-blue #5a7d9a ->
# need blue, red #b85450 -> flare orange, run green #2a8a2a -> tool lime, accent rust -> mark violet.
from pathlib import Path as _P
JARVIS_FONT = (_P(__file__).resolve().parent.parent / "meta-generator" / "jarvis-mono.css").read_text()
JARVIS_FONT += (_P(__file__).resolve().parent.parent / "meta-generator" / "jarvis-display.css").read_text()
JARVIS_CSS = JARVIS_FONT + """
body.jv{--paper:#0F0D1A;--ink:#ECE9F8;--muted:#8F8AAD;--soft:#A7A2C6;--rule:#2B2746;--accent:#9D8CFF;--link:#6E8DFF;
--bg:#08070E;--sunk:#16132A;--line:#2B2746;--faint:#3B3659;--mark:#9D8CFF;--mark-ink:#0D0A1F;--mark-soft:#231D4A;--flare:#FF8A3D;--lime:#A4FF3E;--cyan:#3FE0F0;
--sans:'JetBrains Mono',ui-monospace,monospace;--serif:'JetBrains Mono',ui-monospace,monospace;--mono:'JetBrains Mono',ui-monospace,monospace;
--glow:rgba(157,140,255,.14);--scan:rgba(236,233,248,.022);
background:var(--bg);color:var(--ink);color-scheme:dark;font-variant-ligatures:none;scrollbar-width:thin;scrollbar-color:var(--faint) transparent}
body.jv ::selection{background:var(--mark);color:var(--mark-ink)}
/* frame */
body.jv .stage{background:radial-gradient(60% 55% at 50% 50%,var(--glow),transparent 72%),repeating-linear-gradient(0deg,var(--scan) 0 1px,transparent 1px 4px),var(--paper);
  border:1px solid var(--line);border-radius:0;position:relative}
body.jv .stage::before{content:"";position:absolute;left:-1px;top:-1px;width:2px;height:20px;background:var(--mark)}
body.jv .caption{font-size:.78rem;color:var(--soft)}body.jv .caption b{color:var(--ink)}
body.jv .vcap{color:var(--muted);letter-spacing:.04em}body.jv .vcap b{color:var(--mark)}
body.jv .fl-log{color:var(--soft);border-left-color:var(--lime)}body.jv .fl-log span{color:var(--lime)}
body.jv a,body.jv .back{color:var(--link)}
/* svg: text */
body.jv svg .name{font:600 9.5px var(--mono);letter-spacing:-.01em}
body.jv svg .sub{font-size:7px}
body.jv #vw-mod text.name{font-size:9.5px!important;letter-spacing:-.02em}
body.jv #vw-flow text.name{font-size:8.5px!important;letter-spacing:-.03em}   /* mono is wider than Geist: the longest step titles fit at 8.5 px */
body.jv svg .role,body.jv svg .eyebrow-t,body.jv svg .arrow-label{letter-spacing:.14em;text-transform:uppercase}
body.jv svg .legend{font-size:8.5px}
body.jv svg .band{fill:var(--ink);letter-spacing:.2em}
body.jv svg text{font-variant-ligatures:none}
body.jv svg text:is(.name,.role,.arrow-label):not([fill]){fill:var(--ink)}
body.jv svg rect{rx:1.5px;ry:1.5px}
/* svg: literal colours */
body.jv svg [fill="#fff"]{fill:var(--sunk)}
body.jv svg [fill="#eef0f3"],body.jv svg [fill="rgba(240,243,246,1)"]{fill:#1D1A33}
body.jv svg [fill="#2d3142"]:not(text){fill:var(--mark-soft)}
body.jv svg [fill="#3d4460"]:not(text){fill:#2B2746}
body.jv svg [fill="var(--ink)"]:not(text){fill:var(--mark)}
body.jv svg [fill="var(--ink)"]:not(text) + text[fill="var(--paper)"],body.jv svg text[fill="var(--paper)"]{fill:var(--mark-ink)}
body.jv svg [fill="rgba(245,245,245,.6)"]{fill:rgba(15,13,26,.78)}
body.jv svg [fill="rgba(45,49,66,.035)"],body.jv svg [fill="rgba(45,49,66,.02)"],body.jv svg [fill="rgba(45,49,66,.04)"]{fill:rgba(157,140,255,.045)}
body.jv svg [fill="rgba(45,49,66,.10)"]{fill:rgba(157,140,255,.12)}
body.jv svg [fill="rgba(191,69,32,.08)"]{fill:rgba(157,140,255,.12)}
body.jv svg [stroke="rgba(191,69,32,.45)"]{stroke:rgba(157,140,255,.6)}
body.jv svg [stroke^="rgba(45,49,66,"]{stroke:var(--faint)}
body.jv svg [stroke="var(--ink)"]{stroke:#C9C3EA}
body.jv svg [stroke="var(--muted)"]{stroke:#6F6994}
body.jv svg [fill="#5a7d9a"]{fill:var(--link)}body.jv svg [stroke="#5a7d9a"]{stroke:var(--link)}
body.jv svg [fill^="rgba(90,125,154,"]{fill:rgba(110,141,255,.08)}body.jv svg [stroke^="rgba(90,125,154,"]{stroke:rgba(110,141,255,.6)}
body.jv svg [fill="#b85450"]{fill:var(--flare)}body.jv svg [stroke="#b85450"]{stroke:var(--flare)}
body.jv svg [fill^="rgba(184,84,80,"]{fill:rgba(255,138,61,.07)}
body.jv svg [fill="#2a8a2a"]{fill:var(--lime)}body.jv svg [stroke="#2a8a2a"]{stroke:var(--lime)}
body.jv svg [style*="fill:#5a7d9a"]{fill:var(--link)!important}
/* svg: states */
body.jv svg .pip circle,body.jv svg .pipc{fill:var(--sunk);stroke:var(--muted)}
body.jv svg .pip.filled circle,body.jv svg .pipc.fill{fill:var(--mark);stroke:var(--mark)}
body.jv svg .pip.filled .pipn{fill:var(--mark-ink)}
body.jv svg [fill="var(--accent)"]:not(text),body.jv svg [stroke="var(--accent)"]{filter:drop-shadow(0 0 4px rgba(157,140,255,.55))}
body.jv .el.sel .hit,body.jv svg .el.vsel .hit{stroke:var(--link)!important;filter:drop-shadow(0 0 5px rgba(110,141,255,.7))}
body.jv .el.sel .hit-line{stroke:rgba(110,141,255,.35)!important}
body.jv [data-info].on:hover .hit,body.jv svg .vi.on:hover .hit{filter:drop-shadow(0 0 4px rgba(157,140,255,.5))}
@keyframes jvglow{0%{filter:drop-shadow(0 0 0 rgba(157,140,255,0))}30%{filter:drop-shadow(0 0 7px rgba(157,140,255,.8))}100%{filter:drop-shadow(0 0 0 rgba(157,140,255,0))}}
body.jv .el.new .hit{animation-name:jvglow}
/* dock: Jarvis keys and terminals */
body.jv .dock{background:var(--paper);border:1px solid var(--line);border-radius:0;position:relative}
body.jv .dock::before{content:"";position:absolute;left:-1px;top:-1px;width:2px;height:20px;background:var(--mark)}
body.jv .dock.closed{background:transparent;border-style:dashed}
body.jv .dock-runs button,body.jv #dock-replay,body.jv .viewtabs button,body.jv .controls button,body.jv .ticks button{background:transparent;border:1px solid var(--line);border-radius:0;
  color:var(--ink);font:500 .64rem var(--mono);letter-spacing:.1em;text-transform:uppercase}
body.jv .dock-runs button:hover,body.jv #dock-replay:hover{border-color:var(--mark);color:var(--mark)}
body.jv .dock-runs button.on{background:var(--mark);border-color:var(--mark);color:var(--mark-ink)}
body.jv .dock-runs .ne{color:var(--flare)}body.jv .dock-runs button.on .ne{color:#5a2a14}
body.jv .dock-meta,body.jv .dock-closed-msg{color:var(--muted);letter-spacing:.06em}
body.jv .dock-diffs{border-left-color:var(--flare);background:rgba(255,138,61,.07);color:var(--soft)}
body.jv .dock-diffs b{color:var(--ink)}
body.jv .dock-diffs .rv{background:rgba(255,138,61,.18);color:#FFC7A3;border-radius:0}
body.jv .dock-diffs button.dl{color:var(--link)}
body.jv .tm{background:#04070B;color:#C9D3DE;border:1px solid #1B2430;border-radius:0}
body.jv .tm .bar{background:#0B1018;color:#8494A4;letter-spacing:.12em;text-transform:uppercase;font-size:9.5px;box-shadow:inset 0 -1px 0 rgba(169,186,203,.25)}
body.jv .tm .dot{border-radius:50%;box-shadow:0 0 6px currentColor}
body.jv .tm.srv .dot{background:var(--cyan);color:var(--cyan)}body.jv .tm.cli .dot{background:var(--lime);color:var(--lime)}
body.jv .tm .cwd,body.jv .tm .clock,body.jv .tm .end{color:#56687A}
body.jv .tm .cmd{color:#fff}body.jv .tm .cmd::before{color:var(--lime)}
body.jv .tm .idle{color:#56687A}
body.jv .tm .hit{background:rgba(157,140,255,.13);box-shadow:inset 2px 0 var(--mark)}
body.jv .tm .diff{background:rgba(255,138,61,.13);box-shadow:inset 2px 0 var(--flare)}
body.jv .tm .in{color:var(--mark-ink);background:var(--mark);border-radius:0}
body.jv .tm .who{color:var(--mark)}
body.jv .tm .end{border-top-color:#1B2430}
/* side panel under a component */
body.jv aside,body.embed.jv aside{background:var(--bg);border-color:var(--line)}
body.jv .box{color:var(--ink)}
body.jv .box h2,body.jv .note h1{font:600 .82rem/1.35 var(--mono);letter-spacing:.06em;color:var(--ink)}
body.jv .note h2{font:600 .76rem var(--mono);letter-spacing:.08em;text-transform:uppercase}
body.jv .box h3,body.jv .detail dt{color:var(--muted);letter-spacing:.16em}
body.jv .box p,body.jv .note p,body.jv .note li{font-size:.76rem;color:var(--soft)}
body.jv .box .kind{color:var(--mark);letter-spacing:.16em}
body.jv .term{border-left-color:rgba(110,141,255,.5);font-size:.74rem}
body.jv .ev,body.jv .les{color:var(--soft)}
body.jv .note pre,body.jv .note pre.mermaid{background:var(--sunk);border-color:var(--line);border-radius:0;color:var(--ink)}
body.jv .note th,body.jv .note td{border-bottom-color:var(--line)}
body.jv .nf dt{color:var(--muted)}body.jv .nf dd{color:var(--ink)}
body.jv code{color:#C9C3EA}
/* the full page (not embedded): Jarvis header, keys, ticks, tabs and side column */
body.jv .app{background:var(--bg)}
body.jv main{gap:.7rem}
body.jv main > div:first-child{border-bottom:1px solid #1D1A33;padding-bottom:.8rem}
body.jv .eyebrow{font:500 .64rem var(--mono);letter-spacing:.14em;color:var(--muted)}
body.jv main > div:first-child .eyebrow::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--mark);margin-right:.6em;vertical-align:1px;box-shadow:0 0 6px var(--mark)}
body.jv h1{font:700 1.55rem/1.15 'Unbounded','JetBrains Mono',sans-serif;letter-spacing:-.01em;margin:.35rem 0 .45rem;color:var(--ink)}
body.jv .lede{font-size:.76rem;line-height:1.6;color:var(--muted);max-width:110ch}
body.jv .controls{gap:.35rem}
body.jv .controls > button{height:28px;padding:0 .75rem}
body.jv .controls button:hover,body.jv .viewtabs button:hover,body.jv .ticks button:hover{border-color:var(--mark);color:var(--mark)}
body.jv .controls > button.primary{background:var(--mark);border-color:var(--mark);color:var(--mark-ink)}
body.jv .controls > button.primary:hover{background:var(--hi,#AB9EFF);color:var(--mark-ink)}
body.jv .counter{font:500 .66rem var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);font-variant-numeric:tabular-nums}
body.jv .ticks{gap:2px}
body.jv .ticks button{height:24px;color:var(--muted);font-variant-numeric:tabular-nums;letter-spacing:0}
body.jv .ticks button.done{background:var(--mark-soft);border-color:#3A3170;color:var(--ink)}
body.jv .ticks button.cur{background:var(--mark);border-color:var(--mark);color:var(--mark-ink);box-shadow:0 0 8px rgba(157,140,255,.5)}
body.jv .ticks button.rec::after{background:var(--lime);border-radius:0;width:3px;height:3px}
body.jv .viewtabs{gap:0;margin-bottom:-.35rem}
body.jv .viewtabs button{height:26px;padding:0 .8rem;color:var(--muted)}
body.jv .viewtabs button+button{border-left:0}
body.jv .viewtabs button.on{background:var(--mark);border-color:var(--mark);color:var(--mark-ink)}
body.jv .caption{border-left:2px solid var(--mark);padding-left:.7rem}
body.jv aside{background:var(--bg);border-left:1px solid var(--line);gap:8px;padding:8px}
body.jv:not(.embed) .box{background:var(--paper);border:1px solid var(--line);position:relative}
body.jv:not(.embed) .box::before{content:"";position:absolute;left:-1px;top:-1px;width:2px;height:20px;background:var(--mark)}
body.jv .box+.box{border-top:1px solid var(--line)}
body.jv .box .eyebrow{color:var(--ink);font-weight:600;letter-spacing:.16em}
body.jv .box .eyebrow::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--mark);margin-right:.6em;vertical-align:1px}
body.jv ol.steps li{border-bottom-color:#1D1A33}
body.jv ol.steps .n{color:var(--muted);font-variant-numeric:tabular-nums}
body.jv ol.steps .tt{font-size:.78rem}
body.jv ol.steps .lb{color:var(--muted)}
body.jv ol.steps li.future .tt{color:#6F6994}
body.jv ol.steps li.cur{background:linear-gradient(90deg,rgba(157,140,255,.10),transparent 70%);box-shadow:inset 2px 0 var(--mark)}
body.jv ol.steps li.cur .n,body.jv ol.steps li.cur .tt{color:var(--mark)}
body.jv ol.steps li>button{padding-left:.4rem}
body.jv .detail dd{font-size:.76rem;color:var(--soft)}
body.jv .linkmode{color:var(--muted)}
body.jv select{background:var(--sunk);color:var(--ink);border:1px solid var(--line);border-radius:0}
body.jv footer{font-size:.7rem;color:var(--muted);border-top-color:var(--line)}
body.jv footer a{color:var(--link)}
"""

CSS += JARVIS_CSS


# Phase navigation in the header's empty right part, on the full page only (not embedded). On its own a key opens
# the sibling page; inside the unified page (meta-generator/phases_page.py) it asks that page to switch phases.
# Names and step counts match the tower prototype (progress3d.data()).
PHASES = [(0, "TS/SDK literacy", 15), (1, "The manual bounded loop", 21), (2, "Graph RAG through MCP", 18),
          (3, "The workflow graph", 22), (4, "Reliability and evaluation", 21),
          (5, "The live loop and the Agent SDK (Qwen, local)", 21)]
CSS += """
.phnav{display:none}
body:not(.embed) .hdr{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:2rem;align-items:start}
body:not(.embed) .hdr > :not(.phnav){grid-column:1}
body:not(.embed) .phnav{display:flex;flex-direction:column;gap:.4rem;grid-column:2;grid-row:1 / span 3;width:340px;font:500 .62rem var(--mono);
  letter-spacing:.12em;text-transform:uppercase;color:var(--muted);background:var(--paper);border:1px solid var(--rule);padding:.55rem .7rem .6rem;position:relative}
.phnav::before{content:"";position:absolute;left:-1px;top:-1px;width:2px;height:18px;background:var(--accent)}
.phnav .ph-head{display:flex;align-items:center;gap:.5rem}
.phnav .ph-head b{color:var(--ink);font-weight:600;letter-spacing:.16em}
.phnav .ph-head b::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--accent);margin-right:.55em;vertical-align:1px}
.phnav .ph-of{margin-left:auto;font-variant-numeric:tabular-nums}
.phnav .ph-step{display:inline-flex;align-items:center;justify-content:center;width:22px;height:20px;border:1px solid var(--rule);color:var(--ink);text-decoration:none}
.phnav .ph-step:hover{border-color:var(--accent);color:var(--accent)}
.phnav .ph-step[aria-disabled=true]{opacity:.3;pointer-events:none}
.phnav .ph-keys{display:grid;grid-template-columns:repeat(6,1fr);gap:3px}
.phnav .ph-k{display:flex;flex-direction:column;gap:3px;padding:.3rem .35rem .3rem;border:1px solid var(--rule);color:var(--ink);text-decoration:none;min-width:0}
.phnav .ph-k b{font:600 .95rem/1 var(--mono);letter-spacing:0}
.phnav .ph-cap{letter-spacing:.06em;text-transform:none}
.phnav .ph-k small{font:400 .6rem var(--mono);font-variant-numeric:tabular-nums;letter-spacing:.06em;color:var(--muted);text-transform:none;white-space:nowrap}
.phnav .ph-k i{display:block;height:2px;background:var(--rule)}
.phnav .ph-k:hover{border-color:var(--accent)}
.phnav .ph-k:hover b{color:var(--accent)}
.phnav .ph-k.on{background:var(--accent);border-color:var(--accent);color:var(--paper)}
.phnav .ph-k.on small{color:var(--paper);opacity:.75}.phnav .ph-k.on i{background:var(--paper);opacity:.5}
.phnav .ph-name{color:var(--ink);letter-spacing:.06em;text-transform:none;font-size:.7rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
body.jv .phnav{background:var(--paper);border-color:var(--line)}
body.jv .phnav .ph-k.on{color:var(--mark-ink);box-shadow:0 0 10px rgba(157,140,255,.45)}
body.jv .phnav .ph-k.on small,body.jv .phnav .ph-k.on i{color:var(--mark-ink);background:var(--mark-ink)}
body.jv .phnav .ph-k.on small{background:none}
body.in-shell main{padding-bottom:3.6rem}
footer:not(:has(> :not([style*="display:none"]))){border:0;padding:0}   /* only a hidden control left: no stray rule */
@media (max-width:1100px){body:not(.embed) .hdr{grid-template-columns:1fr}body:not(.embed) .phnav{grid-column:1;grid-row:auto;width:auto}}
"""

JS = r"""

function phaseNav(){                       // the phase keys in the header's right part
  const PHS = __PHASES__, m = location.pathname.match(/p(\d)-animated\.html$/), me = m ? +m[1] : -1;
  const hdr = document.querySelector('main > div:first-child');
  if(!hdr || me < 0) return;
  const shell = window.parent !== window;  // inside the unified page: ask it to switch instead of loading a page
  if(shell) document.body.classList.add('in-shell');
  const href = n => 'lab-highlevel-p' + n + '-animated.html';
  const nav = document.createElement('nav');
  nav.className = 'phnav'; nav.setAttribute('aria-label', 'Phases');
  const step = (n, t, l) => '<a class="ph-step" data-ph="' + n + '" href="' + href(n) + '" aria-label="' + l + '"' + (PHS[n] ? '' : ' aria-disabled="true"') + '>' + t + '</a>';
  nav.innerHTML = '<div class="ph-head"><b>Phases</b><span class="ph-cap">steps under each</span><span class="ph-of">P' + me + ' of ' + PHS.length + '</span>' +
    step(me - 1, '‹', 'previous phase') + step(me + 1, '›', 'next phase') + '</div>' +
    '<div class="ph-keys">' + PHS.map(([n, name, k]) => '<a class="ph-k' + (n === me ? ' on' : '') + '" data-ph="' + n + '" href="' + href(n) + '" title="Phase ' + n + ' · ' + name + '"' +
      (n === me ? ' aria-current="page"' : '') + '><b>' + n + '</b><i></i><small>' + k + '</small></a>').join('') + '</div>' +
    '<div class="ph-name">Phase ' + me + ' · ' + PHS[me][1] + '</div>';
  hdr.classList.add('hdr'); hdr.append(nav);
  if(shell) nav.addEventListener('click', e => {
    const a = e.target.closest('[data-ph]');
    if(!a || !PHS[+a.dataset.ph]) return;
    e.preventDefault(); window.parent.postMessage({hermes: 'nav', phase: +a.dataset.ph}, '*');
  });
}
(function(){
  const H = new URLSearchParams(location.hash.slice(1)), E = H.get('embed');
  document.body.classList.toggle('jv', H.get('theme') !== 'light');   // the Jarvis theme by default; #theme=light gives the old look
  if(!E){ phaseNav(); return; }
  document.body.classList.add('embed');
  document.body.dataset.embed = E;
  // scrollIntoView in a frame also scrolls the page around it; scroll this window only
  Element.prototype.scrollIntoView = function(){
    const r = this.getBoundingClientRect();
    if(r.width || r.height) window.scrollBy(0, r.top - 8);
  };
  setView(E.startsWith('vw-') ? E : 'dia');
  const owns = k => !!k && (E === 'dia' ? !!D.info[k] : E.startsWith('vw-') && !D.info[k]);
  document.body.classList.toggle('has-sel', owns(sel));  // a #sel= link selected before this wrapper existed
  const framed = window.parent !== window;
  const post = m => { if(framed) window.parent.postMessage(Object.assign({hermes: 'state', comp: E}, m), '*'); };
  let quiet = false;
  const goEmbed = go;
  go = function(n, fromPlay){ const was = cur; goEmbed(n, fromPlay); if(!quiet && cur !== was) post({step: cur}); };
  window.go = go;
  const selectEmbed = select;
  select = function(k){
    selectEmbed(k);
    document.body.classList.toggle('has-sel', owns(k));
    if(!quiet) post({sel: k || null});
  };
  window.select = select;
  const viewInfoEmbed = viewInfo;
  viewInfo = function(k){ viewInfoEmbed(k); document.body.classList.toggle('has-sel', owns(k)); if(!quiet) post({sel: k}); };
  window.addEventListener('message', e => {
    const m = e.data;
    if(!m || m.hermes !== 'ctl') return;
    quiet = true;
    try {
      if(typeof m.step === 'number' && m.step !== cur) go(m.step);
      if('sel' in m){
        if(!m.sel) select(null);
        else if(D.info[m.sel]) select(m.sel);
        else if(document.querySelector('svg.vw .el[data-vi="' + CSS.escape(m.sel) + '"].on')) viewInfo(m.sel);
      }
      if(m.run && RD.runs[m.run]) playRun(m.run);
    } finally { quiet = false; }
  });
  post({ready: true, step: cur});
})();
"""
JS = JS.replace("__PHASES__", str([list(p) for p in PHASES]).replace("'", '"'))
