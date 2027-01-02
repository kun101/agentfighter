# Requests from body (animation engine)

## src3d/index.js
1. KO slow motion still runs at 15 to 30 pictures a second: while `g.slow > 0` give every picture `dt = 1/n` (n = 4, later 2) and a fractional `t`, and draw x / y between the last two rule steps. `Actor3D` takes fractions of a frame already.
2. `sp` (follow speed) and the `a.hit(...)` line do nothing in a fight any more: the actor reads hits, freezes and timing from `pose.src`. They can go. Shake `jx` is ignored too, the actor makes its own.
3. The swoosh still starts from the old 2D rig and floats off the limb. Better: take the world position of `handL/R` or `toeL/R` of `a.bones` between `mt = su - 3` and `su + ac`. The burst could snap to the same bone when it is within .5 m.
4. Win camera: the capoeira handstand reaches 2.45 m.

## js/moves.js
5. Plush `turn` flags can stay: the 3D body now makes a real half turn instead of a mirror flip (poses that bring `twist` of 90 or more turn by themselves).
6. Gemini chain names from move_gemini.md section C: KITS.gemini q1, q5 anim `lkickM`, r1 anim `hkickM`. Only after its table is in, or the pose is missing.

## js/characters.js
7. Delete `poses: { stance, taunt, win }` from the muse block once its table is in, it hides the new ones.

## js/styles/*.js
8. Paste each spec table as it is (see CHANNELS.md), wrapped in `{ }` when it has its own `const U` / `K_`, and add the header and `seq` lines from CHANNELS.md section 4.

## From style_plush (muse), src3d/actor.js
9. Stub body in the air: `lie = lerp(free, .2, ...)` uses a human back height. Musie's belly radius is .36 to .43, so it drops 15 to 55 cm through the floor in the last frames of a fall (`*sHK` frame 48). Use `B.stub ? .38 : .2`, and never let the stub body go under the floor in the air: for `B.stub && !ground` also `hy = Math.max(hy, base0 - c.y / K)` with base0 = the belly height already computed in the stub branch.
10. Stub legs: `lock()` may pull a foot .3 to .66 m from the body and the leg stretches like a seal tail. Strikes now carry `ul / ur: .6` so the lock lets go, but hits and dashes still use it. Please clamp the stub leg: after `let len = d.length()` add `len = Math.min(len, (L.thigh + L.shin) * 1.35)`.
