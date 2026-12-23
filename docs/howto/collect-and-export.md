# How to collect observations and export them

1. Build the form: `field-kit build-form --out form.html`.
2. Put `form.html` on each surveyor's phone. It needs no network and no app.
3. Open it in the phone browser. For each building enter the **Building ID** (required) and any of year built, storeys, structural class, floor area (m2), occupancy count (persons) and latitude/longitude. Leave unknown fields empty; empty fields are omitted from the export, never written as zero.
4. Tap **Add Building Observation** after each building. The preview box shows the JSON so far.
5. Tap **Export Survey JSON**. The browser downloads `survey_export.json`.
6. Bring the file back and merge it (see [Tutorial 2](../tutorials/02-merge-a-survey.ipynb)).

What the form writes, per observation:

| Input | JSON written |
|---|---|
| Building ID | `"id": "SCH-003"` |
| Year built, storeys | integers |
| Structural class `ILL_CLASS_B` | `"structural_class": {"ILL_CLASS_B": 1.0}` (probability 1.0 on one class) |
| Floor area | `{"value": 1450.0, "unit": "m2", "provenance": "MEASURED"}` |
| Occupancy count | `{"value": 120.0, "unit": "persons", "provenance": "MEASURED"}` |
| Latitude and longitude (both needed) | `{"latitude": ..., "longitude": ..., "precision_m": 10.0, "provenance": "MEASURED"}` |

The form records building attributes only. There is no field for names, photos or any personal data.

The optional "Load Measure-Next List" input accepts a JSON array of objects with `building_id` and `field` and shows the first eight as a reminder of what to prioritise. It does not change what is exported.
