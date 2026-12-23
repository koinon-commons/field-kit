# Tutorial 5: a multi-survey campaign

Goal: merge several overlapping surveys into one inventory and measure how often they disagree. The data comes from `scripts/figures/_common.py::synthetic_campaign`, a seeded SYNTHETIC generator (40 buildings, three surveys). The helper lives in the figure scripts, so this tutorial rebuilds a small version inline.

```python example
import random
from koinon_schema import Building
from field_kit.merge import merge_surveys

rng = random.Random(11)
ids = [f"SYN-{i:02d}" for i in range(10)]
inventory = [Building(id=i) for i in ids]
cur = inventory
for n in range(1, 4):
    survey = [Building(id=i, year_built=rng.randint(1950, 2005)) for i in rng.sample(ids, 7)]
    res = merge_surveys(cur, survey)
    cur = res.buildings
    print(f"survey {n}: updated={res.updated_count} conflicts={len(res.conflicts)}")
print(sum(b.year_built is not None for b in cur), "of", len(cur), "buildings have year_built")
```

```text output
survey 1: updated=7 conflicts=0
survey 2: updated=2 conflicts=5
survey 3: updated=1 conflicts=5
10 of 10 buildings have year_built
```

Each building covered by an earlier survey conflicts with every later survey that gives a different year. The expected number of conflicts is simple to state, because random years differ most of the time; the sweep below checks the code against that expectation.

![Conflict sweep](../_static/img/conflict_sweep.png)

*Figure: mean conflicts against the number of merged full-coverage surveys, 40 seeds, 60 SYNTHETIC buildings, `year_built` drawn uniformly from 1950-2005 (56 values). The dashed line is the closed form (k-1) x 60 x (1 - 1/56); the real merge output lies on it. This validates the bookkeeping, not any real-world rate. From `scripts/figures/make_sweep.py`.*

For real campaigns the useful numbers are your own: the count of conflicts per survey tells you which surveyor or which field to re-visit.

![Data quality](../_static/img/data_quality.png)

*Figure: provenance tag counts per field before and after three overlapping SYNTHETIC surveys. From `scripts/figures/make_quality.py`.*
