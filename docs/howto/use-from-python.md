# How to call the merge from Python

```python example
from koinon_schema import Building
from field_kit import ConflictRecord, MergeResult, merge_surveys

inv = [Building(id="SYN-1", year_built=1960)]
res: MergeResult = merge_surveys(inv, [Building(id="SYN-1", storeys=2), Building(id="SYN-2")])
print([b.id for b in res.buildings], res.updated_count)
print(inv[0].storeys)
```

```text output
['SYN-1', 'SYN-2'] 2
None
```

Inputs are never mutated (the last line shows the original inventory is untouched). `updated_count` counts buildings added or changed. To serialise like the CLI does:

```python
import json

payload = json.dumps([b.model_dump(mode="json") for b in res.buildings], indent=2)
conflicts = [dataclasses.asdict(c) for c in res.conflicts]  # ConflictRecord is a dataclass
```
