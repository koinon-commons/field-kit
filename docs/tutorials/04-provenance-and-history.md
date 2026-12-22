# Tutorial 4: provenance tags and field history

Goal: see how an `ASSUMED` value is replaced, where the old value goes, and why a `SYNTHETIC` survey value is never upgraded.

## Replacing an assumed value

```python example
from koinon_schema import Building, Provenance
from field_kit.merge import merge_surveys

inv = [Building(id="SYN-2", year_built=1950, field_provenance={"year_built": Provenance.ASSUMED})]
res = merge_surveys(inv, [Building(id="SYN-2", year_built=1962)])
b = res.buildings[0]
print(b.year_built, b.field_provenance["year_built"].value)
print(b.field_history)
```

```text output
1962 MEASURED
{'year_built': [{'value': 1950, 'provenance': 'ASSUMED'}]}
```

The assumed 1950 is not lost: it is appended to `field_history["year_built"]` with its tag.

## Tags are never upgraded

```python example
syn = merge_surveys(
    [Building(id="SYN-3")],
    [Building(id="SYN-3", storeys=3, field_provenance={"storeys": Provenance.SYNTHETIC})],
)
print(syn.buildings[0].storeys, syn.buildings[0].field_provenance["storeys"].value)
```

```text output
3 SYNTHETIC
```

A survey that says its value is `SYNTHETIC` (or `ILLUSTRATIVE`, `ASSUMED`, `DEFAULT`) keeps that tag. Only an untagged or explicitly `MEASURED` survey value becomes `MEASURED`.

## A weaker survey cannot overwrite a measured value

```python example
weak = merge_surveys(
    res.buildings,
    [Building(id="SYN-2", year_built=1990, field_provenance={"year_built": Provenance.ASSUMED})],
)
print(weak.buildings[0].year_built, [c.incoming_value for c in weak.conflicts])
```

```text output
1962 [1990]
```

The difference is recorded as a conflict and the `MEASURED` value stays. See [Provenance](../theory/provenance.md) for the full tag table.

![Field lifecycle](../_static/img/lifecycle.png)

*Figure: one SYNTHETIC building's `year_built` through an inventory plus three merges, from `scripts/figures/make_lifecycle.py`. The third survey disagrees with the now-`MEASURED` 1962 and is recorded as a conflict.*

Next: [a whole campaign](05-a-campaign.md).
