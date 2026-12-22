"""Architecture diagram of the field-kit data flow (drawn boxes, no data)."""

from __future__ import annotations

import matplotlib.pyplot as plt
from _common import GREY, NAVY, OUT, TEAL
from matplotlib.patches import FancyBboxPatch

boxes = [
    (0.2, 0.62, "koinon_schema.Building\n(field list, validation)", NAVY),
    (0.2, 0.18, "form_gen\nbuild-form", TEAL),
    (2.7, 0.18, "Browser form (offline)\nExport Survey JSON", GREY),
    (5.2, 0.18, "merge\nload_buildings_file\nmerge_surveys", TEAL),
    (5.2, 0.62, "inventory JSON\n(existing)", NAVY),
    (7.7, 0.62, "merged JSON\nconflicts JSON", NAVY),
    (7.7, 0.18, "CSV\n(write_buildings_csv)", GREY),
]
fig, ax = plt.subplots(figsize=(10, 3.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 1.1)
ax.axis("off")
for x, y, t, c in boxes:
    ax.add_patch(FancyBboxPatch((x, y), 2.1, 0.32, boxstyle="round,pad=0.02", fc=c, ec="none"))
    ax.text(x + 1.05, y + 0.16, t, ha="center", va="center", color="white", fontsize=8)
arrows = [
    ((1.25, 0.62), (1.25, 0.5)),
    ((2.3, 0.34), (2.7, 0.34)),
    ((4.8, 0.34), (5.2, 0.34)),
    ((6.25, 0.62), (6.25, 0.5)),
    ((7.3, 0.34), (7.7, 0.34)),
    ((7.3, 0.4), (7.7, 0.7)),
]
for a, b in arrows:
    ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "->", "color": "#333"})
ax.set_title("field-kit data flow (diagram, not data)", fontsize=10)
fig.savefig(OUT / "architecture.png", dpi=150, bbox_inches="tight")
print("wrote architecture.png")
