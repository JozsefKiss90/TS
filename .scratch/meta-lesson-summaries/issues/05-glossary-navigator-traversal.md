# 05: Glossary, graph navigator and traversal links

**What to build:** The hub becomes explorable. Its glossary lists every term the summary uses. Each entry carries the registry's definition and introducing lesson, and links to every panel that uses the term. A navigator draws the in-scope subgraph. Clicking a node lists and links the panels that cover it. Each panel shows the nodes it covers and links back to them. Panels have next and previous links in reading order, plus links to related panels derived from graph edges. Only extracted edges count. Inferred edges never become links. The glossary, node-to-panel and traversal data are recorded in the manifest, so a later compiler can reuse them. The page works offline, in light and dark themes.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 03, 04

**Status:** ready-for-agent

- [ ] Every term in the drafts appears once in the hub glossary with the registry's definition and lesson
- [ ] Every glossary entry links to each panel that uses the term
- [ ] Every navigator node links to each panel that covers it, and every panel links back to its nodes
- [ ] Every panel has next and previous links; the first and last have one each
- [ ] Related-panel links exist only where an extracted edge joins the panels' nodes; a fixture inferred edge produces none
- [ ] The manifest's glossary and panel entries match the hub's links
- [ ] The hub opens offline with no network requests and supports light and dark themes
