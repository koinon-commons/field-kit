# Module field_kit.form_gen

Purpose: generate the self-contained offline HTML survey form. The field list is read from `koinon_schema.Building.model_fields` (minus `field_provenance` and `field_history`), so the form cannot drift from the schema (criterion F5).

Inputs: none. Outputs: HTML text (`generate_form_html`), a field-name list (`schema_field_names`), or a written file (`write_form`). The form has no external URL (F1). Values entered on the form are tagged `MEASURED` at merge time. No uncertainty is produced here. Usage: [Tutorial 1](tutorials/01-build-the-form.ipynb) and the [collection how-to](howto/collect-and-export.md).

```python example
from field_kit.form_gen import generate_form_html, schema_field_names

names = schema_field_names()
html = generate_form_html()
assert "id" in names and "http://" not in html and "https://" not in html
```

## Reference

::: field_kit.form_gen
    options:
      show_root_heading: false
      show_root_toc_entry: false
      docstring_style: numpy
      members_order: source
      show_source: false
