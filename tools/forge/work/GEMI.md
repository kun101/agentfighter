# Gemi: short notes (gemi)
Files: agentfighter/tools/forge/gemini.py + gemi_head/torso/arms/legs/pose/paint.py; gemi_pose.py = stance and camera of the owner's picture, gemi_paint.py = worn paint taken from the picture (light divided out) + chips, scratches, engraved lines. src3d/gemi.js = ribbons, stars, lightning, hologram twin.
Look fast: cd work3d/gemi; H=900 ./gemi.sh sketch <all|head|torso,arms..> <body head chest arm_left arm_right belt_hips legs rest0 rest90 rest180> -> gemi/<name>/sketch.jpg (magenta = inside of a surface)
Real build: cd work3d; ATLAS=1024 AOS=12 ./run.sh gemini x nopv    (final: ATLAS=2048 AOS=24)
Game pictures beside the owner's: gemi/cmp.sh hero,heroF,chest,legs,arm,armR,front,back,face,stance [skin] -> pv/now_gemini.jpg, gemi/v/all.jpg
plate()/band() make their own clean game mesh (pair(lo, hi)); tris= only for things that should be reduced.
Done: rounds 1-3 (17:00, 17:40, 18:11): clean edges, hair in broad locks, cool rim light, eyes, face, armour bevels.
Next: round 3 (eyes, chin, lighter blues, glove, hip plates), play tests (gemi/play.js), skins, screens, final bake ATLAS=2048 AOS=24, tests, final_gemini.png + compare_gemini.png.
Rounds 4 (18:24), 5 (18:54): violet tips, swept outer locks, shut mouth (BUILD shut), thin bright edges, lighter lacquer, steel fingers, hand turned side-on, lightning round the forearm. gemi/pack.sh packs under 1.4 MB (one skin): ALWAYS run after run.sh.
Round 6 (19:12), 7 (19:45): hip plates and pouch of his left leg to the front, thin worn edges, fringe in separate locks, win pose with open hips (yh -30). Round 8 running: inner thigh shade taken out in pack.sh (out/gemini_seat.png), left hip plate rides less. Then gemi/scr.sh (final, skins, screens), play tests, rules tests, report.

Rounds 9 (20:35), 10 (20:57), 11 (21:40, final): fringe colours back, one highlight band, hair relief smoothed in pack.sh (out/gemini_hair.png), edge light on trousers .08 (src3d/gemi.js), seat mask navy and dark. BUILD near .6 (actor.js): low right fist beside the waist, not in it.
Left hip plate: weights hips .88 / thigh .12 are in gemi_legs.py; the shipped file got them by patching out/gemini.glb, no full rebuild since. Next run.sh gemini + pack.sh should give the same; look at the plate once.

Rounds 12-15 (22:14, 22:34, 22:48, 22:58, final): full rebuild from source (2048/24), the note above about the patched hip plate is obsolete. 50,656 tris, 13 meshes, 1,440,888 bytes.
gemini.py rim() = closed steel moulding. gemi_legs.py: fold list `big`, cinch() presses cloth under strap/pouch/plates, cavity() colours the folds, pouch pc/pz, buckles bu, left hip plate ends at E1. gemi_paint.py cloth() = matte worn trousers. gemi_arms.py LONG = finger length.
src3d/gemi.js: TURN / FIST = turn of the metal hand / of the right fist in the guard (off in strikes), finger joints x 1.35, hand scale 1.36. actor.js: HANDS.claw, near .6, zf .34 (rear fist out from the belly).
Tools: gemi/side.sh (pictures beside the owner's), gemi/tune.js (needs temporary window.GT hooks, removed from the source).

## Last stretch (fist, hip plate, steel fingers, trousers, hair)
- `src3d/gemi.js gemiArm` turns the rear arm for idle and menus only; weight `G.g` is 0 in attacks, guard, walking. Numbers: TURN, FIST, FISTG, FLEX, UP, FO. Drawing only.
- Left hip plate: outline `OL` and class `On2` in gemi_legs.py. Glove: `cuts` / `hem`; steel fingers: `loft` segments, drum and pin, all with a fixed triangle count.
- Right shoulder skin is weighted partly to clav.R, otherwise the back of the arm breaks up in the idle pose.
- Trousers: inside the thigh some normals face away from the camera and took the rim light as a grey patch (seen in gold and shadow skins). `gemi()` turns them back and drops the rim there.
- Hair: violet only at the last tips (`vt`). Check views city and cityB in cmp.js.
