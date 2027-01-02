# Requests from results_menus (js/menus.js, js/ui.js, js/touch.js, css/style.css)

## js/fight.js, drawHUD: use the new combo counter (sys_ui 7)
Replace the whole `this.combos.forEach((c, i) => { ... });` block (from `this.combos.forEach` up to its closing `});`, about 15 lines) with one line:
```js
this.combos.forEach((c, i) => hudCombo(ctx, c, i, on));
```
`hudCombo` is in js/ui.js: number, HITS and rank beside it, damage under it, on a strip of smoked steel from the screen edge; it finds its own place (also above the touch buttons). It checks `c.t`, `c.n` and `on` itself.

## js/fight.js, draw: the K.O. call
For `SUPER K.O.` use the winner's colour behind the letters: in the `bigText(ctx, this.koInfo.sup ...` call write `col: this.koInfo.sup ? this.koInfo.att.def.color : '#FF4A3D'` instead of `col: '#FF4A3D'`. The split through the letters and the sparks of FIGHT are drawn by `bigText` itself.

## js/progress.js, gradeMatch (not urgent, menus.js already shows it right)
'1 hits' and '16s a round' are turned into '1 hit' and '16 s a round' when shown.

## src3d/index.js, G3.portrait (bug, one word): the boss can show the wrong face
A.G.I. is the shadow of whoever the player picked, but his portraits are stored under 'agi/...' for everybody: play Arcade with Jipity after Clawdius and the boss still has Clawdius's face on the health bar. Write `(def.isAGI ? 'agi-' + id : id)` instead of `(def.isAGI ? 'agi' : id)`.

## js/characters.js, Jipity's ending
"a 40-page report on its victory" should be "on her victory".

## Still open from above: js/fight.js
The `hudCombo` line and the SUPER K.O. colour are not in yet. Seen on a phone held sideways: without `hudCombo` the right combo words lie under the Super and Overclock buttons.
For test tools: portraits are blank when a tool switches D.R.render off while it waits. Ask for them and wait until G3.portrait(...) gives a canvas before switching drawing off.
