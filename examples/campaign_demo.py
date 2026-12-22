"""Runnable example: three overlapping SYNTHETIC surveys merged into one inventory.

Run with ``uv run python examples/campaign_demo.py``. All data is SYNTHETIC and
seeded, so the printed numbers are reproducible.
"""

from __future__ import annotations

import random

from koinon_schema import Building

from field_kit.merge import merge_surveys

rng = random.Random(11)
ids = [f"SYN-{i:02d}" for i in range(10)]
current = [Building(id=i) for i in ids]
for n in range(1, 4):
    survey = [Building(id=i, year_built=rng.randint(1950, 2005)) for i in rng.sample(ids, 7)]
    result = merge_surveys(current, survey)
    current = result.buildings
    print(f"survey {n}: updated={result.updated_count} conflicts={len(result.conflicts)}")
for c in result.conflicts[:3]:
    print(f"  {c.building_id} {c.field}: kept {c.existing_value}, survey said {c.incoming_value}")
