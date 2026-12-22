# Verification

## Acceptance criteria

Defined in `gates.json` and run one test each by `scripts/gate.py`:

| ID | Criterion |
|---|---|
| F1 | The form file contains no external URL |
| F2 | An export from the bundled sample validates against the schema |
| F3 | Merging the same file twice changes nothing the second time |
| F4 | Two conflicting values produce a conflict record and leave the inventory value unchanged |
| F5 | The form's field list is generated from the schema, and a test fails if they drift |
| D1 | Every module under `src/` has a docs page |
| D2 | Every example code block in the docs runs, and printed output matches a real run |
| D3 | The changelog has a section for every tag and the version matches the latest tag |
| D4 | Commit subjects have an allowed prefix and carry no attribution trailer |

## What else is checked

- `ruff check`, `ruff format --check` and `pyright` in CI.
- Licence gate: `scripts/license_gate.py` checks dependencies are permissive.
- `tests/test_no_verdicts.py`: package code contains no verdict language.
- `tests/test_properties.py`: no mutation of inputs, output order, CSV and file loading, CLI outputs.
- `tests/test_docs.py`: every public function has a docstring; docstring examples run as doctests; every page's executed blocks reproduce their printed output.
- `mkdocs build --strict` in the docs workflow, so a broken link or a bad API directive fails the build.

## Figures

Figures are produced by `scripts/figures/make_*.py` from runs of the package on seeded SYNTHETIC data and committed under `docs/_static/img/`. No figure uses data from a real survey. Regenerate with:

```bash
for s in form_layout merge_flow quality hero_gif lifecycle order sweep architecture; do
  uv run --with matplotlib --with pillow python scripts/figures/make_$s.py
done
```

## Refreshing printed output

```bash
uv run python scripts/docs_exec.py          # check
uv run python scripts/docs_exec.py --write  # rewrite output blocks from a real run
```
