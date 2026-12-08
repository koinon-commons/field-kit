# Methods

field-kit implements no numerical equations. It applies one merge rule per building and field:

- If the inventory field is missing or not `MEASURED`, the survey value replaces it, is tagged `MEASURED`, and the prior value is appended to `field_history`.
- If the survey value equals the existing `MEASURED` value, nothing changes (idempotent).
- If both are `MEASURED` and differ, the inventory is unchanged and a conflict record is written.

Constants: none. The form field list derives from the `koinon-schema` `Building` model, not from any external source.
