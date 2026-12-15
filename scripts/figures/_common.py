"""Shared synthetic data and style for the field-kit figures. All data is SYNTHETIC."""

from __future__ import annotations

import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from koinon_schema import Building, Provenance, Quantity  # noqa: E402

from field_kit.merge import merge_surveys  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "docs" / "_static" / "img"
OUT.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, AMBER, RED, GREY = "#1f3a5f", "#2a9d8f", "#e9a23b", "#c8553d", "#8a8f98"
TAG_COLOURS = {"MEASURED": TEAL, "ASSUMED": AMBER, "SYNTHETIC": "#6c7a89", "unset": "#d9dde2"}
FIELDS = ("year_built", "storeys", "floor_area", "occupancy_count")
WATERMARK = "SYNTHETIC data - illustrative only, not a safety or occupancy assessment"


def synthetic_campaign(seed: int = 7):
    """Return (inventory, [survey_a, survey_b, survey_c]) of SYNTHETIC Building lists."""
    rng = random.Random(seed)
    ids = [f"SYN-{i:03d}" for i in range(1, 41)]
    inv = []
    for bid in ids:
        kw: dict = {"id": bid}
        if rng.random() < 0.6:
            kw["year_built"] = rng.randint(1950, 2005)
        if rng.random() < 0.3:
            kw["storeys"] = rng.randint(1, 4)
        inv.append(Building(id=bid, **{k: v for k, v in kw.items() if k != "id"}))

    def survey(n_ids: int, drift: float):
        out = []
        for bid in rng.sample(ids, n_ids):
            kw: dict = {}
            if rng.random() < 0.7:
                kw["year_built"] = rng.randint(1950, 2005)
            if rng.random() < 0.6:
                kw["storeys"] = rng.randint(1, 4)
            if rng.random() < 0.5:
                kw["floor_area"] = Quantity(
                    value=float(rng.randint(300, 3000)), unit="m2", provenance=Provenance.MEASURED
                )
            if rng.random() < 0.4:
                kw["occupancy_count"] = Quantity(
                    value=float(rng.randint(40, 600)),
                    unit="persons",
                    provenance=Provenance.MEASURED,
                )
            out.append(Building(id=bid, **kw))
        return out

    return inv, [survey(18, 0.0), survey(16, 0.0), survey(14, 0.0)]


def run_merges(seed: int = 7):
    inv, surveys = synthetic_campaign(seed)
    stages, conflicts = [inv], []
    cur = inv
    for s in surveys:
        res = merge_surveys(cur, s)
        cur = res.buildings
        stages.append(cur)
        conflicts.append(res.conflicts)
    return stages, conflicts, surveys


def tag_of(b: Building, f: str) -> str:
    if getattr(b, f) is None:
        return "unset"
    p = b.field_provenance.get(f)
    return p.value if p else "ASSUMED"


def mark(ax):
    ax.figure.text(0.5, 0.01, WATERMARK, ha="center", fontsize=7, color=GREY)
