# From stage_observatory
- stagekit.py `end_walls('balustrade')`: 2,694 triangles (the kit's own limit is 2,000) and 70 KB of geometry. Fewer sides or fewer balusters would save about 20 KB in this stage.
- src3d/stage.js splinters: stone pieces look much paler than their colour (`cols` is already '#767c8c'), night stages need them about half as bright.
- src3d/stage.js lens blur on the first card (tier 2): stars open into small discs and read a little like snow. A way to leave the sky card sharp in normal fights (k = 0) would give fine stars and a clear Milky Way.
