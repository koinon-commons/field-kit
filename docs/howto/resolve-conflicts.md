# How to find and resolve conflicts

A conflict means two `MEASURED` sources disagree. field-kit keeps the inventory value and tells you; it never chooses.

1. Run the merge with `--conflicts-out`:

    ```bash
    field-kit merge inventory.json survey.json --out merged.json --conflicts-out conflicts.json
    ```

2. Open `conflicts.json`. Each entry has `building_id`, `field`, `existing_value` and `incoming_value`. For `location`, `floor_area` and `occupancy_count` the values are dicts including their provenance tag.
3. Decide, in the field or from other records, which value is right. This is a human judgement; the tool offers no rule for it.
4. If the survey is right, edit the inventory JSON: set the field to the correct value and remove or retag the old one, then re-merge the survey. If the inventory is right, do nothing: the conflict will simply recur if you re-merge the same survey, which is a useful reminder to correct the survey file.
5. Keep `conflicts.json` with the campaign record.

Tip: because the first survey to fill an empty field fixes the `MEASURED` value that later surveys are compared with, a conflict names two sources but does not say which is more trustworthy. See [Limitations](../limitations.md).
