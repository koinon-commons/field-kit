# Worked examples

All inputs are SYNTHETIC.

## 1. Merge a survey from the command line

```bash
uv run field-kit merge examples/inventory.json examples/survey_export.json --out out/merged.json
```

Output (real run):

```text
Merged 1 survey records; conflicts=0
```

In `out/merged.json`, building `SCH-003` now has `storeys`, `structural_class` and `floor_area` tagged `MEASURED` in `field_provenance`, while its original `year_built` of 1975 is untouched.

## 2. Detect a conflict

```python
from koinon_schema import Building
from field_kit.merge import merge_surveys

first = merge_surveys([Building(id="SYN-1")], [Building(id="SYN-1", year_built=1968)])
clash = merge_surveys(first.buildings, [Building(id="SYN-1", year_built=1972)])
print(clash.buildings[0].year_built, len(clash.conflicts))
print(clash.conflicts[0])
```

Output (real run):

```text
1968 1
ConflictRecord(building_id='SYN-1', field='year_built', existing_value=1968, incoming_value=1972)
```

![Merge outcomes](_static/img/merge_flow.png)

## 3. Build the offline form

```bash
uv run field-kit build-form --out out/form.html
```

![Form layout](_static/img/form_layout.png)

## 4. Merge several surveys and summarise quality

`scripts/figures/make_quality.py` merges three overlapping synthetic surveys into a 40-building inventory. In the default seed the conflicts per survey are 0, 13 and 11 (real run).

![Data quality](_static/img/data_quality.png)
