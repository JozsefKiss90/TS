"""Tests for links, the one place a phase page turns a repo path into an href.

Run: python3 -m unittest .scratch/summaries-graph/highlevel-generator/test_links.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import links  # noqa: E402

BLOB = "https://github.com/JozsefKiss90/TS/blob/main/"


class RepoHref(unittest.TestCase):
    def test_published_wiki_note_links_to_github(self):
        self.assertEqual(links.repo_href("wiki/terms/guard.md", mode="publish"),
                         BLOB + "wiki/terms/guard.md")

    def test_published_lesson_stays_relative_because_pages_serves_it(self):
        self.assertEqual(links.repo_href("lessons/0001-x.html", mode="publish"), "../../lessons/0001-x.html")
        self.assertEqual(links.repo_href("assets/vendor/mermaid.min.js", mode="publish"),
                         "../../assets/vendor/mermaid.min.js")

    def test_local_build_links_every_repo_file_relative(self):
        self.assertEqual(links.repo_href("wiki/terms/guard.md", mode="local"), "../../wiki/terms/guard.md")
        self.assertEqual(links.repo_href("hermes-sdk-lab/x.ts", mode="local", rel="./"), "./hermes-sdk-lab/x.ts")


class SourceHref(unittest.TestCase):
    def test_published_source_line_links_to_github_line(self):
        self.assertEqual(links.source_href("hermes-sdk-lab/04/src/run.ts", 12, mode="publish"),
                         BLOB + "hermes-sdk-lab/04/src/run.ts#L12")

    def test_published_source_read_at_a_commit_links_to_that_commit(self):
        # a file the module view read at an old commit may since have been renamed on main
        self.assertEqual(links.source_href("hermes-sdk-lab/02/src/cilent2.ts", 1, mode="publish", ref="de7d5da"),
                         "https://github.com/JozsefKiss90/TS/blob/de7d5da/hermes-sdk-lab/02/src/cilent2.ts#L1")

    def test_local_source_line_opens_in_vscode(self):
        self.assertEqual(links.source_href("hermes-sdk-lab/04/src/run.ts", 12, mode="local", root="/r/TS"),
                         "vscode://file//r/TS/hermes-sdk-lab/04/src/run.ts:12")


if __name__ == "__main__":
    unittest.main()
