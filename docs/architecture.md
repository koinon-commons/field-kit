# Architecture

![Architecture](_static/img/architecture.png)

*Figure: data flow, drawn by `scripts/figures/make_architecture.py`. A diagram, not data.*

## Modules

| Module | Responsibility | Depends on |
|---|---|---|
| `field_kit.form_gen` | Render the offline form; derive its field list from the schema | `koinon_schema` |
| `field_kit.merge` | Merge rules, `MergeResult`, `ConflictRecord`, JSON and CSV helpers | `koinon_schema`, `pydantic` (through the schema) |
| `field_kit.cli` | Argument parsing and file output | the two above |
| `field_kit/__init__` | Re-exports the main entry points | the above |

`merge` and `form_gen` do not import each other. The browser form and the merge share only a data contract: the JSON shape of `Building`.

## Control flow of `merge_surveys`

1. Deep-copy the inventory into a dict keyed by id, remembering order.
2. For each survey record: add if the id is new, else compare field by field over `MERGEABLE_FIELDS`.
3. For each set field compute the survey tag, then no-op, conflict or update (see [Merge rules](theory/merge-rules.md)).
4. Re-validate a changed building with `Building.model_validate` so the result is always a valid record.
5. Return buildings in original order with new ones appended.

## Boundaries

- No network access anywhere. The form is offline by construction and tested for it.
- No persistence beyond the files the CLI writes.
- No verdicts: a test scans package code for verdict language.
- `koinon-schema` owns validation; field-kit adds no validation of its own beyond argument handling.
