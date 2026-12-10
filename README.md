# field-kit

[![CI](https://github.com/koinon-commons/field-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/koinon-commons/field-kit/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230)](https://docs.astral.sh/ruff/)
![Status: alpha](https://img.shields.io/badge/status-alpha-orange)

`field-kit` provides an offline mobile-friendly HTML form for collecting missing building inventory fields on site and a CLI to merge survey exports back into a `koinon-schema` inventory. It tags merged fields as `MEASURED`, preserves prior values in a history list, and flags conflicting surveys without picking a winner.

**What it does not do:** It does not capture or store photos (photos are out of scope for this version), store personal data, or issue any structural or occupancy verdict.

## Quickstart

```bash
uv sync
uv run field-kit merge examples/inventory.json examples/survey_export.json --out out/merged.json
```

## Install

`field-kit` depends on `koinon-schema` through a local path dependency (`../koinon-schema`), so clone the two repositories side by side:

```text
koinon-commons/
  field-kit/
  koinon-schema/
```

```bash
git clone https://github.com/koinon-commons/koinon-schema.git
git clone https://github.com/koinon-commons/field-kit.git
cd field-kit
uv sync
```

## Repository map

| Path | Contents |
|---|---|
| `src/field_kit/` | Form generator, merge logic and CLI |
| `tests/` | Acceptance, docs and no-verdict tests |
| `docs/` | Module pages, methods, decisions, dependencies |
| `examples/` | Sample inventory and survey export |
| `scripts/` | Gate runner and licence gate |
| `sources/` | Source files for any transcribed constants |
| `gates.json` | Acceptance criteria run by the gate |

## Provenance Tags

Merged field observations are tagged `MEASURED`. Existing fields retain their original provenance (`MEASURED`, `ASSUMED`, `DEFAULT`, `SYNTHETIC`, or `ILLUSTRATIVE`) and prior values are recorded in `field_history`.

## Independence

Nothing in this repository requires a Phylas product, Phylas account, or Phylas data. The HTML form and CLI run completely offline.
