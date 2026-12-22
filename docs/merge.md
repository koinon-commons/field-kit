# Module field_kit.merge

Purpose: merge survey `Building` records into an inventory. Each merged field keeps the provenance tag the survey carries for it: untagged or `MEASURED` survey fields become `MEASURED`, while `SYNTHETIC`, `ILLUSTRATIVE`, `ASSUMED` and `DEFAULT` tags are kept and never upgraded. The survey tag is read from `field_provenance` and from the tag embedded in a `Location` or `Quantity`; any non-`MEASURED` tag wins. A non-`MEASURED` survey never overwrites or downgrades an existing `MEASURED` value (a differing value is recorded as a conflict). Prior values go to `field_history`. Re-merging the same survey changes nothing (F3). Two differing `MEASURED` values for one field produce a `ConflictRecord` and leave the inventory value unchanged (F4).

Inputs: lists of `Building`. Outputs: `MergeResult` (buildings, conflicts, updated count). Provenance: the survey's own tag per field (`MEASURED` if untagged or tagged `MEASURED`), original tags otherwise. No uncertainty is attached; conflicts are reported, not resolved. The rules are stated in [Merge rules](theory/merge-rules.md).

```python example
from koinon_schema import Building
from field_kit.merge import merge_surveys

first = merge_surveys([Building(id="B1")], [Building(id="B1", year_built=1968)])
again = merge_surveys(first.buildings, [Building(id="B1", year_built=1968)])
assert again.updated_count == 0 and again.conflicts == []
clash = merge_surveys(first.buildings, [Building(id="B1", year_built=1972)])
assert clash.buildings[0].year_built == 1968 and len(clash.conflicts) == 1

from koinon_schema import Provenance

synth = merge_surveys(
    [Building(id="B2")],
    [Building(id="B2", storeys=2, field_provenance={"storeys": Provenance.SYNTHETIC})],
)
assert synth.buildings[0].field_provenance["storeys"] == Provenance.SYNTHETIC
```

## Reference

::: field_kit.merge
    options:
      show_root_heading: false
      show_root_toc_entry: false
      docstring_style: numpy
      members_order: source
      show_source: false
