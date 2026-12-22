# How to validate a survey export before merging

`load_buildings_file` validates every record against `koinon_schema.Building`, so loading is the validation step:

```python example
import json
from pathlib import Path
from pydantic import ValidationError
from field_kit.merge import load_buildings_file

good = Path("good.json")
good.write_text(json.dumps([{"id": "SYN-9", "storeys": 3}]), encoding="utf-8")
print(len(load_buildings_file(good)))

bad = Path("bad.json")
bad.write_text(json.dumps([{"id": "SYN-9", "storeys": 0}]), encoding="utf-8")
try:
    load_buildings_file(bad)
except ValidationError as err:
    first = err.errors()[0]
    print(first.get("loc"), first.get("type"))

notlist = Path("notlist.json")
notlist.write_text(json.dumps({"id": "SYN-9"}), encoding="utf-8")
try:
    load_buildings_file(notlist)
except ValueError as err:
    print("ValueError:", "JSON array" in str(err))
```

```text output
1
('storeys',) greater_than_equal
ValueError: True
```

`storeys` must be between 1 and 200, `year_built` between 1600 and 2100, `latitude` and `longitude` within their ranges, and a `Quantity` needs a non-empty unit. The merge refuses nothing silently: an invalid record stops the run with the field named.
