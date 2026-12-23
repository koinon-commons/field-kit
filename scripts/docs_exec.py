"""Execute the ``python example`` blocks in docs/ and check or refresh their output blocks.

A ``python example`` fenced block may be followed directly by a ``text output`` fenced
block. Blocks on one page run in order in one shared namespace, from inside a fresh
temporary directory, so a page reads as a continuous session. Captured stdout must
equal the output block. ``--write`` rewrites the output blocks from a real run.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BLOCK = re.compile(
    r"```python example\n(?P<code>.*?)```(?P<gap>\n+)(?:```text output\n(?P<out>.*?)```)?",
    re.S,
)


def run_page(text: str) -> list[tuple[re.Match[str], str]]:
    """Run every example block of a page; return each match with its stdout."""
    ns: dict = {"__name__": "__docs__", "ROOT": ROOT}
    results: list[tuple[re.Match[str], str]] = []
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            for m in BLOCK.finditer(text):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    exec(compile(m["code"], "<docs example>", "exec"), ns)
                results.append((m, buf.getvalue()))
        finally:
            os.chdir(cwd)
    return results


def run_notebook(path: Path) -> list[tuple[str, str | None, str]]:
    """Replay a notebook's code cells in one namespace; return (code, stored, real) per cell.

    ``stored`` is the notebook's saved stdout stream for the cell, or None when the cell has none.
    Cells run with the working directory at the notebook's folder so the setup cell finds ROOT.
    """
    nb = json.loads(path.read_text(encoding="utf-8"))
    ns: dict = {"__name__": "__docs__"}
    out: list[tuple[str, str | None, str]] = []
    cwd = Path.cwd()
    os.chdir(path.parent)
    try:
        for cell in nb["cells"]:
            if cell["cell_type"] != "code":
                continue
            code = "".join(cell["source"])
            stored = "".join(
                "".join(o["text"])
                for o in cell.get("outputs", [])
                if o["output_type"] == "stream" and o["name"] == "stdout"
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(compile(code, "<notebook cell>", "exec"), ns)
            out.append((code, stored or None, buf.getvalue()))
    finally:
        os.chdir(cwd)
    return out


def check_notebook(path: Path) -> list[str]:
    """Return mismatch messages between stored notebook outputs and a fresh replay."""
    problems = []
    for code, stored, real in run_notebook(path):
        if (stored or "") != real:
            problems.append(
                f"{path.name}: stored output differs\n--- stored\n{stored}--- real\n{real}"
            )
    return problems


def check_page(path: Path) -> list[str]:
    """Return a list of mismatch messages for one page (empty means all match)."""
    problems = []
    for m, got in run_page(path.read_text(encoding="utf-8")):
        want = m["out"]
        if want is not None and want != got:
            problems.append(f"{path.name}: output mismatch\n--- docs\n{want}--- real\n{got}")
    return problems


def write_page(path: Path) -> int:
    """Rewrite output blocks of one page from a real run; return blocks rewritten."""
    text = path.read_text(encoding="utf-8")
    pieces, last, n = [], 0, 0
    for m, got in run_page(text):
        if m["out"] is None:
            continue
        pieces.append(text[last : m.start("out")])
        pieces.append(got)
        last = m.end("out")
        n += 1
    pieces.append(text[last:])
    path.write_text("".join(pieces), encoding="utf-8")
    return n


def main() -> int:
    """Check (default) or refresh (``--write``) every docs page."""
    write = "--write" in sys.argv
    bad = 0
    for page in sorted(DOCS.rglob("*.md")):
        if write:
            write_page(page)
        else:
            for msg in check_page(page):
                print(msg)
                bad += 1
    for nb in sorted(DOCS.rglob("*.ipynb")):
        for msg in check_notebook(nb):
            print(msg)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
