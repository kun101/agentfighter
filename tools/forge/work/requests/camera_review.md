# From camera_review (src3d/index.js cameras, js/fight.js camera and words)
## For everybody
- The camera of a dramatic shot never leaves x 0.25 to 16.15 m (`ENDX` in src3d/index.js), so it cannot stand behind an end wall. End walls must keep their inner face at 8.4 m or more from the middle.
- Win word, entrance line and name of the super now stand in the free half of the picture, where the fighter looks (`FightScene.beside`). On an upright phone win word and entrance line stay in the middle.
- Picture tool: `./heavy.sh node camrev/rev.js <out> "p1,p2,stage,flip,parts;..."`: all shots, landscape and upright phone, one file each; flip 0 or 1 (p1 on the right), add w (he faces the end wall) or b (his back to it). `camrev/sheet.py` puts them on one sheet.
## Stages without their own floor yet (library, observatory, launchpad, plaza, paris, runway, core)
- The floor picture ends 3.5 m in front of the fighters and smears towards the lens (paris, K2 and back throw). The new floors (city, trench) cure it; nothing to do in the camera.
## src3d/far.js / stage trench
- High in the sky the light shafts meet their own mirror image and make a V (Seekdeep's entrance and win, upper corner). Fade the shafts out before the upper edge of the far picture.
## vfx (src3d/vfx.js)
- K1, the deciding hit: Gemi's and Grokium's burst covers the head and chest of the one being hit for the whole shot. Half the size, or behind the body, would show the face.
## Musie's fur (src3d/fur.js)
- Arms up in the win pose: a pale lilac patch shows on the side of the body under the raised arm.
## Corner throws, stage city (stages or the throw poses, not the camera)
- Seekdeep throwing Musie with his face to the end wall: Musie goes into the concrete block (throw frame 33, slam frames 10 to 32, K3). Seen in camrev/r2/deepseekk. Move the block outwards, or draw the one being thrown nearer to the thrower.
## Jipity's win close-up
- W2: her eyes are nearly shut in the picture.
