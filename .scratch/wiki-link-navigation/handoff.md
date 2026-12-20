# Handoff: wiki links on the animated phase pages show raw markdown

Status: done (2026-12-20), see the outcome at the end
Date: 2026-12-20
Reported by: the user, reviewing the Phase 1 artifact (https://claude.ai/artifact/Fu6eFPwQtUEvbMMYSJvgbD, private, version 1797705293-e1ff).

## The problem in the user's words

> "the wiki .md nodes render the raw markdown and allows for no further navigation."

When a reader clicks a wiki term or a lesson map on an animated phase page, the browser opens the `.md` file as plain text. The frontmatter, `[[wikilinks]]` and Mermaid fences show as source. Nothing on that page links onward, so the reader is stuck and has to press Back.

## Where the links come from

All six pages are built by Python generators in `.scratch/summaries-graph/highlevel-generator/`. The pages sit in `.scratch/summaries-graph/lab-highlevel-p{0..5}-animated.html`.

| Link | Built by | Target as written |
|---|---|---|
| Wiki term | `wiki_term(slug)` in `animated_p0.py` (around line 79); every phase imports it | `href = "../../wiki/terms/<slug>.md"`, `obs = "wiki/terms/<slug>"` |
| Lesson map | `lessons(*ks)` in each `animated_pN.py`, from its `LESSONS` dict | `REL + "wiki/lessons/lesson-NNNN-*.md"` |
| Lesson | the same `lessons()` | `REL + "lessons/NNNN-*.html"` (HTML, renders fine locally) |
| Code and graph evidence | `ev_node` / `ev_edge` | `vscode://file/...:line` (works only on the user's machine) |

`REL = "../../"` (see `animated_p0.py`, line 21). The page script has a link-mode selector in the footer, `#linkmode`, with two options: `file` (the default) and `obsidian`. Its `href(t)` function in `P0.JS` picks `obsidian://open?vault=TS&file=…` in Obsidian mode. The vault is the repo root, named "TS". Lesson-map links use the same switch inside `lesHTML`.

Link counts on the current pages (unique targets):

| Page | Term notes | Lesson maps |
|---|---|---|
| p0 | 23 | 5 |
| p1 | 31 | 13 |
| p2 | 30 | 10 |
| p3 | 32 | 9 |
| p4 | 49 | 10 |
| p5 | 43 | 13 |

The wiki has 124 term notes in `wiki/terms/`. Their schema is `wiki/GLOSSARY.md`: frontmatter `term`, `aliases`, `lesson`, `phase`, `status`, then a body with `[[wikilinks]]`.

## What has not been checked

- How the links behave inside the claude.ai artifact. An artifact is one `index.html`, so `../../wiki/...` most likely resolves to nothing there. Nobody has clicked one yet. Check this first, because it decides which fix matters.
- Whether Obsidian mode works on the user's machine.
- Whether phases 2–5 build their `lessons()` the same way as Phase 1. They import P1 helpers, but each has its own `LESSONS` dict. Grep before assuming.

## Nothing in the repo renders wiki notes yet

- `tools/build-wiki-index.mjs` writes `wiki/index.md` only.
- `tools/ua-bridge-wiki.mjs` links graph ids and renders nothing.
- The meta-lesson summaries in `summaries/*/index.html` contain no links to `wiki/terms/`. Their glossary is inlined.

## Options to weigh, not decided

1. **Inline navigation in the side panel.** Embed each linked note's rendered body in the page's JSON. A click opens it in the side panel, and its `[[wikilinks]]` open other embedded notes, with a back button. Embed every term a note links to, not only the terms the page uses. This works inside a single-file artifact. The cost is page size: 124 notes is probably a few hundred KB, so measure it.
2. **Rendered HTML copies.** A build step writes one HTML file per note next to the pages, resolves wikilinks to sibling files, and renders Mermaid with the vendored `assets/vendor/mermaid.min.js`. This works locally. Inside an artifact it needs a multi-file artifact: `publish_files` takes up to 256 files in one call.
3. **Make Obsidian the default** when the reader has the vault. This is cheap, but it does nothing for anyone reading the artifact.

The user has not said which reader matters most: the artifact, the local file, or Obsidian. Ask before you build, unless your artifact check makes the answer obvious.

## Constraints

- **Do not edit `wiki/` notes** to suit the renderer. They are course material under `CLAUDE.md` Article VIII and are linted by `tools/lesson-lint.mjs`.
- **Rendering must not change the text.** Any text the fix adds around a note (headings, a back button, a "from lesson NNNN" line) is course material under Article VIII, so lint it.
- **Keep the build-time checks.** `wiki_term` asserts that each note exists. Keep that assert, and fail the build on a wikilink that resolves to no note.
- **Shared helpers.** Put the change in `animated_p0.py` (`wiki_term`, `P0.JS`, `href`, `lesHTML`) or in a new module beside `dock.py` and `views.py`. All six pages then get it from one place.
- **Avoid clashing with the phase workflow.** The workflow that builds phases 0 and 2–5 (dock and views) runs next, and it edits `animated_p0.py` to `animated_p5.py`. Agree the order with the user, or touch only the shared helpers and a new module.
- **The page script grows by wrapping.** `dock.py` and `views.py` reassign `go`, `play`, `playRun`, `dockStep` and `select` after `P0.JS`. A new panel renderer must follow the same pattern and keep `select(null)` returning to the one-minute summary.

## How to build and check

- Build Phase 1: `python3 .scratch/summaries-graph/highlevel-generator/animated_p1.py .scratch/summaries-graph/lab-highlevel-p1-animated.html <narrative.md>`. The other phases build the same way and take no narrative argument.
- Lint the narrative: `node tools/lesson-lint.mjs <narrative.md>`.
- Render headless with `~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome --headless=new --disable-gpu --no-sandbox --hide-scrollbars --window-size=1600,1000 --virtual-time-budget=4000`, then `--screenshot=…` or `--dump-dom`. Deep links take the form `#step=N&sel=<card>&view=<view>&run=<run-id>`.
- The Chrome DevTools MCP server cannot find Chrome on this machine, so use the headless binary above.
- Artifacts: the six phase artifacts are private to the user. Update one only when the user asks, and say "updated", not "published". Phase 1's slug is `78a6182b-9d0a-413c-824e-fad26d9094f4`. The links are:
  - P0 https://claude.ai/artifact/9mjzEfQyvvTkZpXsxiUGxK
  - P1 https://claude.ai/artifact/Fu6eFPwQtUEvbMMYSJvgbD
  - P2 https://claude.ai/artifact/6nB4jz3agsSHs2UawAfrAh
  - P3 https://claude.ai/artifact/WuopUNKrDnoLfYoW7u1vV9
  - P4 https://claude.ai/artifact/SLysuW4EF38j1iSj4B6gvD
  - P5 https://claude.ai/artifact/T84oUpoV1y2tJcaR8ZFo6N

  `list_artifacts` with a title query gives the other slugs.

## Done when

- A reader clicks a term or a lesson map on any phase page and gets a readable rendering: frontmatter shown as a few fields, Markdown as HTML, Mermaid drawn.
- Every `[[wikilink]]` in that rendering leads to the next note.
- The route back to the diagram is visible.
- It works in the reader the user chose, and the report says which readers were actually checked.
- All six pages still build. Lint results are reported honestly.

## Related records

- Spec for the phase pages: `.scratch/summaries-graph/phase-views-spec.md`.
- Memory note: `phase-views-decisions` (auto-memory).

## Outcome (2026-12-20)

Option 1 was built. The artifact check decided it: the Phase 1 artifact holds one file, `index.html`, so every `../../wiki/` link inside it leads nowhere.

- `highlevel-generator/wikinotes.py` renders the notes. `build_notes(seeds)` follows wikilinks and Markdown links until the set is closed. It fails the build on a wikilink or `.md` link that names no note, and on a DataView query it cannot run. It runs the wiki's DataView `TABLE … FROM … WHERE … SORT` queries at build time.
- Every page embeds all term notes and lesson maps plus the notes they link to: 162 of 165 notes, about 470 KB. One term alone reaches 158 notes, so a per-page subset saves almost nothing.
- `animated_p0.py` holds the change: `wikiA()` replaces the term, map and glossary anchors, and `wikinotes.js()` and `wikinotes.CSS` are appended to `P0.JS` and `P0.CSS`. Phases 1–5 changed by two lines each: `{P0.LINKMODE}` in the footer and `{P0.wiki_tag()}` after the data tag.
- The link selector offers "beside the diagram" (the default) and "in Obsidian (vault TS)". The raw-file option is gone.
- Mermaid loads on first use: first the vendored `assets/vendor/mermaid.min.js`, then the same version, 11.16.0, from cdn.jsdelivr.net, which the artifact policy allows.
- Deep link: `#note=terms/<slug>` opens a note at load. This was not asked for. It is there for headless checks.
- A wikilink with a heading, such as `[[hermes-integration#…|why]]`, opens the note at that heading.
- A Markdown link to a repo `.md` file outside `wiki/` (`ROADMAP.md`, `CLAUDE.md`, `docs/hermes_os/…`) opens in Obsidian, because a browser shows its source. Links to `lessons/*.html` stay relative: they work locally and lead nowhere in a single-file artifact, the same as the lesson links that were already on the pages.

Checked: unit tests (`test_wikinotes.py`, 11 tests). All six pages build. On local files in headless Chrome, on all six pages: a term opens, a wikilink inside it opens the next note, back returns, and home returns to the summary or to the selected card. No page errors. Obsidian mode gives `obsidian://` links. 73 of 74 Mermaid blocks in the wiki draw.
Lint: `node tools/lesson-lint.mjs` on the added text ("wiki links open beside the diagram", "in Obsidian (vault TS)", "open in Obsidian", the back labels) gave 0 errors and 0 warnings. The Phase 1 narrative gave 0 errors and 1 warning, as before this change.
Not checked: the claude.ai artifact itself (not updated), and Obsidian on the user's machine.

Found, not fixed (wiki notes are out of scope): `wiki/course/hermes-integration.md`, second Mermaid block, last line. `S9 score vs golden tasks; Drift → Open Decision` has a `;`, which Mermaid reads as the end of a statement, so the diagram fails to parse.

Known limits, left as they are:
- During play, a card that leaves the diagram calls `select(null)`, which also closes an open note.
- A note opened from a class, module or flow panel returns to the selected card or the summary, not to that panel.
- The build checks use `assert`, like the existing `wiki_term` check, so `python3 -O` would skip them.
