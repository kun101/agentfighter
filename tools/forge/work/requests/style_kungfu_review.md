# Requests from style_kungfu_review

## js/rig.js (owner: body), WALKS.step
1. The arms are frozen while he walks (only legs, lean and hips move). Ask: let the hands trail the step, e.g. `fa: add2(b.fa, 2.5 * f * dir, -3.5 * f * dir), ba: add2(b.ba, -2 * r * dir, 3 * r * dir)`.
2. The feet march: toes rise 11 to 14 cm. A fighting shuffle skims at 4 to 6 cm. Ask: `ul: (W.up || 9) * Lf, ur: (W.up || 9) * .8 * Lr`, and I will set `up: 4` in kungfu. Hip bob is 10 cm (spec 9): it falls with it.
## js/fighter.js (owner: body), case 'throwing'
3. The holder stands still for 15 frames (`two('grab')[1]`), then punches. Ask: `lerpPose(two('grab')[1], own('grabPull') || two('grab')[1], sm3(clamp(g / 12, 0, 1)))`, so an art can pull the foe in before it strikes.
## fighter_claude (model/cloth owner)
4. The trousers have a hole at the inner thigh: the stage shows through in idle, walk, sweep, lunges and the super. It is the most visible fault left on him. Close the crotch gusset or draw the cloth double sided there. Picture: /tmp/claude-0/s/336307098625/scratchpad/kfr/a1.jpg.
## Still open from requests/style_kungfu.md
5. Knee pole jump with `sc`, and the lock key term.
