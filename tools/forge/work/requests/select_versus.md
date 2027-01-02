# Requests from select_versus (js/menus.js, menu parts of js/ui.js and css/style.css)

## src3d/index.js, G3.scene: two small things
1. `o.edge: [colour for actor 0, colour for actor 1]`: on the versus screen each fighter should get the edge light of the OPPONENT's colour on the side that faces the opponent. Same way as the overcharge edge in `fightCues`: for actor i, `u = i ? r.uOwnL : r.uOwnR`, `cc.set(colour)`, power about 7, minus the base rim. Without `edge` set both to 0. js/menus.js, VsScene.draw can then pass `edge: [b.color, a.color]` in `Menu3.custom` (one word to add, nothing breaks until then).
2. `cam.shift` does nothing: `cam.clearViewOffset()` calls `updateProjectionMatrix()` itself and throws the shift away. Nobody uses it in the menus any more (select uses `cam.plane`).

## For your information
- `Menu3.custom.half = {...same scene, cam}` (js/ui.js, menu3d) shoots the same scene with a second camera first and keeps that picture in `Menu3.cut`. Used by the upright versus screen. It costs a second render for about 80 frames.
- `UI.heads()` paints portraits that were added after `mount`. Portraits already painted at the right size are skipped.
