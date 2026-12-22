# Merge rules

`field-kit` does not estimate anything; it applies a small set of deterministic merge rules so that field observations keep their provenance and disagreements stay visible. This page states the rules exactly as `field_kit.merge.merge_surveys` implements them.

## Setting

An inventory is a list of records \(I = \{b_i\}\) keyed by building id. A survey is a list of records \(S = \{s_j\}\) of the same type (`koinon_schema.Building`). Each mergeable field \(f\) in the set \(F\) = {`location`, `year_built`, `storeys`, `structural_class`, `floor_area`, `occupancy_count`} carries a provenance tag \(p(f)\) in {`MEASURED`, `ASSUMED`, `DEFAULT`, `SYNTHETIC`, `ILLUSTRATIVE`}. Surveys are applied in list order.

## Survey tag

For an incoming value \(v\) of field \(f\) in survey record \(s\), the tag the survey carries is

\[
t(v) =
\begin{cases}
p_{\text{explicit}} & \text{if } s \text{ attaches a non-MEASURED tag (in } \texttt{field\_provenance} \text{ or inside a Location/Quantity)}\\
\text{MEASURED} & \text{otherwise (untagged or tagged MEASURED)}
\end{cases}
\]

If both the `field_provenance` entry and the embedded tag are non-`MEASURED`, the `field_provenance` entry wins. A tag is never upgraded to `MEASURED`.

## Rules for incoming value \(v\) and current value \(c\)

Fields the survey leaves unset are skipped. For each set field:

1. **No record.** A building id absent from the inventory is added with each field tagged \(t(v)\).
2. **Equal.** If \(c = v\) the merge is a no-op. Equality ignores the tag embedded in a `Location` or `Quantity`; if the values are equal but the current tag is weaker than \(t(v)\) and not `MEASURED`, the tag is adjusted to \(t(v)\) and the building counts as updated.
3. **Conflict.** If \(c \ne v\) and \(c\) exists and is `MEASURED`, the inventory value is kept and a `ConflictRecord(building_id, field, existing_value, incoming_value)` is emitted. No winner is picked.
4. **Update.** Otherwise the value is written with tag \(t(v)\) and the prior value, if any, is appended to `field_history[f]` as `{"value": c, "provenance": p(c)}` (a missing prior tag is recorded as `ASSUMED`).

Rule 3 means a non-`MEASURED` survey can never overwrite or downgrade a `MEASURED` value either: the difference is recorded as a conflict.

Decision table, for a value that differs from the current one:

| Current value | Survey tag | Outcome |
|---|---|---|
| empty | any | written with the survey tag |
| non-`MEASURED` | any | replaced; old value to `field_history` |
| `MEASURED` | any | **conflict**; inventory unchanged |

## What this is not

No uncertainty is attached, no values are averaged, and no safety, occupancy or structural verdict is issued. The tool records who said what, and where they disagree.

Next: [Provenance](provenance.md) and [Properties](properties.md).
