# Decisions

- Generated the HTML form's `SCHEMA_FIELDS` list directly from `koinon_schema.Building.model_fields` (excluding internal metadata `field_provenance` and `field_history`) so the form and schema stay synchronized.
- Stored per-building survey conflicts in a separate `conflicts.json` report alongside `merged.json`, leaving conflicting inventory values unchanged until a human resolves them.
- Catch-up exception to hard rule 10 (one time): the repo passed its gate before criteria D1-D4 existed, so D1-D4 were appended to `gates.json`. Only additions; no existing criterion changed. `scripts/gate.py` already runs one `pytest -k <id>` per criterion in `gates.json`, so it needed no edit and the D tests in `tests/test_docs.py` are picked up automatically.
- D4 lists the seven pre-rule commit subjects as legacy because history is not rewritten; every later commit must carry an allowed prefix.
- Tags added retroactively: `v0.1.0-alpha.1` on the form generator commit, `v0.1.0-alpha.2` on the last pre-gate code commit, `v0.1.0` on the final commit. pyproject version was already 0.1.0.
