# Decisions

- Generated the HTML form's `SCHEMA_FIELDS` list directly from `koinon_schema.Building.model_fields` (excluding internal metadata `field_provenance` and `field_history`) so the form and schema stay synchronized.
- Stored per-building survey conflicts in a separate `conflicts.json` report alongside `merged.json`, leaving conflicting inventory values unchanged until a human resolves them.
