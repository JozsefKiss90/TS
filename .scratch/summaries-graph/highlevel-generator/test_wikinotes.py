"""Tests for wikinotes.build_notes, the one seam of the in-page wiki viewer.

Run: python3 -m unittest .scratch/summaries-graph/highlevel-generator/test_wikinotes.py
"""
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wikinotes  # noqa: E402


class Wiki:
    """A throwaway repo root with a wiki/ folder."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def note(self, rel, text):
        p = self.root / "wiki" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text).lstrip())
        return self

    def build(self, *seeds, mode="local"):
        return wikinotes.build_notes(list(seeds), root=self.root, rel="../../", mode=mode)

    def close(self):
        self._tmp.cleanup()


TERM = """
---
term: Zod schema
aliases:
  - z.object
type: glossary-term
lesson: "0005"
phase: 0
category: validation
status: demonstrated
tags:
  - glossary
---

# Zod schema

A runtime value that describes a shape.
"""


class BuildNotes(unittest.TestCase):
    def setUp(self):
        self.w = Wiki()

    def tearDown(self):
        self.w.close()

    def test_term_note_gives_title_and_a_few_frontmatter_fields(self):
        notes = self.w.note("terms/zod-schema.md", TERM).build("terms/zod-schema")
        n = notes["terms/zod-schema"]
        self.assertEqual(n["title"], "Zod schema")
        self.assertEqual(n["path"], "wiki/terms/zod-schema.md")
        self.assertEqual(n["fields"], [["aliases", "z.object"], ["lesson", "0005"], ["phase", "0"],
                                       ["category", "validation"], ["status", "demonstrated"]])

    def test_wikilinks_become_note_links_and_pull_in_the_linked_notes(self):
        self.w.note("terms/a.md", "---\nterm: A\n---\nSee [[b]] and [[c|the C note]].\n")
        self.w.note("terms/b.md", "---\nterm: B\n---\nBack to [[a]].\n")
        self.w.note("course/c.md", "---\ntitle: C\n---\nEnd.\n")
        notes = self.w.build("terms/a")
        self.assertEqual(sorted(notes), ["course/c", "terms/a", "terms/b"])
        self.assertIn('<a class="wl" data-note="terms/b">b</a>', notes["terms/a"]["html"])
        self.assertIn('<a class="wl" data-note="course/c">the C note</a>', notes["terms/a"]["html"])

    def test_a_wikilink_to_no_note_fails_the_build(self):
        self.w.note("terms/a.md", "---\nterm: A\n---\nSee [[nowhere]].\n")
        with self.assertRaisesRegex(AssertionError, r"terms/a.*nowhere"):
            self.w.build("terms/a")

    def test_mermaid_fences_become_mermaid_blocks_and_code_is_left_alone(self):
        self.w.note("lessons/m.md", """\
            ---
            title: M
            ---
            ```mermaid
            flowchart LR
              A --> B
            ```

            ```ts
            const x = a < b; // [[not-a-link]]
            ```
            """)
        html = self.w.build("lessons/m")["lessons/m"]["html"]
        self.assertIn('<pre class="mermaid">flowchart LR\n  A --&gt; B</pre>', html)
        self.assertIn('<pre class="code"><code>const x = a &lt; b; // [[not-a-link]]</code></pre>', html)

    def test_markdown_links_resolve_from_the_page_or_open_a_note(self):
        self.w.note("terms/b.md", "---\nterm: B\n---\nB.\n")
        self.w.note("terms/a.md", "---\nterm: A\n---\n"
                    "[Lesson 1](../../lessons/0001-x.html), [B note](b.md), [docs](https://example.com/d).\n")
        html = self.w.build("terms/a")["terms/a"]["html"]
        self.assertIn('<a href="../../lessons/0001-x.html" target="_blank">Lesson 1</a>', html)
        self.assertIn('<a class="wl" data-note="terms/b">B note</a>', html)
        self.assertIn('<a href="https://example.com/d" target="_blank">docs</a>', html)

    def test_dataview_table_is_run_at_build_time_and_links_its_rows(self):
        for slug, term, cat, lesson in [("zeta", "Zeta", "b", "0001"), ("alpha", "Alpha", "b", "0001"),
                                        ("mid", "Mid", "a", "0001"), ("other", "Other", "a", "0002")]:
            self.w.note(f"terms/{slug}.md", f'---\nterm: {term}\ntype: glossary-term\nlesson: "{lesson}"\n'
                        f'category: {cat}\nstatus: introduced\n---\n{term}.\n')
        self.w.note("lessons/map.md", """\
            ---
            title: Map
            ---
            ```dataview
            TABLE term AS Term, category AS Category, status AS Status
            FROM "wiki/terms"
            WHERE type = "glossary-term" AND lesson = "0001"
            SORT category ASC, term ASC
            ```
            """)
        notes = self.w.build("lessons/map")
        self.assertIn("terms/alpha", notes)
        self.assertNotIn("terms/other", notes)
        html = notes["lessons/map"]["html"]
        self.assertIn("<th>File</th><th>Term</th><th>Category</th><th>Status</th>", html)
        rows = [r for r in html.split("<tr>") if "data-note" in r]
        self.assertEqual([r.split('data-note="')[1].split('"')[0] for r in rows],
                         ["terms/mid", "terms/alpha", "terms/zeta"])
        self.assertIn('<td><a class="wl" data-note="terms/mid">mid</a></td><td>Mid</td><td>a</td><td>introduced</td>', html)

    def test_a_dataview_query_the_build_cannot_run_fails_the_build(self):
        self.w.note("lessons/map.md", '---\ntitle: Map\n---\n```dataview\nLIST FROM #tag\n```\n')
        with self.assertRaisesRegex(AssertionError, r"lessons/map.*dataview"):
            self.w.build("lessons/map")

    def test_bold_may_span_a_code_span(self):
        self.w.note("terms/a.md", "---\nterm: A\n---\nThe **tree `x/` with costs** (accepted).\n")
        html = self.w.build("terms/a")["terms/a"]["html"]
        self.assertIn("<p>The <strong>tree <code>x/</code> with costs</strong> (accepted).</p>", html)

    def test_an_escaped_pipe_in_a_table_cell_keeps_the_wikilink_whole(self):
        self.w.note("terms/guard.md", "---\nterm: Guard\n---\nG.\n")
        self.w.note("terms/a.md", "---\nterm: A\n---\n| Graph | [[guard\\|Guards]] |\n|---|---|\n| g | 2 |\n")
        html = self.w.build("terms/a")["terms/a"]["html"]
        self.assertIn('<th>Graph</th><th><a class="wl" data-note="terms/guard">Guards</a></th>', html)

    def test_a_wikilink_heading_is_kept_for_the_panel_to_scroll_to(self):
        self.w.note("course/c.md", "---\ntitle: C\n---\n## The three graphs\n")
        self.w.note("terms/a.md", "---\nterm: A\n---\nSee [[c#The three graphs|why]].\n")
        html = self.w.build("terms/a")["terms/a"]["html"]
        self.assertIn('<a class="wl" data-note="course/c" data-heading="The three graphs">why</a>', html)

    def test_a_markdown_file_outside_the_wiki_opens_in_obsidian(self):
        self.w.note("terms/a.md", "---\nterm: A\n---\nSee [the roadmap](../../ROADMAP.md).\n")
        html = self.w.build("terms/a")["terms/a"]["html"]
        self.assertIn('<a href="obsidian://open?vault=TS&amp;file=ROADMAP" target="_blank">the roadmap</a>', html)

    def test_a_published_markdown_file_outside_the_wiki_opens_on_github(self):
        # a site visitor has no Obsidian vault, and GitHub renders Markdown
        self.w.note("terms/a.md", "---\nterm: A\n---\nSee [the roadmap](../../ROADMAP.md#phase-2).\n")
        html = self.w.build("terms/a", mode="publish")["terms/a"]["html"]
        self.assertIn('<a href="https://github.com/JozsefKiss90/TS/blob/main/ROADMAP.md#phase-2" target="_blank">the roadmap</a>', html)


if __name__ == "__main__":
    unittest.main()
