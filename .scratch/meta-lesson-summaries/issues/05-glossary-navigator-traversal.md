# 05: Glossary, graph navigator and traversal links

**What to build:** The hub becomes explorable. Its glossary lists every term the summary uses. Each entry carries the registry's definition and introducing lesson, and links to every panel that uses the term. A navigator draws the in-scope subgraph. Clicking a node lists and links the panels that cover it. Each panel shows the nodes it covers and links back to them. Panels have next and previous links in reading order, plus links to related panels derived from graph edges. Only extracted edges count. Inferred edges never become links. The glossary, node-to-panel and traversal data are recorded in the manifest, so a later compiler can reuse them. The page works offline, in light and dark themes.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 03, 04

**Status:** done

- [x] Every term in the drafts appears once in the hub glossary with the registry's definition and lesson
- [x] Every glossary entry links to each panel that uses the term
- [x] Every navigator node links to each panel that covers it, and every panel links back to its nodes
- [x] Every panel has next and previous links; the first and last have one each
- [x] Related-panel links exist only where an extracted edge joins the panels' nodes; a fixture inferred edge produces none
- [x] The manifest's glossary and panel entries match the hub's links
- [x] The hub opens offline with no network requests and supports light and dark themes

## Implementation (2026-12-16)

- `plan` gives each panel `related` (panels holding a node one extracted edge away, in reading order) and writes a `navigator` subgraph of the planned nodes and their extracted edges.
- `check` records which registry terms each panel uses, matched as the term gate matches them (plain names any case and plural, code-shaped names exact; headings count, code spans do not). The matching lives in `tools/lib/prose-lint.mjs` as `termsUsed`, sharing one name matcher with `termGate`. Registry entries gain `definition`, the note's first paragraph.
- `hub` adds a panel index (chapter link, covered nodes, related, previous and next), an inline-SVG navigator with one entry per node listing its panels, and a glossary with each term's definition, introducing lesson (linked when the lesson page exists) and panels. No script, no external resource; light and dark through `prefers-color-scheme`.
- The manifest records `terms`, `prev`, `next`, `related` per panel, `definition` per glossary entry, and `navigator`. Spec manifest shape amended.
- Fixture registry gains `fake.md`, a term no draft uses.
- Tests: 7 new hub/plan tests; full suite 95/95. Mutation checks: related from all panels, and terms ignoring headings, each fail their tests. Lesson and wiki lint output byte-identical before and after the library change.

## Review (2026-12-16)

Fixed:
- Glossary definition is the term note's first sentence (first-use definition), not its first paragraph; Markdown links reduced; code spans render as `<code>`. 13 of 112 real term notes have a first sentence over 20 words: registry debt, not fixed here.
- Navigator node entries link straight to the panel text in its chapter page, as glossary entries do; prev/next/related stay on the hub's panel index.
- `traversal()` returns related panels instead of mutating the plan's panels; one helper each for chapter and hub-entry panel links; one `slashed` path helper; conclusions keyed by chapter id.

User decisions (2026-12-16):
- Enforce links in the drafts: `check` refuses a panel with no link to its own hub entry (`LINK-hub`); `hub` refuses a link that does not resolve to the page it writes, and writes nothing. Spec amended.
- "accepted" stays in the status-label list.
- The 13 long first sentences in term notes are left as they are.

Still open: spec "The hub's own prose is bound by the style profile and checked like the chapters": the hub's fixed labels and copied definitions are not linted yet.

Reversed 2026-12-16 (ticket 07): Archify 3.3.5 refuses relative links in drafts, so `LINK-hub` could not pass finalize. User decision: hub-only traversal; the rule is removed.
