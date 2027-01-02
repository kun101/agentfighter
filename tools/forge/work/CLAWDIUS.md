# Clawdius: notes (clawdius)
Done: all pieces built by tools/forge/claude.py + clw_kit/body/head/torso/waist/arms/legs.py; src3d/claw.js (eye and halo glow, embers, open left hand and right fist at rest), hooks in actor.js, EYES.claude in skin.js; title, colours, blurb in characters.js; stance and idle in kungfu.js.
Tools: kit/wip/clshot.js <prefix> <shots.json> = pictures from the game; scratchpad clw/go.sh = quick look without bake.
Next: compare rounds (hood, face, halo first), intro/win poses, FRAME/FRAMING/CROP/LAMP, play test, skins, final bake 2048/24, tests.
Rounds so far: c1..c4 (see pv/c*_*.png). kit/wip/round.sh <tag> <shots> builds and takes pictures, kit/wip/cmp.py <tag> writes pv/now_claude.jpg, kit/wip/fit.js finds the picture's pose. kit/wip/ holds copies of the clw modules.
Extra bones: clavpadL0/R0 (shoulder plates and sleeve top: swing without turning), shincapL0/R0 (knee cap, half the bend); moved by helpers() in src3d/claw.js.
c8 done (18:59): hood cut in two UV pieces (back was squeezed = the grey blur) with crown, centre and side seams; coat skirts short in front and long behind, narrow front panel; rear fist out to the side, palm up (claw.js flesh hook: swings uarmR, turns handR, only at rest); BUILD.claude out .5, chest/shoulders bulkier; less rim and stage colour on cloth.
c9 building: vest armhole low end redone (no shards, no hole), longer bare fingers, more embers. Next: FRAME/FRAMING/CROP check, play test, skins, final bake.
c10 done: finer trouser folds, coat panel hangs, "patch" in the ring = blurred stage window and clock behind him (menu shots blur the stage; clshot has "sharp":1). c11 = first full build 2048/24 with undershirt (closes the armpits). Then: play test, skins, screens, tests, final_claude.png, compare_claude.png, report.
"Blurred patch" in the ring from behind: proven with kit/wip/abl.js (pv/claude_patch_test.jpg): it stays with embers off, halo off, hood off; it is the library's own grandfather clock and bright window seen through the gap, softened by the menu depth of field (stage.blur). Gone with the stage off, sharp with blur off. Nothing on the fighter.
Full build: ATLAS=2048 AOS=24 kit/wip/round.sh <tag> <shots> ; kit/wip/pack.py packs under 1.4 MB (normal map at 1408).
Final build c15: 44,698 triangles, 9 materials, js/data/claude.js 1,380,720 bytes (ATLAS 2048, AOS 24, normal map packed at 1408).
Armpit gap: sleeve and undershirt left a strip between them; both now choose faces by bone weight (armweight in clw_torso.py) and overlap. Left: a thin web of cloth under the front arm in the side view.
Also fixed: open cut on the inner sleeves, two cloth scraps beside the belt (claude.py tidy drops scraps, needles and doubled faces), plate on the right upper arm lies closer.
final_claude.png is a display pose (kit/wip/s_fin.json) on the plain stage colour, stage and other fighters hidden. Feet depth: zf/zb, negative zf = his left foot nearer.

## Round d (tail, sash end, trousers, front cloth, fire)
- Build d7: 49,458 triangles, 9 materials, 103 bones, js/data/claude.js 1,419,824 bytes. `ATLAS=2048 AOS=24 kit/wip/round.sh <tag> kit/wip/s17.json`, then `kit/wip/look.sh <tag>` writes final_claude.png and compare_claude.png.
- The parts carry their own triangle targets (`tris=` in clw_*.py), so budget() in claude.py no longer decides the total: lower those to save triangles.
- Tail = panel `skirtl` on chains skirtL, skirtM and the new skirtT. Its flare is capped near the belt (`.84 * ln * s`), otherwise it starts as a flat shelf.
- Sash end = `backend` on chain capeE, from under the scarf at the nape. The strap is led over the shoulder by `overshoulder()` in clw_torso.py.
- src3d/claw.js: `a.gale.cloth` turns tail and sash end: SWEEP/RISE in menus (to his left), AWAY in a fight (behind him, off the opponent). `warm()` is the firelight of the fists, worked out in the shader without a lamp. `v.spray` is wrapped there so that hits on him throw embers.
- White spot above the hood, observatory throw: it stays when both fighters and the effects are hidden and goes with the stage group: a bright highlight on the dome, blurred by the depth of field. Pictures pv/claude_spot_test.jpg and claude_spot_test2.jpg (kit/wip/spot.js, spot2.js).

## Round e: no holes through the body
- Cause of the hole at the armhole: under the vest there was no body at all, only the far side of the vest. Near and far opening lined up when both arms reached forward.
- `clw_torso.py`: `trunk` (closed dark shirt body, belt to neck, on the chest), `neckcore` (closed neck from shirt into hood), `armcore` (shoulder root, upper arm, forearm and palm as stiff pieces with round ends inside sleeve and wraps). All lie inside the cloth and show only where it opens.
- `clw_head.py`: the two halves of the hood stood up to 1 cm apart down the back; `hoodback` is a dark strip sewn in behind that seam.
- `clw_arms.py` `cuffed` and bones `wristpadL0/R0`; `src3d/claw.js` `helpers`: a hand turned nearly right over wrung the forearm to a thread (get-up attack). The elbow end now takes its share of the turn, the cuff turns with the hand and takes half its bend. Picture only, the hand stays where it was.
- Paid for with the trousers (5500 to 4700 triangles). 49,645 triangles, 105 bones, 9 materials, 1,420,812 bytes.
- Search: `/home/user/work3d/holes.js` (any fighter), all batches for Clawdius: `kit/wip/scan.sh <tag> 8`. What it still lists for him is the lip of a loose cuff standing off a bent hand, or a hollow outline at a bent waist or knee.
