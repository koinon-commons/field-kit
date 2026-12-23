"""Documentation criteria D1-D4."""

from __future__ import annotations

import re
import subprocess
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIXES = ("feat:", "fix:", "test:", "docs:", "refactor:", "chore:", "wip:")


def test_D1_every_module_has_docs_page() -> None:
    for mod in (ROOT / "src" / "field_kit").glob("*.py"):
        if mod.stem == "__init__":
            continue
        assert (ROOT / "docs" / f"{mod.stem}.md").exists(), mod.stem
    for name in (
        "index",
        "getting-started",
        "architecture",
        "design-notes",
        "verification",
        "limitations",
        "faq",
        "glossary",
        "references",
        "changelog",
        "dependencies",
        "gallery",
    ):
        assert (ROOT / "docs" / f"{name}.md").exists(), name


def test_D2_example_blocks_run() -> None:
    mod = _docs_exec()
    n = 0
    for page in (ROOT / "docs").rglob("*.md"):
        n += len(mod.run_page(page.read_text(encoding="utf-8")))
    for nb in (ROOT / "docs").rglob("*.ipynb"):
        n += len(mod.run_notebook(nb))
    assert n >= 20


def test_D3_changelog_matches_tags_and_version() -> None:
    tags = subprocess.run(
        ["git", "tag", "--list", "v*"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    for tag in tags:
        assert f"## {tag}" in log, tag
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    if tags:
        latest = max(
            tags, key=lambda t: ([int(x) for x in re.findall(r"\d+", t)[:3]], "-" not in t)
        )
        assert latest.lstrip("v").split("-")[0] == version.split("-")[0]


# Commits made before the prefix rule existed; history is not rewritten.
LEGACY = {
    "Scaffold field-kit repository",
    "Add gates.json and gate runner",
    "Add offline HTML survey form generator",
    "Add survey merge logic, CLI, and examples",
    "Add F1-F5 acceptance tests and no-verdict check",
    "Wrap long lines in form generator template",
    "Add GATE_REPORT.md for field-kit",
}


def test_D4_commit_subjects_and_no_trailers() -> None:
    out = subprocess.run(
        ["git", "log", "--format=%s%x1f%b%x1e"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    for rec in filter(None, out.split("\x1e")):
        subject, _, body = rec.strip().partition("\x1f")
        if not subject:
            continue
        assert "Co-Authored-By" not in body and "Signed-off-by" not in body, subject
        assert subject.startswith(PREFIXES) or subject in LEGACY, subject


def _docs_exec():
    import importlib.util

    spec = importlib.util.spec_from_file_location("docs_exec", ROOT / "scripts" / "docs_exec.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_doc_output_blocks_match_real_runs() -> None:
    mod = _docs_exec()
    problems = []
    checked = 0
    for page in sorted((ROOT / "docs").rglob("*.md")):
        problems += mod.check_page(page)
        checked += len(re.findall(r"```text output", page.read_text(encoding="utf-8")))
    assert not problems, "\n".join(problems)
    assert checked >= 4


def test_notebook_stored_outputs_match_real_runs() -> None:
    mod = _docs_exec()
    notebooks = sorted((ROOT / "docs" / "tutorials").glob("*.ipynb"))
    assert len(notebooks) == 5
    problems: list[str] = []
    stored_cells = 0
    for nb in notebooks:
        problems += mod.check_notebook(nb)
        stored_cells += sum(1 for _, stored, _ in mod.run_notebook(nb) if stored)
    assert not problems, "\n".join(problems)
    assert stored_cells >= 10


def test_notebooks_have_stored_outputs_and_source_matches() -> None:
    """Each notebook is the build of its source page and carries executed outputs."""
    import json

    for src in sorted((ROOT / "scripts" / "notebook_src").glob("*.md")):
        nb = json.loads((ROOT / "docs" / "tutorials" / f"{src.stem}.ipynb").read_text("utf-8"))
        text = src.read_text(encoding="utf-8")
        code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
        blocks = re.findall(r"```python example\n(.*?)```", text, re.S)
        user_cells = [c for c in code_cells if "tempfile.mkdtemp" not in "".join(c["source"])]
        assert ["".join(c["source"]) for c in user_cells] == [b.rstrip("\n") for b in blocks], src
        assert all(c["outputs"] for c in user_cells if "print(" in "".join(c["source"])), src


def test_every_page_in_nav_and_every_nav_page_exists() -> None:
    nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    listed = set(re.findall(r":\s+([\w/.-]+\.(?:md|ipynb))\s*$", nav, re.M))
    on_disk = {
        p.relative_to(ROOT / "docs").as_posix()
        for ext in ("*.md", "*.ipynb")
        for p in (ROOT / "docs").rglob(ext)
    }
    assert listed == on_disk, listed ^ on_disk


def test_every_image_referenced_in_docs_exists() -> None:
    for page in (ROOT / "docs").rglob("*.md"):
        for ref in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            assert (page.parent / ref).resolve().exists(), (page.name, ref)


def test_no_em_dashes_in_docs_or_readme() -> None:
    for path in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
        assert "\u2014" not in path.read_text(encoding="utf-8"), path


def test_no_process_files_tracked() -> None:
    names = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    banned = {"GATE_REPORT.md", "DECISIONS.md", "REPORT.md", "PROGRESS.md", "BLOCKERS.md"}
    assert not [n for n in names if Path(n).name in banned]


def test_public_api_has_docstrings() -> None:
    import inspect

    import field_kit
    from field_kit import cli, form_gen, merge

    for mod in (field_kit, cli, form_gen, merge):
        assert mod.__doc__, mod.__name__
        for name, obj in vars(mod).items():
            if name.startswith("_") or getattr(obj, "__module__", None) != mod.__name__:
                continue
            if inspect.isfunction(obj) or inspect.isclass(obj):
                assert obj.__doc__ and len(obj.__doc__.split()) > 5, f"{mod.__name__}.{name}"


def test_docstring_examples_run() -> None:
    import doctest

    from field_kit import merge

    res = doctest.testmod(merge)
    assert res.failed == 0 and res.attempted >= 1
