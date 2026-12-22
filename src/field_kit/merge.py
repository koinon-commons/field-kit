"""Merge validated field survey exports into a building inventory.

The merge is a deterministic, per-building, per-field rule set (see the Theory
page of the documentation). It never averages values, attaches no uncertainty of
its own and issues no structural or occupancy verdict. Disagreements between two
``MEASURED`` values are returned as :class:`ConflictRecord` objects and the
inventory value is left unchanged.

Attributes
----------
MERGEABLE_FIELDS : tuple of str
    Names of the :class:`koinon_schema.Building` fields the merge reads from a
    survey and may write into the inventory. ``id``, ``field_provenance`` and
    ``field_history`` are bookkeeping and are never merged as survey values.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from koinon_schema import Building, Location, Provenance, Quantity

MERGEABLE_FIELDS = (
    "location",
    "year_built",
    "storeys",
    "structural_class",
    "floor_area",
    "occupancy_count",
)


@dataclass(frozen=True)
class ConflictRecord:
    """Recorded conflict when a survey disagrees with a ``MEASURED`` inventory value.

    Attributes
    ----------
    building_id : str
        Identifier of the building the disagreement concerns.
    field : str
        Name of the disagreeing field, one of :data:`MERGEABLE_FIELDS`.
    existing_value : Any
        The value kept in the inventory, JSON-serialisable (a ``Location`` or
        ``Quantity`` is dumped to a dict, including its provenance tag).
    incoming_value : Any
        The value the survey carried, in the same representation, with the
        provenance tag the survey attached to it.
    """

    building_id: str
    field: str
    existing_value: Any
    incoming_value: Any


@dataclass
class MergeResult:
    """Result of merging survey records into an inventory.

    Attributes
    ----------
    buildings : list of koinon_schema.Building
        The merged inventory, in original order with new buildings appended in
        survey order. These are copies; the inputs are not mutated.
    conflicts : list of ConflictRecord
        One record per (building, field, survey) disagreement with a
        ``MEASURED`` inventory value, in the order encountered.
    updated_count : int
        Number of buildings added or changed by the merge. A re-merge of an
        identical survey gives 0.
    """

    buildings: list[Building]
    conflicts: list[ConflictRecord] = field(default_factory=list)
    updated_count: int = 0


def _serialize_field_value(val: Any) -> Any:
    """Return a JSON-serialisable form of a field value (dump Location/Quantity)."""
    if isinstance(val, (Location, Quantity)):
        return val.model_dump(mode="json")
    return val


def _survey_tag(surv: Building, field_name: str, val: Any) -> Provenance:
    """Return the provenance tag the survey carries for one field.

    A field is MEASURED only if every tag the survey attaches to it (the
    ``field_provenance`` entry and any tag embedded in a Location or Quantity)
    is MEASURED or absent. Otherwise the non-MEASURED tag is kept; the
    ``field_provenance`` entry wins when both are non-MEASURED.
    """
    tags: list[Provenance] = []
    explicit = surv.field_provenance.get(field_name)
    if explicit is not None:
        tags.append(explicit)
    if isinstance(val, (Location, Quantity)):
        tags.append(val.provenance)
    for tag in tags:
        if tag != Provenance.MEASURED:
            return tag
    return Provenance.MEASURED


def _with_provenance(val: Any, tag: Provenance) -> Any:
    """Return ``val`` with its embedded provenance set to ``tag`` (copy, if embedded)."""
    if isinstance(val, (Location, Quantity)):
        return val.model_copy(update={"provenance": tag})
    return val


def _comparable(val: Any) -> Any:
    """Serialise a value for comparison, ignoring its embedded provenance tag."""
    out = _serialize_field_value(val)
    if isinstance(out, dict):
        out = {k: v for k, v in out.items() if k != "provenance"}
    return out


def merge_surveys(inventory: list[Building], surveys: list[Building]) -> MergeResult:
    """Merge validated survey ``Building`` records into an inventory.

    Parameters
    ----------
    inventory : list of koinon_schema.Building
        The existing inventory. Not mutated.
    surveys : list of koinon_schema.Building
        Survey records, applied in list order. A building id not present in the
        inventory is added; otherwise each field in :data:`MERGEABLE_FIELDS`
        that the survey sets is merged by the rules below.

    Returns
    -------
    MergeResult
        Merged buildings, recorded conflicts and the count of changed buildings.

    Notes
    -----
    - Missing or non-MEASURED fields are updated and keep the provenance tag the
      survey carries for that field; untagged or MEASURED survey fields become
      MEASURED. A tag is never upgraded to MEASURED. Prior values are preserved
      in field_history.
    - Identical re-merges are idempotent no-ops.
    - Differing values against an existing MEASURED value leave the inventory
      unchanged and record a conflict; a non-MEASURED survey never downgrades it.
    - The result can depend on survey order when surveys disagree, because the
      first survey to fill an empty field becomes the ``MEASURED`` value the
      later ones conflict with. The Limitations page shows an example.

    Examples
    --------
    >>> from koinon_schema import Building
    >>> res = merge_surveys([Building(id="B1")], [Building(id="B1", storeys=2)])
    >>> res.buildings[0].storeys, res.updated_count, len(res.conflicts)
    (2, 1, 0)
    """
    by_id: dict[str, Building] = {b.id: b.model_copy(deep=True) for b in inventory}
    order: list[str] = [b.id for b in inventory]
    conflicts: list[ConflictRecord] = []
    updated = 0

    for surv in surveys:
        if surv.id not in by_id:
            new_b = surv.model_copy(deep=True)
            for fname in MERGEABLE_FIELDS:
                val = getattr(new_b, fname)
                if val is not None:
                    tag = _survey_tag(surv, fname, val)
                    setattr(new_b, fname, _with_provenance(val, tag))
                    new_b.field_provenance[fname] = tag
            by_id[surv.id] = new_b
            order.append(surv.id)
            updated += 1
            continue

        cur = by_id[surv.id]
        cur_data = cur.model_dump()
        changed = False

        for fname in MERGEABLE_FIELDS:
            inc_val = getattr(surv, fname)
            if inc_val is None:
                continue

            tag = _survey_tag(surv, fname, inc_val)
            inc_measured = _with_provenance(inc_val, tag)
            cur_val = getattr(cur, fname)
            cur_prov = cur.field_provenance.get(fname)

            if _comparable(cur_val) == _comparable(inc_measured):
                if cur_prov != tag and cur_prov != Provenance.MEASURED:
                    cur.field_provenance[fname] = tag
                    if cur_val is not None and isinstance(cur_val, (Location, Quantity)):
                        cur_data[fname] = _serialize_field_value(inc_measured)
                    changed = True
                continue

            if cur_val is not None and cur_prov == Provenance.MEASURED:
                conflicts.append(
                    ConflictRecord(
                        building_id=cur.id,
                        field=fname,
                        existing_value=_serialize_field_value(cur_val),
                        incoming_value=_serialize_field_value(inc_measured),
                    )
                )
                continue

            if cur_val is not None:
                history = cur.field_history.setdefault(fname, [])
                history.append(
                    {
                        "value": _serialize_field_value(cur_val),
                        "provenance": (cur_prov.value if cur_prov else Provenance.ASSUMED.value),
                    }
                )

            cur_data[fname] = _serialize_field_value(inc_measured)
            cur.field_provenance[fname] = tag
            changed = True

        if changed:
            cur_data["field_provenance"] = {k: v.value for k, v in cur.field_provenance.items()}
            cur_data["field_history"] = cur.field_history
            by_id[surv.id] = Building.model_validate(cur_data)
            updated += 1

    return MergeResult(
        buildings=[by_id[bid] for bid in order],
        conflicts=conflicts,
        updated_count=updated,
    )


def load_buildings_file(path: Path) -> list[Building]:
    """Load a list of ``Building`` records from a JSON file.

    Parameters
    ----------
    path : pathlib.Path
        JSON file holding an array of building objects, as written by the
        survey form's export button or by ``field-kit merge --out``.

    Returns
    -------
    list of koinon_schema.Building
        The validated records.

    Raises
    ------
    ValueError
        If the file does not contain a JSON array.
    pydantic.ValidationError
        If any record fails ``Building`` validation.
    """
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError(f"{path} must contain a JSON array of Building records.")
    return [Building.model_validate(item) for item in raw]


def write_buildings_csv(buildings: list[Building], path: Path) -> None:
    """Export ``Building`` records to a flat CSV for downstream runs.

    Provenance tags, history and uncertainty are not written; keep the JSON
    output as the record of truth. Missing fields are written as empty strings.
    The ``structural_class`` column holds the class-probability dict as JSON.

    Parameters
    ----------
    buildings : list of koinon_schema.Building
        Records to export.
    path : pathlib.Path
        Destination file. Parent directories are created.

    Returns
    -------
    None
    """
    fieldnames = [
        "id",
        "latitude",
        "longitude",
        "precision_m",
        "year_built",
        "storeys",
        "structural_class",
        "floor_area",
        "occupancy_count",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for b in buildings:
            writer.writerow(
                {
                    "id": b.id,
                    "latitude": b.location.latitude if b.location else "",
                    "longitude": b.location.longitude if b.location else "",
                    "precision_m": b.location.precision_m if b.location else "",
                    "year_built": b.year_built if b.year_built is not None else "",
                    "storeys": b.storeys if b.storeys is not None else "",
                    "structural_class": (
                        json.dumps(b.structural_class) if b.structural_class is not None else ""
                    ),
                    "floor_area": b.floor_area.value if b.floor_area else "",
                    "occupancy_count": b.occupancy_count.value if b.occupancy_count else "",
                }
            )
