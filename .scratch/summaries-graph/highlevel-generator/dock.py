"""Terminal dock for the animated phase pages: replays recorded lab runs under the diagram.

Input: a recording written by recorder/record_pN.py (runs with timestamped lines).
Nothing here invents output. Each line shown is a line the recorder captured, at its
recorded time. Where the page quotes a lesson-map number that the recording does not
reproduce, a DIFF entry states both; the recorded value is extracted from the recording
by a pattern, never typed in, and the build fails if the pattern finds nothing.

Used by animated_p0.py and animated_p1.py (page assembly only; P0.JS/P0.CSS and P1.JS/P1.CSS
stay dock-free because later phases import them).
"""
import json
import re
from pathlib import Path

SANDBOX = re.compile(r"/\S*?/lab-sandbox(?:-p\d+)?(?=/|\b)")   # record_p0 used lab-sandbox-p0
REPOCOPY = re.compile(r"/\S*?/rec-p\d+/(?=docs/)")   # record_p4's copy of the repo's docs/, shown repo-relative


def load(path):
    return json.loads(Path(path).read_text())


def _clean(text):
    return SANDBOX.sub("hermes-sdk-lab", REPOCOPY.sub("", text))


def _needle(text):
    return re.compile(r"(?<![\w.])" + re.escape(text) + r"(?![\w])")


def _label(run):
    for ln in run["lines"]:
        m = re.match(r"^=== (.+?) ===$", ln["text"].strip())
        if ln["src"] == "client" and m:
            lab = run["lab"].split("-")[0]
            extra = f" · answer {run['answer']}" if run.get("answer") else ""
            return f"{lab} · {_clean(m.group(1))}{extra}"
    extra = " · tampered copy" if run.get("prep") else ""
    return f"{run['lab'].split('-')[0]} · {run['cmd']}{extra}"


def resolve_diffs(rec, diffs, page_html):
    """Each diff: step, run, what, lesson, src, map, pattern, pick ('first'|'last'), fmt, needle,
    and optionally ref=(run, pattern): a second recorded value, from another run, passed to fmt as {1},
    with that run's first step as {2}.
    A timing diff sets since=[start, ...] instead: each start is "client" (the client's start time)
    or a pattern for a line; fmt gets, per start, the seconds from it to the first line `pattern` matches.
    Returns the diffs with the recorded value filled in from the recording."""
    runs = {r["id"]: r for r in rec["runs"]}
    out = []
    for d in diffs:
        assert d["needle"] in page_html, f"diff needle not on the page any more: {d['needle']!r}"
        run = runs[d["run"]]
        assert d["step"] in run["steps"], f"{d['run']} is not recorded for step {d['step']}"
        if d.get("since"):
            ends = [ln["t_ms"] for ln in run["lines"] if re.search(d["pattern"], ln["text"])]
            assert ends, f"pattern found nothing in {d['run']}: {d['pattern']}"
            args = []
            for st in d["since"]:
                t0 = run["client_start_ms"] if st == "client" else \
                    next((ln["t_ms"] for ln in run["lines"] if re.search(st, ln["text"])), None)
                assert t0 is not None, f"start pattern found nothing in {d['run']}: {st}"
                args.append(f"{(ends[0] - t0) / 1000:.2f}")
        else:
            hits = [m.group(1) for ln in run["lines"] for m in [re.search(d["pattern"], ln["text"])] if m]
            assert hits, f"pattern found nothing in {d['run']}: {d['pattern']}"
            args = [hits[-1] if d.get("pick") == "last" else hits[0]]
        if d.get("ref"):
            rrun, rpat = d["ref"]
            rhits = [m.group(1) for ln in runs[rrun]["lines"] for m in [re.search(rpat, ln["text"])] if m]
            assert rhits, f"ref pattern found nothing in {rrun}: {rpat}"
            args += [rhits[0], min(runs[rrun]["steps"])]
        rec_val = d.get("fmt", "{}").format(*args)
        assert rec_val not in d["lesson"], f"{d['run']}: recording now matches the lesson ({rec_val}); drop the diff"
        out.append(dict(step=d["step"], run=d["run"], what=d["what"], lesson=d["lesson"], src=d["src"],
                        map=d["map"], recorded=rec_val, pattern=d["pattern"]))
    # every lesson value the recorder could not find must be explained by a diff
    for r in rec["runs"]:
        for e in r["expect"]:
            if not e["found"]:
                assert any(d["run"] == r["id"] and e["text"] in d["lesson"] for d in diffs), \
                    f"{r['id']}: lesson value {e['text']!r} is missing from the recording and no diff states it"
    return out


def blob(rec, n_steps, diffs, labels=None):
    """labels: optional run id -> button label, for runs that share one command (edited copies)."""
    runs, bystep = {}, {str(i): [] for i in range(1, n_steps + 1)}
    for r in rec["runs"]:
        found = [e["text"] for e in r["expect"] if e["found"]]
        dpat = [re.compile(d["pattern"]) for d in diffs if d["run"] == r["id"]]
        lines = []
        for ln in r["lines"]:
            text = _clean(ln["text"])
            mark = "diff" if any(p.search(text) for p in dpat) else \
                   "hit" if any(_needle(f).search(text) for f in found) else ""
            lines.append([ln["t_ms"], ln["src"], text, mark, 1 if ln.get("prompt") else 0])
        runs[r["id"]] = dict(id=r["id"], label=labels[r["id"]] if labels else _label(r), lab=r["lab"], cmd=r["cmd"], mock=r["mock"],
                             start=r.get("client_start_ms", 0), dur=r["duration_ms"], exit=r["exit"],
                             lines=lines, prep=r.get("prep"))
        for s in r["steps"]:
            bystep[str(s)].append(r["id"])
    m = rec["meta"]
    meta = dict(date=m["recorded_at"][:10], node=m["node"], pnpm=m["pnpm"], head=m["git_head"], port=m["mock_port"])
    return dict(runs=runs, bystep=bystep, diffs=diffs, meta=meta)


HTML = """<section class="dock" id="dock">
<div class="dock-head"><p class="eyebrow">Recorded run</p><div class="dock-runs" id="dock-runs"></div>
<button id="dock-replay" title="replay this run">↺ replay</button><span class="dock-meta" id="dock-meta"></span></div>
<div class="dock-diffs" id="dock-diffs"></div>
<div class="dock-tms">
<div class="tm srv"><div class="bar"><span class="dot"></span><span class="t" id="tm-srv-t">mock server</span></div><pre id="tm-srv"></pre></div>
<div class="tm cli"><div class="bar"><span class="dot"></span><span class="t" id="tm-cli-t">lab client</span><span class="clock" id="tm-clock"></span></div><pre id="tm-cli"></pre></div>
</div>
</section>"""

CSS = """
.dock{border:1px solid var(--rule);border-radius:8px;background:#fff;display:flex;flex-direction:column;gap:.5rem;padding:.6rem .7rem}
.dock.closed .dock-tms,.dock.closed .dock-diffs,.dock.closed #dock-replay{display:none}
.dock.closed{background:transparent;border-style:dashed}
.dock-head{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap}
.dock-runs{display:flex;gap:.35rem;flex-wrap:wrap}
.dock-runs button,#dock-replay{font:500 .7rem var(--mono);border:1px solid rgba(45,49,66,.25);background:#fff;color:var(--ink);border-radius:4px;padding:.25rem .55rem;cursor:pointer}
.dock-runs button.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.dock-meta{font:400 .66rem var(--mono);color:var(--muted);margin-left:auto}
.dock-closed-msg{font:400 .72rem var(--mono);color:var(--muted)}
.dock-diffs:empty{display:none}
.dock-diffs{font-size:.8rem;line-height:1.5;border-left:3px solid var(--accent);background:rgba(191,69,32,.05);padding:.4rem .6rem}
.dock-diffs b{font-weight:600}
.dock-diffs .rv{font-family:var(--mono);background:rgba(191,69,32,.14);padding:0 .25rem;border-radius:2px}
.dock-diffs .lv{font-family:var(--mono)}
.dock-diffs button.dl{all:unset;cursor:pointer;color:var(--link);font:500 .74rem var(--mono)}
.dock-diffs button.dl:hover{text-decoration:underline}
.dock-runs .ne{color:var(--accent);margin-left:.4em}
.dock-runs button.on .ne{color:#ffb59c}
.dock-tms{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:.6rem;height:230px}
.tm{background:#1e1f22;color:#d6d6d6;border-radius:6px;display:flex;flex-direction:column;min-height:0;overflow:hidden;font:11.5px/1.5 var(--mono)}
.tm .bar{display:flex;align-items:center;gap:6px;padding:4px 8px;background:#2b2d31;color:#aaa;font-size:10.5px}
.tm .dot{width:8px;height:8px;border-radius:50%}
.tm.srv .dot{background:#7fb2ff}.tm.cli .dot{background:#9be39b}
.tm .bar .t{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tm .clock{color:#888}
.tm pre{flex:1;overflow:auto;padding:6px 10px;white-space:pre-wrap;word-break:break-word;margin:0;font:inherit}
.tm pre div{min-height:1.5em}
.tm .cwd{color:#888}.tm .cmd{color:#fff}.tm .cmd::before{content:"$ ";color:#9be39b}
.tm .idle{color:#777;font-style:italic}
.tm .hit{background:rgba(255,233,168,.16);box-shadow:inset 2px 0 #e8c75a}
.tm .diff{background:rgba(255,143,143,.16);box-shadow:inset 2px 0 #ff8f8f}
.tm .in{color:#1e1f22;background:#ffe9a8;padding:0 .3em;border-radius:2px;font-weight:600}
.tm .who{color:#e8c75a;font-size:10px;margin-left:.6em}
.tm .end{color:#888;border-top:1px dashed #444;margin-top:.3em;padding-top:.2em}
.ticks button.rec{position:relative}
.ticks button.rec::after{content:"";position:absolute;right:2px;top:2px;width:4px;height:4px;border-radius:50%;background:#2a8a2a}"""

JS = r"""
/* ---- terminal dock: replays recorded runs; every line was captured by the recorder ---- */
const RD = JSON.parse(document.getElementById('dockdata').textContent);
let dockTimers = [], dockRun = null;
function dockClear(){ dockTimers.forEach(clearTimeout); dockTimers = []; }
function tmLine(pre, cls, html){ const d = document.createElement('div'); if(cls) d.className = cls; d.innerHTML = html || '&nbsp;'; pre.appendChild(d); pre.scrollTop = pre.scrollHeight; return d; }
function playRun(id){
  dockClear(); dockRun = id;
  const r = RD.runs[id], srv = $('#tm-srv'), cli = $('#tm-cli');
  $$('#dock-runs button').forEach(b => b.classList.toggle('on', b.dataset.run === id));
  srv.innerHTML = ''; cli.innerHTML = '';
  $('#tm-srv-t').textContent = r.mock ? `mock server · port ${RD.meta.port}` : 'mock server · not started';
  $('#tm-cli-t').textContent = `lab client · ${r.lab}`;
  if(r.mock){ tmLine(srv, 'cwd', esc('~/hermes-sdk-lab/' + r.lab)); tmLine(srv, 'cmd', esc(`PORT=${RD.meta.port} pnpm mock`)); }
  else tmLine(srv, 'idle', 'nothing listening · this run starts no server');
  tmLine(cli, 'cwd', esc('~/hermes-sdk-lab/' + r.lab));
  if(r.prep) tmLine(cli, 'idle', esc('# in a copy of the lab: ' + r.prep));
  const t0 = performance.now();
  dockTimers.push(setTimeout(() => tmLine(cli, 'cmd', esc((r.mock ? `ANTHROPIC_BASE_URL=http://localhost:${RD.meta.port} ` : '') + r.cmd)), r.start));
  let lastPrompt = null;
  r.lines.forEach(([t, src, text, mark, prompt]) => dockTimers.push(setTimeout(() => {
    if(src === 'stdin'){
      if(lastPrompt) lastPrompt.insertAdjacentHTML('beforeend', `<span class="in">${esc(text)}</span><span class="who">operator typed this</span>`);
      else tmLine(cli, '', `<span class="in">${esc(text)}</span><span class="who">operator</span>`);
      return;
    }
    const d = tmLine(src === 'mock' ? srv : cli, mark, esc(text));
    if(prompt) lastPrompt = d;
  }, t)));
  dockTimers.push(setTimeout(() => tmLine(cli, 'end', esc(`exit ${r.exit} · ${r.dur} ms from start` + (r.mock ? ', mock start-up included' : ''))), r.dur));
  const tick = () => { const ms = Math.min(r.dur, performance.now() - t0); $('#tm-clock').textContent = `${(ms / 1000).toFixed(1)} s`; if(ms < r.dur) dockTimers.push(setTimeout(tick, 100)); };
  tick();
}
function dockStep(n){
  const ids = RD.bystep[n] || [], dock = $('#dock');
  dock.classList.toggle('closed', !ids.length);
  const withRuns = Object.keys(RD.bystep).filter(k => RD.bystep[k].length).join(', ');
  $('#dock-runs').innerHTML = ids.length
    ? ids.map(id => `<button data-run="${id}" title="${esc(RD.runs[id].cmd)}">${esc(RD.runs[id].label)}${RD.diffs.some(d => d.run === id && d.step === n) ? '<span class="ne">≠ lesson</span>' : ''}</button>`).join('')
    : `<span class="dock-closed-msg">No recorded run at this step. Steps with a run: ${withRuns}.</span>`;
  const ds = RD.diffs.filter(d => d.step === n);
  $('#dock-diffs').innerHTML = ds.map(d =>
    `<div><b>${esc(d.what)}</b>, run <button class="dl" data-run="${d.run}">${esc(RD.runs[d.run].label)}</button>. Recorded on ${RD.meta.date}: <span class="rv">${esc(d.recorded)}</span>. ` +
    `<a href="${d.map}" target="_blank">Lesson ${d.src} map</a>: <span class="lv">${esc(d.lesson)}</span>. The diagram keeps the lesson's number.</div>`).join('');
  $$('#dock-runs button, #dock-diffs button.dl').forEach(b => b.onclick = () => playRun(b.dataset.run));
  $('#dock-meta').textContent = ids.length ? `recorded ${RD.meta.date} · node ${RD.meta.node} · commit ${RD.meta.head}` : '';
  dockClear();
  if(ids.length) playRun(ids[0]); else { dockRun = null; $('#tm-srv').innerHTML = ''; $('#tm-cli').innerHTML = ''; }
}
$('#dock-replay').onclick = () => dockRun && playRun(dockRun);
$$('#ticks button').forEach((b, i) => b.classList.toggle('rec', (RD.bystep[i + 1] || []).length > 0));
/* go() and play() now drive the dock; autoplay waits for the first run at a step to finish */
const goBase = go;
go = function(n, fromPlay){ goBase(n, fromPlay); dockStep(cur); };
window.go = go;
function stepDelay(n){ const ids = RD.bystep[n] || []; return Math.max(4200, ...ids.slice(0, 1).map(id => RD.runs[id].dur + 1800)); }
function playNext(){ if(cur >= N){ stop(); return; } go(cur + 1, true); timer = setTimeout(playNext, stepDelay(cur)); }
play = function(){
  if(timer){ stop(); return; }
  if(cur >= N) go(0, true);
  $('#play').textContent = '❚❚ pause';
  go(cur + 1, true); timer = setTimeout(playNext, stepDelay(cur));
};
$('#play').onclick = play;
dockStep(cur);
if(H.get('run') && RD.runs[H.get('run')]) playRun(H.get('run'));
"""


def data_tag(data):
    js_data = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" id="dockdata">{js_data}</script>'
