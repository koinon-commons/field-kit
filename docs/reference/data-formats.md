# Data formats

All files are UTF-8 JSON arrays of `koinon_schema.Building` records, except the conflicts file and the CSV.

## Inventory and survey export

```json
[
  {
    "id": "SCH-003",
    "storeys": 2,
    "structural_class": { "ILL_CLASS_B": 1.0 },
    "floor_area": { "value": 1450.0, "unit": "m2", "provenance": "MEASURED" }
  }
]
```

Only `id` is required. `structural_class` is a probability per class (values in [0, 1], summing to 1). Quantities need `value`, a non-empty `unit` and a `provenance`.

## Merged inventory (`--out`)

The same records, with `field_provenance` and `field_history` filled in for merged fields, written with `model_dump(mode="json")` and indent 2.

## Conflicts file (`--conflicts-out`)

```json
[
  {
    "building_id": "SYN-1",
    "field": "year_built",
    "existing_value": 1968,
    "incoming_value": 1972
  }
]
```

A list of `ConflictRecord` dataclasses via `dataclasses.asdict`. Empty list when nothing disagrees.

## CSV (`--csv-out`)

Columns: `id, latitude, longitude, precision_m, year_built, storeys, structural_class, floor_area, occupancy_count`. See [the CSV how-to](../howto/csv-and-downstream.md).

## Measure-next list (form input)

An optional JSON array of objects with `building_id` and `field`, read only by the form to display reminders.
