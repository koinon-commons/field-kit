"""Generate the self-contained offline field survey HTML form from koinon_schema.

The form is one HTML file with inline CSS and JavaScript and no external URL, so
it works on a phone with no connection. It records building attributes only and
exports a JSON array that :func:`field_kit.merge.load_buildings_file` reads.

Attributes
----------
INTERNAL_FIELDS : frozenset of str
    ``Building`` fields that are bookkeeping rather than survey answers
    (``field_provenance`` and ``field_history``); excluded from the form's
    ``SCHEMA_FIELDS`` list.
"""

from __future__ import annotations

import json
from pathlib import Path

from koinon_schema import Building

INTERNAL_FIELDS = frozenset({"field_provenance", "field_history"})


def schema_field_names() -> list[str]:
    """Return the ordered list of surveyable ``Building`` fields.

    Returns
    -------
    list of str
        Field names from ``koinon_schema.Building.model_fields`` in declaration
        order, without :data:`INTERNAL_FIELDS`. The form embeds this list and a
        test fails if the form and the schema drift apart.
    """
    return [name for name in Building.model_fields if name not in INTERNAL_FIELDS]


def generate_form_html() -> str:
    """Render the self-contained survey form.

    Returns
    -------
    str
        A complete HTML document with inline CSS and JavaScript and no external
        URL. Numeric inputs carry the ``Building`` bounds (for example year
        1600 to 2100). Floor area and occupancy are exported as ``Quantity``
        objects in ``m2`` and ``persons`` tagged ``MEASURED``; a location is
        exported with ``precision_m`` 10.0.
    """
    fields_json = json.dumps(schema_field_names())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Koinon Field Kit Survey</title>
<style>
  body {{
    font-family: system-ui, sans-serif;
    max-width: 640px;
    margin: 1rem auto;
    padding: 0 1rem;
    background: #f8fafc;
    color: #0f172a;
  }}
  h1 {{ font-size: 1.4rem; }}
  label {{ display: block; font-weight: 600; margin-top: 1rem; }}
  input, select, button {{
    width: 100%; min-height: 48px; font-size: 1rem; padding: 0.6rem;
    margin-top: 0.35rem; box-sizing: border-box; border-radius: 8px; border: 1px solid #94a3b8;
  }}
  button {{
    background: #0f766e; color: #ffffff; border: none;
    font-weight: 700; margin-top: 1.25rem; cursor: pointer;
  }}
  .card {{
    background: #ffffff; padding: 1rem; border-radius: 10px;
    border: 1px solid #cbd5e1; margin-top: 1rem;
  }}
  .note {{ font-size: 0.9rem; color: #475569; }}
</style>
</head>
<body>
<h1>Koinon Field Kit (Offline Survey)</h1>
<p class="note">
  Records building attributes only. No personal data. Photos are out of scope in this version.
</p>

<div class="card">
  <label for="mnFile">Load Measure-Next List (JSON, optional)</label>
  <input id="mnFile" type="file" accept=".json">
  <div id="mnList" class="note"></div>
</div>

<div class="card">
  <label for="building_id">Building ID (required)</label>
  <input id="building_id" type="text" placeholder="e.g. SCH-003">

  <label for="year_built">Year Built</label>
  <input id="year_built" type="number" min="1600" max="2100">

  <label for="storeys">Storeys</label>
  <input id="storeys" type="number" min="1" max="200">

  <label for="structural_class">Structural Class</label>
  <input id="structural_class" type="text" placeholder="e.g. ILL_CLASS_B">

  <label for="floor_area">Floor Area (m2)</label>
  <input id="floor_area" type="number" step="any" min="0">

  <label for="occupancy_count">Occupancy Count (persons)</label>
  <input id="occupancy_count" type="number" step="1" min="0">

  <label for="latitude">Latitude</label>
  <input id="latitude" type="number" step="any" min="-90" max="90">

  <label for="longitude">Longitude</label>
  <input id="longitude" type="number" step="any" min="-180" max="180">

  <button id="addBtn" type="button">Add Building Observation</button>
  <button id="exportBtn" type="button">Export Survey JSON</button>
</div>

<pre id="preview" class="card"></pre>

<script>
const SCHEMA_FIELDS = {fields_json};
const observations = [];

document.getElementById("mnFile").addEventListener("change", (ev) => {{
  const file = ev.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {{
    try {{
      const items = JSON.parse(reader.result);
      const summary = items.slice(0, 8).map(it => it.building_id + ": " + it.field).join(", ");
      document.getElementById("mnList").textContent = "Priority fields: " + summary;
    }} catch (e) {{
      document.getElementById("mnList").textContent = "Could not parse measure-next JSON.";
    }}
  }};
  reader.readAsText(file);
}});

document.getElementById("addBtn").addEventListener("click", () => {{
  const id = document.getElementById("building_id").value.trim();
  if (!id) return;
  const rec = {{ id: id }};
  const yb = document.getElementById("year_built").value;
  if (yb) rec.year_built = parseInt(yb, 10);
  const st = document.getElementById("storeys").value;
  if (st) rec.storeys = parseInt(st, 10);
  const sc = document.getElementById("structural_class").value.trim();
  if (sc) rec.structural_class = {{ [sc]: 1.0 }};
  const fa = document.getElementById("floor_area").value;
  if (fa) rec.floor_area = {{ value: parseFloat(fa), unit: "m2", provenance: "MEASURED" }};
  const oc = document.getElementById("occupancy_count").value;
  if (oc) {{
    rec.occupancy_count = {{ value: parseFloat(oc), unit: "persons", provenance: "MEASURED" }};
  }}
  const lat = document.getElementById("latitude").value;
  const lon = document.getElementById("longitude").value;
  if (lat && lon) {{
    rec.location = {{
      latitude: parseFloat(lat),
      longitude: parseFloat(lon),
      precision_m: 10.0,
      provenance: "MEASURED",
    }};
  }}
  observations.push(rec);
  document.getElementById("preview").textContent = JSON.stringify(observations, null, 2);
}});

document.getElementById("exportBtn").addEventListener("click", () => {{
  const blob = new Blob([JSON.stringify(observations, null, 2)], {{ type: "application/json" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "survey_export.json";
  a.click();
}});
</script>
</body>
</html>
"""


def write_form(out_path: Path | None = None) -> Path:
    """Write the generated HTML form to disk.

    Parameters
    ----------
    out_path : pathlib.Path or None, optional
        Destination file. Parent directories are created. When ``None`` the
        packaged copy ``field_kit/form/index.html`` is rewritten.

    Returns
    -------
    pathlib.Path
        The path written.
    """
    target = out_path or (Path(__file__).resolve().parent / "form" / "index.html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(generate_form_html(), encoding="utf-8")
    return target
