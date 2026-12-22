"""Wiki notes rendered into the phase pages, so a term or lesson-map link opens in the side panel.

build_notes(seeds) reads each seed note from wiki/, renders it to HTML, and follows its
[[wikilinks]] until every linked note is included. A wikilink that names no note fails the build.
The note text is not changed: the renderer only turns Markdown into HTML.
"""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

import yaml

import links

ROOT = Path(__file__).resolve().parents[3]
FIELDS = ["aliases", "lesson", "phase", "category", "status"]
OBSIDIAN = "obsidian://open?vault=TS&amp;file="   # the vault is the repo root, named TS


def _split(text):
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body
    return {}, text


def _field(v):
    if isinstance(v, list):
        return ", ".join(_field(x) for x in v)
    if isinstance(v, bool):
        return str(v).lower()
    return "" if v is None else str(v)


DV = re.compile(r"""^TABLE\s+(?P<cols>.+?)\s*\n\s*FROM\s+"(?P<src>[^"]+)"\s*\n"""
                r"""\s*WHERE\s+(?P<where>.+?)\s*\n\s*SORT\s+(?P<sort>.+?)\s*$""", re.S)


def _dataview(query, ctx):
    """The one DataView shape the wiki uses: TABLE cols FROM "folder" WHERE a = "x" AND ... SORT k ASC, ..."""
    m = DV.match(query.strip())
    assert m, f"wiki/{ctx.nid}.md: dataview query the build cannot run:\n{query}"
    cols = []
    for c in m["cols"].split(","):
        cm = re.fullmatch(r"\s*(\w+)(?:\s+AS\s+(\w+))?\s*", c)
        assert cm, f"wiki/{ctx.nid}.md: dataview column the build cannot run: {c!r}"
        cols.append((cm[1], cm[2] or cm[1]))
    conds = []
    for w in re.split(r"\s+AND\s+", m["where"]):
        wm = re.fullmatch(r'(\w+)\s*=\s*"([^"]*)"', w.strip())
        assert wm, f"wiki/{ctx.nid}.md: dataview condition the build cannot run: {w!r}"
        conds.append((wm[1], wm[2]))
    keys = []
    for k in m["sort"].split(","):
        km = re.fullmatch(r"\s*(\w+)(?:\s+(ASC|DESC))?\s*", k)
        assert km, f"wiki/{ctx.nid}.md: dataview sort the build cannot run: {k!r}"
        keys.append((km[1], km[2] == "DESC"))
    folder = ctx.root / m["src"]
    rows = []
    for f in sorted(folder.glob("*.md")):
        fm, _ = _split(f.read_text())
        if all(_field(fm.get(k)) == v for k, v in conds):
            rows.append((str(f.relative_to(ctx.root / "wiki").with_suffix("")), f.stem, fm))
    for k, desc in reversed(keys):
        rows.sort(key=lambda r: (r[2].get(k) is None, _field(r[2].get(k)).lower()), reverse=desc)
    th = "<th>File</th>" + "".join(f"<th>{escape(label)}</th>" for _, label in cols)
    trs = []
    for nid, stem, fm in rows:
        ctx.links.append(nid)
        tds = "".join(f"<td>{escape(_field(fm.get(k)))}</td>" for k, _ in cols)
        trs.append(f'<tr><td><a class="wl" data-note="{nid}">{escape(stem)}</a></td>{tds}</tr>')
    return f'<div class="scroll"><table><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def _index(root):
    """Obsidian resolves [[name]] by file name anywhere in the vault; wiki/ holds every target."""
    wiki = root / "wiki"
    return {p.stem: str(p.relative_to(wiki).with_suffix("")) for p in sorted(wiki.rglob("*.md"))}


WIKILINK = re.compile(r"\[\[([^\]|#\\]+)(?:#([^\]|\\]*))?(?:\\?\|([^\]]+))?\]\]")


class _Ctx:
    def __init__(self, nid, root, index, rel, mode=links.MODE):
        self.nid, self.root, self.index, self.rel, self.mode, self.links = nid, root, index, rel, mode, []

    def wikilink(self, m):
        name, heading, text = m.group(1).strip(), (m.group(2) or "").strip(), (m.group(3) or m.group(1)).strip()
        target = self.index.get(Path(name).name)
        assert target, f"wiki/{self.nid}.md: [[{name}]] names no note in wiki/"
        self.links.append(target)
        h = f' data-heading="{heading}"' if heading else ""
        return f'<a class="wl" data-note="{target}"{h}>{text}</a>'

    def mdlink(self, m):
        text, url = m.group(1), m.group(2).replace('"', "&quot;")
        if re.match(r"^[a-z][a-z0-9+.-]*:", url) or url.startswith("#"):
            return f'<a href="{url}" target="_blank">{text}</a>'
        path, _, frag = url.partition("#")
        target = (self.root / "wiki" / self.nid).parent.joinpath(path).resolve()
        rel = target.relative_to(self.root.resolve()) if target.is_relative_to(self.root.resolve()) else None
        if rel and rel.parts[0] == "wiki" and rel.suffix == ".md":
            nid = str(rel.relative_to("wiki").with_suffix(""))
            assert nid in self.index.values(), f"wiki/{self.nid}.md: link to {url} names no note"
            self.links.append(nid)
            return f'<a class="wl" data-note="{nid}">{text}</a>'
        if rel and rel.suffix == ".md" and self.mode == "local":
            # A repo Markdown file outside wiki/ (ROADMAP.md, docs/...): the browser would show its
            # source, so it opens in Obsidian, whose vault is the repo root. A published page has
            # no vault, so there it falls through to GitHub, which renders Markdown.
            return f'<a href="{OBSIDIAN}{quote(str(rel.with_suffix("")), safe="")}" target="_blank">{text}</a>'
        href = links.repo_href(str(rel), mode=self.mode, rel=self.rel) + (f"#{frag}" if frag else "") if rel else url
        return f'<a href="{href}" target="_blank">{text}</a>'

    def fence(self, lang, code):
        if lang == "dataview":
            return _dataview(code, self)
        if lang == "mermaid":
            return f'<pre class="mermaid">{escape(code, quote=False)}</pre>'
        return f'<pre class="code"><code>{escape(code, quote=False)}</code></pre>'


def _inline(s, ctx):
    """Code spans become placeholders first, so [[...]] and ** inside backticks stay literal
    while bold and links may still span them."""
    spans = []

    def hold(m):
        spans.append(f"<code>{escape(m.group(1), quote=False)}</code>")
        return f"\x00{len(spans) - 1}\x00"
    s = _inline_text(re.sub(r"`([^`]*)`", hold, s), ctx)
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], s)


def _inline_text(s, ctx):
    s = escape(s, quote=False)
    s = WIKILINK.sub(ctx.wikilink, s).replace("\\|", "|")
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", ctx.mdlink, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])", r"<em>\1</em>", s)
    return s


BLOCK_START = re.compile(r"^(```|#{1,6}\s|>|\||\s*(?:[-*+]|\d+\.)\s|(?:---|\*\*\*)\s*$)")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+\.)\s+(.*)$")


def _render(body, ctx):
    lines, out, i = body.split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            lang, j = line[3:].strip(), i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            assert j < len(lines), f"wiki/{ctx.nid}.md: unclosed code fence"
            out.append(ctx.fence(lang, "\n".join(lines[i + 1:j])))
            i = j + 1
        elif m := re.match(r"^(#{1,6})\s+(.*)$", line):
            n = len(m.group(1))
            out.append(f"<h{n}>{_inline(m.group(2).strip(), ctx)}</h{n}>")
            i += 1
        elif re.match(r"^(---|\*\*\*)\s*$", line):
            out.append("<hr>")
            i += 1
        elif line.startswith(">"):
            j = i
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            inner = "\n".join(re.sub(r"^>\s?", "", x) for x in lines[i:j])
            out.append(f"<blockquote>{_render(inner, ctx)}</blockquote>")
            i = j
        elif line.startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out.append(_table(lines[i:j], ctx))
            i = j
        elif LIST_ITEM.match(line):
            j = i + 1
            while j < len(lines) and (LIST_ITEM.match(lines[j]) or
                                      (lines[j].startswith((" ", "\t")) and lines[j].strip())):
                j += 1
            out.append(_list(lines[i:j], ctx))
            i = j
        else:
            j = i + 1
            while j < len(lines) and lines[j].strip() and not BLOCK_START.match(lines[j]):
                j += 1
            out.append(f"<p>{_inline(' '.join(x.strip() for x in lines[i:j]), ctx)}</p>")
            i = j
    return "".join(out)


def _cells(row):
    """Split on unescaped pipes; an escaped pipe stays, as in [[note\\|label]]."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", row.strip().strip("|"))]


def _table(rows, ctx):
    head, body = rows[0], rows[1:]
    if body and re.match(r"^\|?[\s:|-]+\|?$", body[0]):
        body = body[1:]
    th = "".join(f"<th>{_inline(c, ctx)}</th>" for c in _cells(head))
    trs = "".join("<tr>" + "".join(f"<td>{_inline(c, ctx)}</td>" for c in _cells(r)) + "</tr>" for r in body)
    return f'<div class="scroll"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def _list(lines, ctx):
    """Items at the first line's indent; deeper lines belong to the item above them."""
    base = len(LIST_ITEM.match(lines[0]).group(1))
    tag = "ol" if LIST_ITEM.match(lines[0]).group(2)[0].isdigit() else "ul"
    items = []
    for line in lines:
        m = LIST_ITEM.match(line)
        if m and len(m.group(1)) <= base:
            items.append([m.group(3), []])
        elif m:
            items[-1][1].append(line)
        else:
            items[-1][0] += " " + line.strip()
    lis = []
    for text, sub in items:
        lis.append(f"<li>{_inline(text, ctx)}{_list(sub, ctx) if sub else ''}</li>")
    return f"<{tag}>{''.join(lis)}</{tag}>"


def _note(nid, root, index, rel, mode):
    path = f"wiki/{nid}.md"
    fm, body = _split((root / path).read_text())
    title = fm.get("term") or fm.get("title") or Path(nid).name
    fields = [[k, _field(fm[k])] for k in FIELDS if fm.get(k) not in (None, "", [])]
    ctx = _Ctx(nid, root, index, rel, mode)
    html = _render(body, ctx)
    return dict(id=nid, title=str(title), path=path, fields=fields, html=html), ctx.links


def build_notes(seeds, root=ROOT, rel="../../", mode=links.MODE):
    index, notes, todo = _index(root), {}, list(seeds)
    while todo:
        nid = todo.pop()
        if nid in notes:
            continue
        notes[nid], found = _note(nid, root, index, rel, mode)
        todo += found
    return notes


# ------------------------------------------------------------------ page side
# Every page embeds every term note and lesson map, plus the notes they link to. One term already
# reaches 158 of the wiki's 165 notes, so a per-page subset would save almost nothing.
MERMAID_VERSION = "11.16.0"   # the vendored assets/vendor/mermaid.min.js; the CDN copy is the same build


def all_seeds(root=ROOT):
    return [n for n in _index(root).values() if n.startswith(("terms/", "lessons/"))]


_TAG = {}


def data_tag(root=ROOT, rel="../../"):
    """The notes as one JSON script tag, built once per process."""
    if rel not in _TAG:
        notes = build_notes(all_seeds(root), root=root, rel=rel)
        blob = json.dumps(notes, ensure_ascii=False, sort_keys=True).replace("</", "<\\/")
        _TAG[rel] = f'<script type="application/json" id="wiki-notes">{blob}</script>'
    return _TAG[rel]


LINKMODE = ('<div class="linkmode">wiki links open <select id="linkmode">'
            '<option value="page">beside the diagram</option>'
            '<option value="obsidian">in Obsidian (vault TS)</option></select></div>')
if links.MODE != "local":   # a site visitor has no vault; the page script still reads the select, so hide it
    LINKMODE = LINKMODE.replace('<div class="linkmode">', '<div class="linkmode" style="display:none">')

CSS = """
.note{font-size:.86rem;line-height:1.55}
.note h1{font:400 1.3rem/1.2 var(--serif);margin:.15rem 0 .5rem}
.note h2{font:400 1.1rem/1.25 var(--serif);margin:1rem 0 .4rem}
.note h3,.note h4{font:600 .82rem var(--sans);margin:.9rem 0 .35rem;text-transform:none;letter-spacing:0;color:var(--ink)}
.note p,.note li{font-size:.84rem;line-height:1.55}
.note p{margin-bottom:.55rem}
.note ul,.note ol{padding-left:1.2rem;margin-bottom:.55rem}
.note li{margin:.15rem 0}
.note blockquote{border-left:2px solid var(--rule);padding-left:.7rem;color:var(--soft);margin:.5rem 0}
.note hr{border:none;border-top:1px solid var(--rule);margin:.8rem 0}
.note .scroll{overflow-x:auto;margin:.5rem 0}
.note table{border-collapse:collapse;font-size:.76rem;line-height:1.4}
.note th,.note td{border-bottom:1px solid var(--rule);padding:.25rem .4rem;text-align:left;vertical-align:top}
.note th{font-weight:600}
.note pre{font:400 .72rem/1.45 var(--mono);background:#fff;border:1px solid var(--rule);border-radius:4px;padding:.5rem;overflow-x:auto;margin:.5rem 0}
.note pre.mermaid{background:#fff;text-align:center}
.note pre.mermaid[data-processed]{border-color:transparent}
.nf{display:grid;grid-template-columns:auto 1fr;gap:.1rem .7rem;font:400 .7rem var(--mono);color:var(--muted);margin:.2rem 0 .8rem}
.nf dt{color:var(--soft)}
.nf dd{color:var(--ink)}
.notenav{display:flex;gap:1rem;flex-wrap:wrap}
.notesrc{font:400 .66rem var(--mono);color:var(--muted);margin-top:1rem}"""


def js(rel="../../", mode=links.MODE):
    """Appended to the page script. wikiA() draws the term, map and glossary anchors, and
    openNote() draws a note in #top with a route back."""
    return r"""
const WIKI = JSON.parse(document.getElementById('wiki-notes').textContent);
let noteTrail = [];
function obsURL(path){ return 'obsidian://open?vault=TS&file=' + encodeURIComponent(path); }
function wikiA(obs, text, title){
  const id = obs.replace(/^wiki\//, '');
  const t = title ? ` title="${title}"` : '';
  if(linkMode === 'obsidian') return `<a href="${obsURL(obs)}"${t}>${text}</a>`;
  return `<a href="#" class="wl" data-note="${id}"${t}>${text}</a>`;
}
function openNote(id, deeper, heading){
  if(!WIKI[id]) return;
  noteTrail = deeper ? noteTrail.concat(id) : [id];
  renderNote();
  const h = heading && $$('#top .note :is(h1,h2,h3,h4)').find(x => x.textContent.trim() === heading);
  if(h) h.scrollIntoView({block: 'start'});
}
function renderNote(){
  const n = WIKI[noteTrail[noteTrail.length - 1]];
  const prev = noteTrail.length > 1 ? WIKI[noteTrail[noteTrail.length - 2]] : null;
  const home = sel && D.info[sel] ? D.info[sel].t : 'one-minute summary';
  $('#top').innerHTML = '<div class="notenav">' +
    (prev ? `<button class="back" data-noteback>← ${esc(prev.title)}</button>` : '') +
    `<button class="back" data-notehome>← ${esc(home)}</button></div>` +
    (n.fields.length ? '<dl class="nf">' + n.fields.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('') + '</dl>' : '') +
    `<div class="note">${n.html}</div>` +
    """ + (
    "`<p class=\"notesrc\">${n.path} · <a href=\"${obsURL(n.path.slice(0, -3))}\">open in Obsidian</a></p>`;" if mode == "local" else
    "`<p class=\"notesrc\">${n.path} · <a href=\"" + links.BLOB + "${n.path}\" target=\"_blank\">open on GitHub</a></p>`;") + r"""
  $('#top').scrollTop = 0;
  const m = $$('#top pre.mermaid');
  if(m.length) loadMermaid().then(mm => mm && mm.run({nodes: m}).catch(() => {}));
}
let mermaidP = null;
function loadMermaid(){
  if(mermaidP) return mermaidP;
  const srcs = ['""" + rel + r"""assets/vendor/mermaid.min.js', 'https://cdn.jsdelivr.net/npm/mermaid@""" + MERMAID_VERSION + r"""/dist/mermaid.min.js'];
  mermaidP = srcs.reduce((p, src) => p.then(m => m || new Promise(res => {
    const s = document.createElement('script'); s.src = src;
    s.onload = () => res(window.mermaid || null); s.onerror = () => res(null);
    document.head.appendChild(s);
  })), Promise.resolve(window.mermaid || null)).then(m => {
    if(m) m.initialize({startOnLoad: false, theme: 'neutral', fontFamily: 'Geist, system-ui, sans-serif'});
    return m;
  });
  return mermaidP;
}
document.addEventListener('click', e => {
  const a = e.target.closest('a.wl[data-note]');
  if(a){ e.preventDefault(); openNote(a.dataset.note, !!a.closest('#top .note'), a.dataset.heading); return; }
  if(e.target.closest('[data-noteback]')){ noteTrail.pop(); renderNote(); return; }
  if(e.target.closest('[data-notehome]')) select(sel);
});
setTimeout(() => { const nt = new URLSearchParams(location.hash.slice(1)).get('note'); if(nt) openNote(nt); }, 0);
"""

