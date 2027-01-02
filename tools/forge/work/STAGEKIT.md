# Stage kit: how to build one of the nine sets

You write one Blender function; the kit renders it, cuts it, packs it, and the game does the rest (moving lights, people, breaking walls, puddles). You never touch `src3d/`.
Read your stage's part of `specs/sys_stageA.md` / `sys_stageB.md` for WHAT to build. This file is HOW. A whole small street that uses every helper once: `/home/user/work3d/stagekit/demo.py` (copy from it).

## 1. Work loop
Put your set in its own file `tools/forge/st_<key>.py`: `from stagekit import *`, then `def <key>(): ... return order`. That file wins over the old function in `stages.py`, so nine people can work at once. Old helpers (`tower`, `sign`, `rack`, `ridge`, `rocks`, `mast`): `from stages import ridge, rocks`. Do not edit `stagekit.py`; ask in `requests/`.
```
cd /home/user/work3d
stagekit/draft.sh city                       # 10 spp, half size, into stagekit/city/ ; the game's file is not touched. Run it in the background
stagekit/draft.sh city 10 1200 only=near,crowd   # only these parts again (layer names, and: crowd, wall). Floor, air, paint and live are always redone (free)
stagekit/view.sh city                        # real fights with the draft: stagekit/city/v.jpg, plus the numbers to hit
stagekit/view.sh city shots=mid,wall2 tier=1 p1=gemini p2=muse size=1920x1080    # other shots: empty left right mid zoom wall wall2 broken cheer ko ; SHIPPED=1 = the game's own file
stagekit/draft.sh city 48 2400 && stagekit/ship.sh city     # final, then into js/data/stage_city.js
```
Single layers at full size: `stagekit/city/city_<layer>.png`, the people: `stagekit/city/crowd.png`. Look at each at 100 %. Everything goes through `heavy.sh` by itself; a draft takes 2 to 5 minutes of work plus the queue (the people sheet alone is 1 minute in a draft, 4 to 5 at full size: leave it out with `only=` while you work on buildings). Ask for 2 to 4 shots per view, 960x540 is enough for most checks.
Order that works: floor and lamps first, then one layer at a time with `only=`, people last. A new set is never finished in one render: plan 3 drafts, 1 final.
Measured on the demo street at full size: 429 KB, 60 draw calls with no fighters (the mirror in the floor draws everything twice).

## 2. Axes, and what the camera can see
X along the fight (0 = middle of the stage), Y away from the camera (fighters at Y 0), Z up, metres. Camera: height 1.42, 9.2 m in front. Visible half width at depth Y: 8.9 + .52 Y (the camera travels). Highest visible point at zoom 1: 1.42 + 3.28 (9.2 + Y) / 9.2; model 30 % higher for the dramatic cameras.
Fighters cover heights 0 to 2.9 m behind them: keep that band quiet and mid-dark. Body walls are at X -7.8 and 7.8, the end walls at 8.55.
Layers: `add(layer, obj)` or the layer name as first argument of every helper. Names are free; `ground` is the floor. The function returns the order, back to front: `dict(far=90, tow=24, shop=12, near=5, ground=0)`, number = the layer's depth Y. Keep each layer's things within 25 % of its depth, 5 to 8 layers. The first layer shows the sky and is the only one without a cut-out.
A layer may have options: `near=dict(y=5, w=2800, q=80, soft=0, hi=.62, hot=1.1, sway=(...), move=dict(...))`. `w` picture width, `q` quality, `soft` blur (already sensible by depth: give `soft=0` for a far layer with stars), `hot` how strongly its lamps shine.

## 3. Light
- `sun(key, energy, colour, elev=None)` shines from the same side as the game's key light, so set shadows and fighter shadows fall together. `elev` lowers it (24 for Mars). Put no other sun from another side. `key_dir(key)` gives the direction, `look(key)` your row of the `LOOK` table (never change that table: `sys_light.md` owns it).
- Only emission of real strength counts as a lamp: the kit renders a light mask and only that glows in the game. Emission 1 to 2 = a screen, read clearly; 6 to 12 = a tube or bulb. White paint never glows any more. Painted brightness is softly capped, so nothing clips.
- `sky(hdri, k, rz, vis=, tint=)`, `lamp(pos, power, colour, size, kind, to)` as before. Area lamps in front of the set: 150 to 300 W, nearly neutral. Coloured light belongs on walls, not in the air.

## 4. Floor (always use this instead of `ground(...)`)
```
floor('asphalt_02', 3.2, '#8d8a96', gloss=.34, puddles=[(-4.6, 1.1, 1.5, 1)], cover=.05, rain=1, mark='crack',
      b=dict(name='slate_floor', size=2.4, tint='#a9a6b4', gloss=.25, where=lambda X, Y: rect(X, Y, -99, 99, 4.4, 99)))
```
- The scan (a folder in `ph/`; fetch with `v/bin/python phget.py t:<name>`) repeats in real metres in the game: sharp under the shoes at any zoom, with relief that catches the light. The baked picture holds only light, shadows and stains. `tint` multiplies the scan. `relief` in metres (default .5 % of size; cobbles .03).
- `gloss` 0 to 1, a number or `f(X, Y)` (numpy arrays in, metres): dry stone .1, damp film .3, varnish .45, polished metal .6. Carpet and sand 0. `puddles` = (x, y, radius, depth 0..1); `cover` = part of the floor wet by chance. Water fills the joints first and mirrors the set; keep it at 15 to 25 % for wet stages, 0 for dry ones (the log prints it).
- `b` = a second surface (carpet, pavement), `where` says where; `rect(X, Y, x0, x1, y0, y1, soft)` and `vnoise(X, Y, size, seed)` help. `where=` on the floor itself: 0 where neither scan applies and your own objects in layer `ground` show instead.
- `soak` how dark wet stone gets: .5 stone, 1 for varnish, metal, carpet. `rain=1` rings in puddles, `caustic=.22` ripples of light under water, `cloud=.15` shadows of clouds passing over, `mark` what a hard landing leaves: crack, scuff, ring, none. `stain` .2, `floor_lum` is a `render_layers` value (88).
- Painted marks are shapes, not pictures or boxes: `line(x0, y0, x1, y1, w, col)`, `hoop(cx, cy, r, w, col)`, `paint([(x, y)...], col)`, `letters('365', x, y, size, col, font)`. Paint wears off the high stones. With `gloss=.7` it is an inlay (brass, drain, metal strip) that does not. No tubes, boxes or rings on the floor any more: feet would sink into them.
- Kerbs and steps are real boxes in a card layer (`near`), not in `ground`.

## 5. People
```
c = Cast('street', 9, seed=3); c[0].update(act='sit', hat=None); crowd('city', c, [(-9, 9, 6.5, .12, 22), (-12, -6, 7.6, .12, 6, dict(rows=[0, 1], scale=.97))], lite=12)
```
- Themes: `street smart evening ground` (airport) `crew` (closed suits, no faces) `diver` (copper helmets) `tech bots` (our round robots) `fish`. 8 to 10 different people are enough. Every person is a dict: change `act` (stand fold phone hips clap pocket rail sit work), `cheer` (fists clap pump phone shout raise wave), `kit` (jacket hoodie tee shirt knit coat skirt vest suit), `hat` (beanie cap hood ears helmet copper None), `do` (hair: short quiff afro bun bob long bald), `beard` 0..1, `hair`, `skin`, `top`, `low`, `trim` (second colour), `print` (plaid stripe chest block mark None), `shirt` and `tie` and `open` (.015 to .06) under a jacket, `h`, `yaw`, `prop='lamp'`, or `pose={'uarm.L': (x, y, z)}` (direction of a limb; `lean`, `drop`, `yaw` too). Mix light and dark tops: that is what makes a crowd. Look at them close up before you render a sheet: `./heavy.sh v/bin/python stagekit/closeup.py street 8 stagekit/<key>/people.png` (1 to 2 minutes).
- Bands: (x0, x1, depth, height of their feet, how many, options). Options: `rows` who may stand there, `scale`, `gap`, `roam=(speed, half range)` with `tall`, `deep` for things that swim or fly (`Cast('fish', 3)` in a band = a shoal of 70 in the same draw call; fish and people do not share a sheet, use one theme per stage or mix by adding casts: `Cast('diver', 4) + Cast('fish', 2)` works too).
- One picture, one draw call, about 10 KB a person at full quality, squeezed to `cap` KB (default 80; stages with room may take 95). `lite` = how many on phones. Half density in the middle 5 m. Put a wall, rail or barrier in front of them; nobody in front of Y 5. They cheer by themselves on combos, supers, wall hits, knockouts. Their edges carry the two edge colours of your stage (`rim=1`, 0 for underwater or daylight). They cast soft shadows in the bake. Too bright or dark: `lum` (.05).
- Single still figures inside rooms: `figure(layer, x, y, z)`.

## 6. End walls
`end_walls('barrier')` gives concrete and chain-link; also `balustrade`, `shelf` (bookcase, pages fly), `rail` (steel, board), `crates`, `rock`. Give `m`, `m2` to use your materials. They are lit in the bake, mirrored to the right side, crack and lean on the first body, and lose their middle on the second (shot `broken` shows that).
Your own: model the LEFT one where it stands (inner face at X -8.55, further out is smaller X, Y -3.2 to 5, 1.2 m high and see-through above), then `wall_add(objs, 'fixed' | 'mid' | 'broken' | 'crack', link_=False)` and `shards('stone' | 'wood' | 'glass' | 'page' | 'metal', colours, n)`. `mid` = the part between Y -.8 and .8 that goes, `broken` = stumps and rubble that appear. `link_=True` turns a plain sheet into chain-link. At most 2,000 triangles (the log prints them; 1,000 triangles are about 25 KB). No lettering (the right side is mirrored).

## 7. Things that live
- `live(layer, x, y, z, w, h, mode, rate, phase, amt)`: a rectangle of light. `buzz` neon, `scroll` a screen that slides to its next post (the picture must repeat at its top and bottom edge), `breathe`, `window` on and off, `flame`, `blink` beacon, `react` (flares up with supers, wall hits and the knockout, `amt` .8: seams, emblem, arena lamps). At most 6 a layer. Works only on what really shines there.
- `sway=(metres, speed, z0, z1)` on a layer: weed (.10, 1, 0, 5), flags (.05, 3, 4, 6), awning edge (.02, 2, ..). Everything above z0 bends, fully at z1, so give such things their own layer.
- `move=dict(mode='pass', x0=30, x1=-30, every=25, dur=6)` the whole layer drives by (tram, plane, whale); `mode='swing', piv=(x, y, z), deg=2, rate=1` (lamp on a cable; swings harder after wall hits); `mode='spin', piv=...`; `mode='bob', ax=.05, deg=1, rate=.6`. Small layers are cheap: only the used part is stored.
- `air(x, y, z, w, h, 'steam' | 'mist' | 'shaft', colour, alpha, shear)`: drifting steam (alpha .16), low mist (.10), light beams (.06). All of them are one draw call.

## 8. Things to build with
- `interior(layer, cx, y, w, h, d, kind, z=)` a real lit room behind glass: cafe noodle arcade server florist library flat workshop. Leave the wall open there. Never use `room()` again (the blotchy windows).
- `wall(layer, x0, x1, z0, z1, y, th, material, holes=[(cx, cz, w, h)])` a wall with real openings, then `flatwin(layer, cx, y, z, w, h, lit=.35)` in each: upstairs windows, five looks, neighbours differ.
- `tube_sign(layer, 'Ramen', (x, y, z), size, col, font, buzz=True)` bent glass tubes; fonts Neonderthaw-Regular.ttf, Monoton-Regular.ttf, Oswald.ttf, BebasNeue-Regular.ttf, PlayfairDisplaySC-Bold.ttf, PermanentMarker-Regular.ttf (all open licences). One sign in three is neon; the rest `box_sign(layer, s, loc, size, letters, board, font, lit=1.6 or 0)`. `text(..., font='Oswald.ttf')` for plain letters.
- `with turned('shop', cx, cy, 25): ...` turns everything built inside. Every set needs at least 3 big pieces turned 15 to 35 degrees and one opening that recedes.
- `grime(material, .6)` streaks, blotches, dirty foot; call it on every large surface. `tx(scan, size, tint, gloss=(a, b))`, `pm(name, colour, rough, metal, emission)`, `bx`, `qb` (thousands of boxes), `rod`, `lathe`, `put` (scanned props), `books`, `arch_wall` as before.

## 9. Limits and targets
File sizes: the tables in the two specs (city 560 KB ... paris 800), read as the size of the whole stage file, text-coded (a third more than the pictures). The kit's fixed parts take about 290 KB of it: floor 165 (110 without a second surface), people 90, end wall 35 to 50. The rest is for your layers. Floor scans: `cap` (46) and `b=dict(cap=26)` in KB. `view.sh` prints size per part and the tone numbers. Over size: lower `q` or `w` of the layers beyond 10 m first, never the floor or the people. If the band behind the fighters misses its median, change your lamps or `expo`, never `LOOK`.
Draw calls of a kit stage: layers + floor + people + walls + splinters + air. Phones load every picture at a third of the memory, half the people, no rings or caustics on the lowest level.
Check by eye: left, right and wall shots (the end wall must not hide the fight), no black or white rims round cut-outs, no repeated prop at the same angle, signs readable, people not sharper or brighter than the fighters. At least 3 rounds beside `tkref/s2.jpg`, `s7.jpg`, `s8.jpg`, `s10.jpg`.
