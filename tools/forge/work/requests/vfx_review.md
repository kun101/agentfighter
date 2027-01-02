# From vfx_review
## Broken numbers: pow() of a negative base is undefined in GLSL and gives NaN on some phones. Please write x * x instead
- src3d/gemi.js line 29: `pow((fract(...) - .5) * 9., 2.)`
- src3d/claw.js line 23: `pow((r - .178) / .030, 2.)`
- src3d/grok3d.js line 21: `pow((y - .25 * sin(...)) * 3.4, 2.)`
- src3d/fur.js line 221: `pow(fe / .047, 2.)`, `pow(sd / .008, 2.)` (if fe or sd are signed)
## src3d/grok3d.js (Grokium's builder or the lead): the worst effect left that I may not touch
- pv/vfx_review_d.jpg, tiles 7 to 10 (qcf@12+24+36+48): while his move glows, the wind streams round his hands swell to hoops about 1.5 m wide, cover his own coat and look like grey tyres. In VS, `g = k == 0 ? 1. + .35 * uP : 1. + .9 * uP` -> `1. + .25 * uP` for both, and the width factor `(1. + .6 * uP)` -> `(1. + .15 * uP)`; in `step`, `.52 + .34 * this.p` -> `.52 + .08 * this.p`. The blade he throws and the torn strands of src3d/shots.js already show the power of the move.
## For the camera / post owner
- The radial smear (index.js `smear`, post.js) on finishers still blurs the struck fighter's face and turns small flying bits into slanted tiles (pv/vfx_review_m.jpg, row 1). Half the strength while a close shot is up would help.
## Tools
- `vfxrev.js` = vfxplay.js plus modes `=ko` (foe at 5 hp, never guards) and `=oc` (overcharge), and it prints what is alive in the effects.
DONE by the lead 04:25 UTC: all pow() guards, Grokium's wind hoops, portrait 'head' error (index.js snap).
