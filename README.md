# field-kit

`field-kit` provides an offline mobile-friendly HTML form for collecting missing building inventory fields on site and a CLI to merge survey exports back into a `koinon-schema` inventory. It tags merged fields as `MEASURED`, preserves prior values in a history list, and flags conflicting surveys without picking a winner.

**What it does not do:** It does not capture or store photos (photos are out of scope for this version), store personal data, or issue any structural or occupancy verdict.

## Quickstart

```bash
uv sync
uv run field-kit merge examples/inventory.json examples/survey_export.json --out out/merged.json
```

## Provenance Tags

Merged field observations are tagged `MEASURED`. Existing fields retain their original provenance (`MEASURED`, `ASSUMED`, `DEFAULT`, `SYNTHETIC`, or `ILLUSTRATIVE`) and prior values are recorded in `field_history`.

## Independence

Nothing in this repository requires a Phylas product, Phylas account, or Phylas data. The HTML form and CLI run completely offline.
