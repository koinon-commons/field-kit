# Properties of the merge

These are properties of `merge_surveys`. Each one is tested; the table says where.

| Property | Statement | Test |
|---|---|---|
| Idempotence | Merging a survey that was already merged changes nothing and records no conflict | F3, `tests/test_acceptance.py` |
| Safety of `MEASURED` | A differing value never changes a `MEASURED` inventory value | F4 |
| No mutation | Inputs are deep-copied; the caller's lists and records are unchanged | `tests/test_properties.py` |
| Order of buildings | Output order is inventory order, then new buildings in survey order | `tests/test_properties.py` |
| Tag monotonicity | No path turns a non-`MEASURED` survey tag into `MEASURED` | `tests/test_merge.py` |
| Conflict count | For \(k\) full-coverage surveys with independent values from \(m\) possible values, the expected conflicts are \((k-1)\,N\,(1-1/m)\) | [Conflict sweep](../gallery.md#conflict-sweep) |

## Idempotence, briefly

Let \(M\) be the state after merging survey \(S\). Every set field of \(S\) then equals the current value (rule 2) or was written from it (rule 4), so a second pass finds equality in every field and takes the no-op branch. The one subtlety is tags: a weaker tag on equal values is adjusted once, after which the second pass is a no-op.

## What is not a property

**Order independence does not hold** when surveys disagree. The first survey to fill an empty field becomes the `MEASURED` value the later ones conflict with, so the kept value depends on the order.

```python example
from itertools import permutations
from koinon_schema import Building
from field_kit.merge import merge_surveys

values = {"A": 1960, "B": 1970, "C": 1980}
for order in ("ABC", "BAC", "CBA"):
    res = merge_surveys([Building(id="X")], [Building(id="X", year_built=values[k]) for k in order])
    print(order, res.buildings[0].year_built, len(res.conflicts))
```

```text output
ABC 1960 2
BAC 1970 2
CBA 1980 2
```

Disagreeing surveys always produce conflicts (here 2 whatever the order), so nothing is silently wrong; but the stored value is not a vote. This is why the tool refuses to call any value "resolved".

![Order dependence](../_static/img/order_dependence.png)

*Figure: all six orders of three disagreeing SYNTHETIC surveys. The kept year follows the first survey; conflicts are always 2. From `scripts/figures/make_order.py`.*
