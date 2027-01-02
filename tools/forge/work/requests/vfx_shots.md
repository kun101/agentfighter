# From vfx_shots (projectiles)
## Done, for whoever edits next
- src3d/shots.js: all six projectiles are new. A shot may have `tick(t, p)`, `fly(p, x, y, d, vfx)` (what it sheds, once per step), `lose(p, n, how, vfx)` (a blow used up n of its hits), `land(p, x, y, vfx, how)` with how = hit, block or fade, and `fall(k)` with `fallT`. `o.real = 1`: never mirrored (writing on it). `o.neat = 1` / `NEAT`: it brings its own flash and sparks.
- `Shots.loose(geo, mat, list, options)`: flying pieces of one kind in one draw call, with gravity, bounce and lying flat. Good for stage or fighter debris too.
- `Shots.ready`: both fighters' shots are drawn once far below the floor in the first pictures of a fight, so the first throw does not wait for its shaders.
- src3d/vfx.js: `vfx.mine(x, y)` keeps the plain 'spark' and the small `burst` (flash 40 / 60 of the rules) away from the new shots. The tuft in the sheet (cell 14) is now a curled wisp.
- Picture tool: `./heavy.sh node shotslab.js <stage> <out.jpg> "gpt@s4+s14+h2;-gpt!=block@h3"` (sN = N pictures after the throw, hN = after the blow, ! = strong version, - = from the right, =block, =miss; GFX=2 light graphics, ZOOM, W, JS=<test bundle>).
## Requests
- src3d/index.js, last loop of `effects()` (`for (const p of g.projs) ...`): the `vfx.add('spark', ...)` there does nothing any more for artifact, ram, twin, saturn, whale, puff and can go.
- src3d/grok3d.js: `vortex` is not used any more (the builder drops it from the bundle by itself).
