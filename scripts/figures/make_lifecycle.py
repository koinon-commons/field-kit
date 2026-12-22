"""Field lifecycle: one SYNTHETIC building's year_built through three real merges."""

from __future__ import annotations

import matplotlib.pyplot as plt
from _common import AMBER, GREY, NAVY, OUT, RED, TEAL, mark
from koinon_schema import Building, Provenance

from field_kit.merge import merge_surveys

inv = [Building(id="SYN-001", year_built=1950, field_provenance={"year_built": Provenance.ASSUMED})]
surveys = [
    ("Survey 1\nyear_built=1962", Building(id="SYN-001", year_built=1962)),
    ("Survey 2\nsame again", Building(id="SYN-001", year_built=1962)),
    ("Survey 3\nyear_built=1965", Building(id="SYN-001", year_built=1965)),
]
stages = [("Inventory\nyear_built=1950\n(ASSUMED)", inv[0], 0, 0)]
cur = inv
for label, s in surveys:
    res = merge_surveys(cur, [s])
    cur = res.buildings
    stages.append((label, cur[0], res.updated_count, len(res.conflicts)))

fig, ax = plt.subplots(figsize=(10, 3.6))
ax.set_xlim(-0.5, len(stages) - 0.5)
ax.set_ylim(0, 1)
ax.axis("off")
for i, (label, b, upd, conf) in enumerate(stages):
    tag = b.field_provenance["year_built"].value
    colour = {"MEASURED": TEAL, "ASSUMED": AMBER}.get(tag, GREY)
    ax.text(i, 0.82, label, ha="center", va="center", fontsize=9, color=NAVY)
    ax.add_patch(plt.Rectangle((i - 0.38, 0.36), 0.76, 0.3, color=colour, alpha=0.9))
    ax.text(i, 0.51, f"{b.year_built}  {tag}", ha="center", va="center", color="white", fontsize=9)
    hist = b.field_history.get("year_built", [])
    ax.text(i, 0.22, f"history: {[h['value'] for h in hist]}", ha="center", fontsize=8, color=NAVY)
    ax.text(
        i,
        0.1,
        "start" if i == 0 else f"updated={upd}, conflicts={conf}",
        ha="center",
        fontsize=8,
        color=RED if conf else GREY,
    )
    if i:
        ax.annotate(
            "",
            xy=(i - 0.4, 0.51),
            xytext=(i - 0.6, 0.51),
            arrowprops={"arrowstyle": "->", "color": GREY},
        )
ax.set_title("year_built through three merges: tag, history and conflicts (SYNTHETIC)", fontsize=10)
mark(ax)
fig.savefig(OUT / "lifecycle.png", dpi=150, bbox_inches="tight")
print("wrote lifecycle.png", [(s[1].year_built, s[2], s[3]) for s in stages])
