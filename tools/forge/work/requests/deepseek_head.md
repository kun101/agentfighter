# Requests from deepseek_head (Seekdeep's body and face)
His file now has bones that nothing moves yet. They have no number at the end on purpose, so they never turn into loose cloth chains.
## src3d/actor.js, `expr()` (owner of the animation engine or of faces)
1. Bone `jaw` (spec name was `jaw0`; please accept both: `this.bones.jaw || this.bones.jaw0`). Opening = turn about character X by a positive angle, same easing as `this.ex`: normal 2, angry 8, strain 20, hurt 16, ko 12, happy 11 degrees. Strikes: a shout of 20 from 2 frames before contact to 6 after. The mouth is really hollow: teeth, gums and tongue show.
   `const jw = this.bones.jaw || this.bones.jaw0; if (jw) { const r = this.R[jw.name]; this.jw = (this.jw || 0) + (({ normal: 2, angry: 8, strain: 20, hurt: 16, ko: 12, happy: 11 }[e] || 2) - (this.jw || 0)) * .3; jw.quaternion.copy(r.lq).multiply(new Q4().setFromAxisAngle(X.clone().applyQuaternion(r.q.clone().invert()), this.jw * D)); }`
2. Lids `lidL0` / `lidR0`: his eyes look 36 degrees sideways. `BUILD.deepseek.lidYaw = 36` is set: turn the lid axis X about Y by +lidYaw (L) / -lidYaw (R). When a lid bone exists, do not squash the eyeball (`b.scale`).
3. Bone `belly` (child of spine, soft weight up to .55 at the tip): a damped spring, at most 28 mm or 8 degrees, peak 2 to 4 frames after contact (sys_body 6, move_deepseek).
4. `springs()`: thigh collision radius .105 -> .135 for him (`B.thighR || .105`), trunk .15 -> `B.thick || .15`, so the paper and the tail do not sink into the new, fatter body.
## src3d/materials.js
5. Material `main_skin` is his hide. If a `hide` surface arrives (look_deepseek 6, sys_skin 3), tell the Seekdeep builder to rename it `main_hide` in tools/forge/deepseek.py (one word in `M`). The blue channel of the map is 0 (no wet mask yet).
## tools/forge/bake.py (kit_bake)
6. `islands()` crashes (NaN, then a 1 TB array) when a reduced mesh holds two triangles back to back on the same three points. `clean()` in deepseek.py removes them for him; better done in `budget()` for everybody.
## tools/forge/core.py
7. `hands_to()` / `hand_mesh()` also pick up the feet when the arms hang wide and low (his stray toes sat 24 cm under the floor in red leather). deepseek.py now cuts everything under z .6 away; a check in the kit would help others.
