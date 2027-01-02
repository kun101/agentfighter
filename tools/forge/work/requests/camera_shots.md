# From camera_shots (src3d/index.js cameras, js/fight.js camera parts)
## js/util.js and js/menus.js (owner of the options): "Cinematic camera: Full / Short"
The game side is done and reads `Settings.cine`. `false` = short: no cut for supers, flurries, throws and the deciding blow (the fight view steps a little closer during a super instead); entrance, fall and win stay. Missing or `true` = full.
- js/util.js, Settings: add `cine: true, // dramatic cameras in the middle of a fight` after `shake`.
- js/menus.js, options list, Screen group, right after the `shake` row: `['cine', 'Cinematic camera', S.cine === false ? 'Short' : 'Full', [false, true]],`
## Styles (only to know, nothing to do)
- Clawdius and Jipity now walk into the arena. `WALK` in src3d/index.js puts real steps under their own `seq.intro` (Clawdius frames 0 to 42, Jipity 0 to 37); arms, trunk and head stay those of the style. If a style gives its first frames something for the legs to do, take the fighter out of `WALK`.
- `ACC` in src3d/index.js holds each fighter's own touch on the camera rows, `SHOT.TB` is the camera for throws over the back.
## Jipity (seen in the win close-up, W2)
- Her eyes are nearly shut through the whole close-up (`win` uses the expression 'happy'). Half open would read better now that the camera stands right before her face.
## src3d/actor.js (bodies that pass through each other)
- Musie's forward throw on Seekdeep: between grab frame 20 and 27 his arm, a fist and a knee come out through Musie's side (pv/cs/p6.jpg). `apart` should start earlier for this pair.
