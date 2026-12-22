"""PROTOTYPE, throwaway: the six animated phase pages as one page.

The page fills the window with one phase page at a time. Each phase page keeps its own header, and the phase
keys in that header's right part (highlevel-generator/embed.py, phaseNav) switch phases here instead of loading
a new page. A phase page is loaded on its first visit and then kept, so its step and selection survive a switch.
Address: #phase=N. Two icons at the bottom left toggle between this page and the tower prototype
(prototype-tower-panes.html); tower_panes.py uses the same TOGGLE markup.

Output: ../lab-highlevel-phases.html
Usage: python3 phases_page.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "lab-highlevel-phases.html"
TOWER, PHASES = "prototype-tower-panes.html", "lab-highlevel-phases.html"

ICON_TOWER = ('<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 2.2 14 4.8 8 7.4 2 4.8Z'
              'M2 8.2 8 10.8 14 8.2M2 11.4 8 14 14 11.4" fill="none" stroke="currentColor" stroke-width="1.3" '
              'stroke-linejoin="round"/></svg>')
ICON_PHASES = ('<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">' +
               "".join(f'<rect x="{1.5 + 4.8 * c:.1f}" y="{3.5 + 4.8 * r:.1f}" width="3.6" height="3.6" fill="none" '
                       f'stroke="currentColor" stroke-width="1.2"/>' for r in range(2) for c in range(3)) + '</svg>')

# The toggle: two square keys, fixed at the bottom left, the current page's key filled violet.
TOGGLE_CSS = """
.pg-toggle{position:fixed;left:12px;bottom:12px;z-index:50;display:flex;background:rgba(4,7,11,.82);border:1px solid #2B2746;
  box-shadow:0 0 0 1px rgba(8,7,14,.6)}
.pg-toggle a{display:flex;align-items:center;justify-content:center;width:32px;height:30px;color:#8F8AAD;text-decoration:none;
  transition:color 160ms,background-color 160ms}
.pg-toggle svg{display:block;width:16px;height:16px;flex:none}
.pg-toggle a+a{border-left:1px solid #2B2746}
.pg-toggle a:hover{color:#9D8CFF}
.pg-toggle a[aria-current=page]{background:#9D8CFF;color:#0D0A1F}
.pg-toggle a:focus-visible{outline:2px solid #9D8CFF;outline-offset:2px}
"""


def toggle(here):
    """The toggle markup; here is 'tower' or 'phases'. Its hrefs are set again by the page's script."""
    cur = lambda k: ' aria-current="page"' if k == here else ""
    return (f'<nav class="pg-toggle" aria-label="Switch page">'
            f'<a id="to-tower" href="{TOWER}" title="Course tower"{cur("tower")}>{ICON_TOWER}</a>'
            f'<a id="to-phases" href="{PHASES}" title="Phase pages, one at a time"{cur("phases")}>{ICON_PHASES}</a></nav>')


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#08070E;overflow:hidden}
.ph-frame{position:fixed;inset:0;width:100%;height:100%;border:0;display:none;background:#08070E}
.ph-frame.on{display:block}
""" + TOGGLE_CSS

JS = r"""
const frames = {}, N = 6;
let cur = null;
function show(n) {
  n = Math.max(0, Math.min(N - 1, n | 0));
  if (!frames[n]) {                           // loaded on first visit, then kept
    const f = document.createElement('iframe');
    f.className = 'ph-frame'; f.title = 'Phase ' + n; f.src = 'lab-highlevel-p' + n + '-animated.html';
    document.body.prepend(f); frames[n] = f;
  }
  for (const k in frames) frames[k].classList.toggle('on', +k === n);
  cur = n;
  history.replaceState(null, '', '#phase=' + n);
  document.getElementById('to-tower').href = 'prototype-tower-panes.html#open=' + n;   // the tower opens on this phase
  frames[n].focus();
}
window.addEventListener('message', e => {
  const m = e.data;
  if (m && m.hermes === 'nav' && typeof m.phase === 'number') show(m.phase);
});
window.addEventListener('hashchange', () => { const p = new URLSearchParams(location.hash.slice(1)).get('phase'); if (p !== null && +p !== cur) show(+p); });
show(+(new URLSearchParams(location.hash.slice(1)).get('phase') || 0));
"""


def build():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PROTOTYPE · Hermes lab phases 0-5</title>
<style>{CSS}</style>
</head>
<body>
{toggle("phases")}
<script>{JS}</script>
</body>
</html>
"""


def main():
    OUT.write_text(build())
    print("written", OUT)


if __name__ == "__main__":
    main()
