# How to produce a CSV for downstream tools

```bash
field-kit merge inventory.json survey.json --out merged.json --csv-out merged.csv
```

The CSV has the columns `id, latitude, longitude, precision_m, year_built, storeys, structural_class, floor_area, occupancy_count`. Missing values are empty cells. `structural_class` is the class-probability dict serialised as JSON inside the cell. `floor_area` and `occupancy_count` are the numeric `value` only: units (m2, persons), provenance tags, history and uncertainty are not in the CSV. Use `merged.json` whenever provenance matters, and treat the CSV as a convenience export for tools that read flat tables.

From Python:

```python
from pathlib import Path
from field_kit.merge import load_buildings_file, write_buildings_csv

write_buildings_csv(load_buildings_file(Path("merged.json")), Path("merged.csv"))
```
