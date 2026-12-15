# Theory and method

`field-kit` does not estimate anything; it applies a small set of deterministic merge rules so that field observations keep their provenance and disagreements stay visible. This page states the rules exactly as `field_kit.merge.merge_surveys` implements them.

## Setting

An inventory is a list of records `I = {b_i}` keyed by building id. A survey is a list of records `S = {s_j}` of the same type (`koinon_schema.Building`). Each mergeable field `f` in
`{location, year_built, storeys, structural_class, floor_area, occupancy_count}` carries a provenance tag `p(f)` in `{MEASURED, ASSUMED, DEFAULT, SYNTHETIC, ILLUSTRATIVE}`.

## Survey tag

For an incoming value \(v\) the survey tag is

\[
t(v) =
\begin{cases}
p_{\text{explicit}} & \text{if the survey attaches a non-MEASURED tag (in } \texttt{field\_provenance} \text{ or inside a Location/Quantity)}\\
\text{MEASURED} & \text{otherwise (untagged or tagged MEASURED)}
\end{cases}
\]

A tag is never upgraded to `MEASURED`.

## Merge rules for a field with incoming value \(v\) and current value \(c\)

1. **No record.** The building is added with each field tagged \(t(v)\).
2. **Equal.** If \(c = v\) (comparison ignores the embedded tag) the merge is a no-op, so re-merging the same survey changes nothing (idempotence).
3. **Conflict.** If \(c \neq v\) and \(c\) is `MEASURED`, the inventory value is kept and a `ConflictRecord(building_id, field, existing_value, incoming_value)` is emitted. No winner is picked.
4. **Update.** Otherwise the value is written with tag \(t(v)\) and the prior value, if any, is appended to `field_history[f]` with its tag.

Rule 3 means a non-`MEASURED` survey can never overwrite or downgrade a `MEASURED` value either; the difference is recorded as a conflict.

## Properties checked by the tests

| Property | Test |
|---|---|
| Idempotent re-merge | F3 in `tests/test_acceptance.py` |
| Conflicts leave inventory unchanged | F4 |
| Form fields equal schema fields | F5 |
| Form has no external URL | F1 |
| No verdict language in package code | `tests/test_no_verdicts.py` |

## What this is not

No uncertainty is attached, no values are averaged, and no safety, occupancy or structural verdict is issued. The tool records who said what, and where they disagree.

## References

- Provenance tags and the `Building` record: [`koinon-schema`](https://github.com/koinon-commons/koinon-schema).
- Moreau, L. et al. (2013). PROV-DM: the PROV data model. W3C Recommendation, for the general idea of recording where a value came from.
