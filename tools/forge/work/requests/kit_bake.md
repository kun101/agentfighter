STATUS 11:15: items 1 (d.xy normal maps) and 2 (new SURF rows, old tiles dropped) are DONE. Item 4 (core.py) is being tested by the lead.

# From kit_bake (bake.py, packglb.sh, pack.py, detail.js)

## 1. src3d/actor.js, skinMaps(): read the sharper normal map (for whoever owns actor.js)
packglb.sh can store the normal map as ONE GREY picture, X in the left half and Y in the right half (key `xy` instead of `n`): WebP halves colour resolution
but never grey, so seams and stitches come out twice as exact in fewer bytes (gpt at 1024: 182 KB, error 8.0 of 255, becomes 117 KB, error 3.9).
packglb.sh switches over by itself as soon as actor.js contains the text `d.xy`, and old files with `n` keep working. No shader change is needed.
Change the last line of skinMaps to:
```js
  const [c, n, r] = await Promise.all([texture(d.c, w, { ...o, srgb: true }), d.xy ? normalXY(await image(d.xy, w, o.maxW * 2, false)) : texture(d.n, w, o), texture(d.o, w, o)]); return { c, n, o: r };
```
import `image` from './assets.js', and add above skinMaps:
```js
// the normal map comes as one grey picture, X left and Y right (grey keeps full sharpness in WebP); Z is worked out here
function normalXY(im) {
  const w = im.width >> 1, h = im.height, cv = document.createElement('canvas'); cv.width = w * 2; cv.height = h; const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); if (im.close) im.close();
  const A = g.getImageData(0, 0, w, h).data, B = g.getImageData(w, 0, w, h).data, O = new Uint8Array(w * h * 4);
  for (let i = 0; i < O.length; i += 4) { const x = A[i] / 127.5 - 1, y = B[i] / 127.5 - 1; O[i] = A[i]; O[i + 1] = B[i]; O[i + 2] = 127.5 + 127.5 * Math.sqrt(Math.max(0, 1 - x * x - y * y)); O[i + 3] = 255; }
  const t = new THREE.DataTexture(O, w, h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
```
(DataTexture has flipY false, same as the other maps, which are loaded with up: false.)

## 2. src3d/materials.js, SURF: point the surfaces at the new tiles (for whoever owns materials.js)
js/data/detail.js has new tiles next to the old ones, cut from CC0 scans so that single threads, stitches, pebbles and pores show: suit flannel twill sack dobby slub
stitch jersey crepe ripstop suede grain pore hide. The old tiles (knit canvas linen rice leather) are mush and stay only until no SURF row names them: after the
change run `cd /home/user/work3d && v/bin/python pack.py` and detail.js drops them (573 KB now, about 365 KB then). `wool` stays: Musie's fur and plush use it and must not change.
Replace the rows of SURF with these (k and bump are set so threads come out at their real size and about the slope named in sys_cloth.md MUST 4, with the .45 / .35 / .5 cuts
for baked fighters left in place; if you take those cuts out, multiply bump here by .45 and tint by .35). New words: suit twill ripstop chunky suede hide.
```js
  suit: { tex: 'suit', k: 12.8, bump: .6, tint: .55, fuzz: .3 }, wool: { tex: 'flannel', k: 10, bump: .8, tint: .6, fuzz: .5 }, twill: { tex: 'twill', k: 10, bump: .65, tint: .55, fuzz: .25 }, canvas: { tex: 'sack', k: 9.5, bump: 1., tint: .6, fuzz: .22 },
  gi: { tex: 'dobby', k: 10.4, bump: 1.05, tint: .45, fuzz: .3 }, linen: { tex: 'slub', k: 11.8, bump: .65, tint: .65, fuzz: .3 }, rope: { tex: 'slub', k: 15, bump: .7, tint: .7, fuzz: .2 }, paper: { tex: 'suede', k: 8, bump: .12, tint: .1, fuzz: .1 },
  knit: { tex: 'stitch', k: 17.9, bump: 1.1, tint: .6, fuzz: .45 }, chunky: { tex: 'stitch', k: 8.9, bump: 3., tint: .9, fuzz: .5 }, jersey: { tex: 'jersey', k: 13.2, bump: .25, tint: .3, fuzz: .28 }, satin: { tex: 'crepe', k: 15, bump: .12, tint: .15, fuzz: .5 },
  ripstop: { tex: 'ripstop', k: 15.6, bump: .5, tint: .45, fuzz: .08 }, suede: { tex: 'suede', k: 20, bump: .2, tint: .4, fuzz: .5 }, leather: { tex: 'grain', k: 12, bump: 1.1, tint: .45, rk: .35 }, rubber: { tex: 'grain', k: 16, bump: .25, tint: .1, rk: .15 },
  metal: { tex: 'scuff', k: 3, bump: .25, tint: .18, rk: .5 }, enamel: { tex: 'scuff', k: 3, bump: .12, tint: .12, rk: .35, coat: 1 }, flesh: { tex: 'pore', k: 26, bump: .12, tint: .05, rk: .25, fuzz: .25 }, skin: { tex: 'pore', k: 20, bump: .3, tint: .2, rk: .4, coat: .25 },
  hide: { tex: 'hide', k: 9, bump: .6, tint: .3, rk: .5, coat: .5 }, hair: { tex: 'crepe', k: 14, bump: .5, tint: .5, fuzz: .35, rk: .3 }, glass: { tex: null, coat: 1 },
  plush: { tex: 'wool', k: 9, bump: 1.2, tint: .4, fuzz: .8 }, fur: { tex: 'wool', k: 8, bump: .6, tint: .3, fuzz: .6, fur: 1 }, glow: { glow: 1 }, void: { flat: 1 }, flame: { flame: 1 }, crystal: { tex: null, coat: 1, holo: 1 },
```
Tried on a private copy of the game: pictures in /home/user/work3d/pv/kb_*.jpg.

## 3. tools/forge/gpt.py (owner of gpt): the belt comes through the blazer
In the 10:36 build the belt mesh (hide_leather) lies outside the blazer (main_gi) at z .96 to .975, at the back near x -.04 and +.04 and at both sides (x +-.16): brown patches in the back view. Checked with rays on out/gpt.blend: it is geometry, not the bake. Pull the belt in about 5 mm there, or let the jacket out.

## 4. tools/forge/core.py (owner of the kit): cull_hidden eats open strips that were built inside out
`outward(o)` only turns closed pieces, and `cull_hidden` decides by the way a face looks. So a flat strip laid on cloth with its normals inwards (S.band in the committed claude.py: 'hem', 'line', 'rim', the teeth) counts as hidden. The 11:01 build of claude lost pieces of the thin orange line on the cape; the 10:13 build, with the older core.py, had it whole.
Suggested, not tried: first thing in `cull_hidden`, `bake.right_way_out([o for o in parts if not bake.raw(o)], parts)`. It also turns open pieces, needs a second or two, and is harmless to call again in the bake.
