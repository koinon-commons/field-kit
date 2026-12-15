"""Data-quality summary of three merged SYNTHETIC surveys into a 40-building inventory."""

from __future__ import annotations

import matplotlib.pyplot as plt
from _common import FIELDS, NAVY, OUT, RED, TAG_COLOURS, mark, run_merges, tag_of

stages, conflicts, surveys = run_merges()
fig, axes = plt.subplots(1, 3, figsize=(12, 4), gridspec_kw={"width_ratios": [1.2, 1.2, 1]})
for ax, idx, title in (
    (axes[0], 0, "Before surveys"),
    (axes[1], len(stages) - 1, "After 3 surveys"),
):
    bottoms = [0] * len(FIELDS)
    for tag in ("MEASURED", "ASSUMED", "unset"):
        vals = [sum(tag_of(b, f) == tag for b in stages[idx]) for f in FIELDS]
        ax.bar(FIELDS, vals, bottom=bottoms, color=TAG_COLOURS[tag], label=tag)
        bottoms = [a + b for a, b in zip(bottoms, vals)]
    ax.set_title(title, fontsize=10)
    ax.set_ylabel("buildings")
    ax.set_ylim(0, 42)
    ax.tick_params(axis="x", rotation=30, labelsize=8)
axes[0].legend(fontsize=8)
n = [len(c) for c in conflicts]
cf: dict[str, int] = {}
for c in conflicts:
    for r in c:
        cf[r.field] = cf.get(r.field, 0) + 1
axes[2].bar(["A", "B", "C"], n, color=RED)
axes[2].set_title(f"Conflicts per survey (total {sum(n)})\n{cf}", fontsize=9)
axes[2].set_xlabel("survey")
for a in axes:
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Data-quality summary of merged SYNTHETIC surveys", color=NAVY)
mark(axes[0])
fig.tight_layout(rect=(0, 0.03, 1, 0.95))
fig.savefig(OUT / "data_quality.png", dpi=130)
print("wrote data_quality.png", n, cf)
