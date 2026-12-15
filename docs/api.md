# API reference

## `field_kit.merge`

| Name | Signature | Purpose |
|---|---|---|
| `merge_surveys` | `(inventory: list[Building], surveys: list[Building]) -> MergeResult` | Apply the merge rules in [Theory](theory.md). Inputs are not mutated. |
| `MergeResult` | dataclass: `buildings`, `conflicts`, `updated_count` | Merged inventory, recorded conflicts, number of records changed. |
| `ConflictRecord` | frozen dataclass: `building_id`, `field`, `existing_value`, `incoming_value` | One disagreement between two MEASURED values. |
| `load_buildings_file` | `(path: Path) -> list[Building]` | Read a JSON array of `Building`. |
| `write_buildings_csv` | `(buildings, path) -> None` | Flat CSV for downstream runs. |
| `MERGEABLE_FIELDS` | tuple of str | Fields the merge touches. |

## `field_kit.form_gen`

| Name | Signature | Purpose |
|---|---|---|
| `schema_field_names` | `() -> list[str]` | Field names read from `Building.model_fields`. |
| `generate_form_html` | `() -> str` | Self-contained offline HTML form, no external URL. |
| `write_form` | `(out_path: Path \| None = None) -> Path` | Write the form to disk. |

## `field_kit.cli`

```text
field-kit merge INVENTORY SURVEY --out PATH [--csv-out PATH] [--conflicts-out PATH]
field-kit build-form [--out PATH]
```

See the module pages [form_gen](form_gen.md), [merge](merge.md) and [cli](cli.md) for executed examples.
