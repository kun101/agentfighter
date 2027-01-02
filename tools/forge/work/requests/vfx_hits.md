# From vfx_hits (hit effects)
## js/fight.js (owner of the fight scene). Optional tidy-up: the game already works without it
js/fighter.js now wraps every `g.impactFx` / `g.parry` call with `tagFx` (js/effects.js), which keeps only the first part and tags it `{ k, dir, pw, att, who, proj, col }`.
- `impactFx`: the 'cut', 'spark', 'ring' and 'dust' parts after the 'burst' are thrown away again, so their four lines can go. Same for the second 'ring' and the 'cut' loop in `parry()`.
- `drawWorld` (js/fight.js, line with `p.type === 'swoosh' || p.type === 'cut'`): both draw nothing any more and 'swoosh' is never created. The whole line can go.
- `wallHit`: leave the 'burst' as it is (untagged = wall), its 16 'spark' and 8 'dust' parts can go; the 3D side throws its own.
## src3d/shots.js
- `vfx` now caps additive sprites at 3 (2 if wider than 12 cm), so colours above that change nothing. New layers to use: `vfx.fan`, `rods`, `glints`, `puffs`, `star`, `spray`, and `vfx.add('strand'|'bolt'|'star'|'drops'|'fluff'|'scrap'|'arc', ...)` from the painted sheet.
## Trails (done)
- src3d/vfx.js `Trails`, one draw call, matter per fighter in `MATTER`; index.js `wakes()` decides when a limb leaves one (normal strikes, rising/spinning/diving specials, rush supers). Projectile, beam, rain, wave, throw and teleport moves leave none: their own effects do that.
- `vfx.element(id, x, y, z, dir, pw)` throws out a fighter's own matter (embers, water + steam, wind + grit, chips, fluff, stars + lightning). Supers may use it.
## src3d/materials.js, src3d/fur.js (flash)
- The hit flash mixes the whole surface towards white (`uFlash.rgb * 1.15`): black clothes (Grokium, Clawdius) turn flat grey for 3 pictures. I weakened it from index.js to .03 / .07. Better, as in sys_vfx MUST 1d: `outgoingLight = mix(outgoingLight, outgoingLight * 1.45 + uFlash.rgb * .10, uFlash.w * (.25 + .75 * nv))` with steps 0, .4, .8.
## /home/user/work3d/heavy.sh
- The queue sorts by name and the newer script puts a `1` in front of the time, so new jobs (`11798...`) overtake the old ones (`1798...`), which wait for ever.
