# From the light builder
## For vfx (src3d/vfx.js): point lights were tuned for the old tone curve and now burn out the victim
- `hit`: light `6 + pw * 8` -> `1.6 + pw * 1.1`, z 1.1 -> .9, x moved .35 m towards the attacker (`x - dir * .35`) so it rakes the body.
- `block`: 12 -> 3.5. `burst`: `8 + 26 * k * k` -> `2 + 4 * k * k`. Pillar (30 -> 6) and projectile lights (4 / 8 -> 2 / 3) are done in index.js.
- Bloom now starts at linear 1.5 and is a fifth as strong. Keep hit sprites at linear 4 or less, except a core under 12 cm. The white glow on the chest (`s: .34 + pw * .2`, colour 7,6,5) hides the victim: smaller and under 4.
- The flash line in materials.js is now `mix(outgoingLight, uFlash.rgb * 1.15, uFlash.w * (.15 + .85 * nv * nv))`: an edge flash, the folds stay visible.
## For everyone who writes material code (cloth, hair, skin)
- The fighter light rig (`RIG_F` in materials.js) sits right after `#include <aomap_fragment>`. Put your code after it. You can read `rigNv` (edge factor), `rigAo` (baked occlusion, 1 without a map) and `outgoingRim` (the coloured edge, already occluded; add to it or scale it, do not add another coloured rim).
- Per fighter uniforms come from `rigOf(actor.sway)`: front direction `uFront`, own lamp `uLampP` / `uLampC`, overcharge edges `uOwnL` / `uOwnR`.
- New materials that do not go through `makeMaterial` get only the white key and the room: spread `...RIG, ...rigOf(opts.sway)` into their uniforms and add `RIG_F` if they belong to a body.
## For stages A and B
- `LOOK` is the table of sys_light.md: keys are `key, rimL, rimR, haze, gain, sat, gsat, gk, grade`. `rim`, `rim2`, `env` are gone. Cut cards are blended (`transparent`), not alpha to coverage, and blur through `uBlur` (9 taps with mip levels), so card pictures need colour beyond their cut edge.
# From the lead (asked by Clawdius's builder)
- Rim light in materials.js uses the detailed normal, so light edges on cloth folds look hard and drawn (see pv/compare_claude.png, sleeves and trousers; Grokium's coat shows the same in blue and orange). Use the smooth vertex normal (or a mix, mostly smooth) for the rim on cloth and skin. Check all six fighters before and after.
- observatory: the metal domes have large blown-out white spots behind the fighters' heads; they read as faults on the fighter (see pv/claude_spot_test2.jpg). Bring them well below white. Same for the bright window behind the clock in the library.
