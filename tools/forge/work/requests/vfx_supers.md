# From vfx_supers (supers, knockout, overcharge)
## Done, for whoever edits next
- src3d/vfx.js: `ignite` (first picture of a super), `gather(k, bones, h, id)` (its 46 pictures of freeze), `rush` and `finale` (rush supers, per fighter), `ko`, `aura` and `blaze` (overcharge), `starfall`, `summon`, `surf` (spray), `skirt` (floor ring), `arc` (lightning between two bones), new kind `heart`.
- src3d/shots.js: `beam`, `tsunami`, `star` are new. An object may have `spray(x, d, vfx)`, `land(p, x, y, vfx)` when its shot is used up, and `fall(k)` with `fallT`: it then lives on for that many pictures (the wave breaks and runs out).
- src3d/index.js: `SUPER` = light of each fighter's super; `ACC.muse` turns the three rush shots to his own side, so his face is in the picture.
- Picture tool: `node vfxlab_sup.js <stage> <out.jpg> "beam@80;tsunami@104;claude@74+f9"` through heavy.sh. fN = N pictures after the last blow of a rush super. FOE=, HP=, MODE=versus, GFX= (2 is the lightest).
## Requests
- Clawdius (runway, last blow of the super): one can see the sky through a hole in the front of his vest (pv/vfx_supers_l2.jpg, row 1).
- Musie (city, last blow of the super): the far lower half of his face turns black with a hard edge (pv/vfx_supers_l4.jpg, row 2). Self-shadow or back side of the hood; the face should keep some fill light.
- js/characters.js: Jipity's super colour '#DDE6FF' no longer matches her emerald light ('#2BE08A' is used in 3D); Gemi's is '#8A6FFF'. The super title and flat layer still use the old ones.
- js/styles/plush.js (Musie): his super is a bum bump ("Bum Rush"), thrown with his back to the foe. Effects and camera cannot make it read as a hug. If a hug is wanted, the poses must change: face to the foe, both arms round him, held through the flurry.
- Camera / frameFx (src3d/index.js, post.js): the radial smear on the last blow and at the start of a super is strong; at pv/vfx_supers_l8.jpg frames 1, 2 and 4 the attacker's face is not readable. Suggest half the strength while a close shot is up.
- Not built: the heat-haze warp of the spec (SHOULD 9, needs post.js). Not checked in a clean picture: a knockout in the fight view, the overcharge aura in the fight view.
