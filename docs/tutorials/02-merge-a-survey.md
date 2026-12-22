# Tutorial 2: merge a survey

Goal: take the bundled inventory and a survey export, merge them, and read what changed. All inputs are SYNTHETIC.

## The inputs

```python example
import json
from pathlib import Path

inv_raw = json.loads((ROOT / "examples" / "inventory.json").read_text(encoding="utf-8"))
srv_raw = json.loads((ROOT / "examples" / "survey_export.json").read_text(encoding="utf-8"))
print([b["id"] for b in inv_raw], [b["id"] for b in srv_raw])
print(sorted(srv_raw[0]))
```

```text output
['SCH-001', 'SCH-003'] ['SCH-003']
['floor_area', 'id', 'storeys', 'structural_class']
```

The survey touches one building, `SCH-003`, which the inventory already has with only a `year_built`.

## Merge with the CLI

```python example
from field_kit.cli import main

main(
    [
        "merge",
        str(ROOT / "examples" / "inventory.json"),
        str(ROOT / "examples" / "survey_export.json"),
        "--out",
        "out/merged.json",
        "--conflicts-out",
        "out/conflicts.json",
        "--csv-out",
        "out/merged.csv",
    ]
)
```

```text output
Merged 1 survey records; conflicts=0
```

## Read the result

```python example
merged = json.loads(Path("out/merged.json").read_text(encoding="utf-8"))
b = next(x for x in merged if x["id"] == "SCH-003")
print(b["year_built"], b["storeys"], b["structural_class"])
print(b["field_provenance"])
print(json.loads(Path("out/conflicts.json").read_text(encoding="utf-8")))
print(Path("out/merged.csv").read_text(encoding="utf-8").splitlines()[0])
```

```text output
1975 2 {'ILL_CLASS_B': 1.0}
{'storeys': 'MEASURED', 'structural_class': 'MEASURED', 'floor_area': 'MEASURED'}
[]
id,latitude,longitude,precision_m,year_built,storeys,structural_class,floor_area,occupancy_count
```

Reading it:

- `year_built` (1975) is untouched: the survey did not mention it.
- `storeys` and `structural_class` were empty, so the survey values were written and tagged `MEASURED`.
- `floor_area` came in as a `Quantity` already tagged `MEASURED`; it is also recorded in `field_provenance`.
- `SCH-001` is not in the survey and is unchanged.
- The conflicts file is an empty list: nothing disagreed.

Next: [what a conflict looks like](03-conflicts.md).
