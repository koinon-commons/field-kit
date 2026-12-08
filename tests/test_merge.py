"""Tests for survey merge, idempotency, and conflict detection."""

from koinon_schema import Building, Location, Provenance, Quantity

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


def _q(value: float, prov: Provenance) -> Quantity:
    return Quantity(value=value, unit="m2", provenance=prov)


def test_survey_synthetic_tag_is_kept() -> None:
    inv = [Building(id="B1")]
    surv = [
        Building(
            id="B1",
            storeys=2,
            floor_area=_q(500.0, Provenance.SYNTHETIC),
            location=Location(latitude=1.0, longitude=2.0, provenance=Provenance.ILLUSTRATIVE),
            field_provenance={"storeys": Provenance.SYNTHETIC},
        )
    ]
    b = merge_surveys(inv, surv).buildings[0]
    assert b.field_provenance["storeys"] == Provenance.SYNTHETIC
    assert b.field_provenance["floor_area"] == Provenance.SYNTHETIC
    assert b.field_provenance["location"] == Provenance.ILLUSTRATIVE
    assert b.floor_area is not None and b.floor_area.provenance == Provenance.SYNTHETIC
    assert b.location is not None and b.location.provenance == Provenance.ILLUSTRATIVE


def test_survey_never_upgrades_non_measured_tags() -> None:
    for tag in (
        Provenance.SYNTHETIC,
        Provenance.ILLUSTRATIVE,
        Provenance.ASSUMED,
        Provenance.DEFAULT,
    ):
        inv = [Building(id="B1", storeys=1, field_provenance={"storeys": Provenance.ASSUMED})]
        surv = [Building(id="B1", storeys=4, field_provenance={"storeys": tag})]
        r = merge_surveys(inv, surv)
        assert r.buildings[0].field_provenance["storeys"] == tag
        assert r.buildings[0].field_history["storeys"][0]["provenance"] == "ASSUMED"
        # same value, same tag: idempotent
        r2 = merge_surveys(r.buildings, surv)
        assert r2.buildings == r.buildings and r2.updated_count == 0


def test_untagged_survey_field_becomes_measured() -> None:
    r = merge_surveys([Building(id="B1")], [Building(id="B1", storeys=2, year_built=1970)])
    b = r.buildings[0]
    assert b.field_provenance["storeys"] == Provenance.MEASURED
    assert b.field_provenance["year_built"] == Provenance.MEASURED


def test_measured_survey_field_stays_measured() -> None:
    surv = [
        Building(
            id="B1",
            storeys=2,
            floor_area=_q(500.0, Provenance.MEASURED),
            field_provenance={"storeys": Provenance.MEASURED},
        )
    ]
    b = merge_surveys([Building(id="B1")], surv).buildings[0]
    assert b.field_provenance["storeys"] == Provenance.MEASURED
    assert b.field_provenance["floor_area"] == Provenance.MEASURED


def test_synthetic_survey_does_not_overwrite_or_downgrade_measured() -> None:
    first = merge_surveys([Building(id="B1")], [Building(id="B1", storeys=2)])
    synth = [Building(id="B1", storeys=2, field_provenance={"storeys": Provenance.SYNTHETIC})]
    same = merge_surveys(first.buildings, synth)
    assert same.buildings == first.buildings and same.updated_count == 0
    differ = [Building(id="B1", storeys=5, field_provenance={"storeys": Provenance.SYNTHETIC})]
    r = merge_surveys(first.buildings, differ)
    assert r.buildings[0].storeys == 2
    assert r.buildings[0].field_provenance["storeys"] == Provenance.MEASURED
    assert len(r.conflicts) == 1


def test_new_building_keeps_survey_tags() -> None:
    surv = [Building(id="N1", storeys=3, field_provenance={"storeys": Provenance.SYNTHETIC})]
    b = merge_surveys([], surv).buildings[0]
    assert b.field_provenance["storeys"] == Provenance.SYNTHETIC
