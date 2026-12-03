"""Tests for survey merge, idempotency, and conflict detection."""

from koinon_schema import Building, Provenance

from field_kit.merge import merge_surveys


def test_merge_tags_measured_and_is_idempotent() -> None:
    inv = [Building(id="B1", year_built=1970)]
    surv = [Building(id="B1", storeys=2, structural_class={"ILL_CLASS_A": 1.0})]

    r1 = merge_surveys(inv, surv)
    assert r1.buildings[0].storeys == 2
    assert r1.buildings[0].field_provenance["storeys"] == Provenance.MEASURED

    r2 = merge_surveys(r1.buildings, surv)
    assert r2.buildings == r1.buildings
    assert r2.updated_count == 0
    assert r2.conflicts == []


def test_merge_conflict_leaves_existing_unchanged() -> None:
    inv = [Building(id="B1")]
    s1 = [Building(id="B1", storeys=2)]
    s2 = [Building(id="B1", storeys=3)]

    r1 = merge_surveys(inv, s1)
    r2 = merge_surveys(r1.buildings, s2)
    assert r2.buildings[0].storeys == 2
    assert len(r2.conflicts) == 1
    assert r2.conflicts[0].field == "storeys"
    assert r2.conflicts[0].existing_value == 2
    assert r2.conflicts[0].incoming_value == 3
