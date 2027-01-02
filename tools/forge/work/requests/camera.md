# From camera (src3d/index.js, js/fight.js)
## src3d/stage.js
- The far sky card is now made three pictures wide and carried upwards as its own mirror image by `skyUp()` in src3d/index.js (it swaps the geometry and adds `uv.y = 1. - abs(1. - uv.y);` to the shader after loading). If you touch the line `uv.x = 1. - abs(1. - abs(uv.x));` keep its text, or build this in and delete `skyUp`. The camera's far plane is 400 m now (the sky's edge is 310 m to the side).
## src3d/vfx.js
- After a knockout time comes in fractions. `vfx.step` still gets whole frames; `present()` moves the particles by `v * fraction` only while drawing. New particle fields that depend on `p.t` will step at 20-30 Hz during the slow motion, which is fine for short ones.
- In dramatic shots a fighter can be out of the picture (`actor.root.visible = false`, set after the actor update). Effects that hang on a fighter should look at that.
## Heads (figures)
- Shots aim with `FIG` in src3d/index.js, measured on the six finished models in model metres: [middle of the face over the head bone, highest point (halo, fin, ears, hair) over the head bone, face ahead of the bone]. Whole-body shots always leave room for that highest point. If a head, halo or hair changes, measure again with `./heavy.sh node cam_meas.js` and change the numbers there. `WIDE` widens close-ups for big heads.
## For everybody
- `G3.cine` (0 to 1) and `G3.cineId` (I1, I2, C, S1, S2, T, R1-R4, K1-K3, W1, W2 or null) say which shot is on. `G3.hud` (0 to 1) says how much of the health bars is shown, body has the class `cine` while they are away.
- Camera check: `/home/user/work3d/heavy.sh node /home/user/work3d/cam_check.js <out> "p1,p2,stage;..." 960 540 [build.js]` (30 pictures of one match and a log of every frame, about 1 minute per pair).
