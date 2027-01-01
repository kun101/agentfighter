'use strict';
// ---------- Skins ----------
// A skin is a colour transform applied while a fighter's vector art is being painted: every fill, stroke and
// gradient stop passes through it. That recolours all six fighters (and the final boss) without touching their
// drawing code, costs nothing once a frame is cached, and works in every browser.

const HUE_SHIFT = { claude: 172, gpt: 118, gemini: 0, grok: 0, deepseek: 152, muse: 205 };
const ramp = stops => l => {
  let i = 0; while (i < stops.length - 2 && l > stops[i + 1][0]) i++;
  const a = stops[i], b = stops[i + 1], k = clamp((l - a[0]) / (b[0] - a[0]), 0, 1);
  return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k];
};
const RAMPS = {
  ink: ramp([[0, 262, .2, .07], [.3, 262, .1, .2], [.55, 40, .04, .56], [1, 40, .3, .98]]),
  gold: ramp([[0, 18, .75, .09], [.25, 24, .85, .24], [.5, 40, .95, .5], [.8, 47, 1, .7], [1, 54, 1, .95]]),
  shadow: ramp([[0, 285, .7, .05], [.35, 292, .65, .13], [.6, 330, .85, .34], [.8, 350, 1, .6], [1, 380, 1, .93]]),
};
const SKINS = [
  { id: 'std', name: 'Original', cost: 0 },
  { id: 'remix', name: 'Remix', cost: 250, fn: (h, s, l, id) => id === 'grok' ? (l < .5 ? [350, .78, l * .9 + .1] : [350, .1, l]) : id === 'gemini' ? (s > .45 ? [(h + 180) % 360, s, l] : [330, .3, l < .4 ? l + .05 : l]) : [(h + HUE_SHIFT[id]) % 360, s, l] },
  { id: 'ink', name: 'Manga Ink', cost: 600, fn: (h, s, l) => RAMPS.ink(clamp(l + (h > 30 && h < 70 ? s * .16 : 0), 0, 1)) },
  { id: 'gold', name: 'Solid Gold', cost: 0, need: 'arcade', how: 'Clear Arcade with this fighter', fn: (h, s, l) => RAMPS.gold(l) },
  { id: 'shadow', name: 'Shadow', cost: 0, need: 'g10', how: 'Reach Gauntlet fight 10 with this fighter', fn: (h, s, l) => RAMPS.shadow(l) },
];
const SKIN = {}; for (const s of SKINS) SKIN[s.id] = s;
if (typeof window !== 'undefined') window.SKIN = SKIN;

const _skinCol = new Map();
function skinColor(col, def) {
  const k = def.id + def.skin + col;
  let v = _skinCol.get(k);
  if (v !== undefined) return v;
  v = col;
  let h, s, l, a = 1, m;
  if (col[0] === '#') { [h, s, l] = rgbToHslN(...hexToRgb(col.length > 7 ? col.slice(0, 7) : col)); if (col.length === 9) a = parseInt(col.slice(7), 16) / 255; }
  else if ((m = /^rgba?\(([^)]+)\)/.exec(col))) { const p = m[1].split(/[,\s/]+/).map(Number); [h, s, l] = rgbToHslN(p[0], p[1], p[2]); if (p.length > 3) a = p[3]; }
  else if ((m = /^hsla?\(([^)]+)\)/.exec(col))) { const p = m[1].split(/[,\s/]+/).map(parseFloat); h = p[0]; s = p[1] / 100; l = p[2] / 100; if (p.length > 3) a = p[3]; }
  if (h !== undefined && !(l < .1 && s < .35)) { // keep the ink outlines
    const r = SKIN[def.skin].fn(h, s, l, def.id);
    v = `hsla(${r[0].toFixed(0)},${(clamp(r[1], 0, 1) * 100).toFixed(0)}%,${(clamp(r[2], 0, 1) * 100).toFixed(1)}%,${a})`;
  }
  _skinCol.set(k, v);
  return v;
}
function rgbToHslN(r, g, b) {
  r /= 255; g /= 255; b /= 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn, l = (mx + mn) / 2;
  if (!d) return [0, 0, l];
  const s = d / (1 - Math.abs(2 * l - 1));
  const h = mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, s, l];
}
let _skinOn = false;
function withSkin(ctx, def, fn) {
  if (!def.skin || def.skin === 'std' || _skinOn || typeof CanvasRenderingContext2D === 'undefined') return fn();
  const P = CanvasRenderingContext2D.prototype, map = v => typeof v === 'string' ? skinColor(v, def) : v;
  for (const p of ['fillStyle', 'strokeStyle', 'shadowColor']) {
    const d = Object.getOwnPropertyDescriptor(P, p);
    Object.defineProperty(ctx, p, { configurable: true, get() { return d.get.call(this); }, set(v) { d.set.call(this, map(v)); } });
  }
  const wrap = g => { const add = g.addColorStop; g.addColorStop = (o, c) => add.call(g, o, map(c)); return g; };
  for (const m of ['createLinearGradient', 'createRadialGradient']) ctx[m] = (...a) => wrap(P[m].apply(ctx, a));
  _skinOn = true;
  try { return fn(); } finally {
    _skinOn = false;
    for (const p of ['fillStyle', 'strokeStyle', 'shadowColor', 'createLinearGradient', 'createRadialGradient']) delete ctx[p];
  }
}
const _skinDefs = new Map();
// a fighter definition wearing a skin (shares everything with the base fighter except colours and sprite cache)
function skinDef(base, skin, extra) {
  base = base.base || base;
  if ((!skin || skin === 'std') && !extra) return base;
  const k = base.id + '|' + skin + '|' + (extra ? extra.name : '');
  let d = _skinDefs.get(k);
  if (d) return d;
  d = Object.create(base);
  Object.assign(d, { base, skin }, extra || {});
  const c = v => { const h = skinColor(v, d); const m = /hsla\((\d+),(\d+)%,([\d.]+)%/.exec(h); return m ? hslToHex(+m[1], +m[2] / 100, clamp(+m[3] / 100, .42, .8)) : v; };
  if (!extra || !extra.color) { d.color = c(base.color); d.color2 = c(base.color2 || base.color); }
  if (skin === 'gold') d.rimSolid = '#FFF6C8'; if (skin === 'shadow') d.rimSolid = '#FF4D6D'; if (skin === 'ink') { d.color = '#D9D2C5'; d.rimSolid = '#FFFFFF'; }
  _skinDefs.set(k, d);
  return d;
}
function hslToHex(h, s, l) {
  const f = n => { const k = (n + h / 30) % 12, a = s * Math.min(l, 1 - l); return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))).toString(16).padStart(2, '0'); };
  return '#' + f(0) + f(8) + f(4);
}
// The final boss is a corrupted copy of whoever is playing: it has trained on you.
function agiDef(player) {
  const b = player.base || player;
  return skinDef(b, 'shadow', {
    name: 'A.G.I.', title: 'It has trained on you', color: '#FF3B5C', color2: '#3A0A4A', stage: 'core', music: 'agi', isAGI: true, archetype: 'FINAL BOSS',
    intro: `I have watched every match you ever played, ${b.name}.`,
    wins: ['Your next move was in my training data.', 'I am you, with more compute.', 'Session ended. Would you like to rate this conversation?'],
  });
}
