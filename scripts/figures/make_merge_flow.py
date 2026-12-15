"""Merge-conflict resolution flow, with every outcome computed by merge_surveys."""

from __future__ import annotations

import matplotlib.pyplot as plt
from _common import AMBER, GREY, NAVY, OUT, RED, TEAL, mark
from koinon_schema import Building
from matplotlib.patches import FancyBboxPatch

base = merge_inv = [Building(id="SYN-001"), Building(id="SYN-002", year_built=1970)]
from field_kit.merge import merge_surveys  # noqa: E402

s1 = merge_surveys(base, [Building(id="SYN-001", year_built=1968)])
s2 = merge_surveys(s1.buildings, [Building(id="SYN-001", year_built=1968)])
s3 = merge_surveys(s1.buildings, [Building(id="SYN-001", year_built=1972)])
b = s1.buildings[0]
from koinon_schema import Provenance  # noqa: E402

prior = Building(id="SYN-002", year_built=1970, field_provenance={"year_built": Provenance.ASSUMED})
s4 = merge_surveys([prior], [Building(id="SYN-002", year_built=1975)])
h = s4.buildings[0].field_history.get("year_built")
rows = [
    (
        "1. Survey A: year_built=1968 into an empty field",
        "written, tagged MEASURED",
        f"updated={s1.updated_count}, value={b.year_built}",
        TEAL,
    ),
    (
        "2. Same survey again",
        "idempotent no-op",
        f"updated={s2.updated_count}, conflicts={len(s2.conflicts)}",
        GREY,
    ),
    (
        "3. Survey B: year_built=1972 vs MEASURED 1968",
        "conflict recorded, no winner picked",
        f"kept={s3.buildings[0].year_built}, conflicts={len(s3.conflicts)}",
        RED,
    ),
    (
        "4. Survey over a non-MEASURED prior value",
        "prior value moved to field_history",
        f"value={s4.buildings[0].year_built}, history={h}",
        AMBER,
    ),
]
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.6)
ax.axis("off")
for i, (a, rule, res, c) in enumerate(rows):
    y = 3.6 - i * 1.1
    ax.add_patch(
        FancyBboxPatch((0.1, y), 3.9, 0.8, boxstyle="round,pad=0.03", fc="#f3f5f7", ec=NAVY)
    )
    ax.text(2.05, y + 0.4, a, ha="center", va="center", fontsize=8, wrap=True)
    ax.annotate(
        "", xy=(4.6, y + 0.4), xytext=(4.05, y + 0.4), arrowprops=dict(arrowstyle="->", color=NAVY)
    )
    ax.add_patch(
        FancyBboxPatch((4.65, y), 5.2, 0.8, boxstyle="round,pad=0.03", fc="white", ec=c, lw=2)
    )
    ax.text(7.25, y + 0.55, rule, ha="center", va="center", fontsize=8.5, weight="bold", color=c)
    ax.text(7.25, y + 0.22, res, ha="center", va="center", fontsize=7.5, color=NAVY)
ax.set_title("Merge outcomes (computed by field_kit.merge.merge_surveys)", fontsize=10)
mark(ax)
fig.savefig(OUT / "merge_flow.png", dpi=130, bbox_inches="tight")
print("wrote merge_flow.png")
