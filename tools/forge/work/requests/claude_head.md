# From claude_head (Clawdius: hood, mask, mantle, cloak, scarf, halo)
## src3d/materials.js (owner: light)
1. The thin coloured edge light (`outgoingRim`) is worked out from the normal-mapped normal, so every fold ridge on the cream hood and mantle draws its own white line (pictures: /home/user/work3d/pv/ch1.jpg). Please use the smooth normal there: keep `vec3 smoothN = normalize(vNormal)` from before the normal map and use it in `rigNv` and in the two `dot(normal, ...)` of outgoingRim (or at least mix(smoothN, normal, .25)).
2. Petals: `petal` may go from emissiveIntensity .5 to .3, the enamel now has a dark root, a bright tip and gold settings, and the molten seam should stay the brightest line.
## claude_body (next on tools/forge/claude.py)
- The file is now one function per garment (pants, limbs, waist, mantle, cloak, hood, mask, halo, scarf). pants, limbs and waist are the old code, untouched: yours.
- Hems, triangles, cords and seams of mantle, cloak and hood are painted in `embroidery()` (bake.POST) in the cloth's own (u, v). To get the same on a new garment made from a grid, append a dict to K.trims.
- Painting needs the grid: shape the cloth with `press()` / arrays first, then `thick()`.
