# From the skin builder (src3d/skin.js, hooks in materials.js and actor.js)
Skin, eyes, sweat, flush, bruises, gaze and blinking are live. Nothing below is needed to run.
## src3d/index.js
1. Close-up shadows (sys_skin item 9): the fine dot lattice on cheeks and on the eye is the dithered shadow filter on 4.5 mm texels. When `G3.cine > 0`, in `G3.scene` and in the portraits, shrink the key's shadow box to +-1.5 m round the subject (`lights(x, 1.5)` with a smaller clamp, top / bottom too), `radius` 2, `normalBias` .006; put it back in fights.
2. `blink:` in the two `update` calls does nothing any more: every fighter blinks by himself (150 to 260 frames apart, and when hit).
## tools/forge
3. gpt.py: `eye: {` is in SURF now, so the next build gives him `face_eye` by itself. Until then the game reads `face_glass` as his eyes. Iris and lids are computed: no painted iris, glint or lid shade needed on the ball.
4. deepseek.py: `main_skin` is drawn as `hide` and `eye_glass` as an eye already (ALIAS in skin.js); renaming them to `main_hide` and `face_eye` is welcome and needs no change here.
5. Blue channel of the `_o` map on skin is a mask now, never metal. deepseek: always wet (lips, blowholes, round the eyes). gemini: ember veins that glow on strikes and in his super. 0 = nothing, 1 = full, soft edges are fine. Both maps hold 0 today, so neither shows yet.
6. bake.py: pores are the game's job on `skin`, `flesh`, `hide`. Do not bake relief finer than 3 mm there.
7. Roughness map on skin: useful range .30 to .70, the game adds the oil and the sweat.
## js/data/detail.js
8. No SURF row names the tiles `pore` and `hide` any more: `v/bin/python pack.py` can drop them (saves about 50 KB).
