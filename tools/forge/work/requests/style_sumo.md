# Requests from style_sumo

## src3d/index.js (weight, visual only, move_deepseek.md section 6)
1. For `f.def.style === 'sumo'`, once when `f.mt` passes `f.move.su`: anim `lkick` -> `vfx.dust(x + .9 * f.drawFacing, 8, 1.5)` and half the camera kick of a heavy hit; `slam`, `sweep` -> dust 4; `lunge`, `hkick`, `crush` -> dust 3 at the back foot. Nothing when `df` is 0.
2. The ritual stomp lands on frame 50 of the entrance (`f.t - (side ? 78 : 0)`) and frame 46 of the win: same dust, and the low `heavy` sound if the audio is free then.

## tools/forge/deepseek.py
3. The palm strikes bend the wrist back 40 to 60 degrees and show the palm side of the glove to the foe: the palm panel and its creases are seen in every jab, double palm, tachi-ai and win. Cuff must not shear there.

## src3d/actor.js (owner body)
4. Seekdeep struck by Clawdius's bHP (anim `crush`), foe 90 units away: within 4 frames of the hit-stop his hips sink to about .35 m (belly on the floor, pose `hitGut`, which alone stands at .85 m), stay there for the whole freeze, then jump 1 m up in ONE frame when the stop ends (head 1.08 m, hips .98 m). The sweep (cHK) does the same by .84 m. Launchers (cHP) are fine (.11 m). It is the same with two different hitGut poses, so it is not the pose. Repro: `node /tmp/claude-0/s/336307098625/scratchpad/sumo/lab.js out.jpg "s;hitbHP;24,28,32,36,38,40;90"` through heavy.sh.
