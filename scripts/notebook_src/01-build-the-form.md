# Tutorial 1: build the offline form

Goal: generate the survey form, check that it works offline, and see where its field list comes from. Every block runs in the test suite; the output blocks are checked against real runs.

## Generate

```python example
from pathlib import Path
from field_kit.form_gen import write_form

path = write_form(Path("out/form.html"))
print(path.name, path.stat().st_size > 1000)
```

```text output
form.html True
```

The command-line equivalent is `field-kit build-form --out out/form.html`, which prints `Wrote form: out/form.html`.

## Offline check

The form must not reference anything on the network. The test suite scans for `http://` and `https://`; you can do the same:

```python example
html = Path("out/form.html").read_text(encoding="utf-8")
print("http://" in html, "https://" in html)
print(html.count("<script"), html.count("<link"))
```

```text output
False False
1 0
```

One inline script, no `<link>` to an external stylesheet. Copy the file to a phone (AirDrop, USB, a messaging app) and open it in the browser; nothing is fetched.

## Where the field list comes from

```python example
from field_kit.form_gen import schema_field_names

print(schema_field_names())
```

```text output
['id', 'location', 'year_built', 'storeys', 'structural_class', 'floor_area', 'occupancy_count']
```

The list is read from `koinon_schema.Building.model_fields`, minus the two bookkeeping fields `field_provenance` and `field_history`. A test (criterion F5) fails if the form's embedded `SCHEMA_FIELDS` and the schema drift apart, so adding a field to the schema forces you to decide what the form does with it.

![Form layout](../_static/img/form_layout.png)

Next: [merge a survey](02-merge-a-survey.md).
