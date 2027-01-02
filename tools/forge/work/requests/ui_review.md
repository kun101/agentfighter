# From ui_review (menus, HUD, touch)
## js/fight.js, drawHUD: one line, asked for the THIRD time, now the worst fault on the glass
Seen in pictures (pv/rn/uHL.jpg, uHP.jpg): on a phone held sideways the right player's "UNSTOPPABLE / 803 damage" lies under the Super and Overclock buttons, and on bright stages the words have nothing dark behind them (they mix with the "CLUSTER" sign). Replace the whole `this.combos.forEach((c, i) => { ... });` block by
```js
this.combos.forEach((c, i) => hudCombo(ctx, c, i, on));
```
`hudCombo` (js/ui.js) is finished: same counter on a strip of smoked steel, clear of the buttons on every screen.
## js/fight.js, draw: SUPER K.O. in the winner's colour
`col: this.koInfo.sup ? this.koInfo.att.def.color : '#FF4A3D'` in the K.O. `bigText` call.
## js/util.js, Settings
`cine: true, // dramatic cameras in the middle of a fight` after `shake`. The row "Cinematic camera" is in Options now and works without it (missing counts as Full).
## src3d/index.js, G3.portrait
`def.isAGI ? 'agi' : id` stores every shadow boss under one name: after a second run with another fighter the boss shows the first one's face. Write `'agi-' + id`.
## src3d/actor.js, Actor3D.attach: SERIOUS, Musie cannot be shown in any bought skin
`[3D] portrait TypeError: Cannot read properties of undefined (reading 'src')`, once for each of Musie's Remix / Ink / Gold / Shadow skins (seen in the select screen, build of 01:18). Cause: `recolor()` gives a mesh a cloned geometry, and the newer line `if (this.fur) for (const o of this.meshes) if (!/_fur$/.test(INFO.get(o.geometry).src.name)) ...` then looks that clone up in INFO, where it is not. Fix: in `recolor`, right after `o.geometry = o.geometry.clone()`, write `INFO.set(geo, INFO.get(old))` (keep the old geometry in a const first).
