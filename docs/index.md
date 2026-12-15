# field-kit

<p align="center"><img src="_static/img/survey_sync_merge.gif" alt="Survey, sync and merge (SYNTHETIC data)" width="720"></p>

<p align="center"><em>SYNTHETIC data. Illustrative only.</em></p>

field-kit is an offline HTML survey form plus a merge CLI. A surveyor fills in missing building inventory fields on site; the export is merged into a `koinon-schema` inventory, with merged fields tagged `MEASURED`.

It is not a structural assessment tool. It issues no safety or occupancy verdict, stores no photos and no personal data, and needs no Phylas product, account or data.

Module pages: [form_gen](form_gen.md), [merge](merge.md), [cli](cli.md). See also [METHODS](METHODS.md), [DECISIONS](DECISIONS.md), [DEPENDENCIES](DEPENDENCIES.md), [NEEDS_SOURCES](NEEDS_SOURCES.md).

## Start here

| Page | What it gives you |
|---|---|
| [Gallery](gallery.md) | Generated figures and the survey, sync and merge animation |
| [Theory](theory.md) | The exact merge rules, with provenance tags |
| [Worked examples](examples.md) | CLI and Python runs with real output |
| [API](api.md) | Functions, dataclasses and CLI flags |

## Quick start

```bash
uv sync
uv run field-kit build-form --out out/form.html
uv run field-kit merge examples/inventory.json examples/survey_export.json --out out/merged.json
```
