# Tutorial 3: conflicts and idempotence

Goal: see the two behaviours that make the merge safe to re-run: identical surveys change nothing, and disagreeing `MEASURED` values are reported, not resolved.

```python example
from koinon_schema import Building
from field_kit.merge import merge_surveys

first = merge_surveys([Building(id="SYN-1")], [Building(id="SYN-1", year_built=1968)])
print(first.buildings[0].year_built, first.updated_count)
```

```text output
1968 1
```

## Idempotence

```python example
again = merge_surveys(first.buildings, [Building(id="SYN-1", year_built=1968)])
print(again.updated_count, len(again.conflicts), again.buildings == first.buildings)
```

```text output
0 0 True
```

Merging the same survey twice changes nothing the second time (criterion F3). You can re-run a merge after a sync hiccup without double-counting.

## A conflict

```python example
clash = merge_surveys(first.buildings, [Building(id="SYN-1", year_built=1972)])
print(clash.buildings[0].year_built, len(clash.conflicts))
print(clash.conflicts[0])
```

```text output
1968 1
ConflictRecord(building_id='SYN-1', field='year_built', existing_value=1968, incoming_value=1972)
```

The inventory keeps 1968 and the disagreement is recorded with both values. No winner is picked: a person has to look (criterion F4). The [how-to on resolving conflicts](../howto/resolve-conflicts.md) shows the workflow.

![Merge outcomes](../_static/img/merge_flow.png)

Next: [provenance and history](04-provenance-and-history.md).
