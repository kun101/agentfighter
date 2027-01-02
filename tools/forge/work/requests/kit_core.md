# From kit_core (core.py)
Triangle totals after `budget()` with the fighters as they were at 09:12 (limit 45000). Small parts under 900 triangles are never reduced, so only their owners can fix this:
- gpt.py 51832: parts under 900 use 25570. Cheaper: rim, pad, sole, cap, lapel (each 270 to 720, twice).
- grok.py 57800: parts under 900 use 19660 (ropes, spikes, bands). Ropes: one smooth tube plus `strands()` looks better and costs a third.
- gemini.py: 94131 then; its rewrite of 10:54 is at 63272, of which 43256 come from `budget` and the rest from the flames added afterwards.
- claude.py 45964: just over.
Look for `!! over budget` in your log.
