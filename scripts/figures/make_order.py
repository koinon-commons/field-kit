"""Order dependence: three disagreeing SYNTHETIC surveys merged in all six orders."""

from __future__ import annotations

from itertools import permutations

import matplotlib.pyplot as plt
from _common import GREY, NAVY, OUT, RED, TEAL, mark
from koinon_schema import Building

from field_kit.merge import merge_surveys

values = {"A": 1960, "B": 1970, "C": 1980}
rows = []
for order in permutations(values):
    res = merge_surveys(
        [Building(id="SYN-001")], [Building(id="SYN-001", year_built=values[k]) for k in order]
    )
    rows.append(("".join(order), res.buildings[0].year_built, len(res.conflicts)))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
labels = [r[0] for r in rows]
a1.bar(
    labels, [r[1] for r in rows], color=[{1960: TEAL, 1970: NAVY, 1980: RED}[r[1]] for r in rows]
)
a1.set_ylim(1950, 1990)
a1.set_ylabel("kept year_built")
a1.set_xlabel("merge order (A=1960, B=1970, C=1980)")
a2.bar(labels, [r[2] for r in rows], color=GREY)
a2.set_ylabel("conflicts recorded")
a2.set_xlabel("merge order")
fig.suptitle("The first survey to fill a field wins the slot; all later ones conflict", fontsize=10)
mark(a1)
fig.savefig(OUT / "order_dependence.png", dpi=150, bbox_inches="tight")
print("wrote order_dependence.png", rows)
