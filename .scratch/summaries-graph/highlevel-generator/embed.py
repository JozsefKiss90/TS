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

JS = r"""
(function(){
  const E = new URLSearchParams(location.hash.slice(1)).get('embed');
  if(!E) return;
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
