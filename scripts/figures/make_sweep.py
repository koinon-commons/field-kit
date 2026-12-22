"""Conflict rate against number of overlapping surveys: real merges of SYNTHETIC campaigns."""

from __future__ import annotations

import random
import statistics

import matplotlib.pyplot as plt
from _common import AMBER, NAVY, OUT, TEAL, mark
from koinon_schema import Building

from field_kit.merge import merge_surveys

N_BUILDINGS, N_SEEDS = 60, 40
ids = [f"SYN-{i:03d}" for i in range(N_BUILDINGS)]


def run(n_surveys: int, seed: int) -> tuple[int, int]:
    """Merge n_surveys full-coverage random year_built surveys; return (conflicts, filled)."""
    rng = random.Random(seed)
    cur = [Building(id=i) for i in ids]
    total = 0
    for _ in range(n_surveys):
        s = [Building(id=i, year_built=rng.randint(1950, 2005)) for i in ids]
        res = merge_surveys(cur, s)
        cur, total = res.buildings, total + len(res.conflicts)
    return total, sum(b.year_built is not None for b in cur)


ks = [1, 2, 3, 4, 5, 6]
mean, sd = [], []
for k in ks:
    vals = [run(k, s)[0] for s in range(N_SEEDS)]
    mean.append(statistics.mean(vals))
    sd.append(statistics.stdev(vals))

fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.errorbar(ks, mean, yerr=sd, marker="o", color=NAVY, ecolor=AMBER, capsize=3)
ax.plot(
    ks,
    [(k - 1) * N_BUILDINGS * (1 - 1 / 56) for k in ks],
    "--",
    color=TEAL,
    label="expected: (k-1) x 60 x (1 - 1/56)",
)
ax.set_xlabel("overlapping full-coverage surveys merged (k)")
ax.set_ylabel("conflicts recorded (mean, 1 sd, 40 seeds)")
ax.legend(fontsize=8)
ax.set_title("60 SYNTHETIC buildings, random year_built in 1950-2005", fontsize=10)
mark(ax)
fig.savefig(OUT / "conflict_sweep.png", dpi=150, bbox_inches="tight")
print("wrote conflict_sweep.png", [round(m, 1) for m in mean])
