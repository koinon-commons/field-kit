# Module field_kit.cli

Purpose: the `field-kit` command with two subcommands.

```text
field-kit merge INVENTORY SURVEY --out PATH [--csv-out PATH] [--conflicts-out PATH]
field-kit build-form [--out PATH]
```

| Flag | Meaning |
|---|---|
| `INVENTORY` | Existing inventory, JSON array of `Building` |
| `SURVEY` | Survey export, JSON array of `Building` |
| `--out PATH` | Merged inventory JSON (required) |
| `--csv-out PATH` | Optional flat CSV |
| `--conflicts-out PATH` | Optional JSON list of conflict records |
| `build-form --out PATH` | HTML output path; default rewrites the packaged `form/index.html` |

Inputs: JSON arrays of `Building`. Outputs: merged inventory JSON, optional CSV, optional conflicts JSON, or the HTML form. Exit code 0 on success. Merge prints `Merged N survey records; conflicts=K`; conflicts do not change the exit code. Provenance and uncertainty behaviour is that of [merge](merge.md).

```python example
import tempfile
from pathlib import Path
from field_kit.cli import main

out = Path(tempfile.mkdtemp()) / "form.html"
assert main(["build-form", "--out", str(out)]) == 0
assert out.exists()
```

## Reference

::: field_kit.cli
    options:
      show_root_heading: false
      show_root_toc_entry: false
      docstring_style: numpy
      show_source: false
