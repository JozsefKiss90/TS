"""Where a phase page's links point.

The committed pages are published on GitHub Pages from a public repo, so the default build
must not hold a local path. HL_LINKS picks the mode:

  publish (default)  repo files link to their GitHub page; lessons/ and assets/ stay relative,
                     because the Pages deploy publishes them beside the phase pages.
  local              repo files link relative to the page and source lines open in VS Code.
                     For viewing on the owner's machine only; never commit a local build.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REPO = "https://github.com/JozsefKiss90/TS/blob/"
BLOB = REPO + "main/"
MODE = os.environ.get("HL_LINKS", "publish")
ON_SITE = ("lessons/", "assets/")   # folders the Pages deploy copies; keep in step with pages.yml


def repo_href(path, mode=MODE, rel="../../"):
    if mode == "local" or path.startswith(ON_SITE):
        return rel + path
    return BLOB + path


def source_href(path, line, mode=MODE, root=ROOT, ref="main"):
    """ref: the commit the page read the file at; main moves on and may rename it."""
    if mode == "local":
        return f"vscode://file/{root}/{path}:{line}"
    return f"{REPO}{ref}/{path}#L{line}"
