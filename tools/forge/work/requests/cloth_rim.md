# From cloth_rim (materials.js, skin.js)
Live in materials.js: the coloured edge light and the element glow use the smooth body shape (uRound per surface: cloth .9, skin .9, leather .7, rope .7, hair .55, enamel .35, metal .25). The element glow sits on the outline, fists, forearms and feet (attribute aTip, made at load from the bones), no longer on every fold. Cloth has a real sheen (uSheen), leather a stronger shine (uWax).
## Owners of claw.js, grok3d.js, gemi.js (optional, try and look)
- You turned uRimM down (claw .22 / .30, grok .15 / .28, gemi pants .12, gear .3) to hide the hard lines on folds. The lines are gone. If a fighter now sinks into a dark stage, uRimM may go up by about half again.
- Keep these strings when you patch the shader, they did not change: `smoothstep(.5, .9, rigNv)`, `outgoingLight += outgoingRim;`, `pow(nv, 3.5) * uGlow`, `reflectedLight.directSpecular *= mix`.
## src3d/index.js
- Still open from requests/skin.md item 1: in close-ups (G3.cine > 0, G3.scene, portraits) the dotted shadow filter shows as a fine dot pattern on Seekdeep's belly and inside Clawdius's hood. A smaller shadow box round the subject (half width 1.5 instead of at least 2.4) cures it.
- `lamps()`: the lamp on head or hand doubles while a fighter glows. materials.js now takes most of that back, so that the body keeps its colours; no change needed.
## src3d/fur.js
- Musie draws her own glow: `uRimC * pow(nv, 3.5) * uGlow * gl`. In supers her edge is the widest of the six now. To match the others multiply it by `.45 * nv * nv`.
