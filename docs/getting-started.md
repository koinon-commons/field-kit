# Getting started

## Requirements

- Python 3.12 or newer.
- [`uv`](https://docs.astral.sh/uv/) (or any installer that can resolve a local path dependency).
- A checkout of [`koinon-schema`](https://github.com/koinon-commons/koinon-schema) next to this repository, because `pyproject.toml` points at `../koinon-schema`.

```text
koinon-commons/
  field-kit/
  koinon-schema/
```

## Install

```bash
git clone https://github.com/koinon-commons/koinon-schema.git
git clone https://github.com/koinon-commons/field-kit.git
cd field-kit
uv sync
```

## First run

Build the offline form and merge the bundled SYNTHETIC sample survey into the bundled sample inventory:

```bash
uv run field-kit build-form --out out/form.html
uv run field-kit merge examples/inventory.json examples/survey_export.json \
    --out out/merged.json --conflicts-out out/conflicts.json --csv-out out/merged.csv
```

The merge prints one line:

```text
Merged 1 survey records; conflicts=0
```

The same thing from Python. This block is executed by the test suite, and the output below it is checked against a real run:

```python example
from koinon_schema import Building
from field_kit.merge import load_buildings_file, merge_surveys

inventory = load_buildings_file(ROOT / "examples" / "inventory.json")
survey = load_buildings_file(ROOT / "examples" / "survey_export.json")
result = merge_surveys(inventory, survey)
merged = {b.id: b for b in result.buildings}["SCH-003"]
print(result.updated_count, len(result.conflicts))
print(merged.storeys, merged.floor_area.value, merged.floor_area.unit)
print(merged.field_provenance)
```

```text output
1 0
2 1450.0 m2
{'storeys': <Provenance.MEASURED: 'MEASURED'>, 'structural_class': <Provenance.MEASURED: 'MEASURED'>, 'floor_area': <Provenance.MEASURED: 'MEASURED'>}
```

(`ROOT` is the repository root; the docs test runner defines it.)

Next: the [tutorials](tutorials/01-build-the-form.ipynb), or the [how-to guides](howto/collect-and-export.md) if you already know what you need.
