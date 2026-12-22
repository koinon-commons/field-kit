"""Properties of merge_surveys and the file helpers, beyond the F1-F5 acceptance tests."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest
from koinon_schema import Building, Location, Provenance, Quantity

from field_kit.cli import main
from field_kit.merge import (
    MERGEABLE_FIELDS,
    load_buildings_file,
    merge_surveys,
    write_buildings_csv,
)

ROOT = Path(__file__).resolve().parent.parent


def test_inputs_are_not_mutated() -> None:
    inv = [Building(id="A", year_built=1950, field_provenance={"year_built": Provenance.ASSUMED})]
    surv = [Building(id="A", year_built=1960), Building(id="B", storeys=2)]
    inv_before = [b.model_dump() for b in inv]
    surv_before = [b.model_dump() for b in surv]
    merge_surveys(inv, surv)
    assert [b.model_dump() for b in inv] == inv_before
    assert [b.model_dump() for b in surv] == surv_before


def test_output_order_is_inventory_then_new_in_survey_order() -> None:
    res = merge_surveys(
        [Building(id="Z"), Building(id="A")],
        [Building(id="N2", storeys=1), Building(id="A", storeys=2), Building(id="N1", storeys=1)],
    )
    assert [b.id for b in res.buildings] == ["Z", "A", "N2", "N1"]
    assert res.updated_count == 3


def test_replaced_value_goes_to_history_with_tag() -> None:
    inv = [Building(id="A", year_built=1950, field_provenance={"year_built": Provenance.ASSUMED})]
    res = merge_surveys(inv, [Building(id="A", year_built=1962)])
    b = res.buildings[0]
    assert b.field_history["year_built"] == [{"value": 1950, "provenance": "ASSUMED"}]
    assert b.field_provenance["year_built"] == Provenance.MEASURED


def test_non_measured_survey_cannot_override_measured() -> None:
    first = merge_surveys([Building(id="A")], [Building(id="A", storeys=2)])
    weak = Building(id="A", storeys=5, field_provenance={"storeys": Provenance.SYNTHETIC})
    res = merge_surveys(first.buildings, [weak])
    assert res.buildings[0].storeys == 2
    assert len(res.conflicts) == 1 and res.conflicts[0].incoming_value == 5


def test_equal_value_never_conflicts_and_no_survey_field_means_skip() -> None:
    first = merge_surveys([Building(id="A")], [Building(id="A", storeys=2)])
    res = merge_surveys(first.buildings, [Building(id="A")])
    assert res.updated_count == 0 and res.conflicts == []


def test_first_survey_wins_so_order_matters_but_conflicts_do_not() -> None:
    a, b = Building(id="X", year_built=1960), Building(id="X", year_built=1970)
    r1 = merge_surveys([Building(id="X")], [a, b])
    r2 = merge_surveys([Building(id="X")], [b, a])
    assert (r1.buildings[0].year_built, r2.buildings[0].year_built) == (1960, 1970)
    assert len(r1.conflicts) == len(r2.conflicts) == 1


def test_location_and_quantity_conflict_serialise_with_tags() -> None:
    inv = [Building(id="A", location=Location(latitude=1.0, longitude=2.0))]
    inv = merge_surveys([Building(id="A")], inv).buildings
    res = merge_surveys(inv, [Building(id="A", location=Location(latitude=5.0, longitude=2.0))])
    c = res.conflicts[0]
    assert c.field == "location"
    assert c.existing_value["latitude"] == 1.0 and c.incoming_value["provenance"] == "MEASURED"
    json.dumps(c.existing_value)


def test_mergeable_fields_are_schema_fields() -> None:
    assert set(MERGEABLE_FIELDS) <= set(Building.model_fields)


def test_load_buildings_file_rejects_non_array_and_invalid(tmp_path: Path) -> None:
    p = tmp_path / "x.json"
    p.write_text('{"id": "A"}', encoding="utf-8")
    with pytest.raises(ValueError, match="JSON array"):
        load_buildings_file(p)
    p.write_text('[{"id": "A", "storeys": 0}]', encoding="utf-8")
    with pytest.raises(ValueError):
        load_buildings_file(p)


def test_csv_columns_blanks_and_units(tmp_path: Path) -> None:
    b = Building(
        id="A",
        storeys=2,
        floor_area=Quantity(value=100.0, unit="m2", provenance=Provenance.MEASURED),
    )
    out = tmp_path / "sub" / "o.csv"
    write_buildings_csv([b, Building(id="B")], out)
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert rows[0]["floor_area"] == "100.0" and rows[0]["storeys"] == "2"
    assert rows[1]["storeys"] == "" and rows[1]["latitude"] == ""
    assert list(rows[0])[0] == "id" and len(rows[0]) == 9


def test_cli_writes_all_outputs_and_reports_conflicts(tmp_path: Path, capsys) -> None:
    inv = tmp_path / "inv.json"
    s1 = tmp_path / "s1.json"
    s2 = tmp_path / "s2.json"
    inv.write_text(json.dumps([{"id": "A"}]), encoding="utf-8")
    s1.write_text(json.dumps([{"id": "A", "year_built": 1968}]), encoding="utf-8")
    s2.write_text(json.dumps([{"id": "A", "year_built": 1972}]), encoding="utf-8")
    out = tmp_path / "m.json"
    assert main(["merge", str(inv), str(s1), "--out", str(out)]) == 0
    assert main(
        [
            "merge", str(out), str(s2), "--out", str(tmp_path / "m2.json"),
            "--csv-out", str(tmp_path / "m2.csv"),
            "--conflicts-out", str(tmp_path / "c.json"),
        ]
    ) == 0  # fmt: skip
    assert "conflicts=1" in capsys.readouterr().out
    conflicts = json.loads((tmp_path / "c.json").read_text(encoding="utf-8"))
    assert conflicts == [
        {"building_id": "A", "field": "year_built", "existing_value": 1968, "incoming_value": 1972}
    ]
    assert json.loads((tmp_path / "m2.json").read_text(encoding="utf-8"))[0]["year_built"] == 1968
    assert (tmp_path / "m2.csv").exists()


def test_cli_requires_subcommand() -> None:
    with pytest.raises(SystemExit) as e:
        main([])
    assert e.value.code == 2


def test_campaign_example_script_runs(capsys) -> None:
    import runpy

    runpy.run_path(str(ROOT / "examples" / "campaign_demo.py"), run_name="__main__")
    out = capsys.readouterr().out
    assert "survey 1:" in out and "conflicts" in out
