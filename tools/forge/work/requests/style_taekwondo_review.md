# From style_taekwondo_review (js/styles/taekwondo.js)

Nothing here blocks; these are faults I could see but that sit in files I may not edit.

1. js/fighter.js, run: the arms are static (they come from the `run` pose only), so every style runs with frozen fists. Swing fa/ba against the legs with the same phase as the run legs, about 20 deg.
2. js/fighter.js, `kind: 'rise'` and `kind: 'dive'` (dp, qcb): the pose is one frozen pose for about 13 frames in the air. Reading a key track (TK) here, as normal attacks do, would let the style animate them.
3. src3d/index.js: the 2D swoosh of kicks is not on the foot; trail it from the real toe bone (same request as in style_taekwondo.md).
4. Name of jHP: 'Air hammer' -> 'Falling axe' (same request as in style_taekwondo.md).
5. At point-blank range the long kicks still pass through a thin foe, because box and push distance are rules. I drew his hips 8-14 cm back on contact; more would take the foot out of the hit box.
