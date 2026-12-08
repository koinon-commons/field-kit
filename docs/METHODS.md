# Methods

field-kit implements no numerical equations. It applies one merge rule per building and field:

- If the inventory field is missing or not `MEASURED`, the survey value replaces it and the prior value is appended to `field_history`. The new value carries the survey's tag for that field: untagged or `MEASURED` becomes `MEASURED`; `SYNTHETIC`, `ILLUSTRATIVE`, `ASSUMED` and `DEFAULT` are kept, never upgraded.
- If the survey value equals the existing `MEASURED` value, nothing changes (idempotent).
- If the inventory field is `MEASURED` and the survey value differs (whatever its tag), the inventory is unchanged and a conflict record is written. A non-`MEASURED` survey never downgrades a `MEASURED` field.

Constants: none. The form field list derives from the `koinon-schema` `Building` model, not from any external source.
