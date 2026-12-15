"""Form layout figure: the field list is read from the schema, as the real form does."""

from __future__ import annotations

import matplotlib.pyplot as plt
from _common import AMBER, NAVY, OUT, TEAL, mark
from matplotlib.patches import FancyBboxPatch

from field_kit.form_gen import generate_form_html, schema_field_names

names = schema_field_names()
html = generate_form_html()
assert "https://" not in html and "http://" not in html  # offline: no external URL

fig, ax = plt.subplots(figsize=(5.2, 1.0 + 0.62 * len(names)))
ax.set_xlim(0, 10)
ax.set_ylim(0, len(names) + 2.2)
ax.axis("off")
ax.add_patch(
    FancyBboxPatch(
        (0.2, 0.2), 9.6, len(names) + 1.8, boxstyle="round,pad=0.05", fc="white", ec=NAVY, lw=2
    )
)
ax.text(
    5,
    len(names) + 1.35,
    "field-kit offline survey form",
    ha="center",
    fontsize=12,
    weight="bold",
    color=NAVY,
)
for i, n in enumerate(names):
    y = len(names) - i - 0.1
    ax.text(0.7, y + 0.1, n, fontsize=9.5, va="center", color=NAVY)
    ax.add_patch(
        FancyBboxPatch(
            (4.0, y - 0.25), 5.2, 0.7, boxstyle="round,pad=0.02", fc="#f3f5f7", ec="#b8bec6"
        )
    )
ax.add_patch(FancyBboxPatch((6.2, 0.35), 3.0, 0.55, boxstyle="round,pad=0.02", fc=TEAL, ec=TEAL))
ax.text(7.7, 0.62, "Export JSON", ha="center", va="center", color="white", fontsize=9)
ax.text(0.7, 0.62, "values entered here merge as MEASURED", fontsize=7.5, color=AMBER, va="center")
ax.set_title(f"Form layout: {len(names)} schema fields, no network", fontsize=10)
mark(ax)
fig.savefig(OUT / "form_layout.png", dpi=130, bbox_inches="tight")
print("wrote form_layout.png")
