# Gate Report: field-kit

| ID | Status | Description |
| --- | --- | --- |
| ruff-check | PASS | Ruff lint check |
| ruff-format | PASS | Ruff format check |
| pyright | PASS | Pyright basic type check |
| pytest | PASS | Full test suite (14 passed) |
| license-gate | PASS | Permissive license check |
| F1 | PASS | the form file contains no external URL (test by scanning it). |
| F2 | PASS | an export from the bundled sample validates against the schema. |
| F3 | PASS | merging the same file twice changes nothing the second time. |
| F4 | PASS | two conflicting values for one field produce a conflict record and leave the inventory value unchanged. |
| F5 | PASS | the form's field list is generated from the schema, and a test fails if they drift apart. |
| D1 | PASS | every module under src/ has a docs/ page. |
| D2 | PASS | every code block marked as an example in docs/ runs. |
| D3 | PASS | CHANGELOG.md has a section for every tag and the pyproject.toml version matches the latest tag. |
| D4 | PASS | no commit subject lacks an allowed prefix or contains an attribution trailer. |

## Illustrative or Stubbed Items
- None. Photos are documented as out of scope for this version in `README.md`.

## Notes / Open Questions
- Survey conflicts are written to `conflicts.json` without modifying the existing `MEASURED` field value.
- D1-D4 added later as a catch-up; the seven earliest commits predate the prefix rule and are listed as legacy in `tests/test_docs.py`.
