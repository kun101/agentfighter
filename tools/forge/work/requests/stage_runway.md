# Requests from stage_runway

1. src3d/stage.js, layer fragment shader (shared part, not mine): a real heat shimmer. Today a layer can only sway as a whole, so the haze over the far apron is a very slight slow sway of the whole `base` card. Wanted: an optional `heat: [v0, v1, amount]` on a layer that shifts the picture lookup sideways by about `amount * sin(v * 90. + uTime * 3.) * smoothstep(v1, v0, v)`, off in the lite tier. For the runway: layer `base`, v0 = horizon, v1 = horizon + .12, amount = .0012.
2. tools/forge/stagekit.py: the light mask and crowd pictures of the nine stages now add up to about 5.4 MB, over the 5.2 MB plan. Runway is at its own limit (560 KB); to save more, use crowd cap 60 KB for it (16 KB less) before touching the floor tiles.
