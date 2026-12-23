"""Build the executed tutorial notebooks in docs/tutorials from scripts/notebook_src/*.md.

Each source page is Markdown with ``python example`` fenced blocks. Every block becomes a code
cell, the rest becomes Markdown cells, and the notebook is executed in a real Jupyter kernel so
the stored outputs come from a real run. Run with::

    uv run --with nbformat --with nbclient --with ipykernel python scripts/make_notebooks.py

The test suite replays the stored code cells and compares their printed output to the stored
outputs (see ``scripts/docs_exec.py``), so a notebook that drifts from the code fails a test.
"""

from __future__ import annotations

import re
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "notebook_src"
OUT = ROOT / "docs" / "tutorials"
FENCE = re.compile(r"```python example\n(?P<code>.*?)```\n*(?:```text output\n.*?```\n*)?", re.S)
SETUP = """\
# Work in a scratch directory so the tutorial leaves no files behind.
import os
import tempfile
from pathlib import Path

here = Path.cwd().resolve()
ROOT = next(p for p in [here, *here.parents] if (p / "pyproject.toml").exists())
os.chdir(tempfile.mkdtemp())"""


def fix_links(md: str) -> str:
    """Rewrite source-page relative links to the URLs the rendered notebook page needs.

    A notebook is served at ``tutorials/<name>/``, one level deeper than the file, and
    ``mkdocs-jupyter`` does not rewrite links in Markdown cells.
    """
    md = re.sub(r"\]\(\.\./(?P<p>_static/[^)]+)\)", r"](../../\g<p>)", md)
    md = re.sub(r"\]\(\.\./(?P<p>[\w-]+/[\w-]+)\.md(?P<a>#[\w-]+)?\)", r"](../../\g<p>/\g<a>)", md)
    return re.sub(r"\]\((?P<p>0\d-[\w-]+)\.md\)", r"](../\g<p>/)", md)


def build(src: Path) -> nbformat.NotebookNode:
    text = src.read_text(encoding="utf-8")
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    cells = []
    if "ROOT" in text or '"out/' in text:
        cells.append(nbformat.v4.new_code_cell(SETUP))
    last = 0
    for m in FENCE.finditer(text):
        prose = text[last : m.start()].strip()
        if prose:
            cells.append(nbformat.v4.new_markdown_cell(fix_links(prose)))
        cells.append(nbformat.v4.new_code_cell(m["code"].rstrip("\n")))
        last = m.end()
    tail = text[last:].strip()
    if tail:
        cells.append(nbformat.v4.new_markdown_cell(fix_links(tail)))
    nb.cells = cells
    return nb


def main() -> None:
    for src in sorted(SRC.glob("*.md")):
        nb = build(src)
        NotebookClient(
            nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(OUT)}}
        ).execute()
        for i, cell in enumerate(nb.cells):
            cell["id"] = f"c{i:02d}"
            if cell.cell_type == "code":
                cell.metadata = {}
        nbformat.validate(nb)
        dest = OUT / (src.stem + ".ipynb")
        nbformat.write(nb, dest)
        print("wrote", dest.relative_to(ROOT))


if __name__ == "__main__":
    main()
