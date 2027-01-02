# Requests from style_plush_review (muse)

## 0. URGENT, all six fighters: src3d/index.js line 151, every blow is added again on each frame of the hit-stop
`a.hs = f.hitstop > 0` writes true/false into the same field that `live()` in src3d/actor.js line 119 uses for the hit-stop COUNT (`hs > this.hs`). 15 > true is true, so `struck()` runs on every frame of the stop instead of once.
Measured in the real game, Musie hit by bHP: chest push 22, 54, 82, 106 ... 148 degrees (should peak at 34), body 118 cm through the floor, folded upside down. Same with the old plush.js.
Fix: rename the field on line 151 in both places (`!a.hs` and `a.hs =`), for example to `a.hsOn`, and build js/three3d.js again.
Tested on a patched copy of the bundle, repo not touched: peak 34 degrees; lowest point *bHP -118 to -34 cm (rest is item 1), *cHK -22 to -1 cm, *sHP -9 to +1 cm.
Careful: hit reactions get about 3.5 to 4.5 times smaller with this (measured on Musie only; the code is the same for everybody, so the others should change the same way). Anybody who tuned `react` or hit poses in the browser after the bug came in should look again.

## src3d/actor.js (owner: body)
1. Stub body just after a launch: the blow's own push (`im.dy`, 14 cm for crush / slam hits) is taken off after the floor clamp, and the clamp only runs when `ground`. Musie's feet drop up to 34 cm through the floor for 3 frames (`*bHP`, `thrown`; still there after item 0 is fixed). Ask: after `hy -= im.dy * .01;` use `if (B.stub) hy = Math.max(hy, ground ? base : base0 - c.y / K);` with base0 = the belly height already computed in the stub branch. (Same wish as item 9 in body.md, the lying and bouncing part of it is now solved by muse's own airUp / airFall / slap poses.)
2. The squash spring (`this.sq`) needs about 5 frames to answer, so a pose that only stretches on the contact frame is still squashed while the hit-stop holds it. plush.js now lets go earlier by itself (BLOW). If the spring is ever made faster, tell me or lower the lead there.
## js/fighter.js (owner: body)
3. `throwing`: between frames 30 and 55 the victim still passes through the thrower's belly (muse throw and back throw). Same as item 2 of style_boxing_review.
