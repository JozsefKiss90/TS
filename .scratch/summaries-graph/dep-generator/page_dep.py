"""Build lab-dependency-evolution.html from gen_dep.PHASES. Usage: python3 page_dep.py <out.html>"""
import sys
from collections import Counter
from gen_dep import PHASES, PHASE_LABS, lab_of

SECTIONS = {
    0: ('Phase 0 · TS/SDK literacy',
        'Each Phase 0 lab is one file, and no lab imports another. Labs 02 and 03 import the Anthropic SDK. '
        'Lab 04 imports only Zod. Lab 01 calls <code>fetch</code> and imports nothing.',
        'Lab 01’s <code>mock-server.ts</code> imports only <code>node:</code> modules and is left out.'),
    1: ('Phase 1 · the manual bounded loop',
        'Lab 07 splits the loop into modules around <code>gateway.ts</code>. Five of the eight modules drawn import it, '
        'and each of those imports is type-only. Lab 08 is the first lab that imports code from another lab.',
        'Labs 05 and 06 hold earlier copies of these files. Left out: lab 07’s <code>approval.ts</code>, '
        '<code>issues.ts</code>, <code>model-profile.ts</code>, <code>trace-story.ts</code>, <code>read-trace.ts</code> '
        'and <code>main.ts</code>, and lab 08’s <code>replay.ts</code>.'),
    2: ('Phase 2 · Graph RAG through MCP',
        'Lab 10 makes <code>evidence.ts</code> the module with the most importers. The lab 10 server and the lab 11 '
        'client both import its schema as a value. Lab 11 also imports lab 07’s supervisor and task spec.',
        'Lab 09 imports nothing outside lab 09 and is left out. Also left out: lab 10’s <code>server.ts</code>, '
        '<code>client.ts</code> and fixture scripts, lab 11’s <code>main.ts</code>, and lab 07’s <code>issues.ts</code>.'),
    3: ('Phase 3 · the workflow graph',
        'Lab 12’s <code>workflow-graph.ts</code> has the most importers. Lab 13 adds LangGraph and keeps lab 12’s types. '
        '<code>langgraph-runner</code> imports <code>interpreter</code> as a type only, to reuse the '
        '<code>runGraph</code> signature.',
        'Left out: lab 12’s <code>walker.ts</code>, <code>guards.ts</code>, <code>job-state.ts</code>, '
        '<code>checkpoint.ts</code> and <code>main.ts</code>, lab 13’s <code>dispatch.ts</code> and '
        '<code>graph-for-spec.ts</code>, and lab 07’s <code>trace.ts</code>.'),
    4: ('Phase 4 · reliability and evaluation',
        'Phase 4 adds no port of its own. Lab 16’s <code>seeded-gateway</code> imports lab 07’s fake as a value and '
        'wraps it. Lab 15 imports lab 14’s cost report. Lab 07’s <code>gateway.ts</code> and <code>trace.ts</code> '
        'have the most importers.',
        'Left out: lab 14’s <code>landing.ts</code>, <code>artifact.ts</code> and <code>prices.ts</code>, lab 16’s '
        '<code>trials.ts</code>, <code>golden-task.ts</code> and <code>graders.ts</code>, and lab 12’s '
        '<code>handlers.ts</code>.'),
    5: ('Phase 5 · the live loop and the Agent SDK',
        'Lab 17 adds two modules whose classes implement <code>ModelGateway</code>. Lab 18’s wire proxy imports '
        'lab 17’s OpenAI-compatible gateway. The SDK loop imports lab 16’s <code>NamedLoop</code> type, '
        'but not the gateway.',
        'Left out: lab 17’s <code>gpu-meter.ts</code>, <code>profile.ts</code>, <code>live-main.ts</code> and '
        '<code>verify-server.ts</code>, lab 18’s <code>gateway-server.ts</code> and <code>sdk-settings.ts</code>, '
        'and lab 16’s <code>runner.ts</code>.'),
}

CSS = """*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
:root { --paper:#f5f5f5; --ink:#2d3142; --muted:#4f5d75;
  --sans:'Geist', system-ui, sans-serif; --serif:'Instrument Serif', serif; --mono:'Geist Mono', ui-monospace, monospace; }
body { font-family: var(--sans); background: var(--paper); color: var(--ink); padding: 3rem 2rem; }
.frame { max-width: 1120px; margin: 0 auto; }
.eyebrow { font-family: var(--mono); font-size: .66rem; font-weight: 500; letter-spacing: .18em; text-transform: uppercase; color: var(--muted); margin-bottom: .5rem; }
h1 { font-family: var(--serif); font-weight: 400; font-size: clamp(1.6rem, 2.4vw + .8rem, 2.2rem); letter-spacing: -.02em; line-height: 1.15; margin-bottom: .75rem; }
.lede { max-width: 68ch; line-height: 1.55; margin-bottom: 1.5rem; }
table { border-collapse: collapse; font-size: .85rem; margin-bottom: 2.5rem; }
th, td { text-align: left; padding: .4rem 1.1rem .4rem 0; border-bottom: 1px solid rgba(45,49,66,.12); vertical-align: top; }
th { font-family: var(--mono); font-size: .62rem; font-weight: 500; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
td.n { font-family: var(--mono); text-align: right; }
.tablewrap { overflow-x: auto; }
section { border-top: 1px solid rgba(45,49,66,.12); padding-top: 2rem; margin-bottom: 3rem; }
h2 { font-family: var(--serif); font-weight: 400; font-size: 1.55rem; letter-spacing: -.01em; margin-bottom: .5rem; }
.cap { max-width: 72ch; line-height: 1.55; margin-bottom: .5rem; }
.note { max-width: 72ch; line-height: 1.5; font-size: .9rem; color: var(--muted); font-style: italic; margin-bottom: .5rem; }
code { font-family: var(--mono); font-size: .86em; }
.scroll { overflow-x: auto; margin-top: 1rem; }
.scroll svg { display: block; width: 100%; }
footer { border-top: 1px solid rgba(45,49,66,.12); padding-top: 1.5rem; font-size: .85rem; line-height: 1.6; color: var(--muted); max-width: 80ch; }
footer p + p { margin-top: .6rem; }"""


def main(out):
    diagrams = [f() for f in PHASES]
    rows, secs = [], []
    for g in diagrams:
        lo, hi = PHASE_LABS[g.phase]
        fi = Counter(b for _, b, _ in g.edges)
        top_n = max(fi.values())
        tops = [k for k, v in fi.items() if v == top_n]
        names = ', '.join(f'<code>{g.nodes[k]["name"]}</code> (lab {lab_of(g.nodes[k]["path"]):02d})'
                          if lab_of(g.nodes[k]['path']) else f'<code>{g.nodes[k]["name"]}</code>' for k in tops)
        labs = [lab_of(n['path']) for n in g.nodes.values() if lab_of(n['path'])]
        earlier = sum(1 for l in labs if l < lo)
        rows.append(f'<tr><td>{g.phase}</td><td>{lo:02d}–{hi:02d}</td><td class="n">{len(g.nodes)}</td>'
                    f'<td class="n">{earlier}</td><td>{names}</td><td class="n">{top_n}</td></tr>')
        h2, cap, note = SECTIONS[g.phase]
        secs.append(f'<section>\n  <p class="eyebrow">Labs {lo:02d}–{hi:02d}</p>\n  <h2>{h2}</h2>\n'
                    f'  <p class="cap">{cap}</p>\n  <p class="note">{note}</p>\n'
                    f'  <div class="scroll">\n{g.render()}\n</div>\n</section>')
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hermes lab modules, phase 0 to phase 5 · dependency graphs</title>
<meta name="claude:search" content="Six ranked dependency graphs showing which TypeScript modules of a teaching lab import which, phase by phase. Each node shows how many drawn modules import it, and dashed arrows mark type-only imports. Also called an import graph or module dependency map.">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">Dependency graph · Hermes SDK lab · phases 0–5</p>
<h1>Which lab modules import which, phase 0 to phase 5</h1>
<p class="lede">An arrow points from a module to a module it imports. From lab 08 on, labs import earlier labs’ code instead of copying it. Lab 07’s <code>gateway.ts</code> has 23 importers in labs 07–18, and every one imports it as a type only. That file holds only types, so TypeScript erases it from the compiled JavaScript. No lab has an import cycle.</p>
<div class="tablewrap"><table>
<thead><tr><th>Phase</th><th>Labs</th><th>Modules drawn</th><th>From earlier phases</th><th>Most imported</th><th>Importers drawn</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div>
{chr(10).join(secs)}
<footer>
<p><strong>Sources.</strong> Edges come from the <code>import</code> and <code>export … from</code> statements in <code>hermes-sdk-lab/*/src</code> at commit <code>c30abd1</code>. Test files and <code>node:</code> modules are left out. The summaries graph at <code>.scratch/summaries-graph/graphify-out/graph.json</code> records no imports, so it could not supply these edges. The modules drawn are the ones that hold the classes in the companion page, <em>How the lab classes grow, phase 0 to phase 5</em>.</p>
<p><strong>Reading a node.</strong> The name is the file name without <code>.ts</code>. The line under it names the module’s main export. The tag gives the lab folder. The badge counts importers among the modules drawn, so a module can have more importers in the code. An import is drawn dashed when every import between the two files is type-only.</p>
<p><strong>Size limit.</strong> Each graph keeps to at most 9 modules and 14 arrows. Each section names the modules left out. Every import between two drawn modules is drawn. A script checked each arrow against the import statements.</p>
<p><strong>Versions.</strong> <code>@anthropic-ai/sdk</code> 0.113.0, <code>zod</code> 4.4.3, <code>@langchain/langgraph</code> 1.4.21, <code>@qwen-code/sdk</code> 0.1.56.</p>
</footer>
</div>
</body>
</html>
"""
    open(out, 'w').write(page)


if __name__ == '__main__':
    main(sys.argv[1])
