# Jipity (gpt): where the work stands
Quick pictures (own viewer, no bake): `/home/user/work3d/jip/jip.sh <modules|-> <view modules|all> ../pv/jip_a.jpg <views>` (views: body upper head chest arm_right belt_skirt ..., rest0, rest-90; LO=1 = game mesh). Magenta = back faces; the game now draws armour, hair and silk from both sides.
In the real game, same stance and camera as the picture: `STAGE=trench /home/user/work3d/jip/now.sh pv/x.jpg x,y,w,h ...` (crops in picture pixels; SKINN=). Stance: jip/refpose.py, then `v/bin/python jip/posejson.py`. Bake: `jip/bake.sh` (ATLAS=2048 AOS=24 for the last one). Menus: `node jip/menu.js pv/jip_m.png 1280 720 0 selg vsg vsh`.
## Done
- plates.py documented and frozen. gpt.py (with `on_detail`: marks land on the detailed twin, see requests/gpt.md), jip_head/torso/arms/legs/skirt.py. Bake about 43,000 triangles, 12 materials.
- src3d/jip.js: living light, palm halo, light through silk, single hairs and sheen, glowing irises, reflections of plates, head 6 % larger. actor.js: BUILD.gpt (k, look, lookMax). skin.js: EYES.gpt. characters.js: title, colours, blurb. boxing.js: win and super poses without glasses and lapels.
- Rounds 1 to 7: colours, panels, skirt, belts, waist gap, sign; face (lids, brows, lips, jaw), hair (black root to silver, tapered locks), cornrows up to the crown with braids hanging from there, brass harness.
- Select, versus and all skins looked at once (round 6).
- Rounds 8 to 11: silk and leather edges no longer light up (the cause was one shader cache key shared by all my materials: src3d/jip.js now adds the material name), larger irises and lower lids, lobe cleared of the pale shell, hair rebuilt without a cap: `lock()` layers base, mid, top, loose, all from the parting, one gradient `silver()`; a combed-back side `left`. Head budget 25,500 (lead allowed 15,000 triangles more for hair).
- Rounds 12 to 14: dark locks through the silver (bake and shader), mouth corners slightly up, lighter skin, eyes capped by their own colour (src3d/jip.js: the clear coat mirrored the blue back light when she stands on the right). Last pack: `Q=67 QN=36 ./packglb.sh gpt` (1,486,626 bytes).
## State
Finished. 47,590 triangles, 12 materials. Pictures: pv/final_gpt.png, pv/compare_gpt.png, matches pv/jfight (left side, older hair) and pv/jfight2 (right side, final model).
