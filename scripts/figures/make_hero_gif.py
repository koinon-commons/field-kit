"""Hero GIF stepping through survey, sync and merge; also the social preview image."""

from __future__ import annotations

import io

import matplotlib.pyplot as plt
from _common import FIELDS, GREY, NAVY, OUT, RED, TAG_COLOURS, TEAL, WATERMARK, run_merges, tag_of
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

stages, conflicts, surveys = run_merges()
show = [b.id for b in surveys[1]][:6]
inv0 = {b.id: b for b in stages[0]}
inv1 = {b.id: b for b in stages[2]}
sv = {b.id: b for b in surveys[1]}
conf_ids = {(c.building_id, c.field) for c in conflicts[1]}


def frame(step: int, k: int) -> Image.Image:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    titles = [
        "1  SURVEY: fill the offline form on site",
        "2  SYNC: export JSON, carry it back",
        "3  MERGE: tagged MEASURED, conflicts flagged",
    ]
    ax.text(0.2, 5.6, titles[step], fontsize=13, weight="bold", color=NAVY)
    if step == 0:
        ax.add_patch(
            FancyBboxPatch(
                (0.4, 0.8), 4.2, 4.2, boxstyle="round,pad=0.05", fc="white", ec=NAVY, lw=2
            )
        )
        b = sv[show[0]]
        ax.text(0.7, 4.5, f"id: {b.id}", fontsize=10)
        for i, f in enumerate(FIELDS):
            v = getattr(b, f)
            val = v.value if hasattr(v, "value") else v
            shown = "" if i >= k or v is None else str(val)
            ax.text(0.7, 3.8 - i * 0.8, f, fontsize=9, color=GREY)
            ax.add_patch(
                FancyBboxPatch((2.4, 3.65 - i * 0.8), 2.0, 0.5, fc="#f3f5f7", ec="#b8bec6")
            )
            ax.text(2.5, 3.9 - i * 0.8, shown, fontsize=9, va="center")
        ax.text(
            5.2,
            2.8,
            "No network needed.\nValues entered here\nmerge as MEASURED.",
            fontsize=11,
            color=TEAL,
        )
    elif step == 1:
        x = 0.8 + k * 1.6
        ax.add_patch(
            FancyBboxPatch((0.3, 1.8), 2.2, 2.2, boxstyle="round,pad=0.05", fc="#f3f5f7", ec=NAVY)
        )
        ax.text(1.4, 2.9, "survey\nexport.json", ha="center", fontsize=10)
        ax.add_patch(
            FancyBboxPatch((7.2, 1.8), 2.4, 2.2, boxstyle="round,pad=0.05", fc="#f3f5f7", ec=NAVY)
        )
        ax.text(8.4, 2.9, "inventory.json\n(koinon-schema)", ha="center", fontsize=10)
        ax.add_patch(
            FancyBboxPatch((x, 2.5), 1.4, 0.8, boxstyle="round,pad=0.05", fc=TEAL, ec=TEAL)
        )
        ax.text(x + 0.7, 2.9, "JSON", ha="center", va="center", color="white", fontsize=10)
    else:
        for j, bid in enumerate(show[: k + 1]):
            y = 4.6 - j * 0.65
            ax.text(0.3, y, bid, fontsize=9, va="center")
            for i, f in enumerate(FIELDS):
                t = tag_of(inv1[bid], f)
                c = RED if (bid, f) in conf_ids else TAG_COLOURS[t]
                ax.add_patch(Rectangle((2.2 + i * 1.9, y - 0.25), 1.8, 0.5, fc=c, ec="white"))
                label = "CONFLICT" if (bid, f) in conf_ids else t
                ax.text(
                    3.05 + i * 1.9,
                    y,
                    f"{f}\n{label}",
                    ha="center",
                    va="center",
                    fontsize=6,
                    color="white",
                )
        ax.text(
            0.3,
            0.7,
            "teal MEASURED   amber ASSUMED   grey unset   red conflict",
            fontsize=8,
            color=NAVY,
        )
    ax.text(5, 0.15, WATERMARK, ha="center", fontsize=7, color=GREY)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=80)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("P", palette=Image.ADAPTIVE)


frames, durs = [], []
for k in range(5):
    frames.append(frame(0, k))
    durs.append(500)
for k in range(5):
    frames.append(frame(1, k))
    durs.append(300)
for k in range(6):
    frames.append(frame(2, k))
    durs.append(500)
durs[-1] = 1800
frames[0].save(
    OUT / "survey_sync_merge.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0
)
# Social preview (1280x640) built from the final frame.
last = frame(2, 5).convert("RGB")
canvas = Image.new("RGB", (1280, 640), "white")
last = last.resize((1180, int(1180 * last.height / last.width)))
canvas.paste(last, (50, 0))
canvas.save(OUT / "social_preview.png")
print("wrote gif, social_preview.png", len(frames))
