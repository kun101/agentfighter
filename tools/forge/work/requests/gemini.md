# From gemi (Gemi, id gemini)
- js/audio.js lines 183 and 197: he no longer burns. His element should be electricity and glass chimes, not 'fire' ('volt' if there is one, else 'glass').
- js/moves.js KITS.gemini: names 'Burning Palm' and 'Wildfire Sweep' belong to the old flame look. Suggestion: 'Spark Palm', 'Comet Sweep'; jHP 'Air hammer' -> 'Falling axe'. Text only.
- js/fight.js:303 TALL.gemini 250 was for the flames on his head; about 215 fits him now (camera only).
- BUG, src3d/index.js G3.scene (not my function, not changed by me): the line ending in `// edge: the rival's colour on the side that faces him dropActors(o.actors.length);` has the call inside the comment. So fighters of an earlier menu screen stay in the scene (seen: title line-up standing in front of a single fighter). Put the comment before the line, or a line break before `dropActors`.
- js/skins.js, skin `remix`, gemini: the rule flips hue at s > .45, and his blue-violet star clouds lie on both sides of that value, so the armour gets green and pink blotches (see gemi/v/skins.jpg). Please use one smooth rule, e.g. `id === 'gemini' ? [(h + 110) % 360, s * .9, l]`.
