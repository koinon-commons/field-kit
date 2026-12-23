# Changelog

## v0.1.2

### Added
- The five tutorials are now executed Jupyter notebooks with stored outputs, rendered by `mkdocs-jupyter`; `scripts/make_notebooks.py` rebuilds them from `scripts/notebook_src/`, and the tests replay every stored cell and compare its output.
- Documentation book: getting started, five tutorials with executed and checked output, five how-to guides, three theory pages (merge rules, provenance, properties), architecture, design notes, verification, limitations, FAQ, glossary, references, data formats.
- API reference rendered from docstrings with `mkdocstrings`; full numpy-style docstrings for every public function, class and module.
- Four figure scripts (`make_lifecycle`, `make_order`, `make_sweep`, `make_architecture`) and their images.
- `scripts/docs_exec.py` runs docs examples and checks or refreshes their printed output.
- `tests/test_properties.py` and extra docs tests (output blocks, nav, images, docstrings, doctests).
- `examples/campaign_demo.py`.

### Changed
- Process notes (`DECISIONS`, `METHODS`, `NEEDS_SOURCES`, `GATE_REPORT`) removed from the tree; the useful content lives in the design notes, theory and references pages.

- Docs: gallery, theory, API and worked-examples pages; MathJax; `scripts/figures/make_*.py` generating SYNTHETIC figures and the survey, sync and merge GIF; social preview image.
- README badges, install note (side-by-side clone with `koinon-schema`) and repository map.
- `CITATION.cff`, `SECURITY.md`.
- CI workflow (`ruff`, `pyright`, `pytest`, licence gate) and a docs workflow that builds a `mkdocs-material` site and deploys it to GitHub Pages.
- `mkdocs.yml`; `mkdocs-material` listed in `docs/DEPENDENCIES.md` as CI-only.

## v0.1.1

### Added
- Tests that a survey tag of `SYNTHETIC`, `ILLUSTRATIVE`, `ASSUMED` or `DEFAULT` is kept, untagged becomes `MEASURED`, and `MEASURED` stays `MEASURED`.

### Changed
- `merge` keeps the provenance tag the survey carries for each field instead of forcing `MEASURED`; tags propagate to the merged inventory and `field_history`. A non-`MEASURED` survey never overwrites or downgrades a `MEASURED` value.

### Fixed
- Synthetic or illustrative survey values could be shown as `MEASURED` after a merge (hard rule 5).

## v0.1.0

### Added
- Gate report with F1-F5 passing; documentation criteria D1-D4 (catch-up, no behaviour change).
- `docs/` pages for every module, `docs/index.md`, `docs/METHODS.md`, and this changelog.

### Changed
- None.

### Fixed
- Long lines in the form generator template wrapped for ruff (earlier commit).

## v0.1.0-alpha.2

### Added
- Survey merge logic, CLI, examples, and F1-F5 acceptance tests with a no-verdict check.

## v0.1.0-alpha.1

### Added
- Scaffold, `gates.json` and gate runner, offline HTML survey form generator.
