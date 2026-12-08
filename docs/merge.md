# Module field_kit.merge

Purpose: merge survey `Building` records into an inventory. Merged fields are tagged `MEASURED`; prior values go to `field_history`. Re-merging the same survey changes nothing (F3). Two differing `MEASURED` values for one field produce a `ConflictRecord` and leave the inventory value unchanged (F4).

Inputs: lists of `Building`. Outputs: `MergeResult` (buildings, conflicts, updated count). Provenance: `MEASURED` for merged survey fields, original tags otherwise. No uncertainty is attached; conflicts are reported, not resolved.

```python example
from koinon_schema import Building
from field_kit.merge import merge_surveys

first = merge_surveys([Building(id="B1")], [Building(id="B1", year_built=1968)])
again = merge_surveys(first.buildings, [Building(id="B1", year_built=1968)])
assert again.updated_count == 0 and again.conflicts == []
clash = merge_surveys(first.buildings, [Building(id="B1", year_built=1972)])
assert clash.buildings[0].year_built == 1968 and len(clash.conflicts) == 1
```
