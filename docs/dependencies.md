# Dependencies

- `koinon-schema` (Apache-2.0): Shared `Building` and `Provenance` contracts.
- `pydantic` (MIT): Validation of survey export payloads.
- `mkdocs-material` (MIT): CI-only, builds the documentation site in the docs workflow. Not a project dependency and not installed by `uv sync`.
- `mkdocstrings` and `mkdocstrings-python` (ISC and MIT): CI-only, render the API reference from docstrings.
- `matplotlib` and `pillow` (PSF-style and HPND): used only by `scripts/figures/`, run with `uv run --with`; not project dependencies.
