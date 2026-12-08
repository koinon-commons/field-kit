# Module field_kit.cli

Purpose: the `field-kit` command with two subcommands: `merge INVENTORY SURVEY --out PATH [--csv-out PATH] [--conflicts-out PATH]` and `build-form [--out PATH]`.

Inputs: JSON arrays of `Building`. Outputs: merged inventory JSON, optional CSV for school-screen, optional conflicts JSON, or the HTML form. Returns exit code 0 on success. Provenance and uncertainty behaviour is that of [merge](merge.md).

```python example
import tempfile
from pathlib import Path
from field_kit.cli import main

out = Path(tempfile.mkdtemp()) / "form.html"
assert main(["build-form", "--out", str(out)]) == 0
assert out.exists()
```
