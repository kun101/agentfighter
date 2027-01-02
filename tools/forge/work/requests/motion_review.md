# Requests from motion_review

## js/fighter.js, updateThrow(): the victim is still held for 14 frames after he was let go
The thrower's state runs on until `t >= gr.dur + 14`, and the lines `o.x = ...; o.y = ...; o.throwRot = ...` run on every one of those frames.
- Back throw: at `t === gr.dur` the thrower's `facing` is turned round, so from the next frame on the victim is set down in FRONT again, about 1 m from where he landed. The picture shows a throw over the back that ends in front, through the thrower's body.
- Front throw: the body is pinned 48 units in front and 30 above the floor for those 14 frames instead of flying (`launch [4.5, -7]` never shows).
Patch: hold him only until the release.
`if (t <= gr.dur) { const k = clamp((t - 15) / 16, 0, 1); o.x = ...; o.y = ...; o.throwRot = ...; }`
This changes where both stand after a throw (they end further apart), so it is a rules decision for the lead: run moves, determinism and the balance check after it.
src3d/actor.js works with both versions. Today it hides the jump as a tumble and lays him clear of the thrower's feet.

## src3d/seek.js (owner of Seekdeep's skin/light): flat yellow patch when he lies on his back
Knocked out with the feet to the camera (gemini sHK as last hit, frames 120 to 140), the leather below the belt burns out to one flat bright yellow band. Same cause as the earlier "yellow disc" (warm edge light on turned-away normals), now on the hip leather. Picture: /home/user/work3d/pv/mr6_5_gemini_deepseek_sHK.jpg

## src3d/fur.js (owner of Musie): small dark slit at the near armpit
Seen while he is launched with the arm up (gemini dp, frames 26 to 58). Picture: /home/user/work3d/pv/mr5_5_gemini_muse_dp.jpg
