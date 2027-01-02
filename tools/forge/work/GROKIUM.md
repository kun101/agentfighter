# Grokium, working notes
Build: tools/forge/grok.py (rig, chains, colours) + grk_head, grk_coat, grk_arms, grk_legs, grk_tools. Look: `grk/grk.sh look all body rest0:.95,1.9` (no bake, beside the picture, output grk/<name>.jpg). grk/trace.py turns picture pixels into places on the body.
## Done
- Round 0: all modules build; whole figure in rough form.
- src3d/grok3d.js written (wind cloth, streams, lights, vortex projectile) and hooked in actor.js, shots.js, index.js LAMP; bundle builds.
- characters.js title, colours, blurb, fx colours; capoeira.js idle and ginga poses like the picture.
## Next
- judge the whole figure, first game build, chains in the wind (actor.js), grok3d.js, colours in characters.js, stance
- Round 1: first game build 43k tris, 14 materials, 938 KB at 1024. In-game pictures: `heavy.sh node grk/game.js <out> stance:34:1:5.4:1.0 ...`. Likeness already strong. Then fixed: lapels, kimono V, pauldron, ribbons, fuller trousers, closed toes.
- Round 2/3 (in game, grk/shots/r2.jpg, r3.jpg): yaw 78 stance = the picture's view. Shoulder weights, sleeve bands, armpit web fixed (the flattening step used to pull the inner sleeves in). Handstand, cartwheel, kick, knockdown, back all clean.
- Note: pv/g2.jpg and pv/g1.png are NOT mine; my shots live in grk/shots/.
- Next: pauldron must read (bigger, steel edges), coat holes less angular, framing in menus, tests, final bake.
- Lead feedback 17:44 being worked in order: (1) broaden() in grok.py + lower stance; (2) arm roll in grok3d.js roll() turns pauldron/clasp/plates to the camera; (3) wing with glowing flow line, ridge; (4) trousers smoothed, panels, pocket moved to front; (5) wind = broad soft spirals, normal blending; (6) front hem wide, cf/cs chains blown apart so the tail shows its width.
- Safe copy of the last good model: work3d/grk/grok_data_ok.js
- Round 5 (18:12): bracers pale with light, clasp, pocket, panels, broad spirals all in; both facings equal. Rim on cloth lowered (.3). Final bake 2048/24 started 18:15.
- Next: recheck hard poses (handstand etc.), moves/determinism tests, screens, final_grok.png + compare_grok.png at DPR 2.
- Lead feedback 18:11: rim/glare of cloth limited by dull() in grok3d.js, lining dark charcoal, coat mid grey, pauldron steel edges wider, stance lower. Pack with LIMIT=1300000 (js/data/grok.js must be <= 1.3 MB).
- Then grk/last.sh makes all closing pictures; then tests; then report.
- 19:25: final_grok.png / compare_grok.png / now_grok.jpg are final (data 1243 KB, 43956 tris, 14 mats). Belt ends kept out of the trousers (Wind.cloth in grok3d.js). moves + determinism clean with the lower stance. Select, vs, win seen. Waiting only for: fight shot (grk/shots/f_fight.png), skins (last.jpg), hard poses (r13.jpg), then report.
- 19:55 DONE: fight (grk/shots/f_fight.png), skins, hard poses all seen and clean. Open: visor blades larger than the picture, blue rim under the front arm and at the front tail on the launch pad, stance turned more than the picture, hand hidden behind the VS sign, wind gentler.
