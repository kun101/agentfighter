# Requests from style_kungfu

## src3d/actor.js (owner: body)
1. A kicking leg that folds into a side chamber (`sc`: knee to the camera) jumps by .2 m in one frame when its commitment `G.k` crosses .5, because the planted solution always puts the knee over the toes. Ask: in the `if (plant)` block mix the pole with the knee the pose asked for while the foot is still off the floor, e.g. `const a = sm(.06, .25, fy); pole.lerp(<old u, minus its part along dn>, a)`. Same for the normal `n` of the leg.
2. `c.key` for `f.lock` changes every 6 frames (`Math.floor(f.lock.t / 6) % 3`). With a `seq.lock` track that starts a needless fade exactly on each hit. Ask: leave that term out when `STYLES[style].seq.lock` exists.

## tools/forge (owner: fighter_claude)
3. Clawdius' trousers: in every wide stance a bright pink / orange patch with a torn edge shows on the inside of the far leg (pictures: /tmp/claude-0/s/336307098625/scratchpad/kf3/r1.jpg). It takes the colour of the edge light and of the special-move glow. Either the inner thigh has reversed normals or a piece of cloth is missing there.
