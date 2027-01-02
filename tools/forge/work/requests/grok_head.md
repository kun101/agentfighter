# From grok_head (tools/forge/grok.py)

The new model has: one sphere with material `head_glass` (vertex colour only, rest centre (0, 1.63, .012), radius .178, rigid to `head`), NO eye meshes and NO `eyeL0 / eyeR0` bones,
the light line of the orbit as `ring_glow`, and the whole orbit (hoop, clips, moon) on the bone `ring0`, whose own Y axis is the axis of the orbit.

## 1. src3d/materials.js (whoever writes the glass shader)
- Draw both eyes inside `head_glass` exactly as look_grok.md MUST 1 says. Until that is in, Grokium has no eyes in the game.
- `sf.glow` branch: `const GLOW = { ring: 1.15 }` by slot, default 2.2, so the orbit light stays a thin line and never blurs the eyes.
- SURF needs no new word: I use `linen` (scarf), `rubber` (caps, seals), `metal`, `glass`, `glow`.

## 2. src3d/actor.js (whoever owns it)
- At the end of `update()`, next to `this.expr(...)`: the orbit turns once in 4 s, twice as fast while he glows, and stands still in hitstop.
```js
const og = this.bones.ring0; if (og) { this.orb = (this.orb || 0) + (c.cdt == null ? c.dt : c.cdt) * (this.glow > 0 ? 2 : 1) * Math.PI / 120; og.quaternion.copy(this.R.ring0.lq).multiply(new Q4().setFromAxisAngle(Y, this.orb)); }
```
- In `expr()`: hand open and tilt to the glass (materials of the glass carry `userData.u.uEye`, a Vector4 open, brow tilt in degrees, look x, look y):
```js
for (const m of this.mats) { const q = m.userData.u && m.userData.u.uEye; if (q) { q.value.x = this.ex[0]; q.value.y = this.ex[1] * .6; } }
```

## 3. tools/forge/core.py, budget() (kit_core)
The search for the shared ratio starts at `lo = .1`, so a part with over 10 x its share (trousers and jacket straight from the cloth simulation, 200k each) can never come down far enough:
Grokium came out at 58,588 triangles with a budget of 42,000 and only the small-parts warning. `lo = 0.` fixes it. Until then set `o['tris']` on such parts (I did for his trousers and jacket).

## 4. For everyone who builds fighters
`/home/user/work3d/quick/look.py <who> out.png "((yaw, height, distance, fov), ...)"`: shapes and colours of the full-detail parts in about 25 s on one core, without bake, simulation or a heavy.sh slot.
