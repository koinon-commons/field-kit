"""Acceptance tests F1-F5 for field-kit."""

from __future__ import annotations

import json
import re
from pathlib import Path

from koinon_schema import Building

from field_kit.form_gen import schema_field_names
from field_kit.merge import load_buildings_file, merge_surveys

ROOT = Path(__file__).resolve().parent.parent
FORM_PATH = ROOT / "src" / "field_kit" / "form" / "index.html"


def test_F1_form_contains_no_external_urls() -> None:
    text = FORM_PATH.read_text(encoding="utf-8")
    assert not re.search(r"https?://", text, re.IGNORECASE)


def test_F2_bundled_export_validates_against_schema() -> None:
    export_file = ROOT / "examples" / "survey_export.json"
    records = load_buildings_file(export_file)
    assert len(records) >= 1
    for rec in records:
        assert isinstance(rec, Building)


def test_F3_merging_same_file_twice_is_noop_second_time() -> None:
    inv = load_buildings_file(ROOT / "examples" / "inventory.json")
    surv = load_buildings_file(ROOT / "examples" / "survey_export.json")
    first = merge_surveys(inv, surv)
    second = merge_surveys(first.buildings, surv)
    assert second.buildings == first.buildings
    assert second.updated_count == 0
    assert second.conflicts == []


def test_F4_conflicting_values_produce_conflict_and_preserve_inventory() -> None:
    inv = [Building(id="B-CONFLICT")]
    s1 = [Building(id="B-CONFLICT", year_built=1968)]
    s2 = [Building(id="B-CONFLICT", year_built=1972)]

    first = merge_surveys(inv, s1)
    second = merge_surveys(first.buildings, s2)
    assert second.buildings[0].year_built == 1968
    assert len(second.conflicts) == 1
    assert second.conflicts[0].field == "year_built"


def test_F5_form_field_list_matches_schema() -> None:
    text = FORM_PATH.read_text(encoding="utf-8")
    m = re.search(r"const SCHEMA_FIELDS = (\[.*?\]);", text)
    assert m is not None
    embedded = json.loads(m.group(1))
    assert embedded == schema_field_names()
