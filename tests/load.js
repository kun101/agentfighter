// Loads the fight engine (no menus, no browser) into a Node VM with a stub canvas.
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const files = [...html.matchAll(/<script src="([^"]+)"/g)].map(m => m[1]).filter(f => !/(main|menus|voice|fonts)\.js$/.test(f));

// --- stub 2D context: every method is a no-op, gradients have addColorStop
function makeCtx() {
  const grad = { addColorStop() {} };
  const target = { canvas: null, measureText: s => ({ width: String(s).length * 8 }), createLinearGradient: () => grad, createRadialGradient: () => grad, createConicGradient: () => grad, getImageData: () => ({ data: [] }) };
  return new Proxy(target, {
    get(t, k) { if (k in t) return t[k]; return () => undefined; },
    set(t, k, v) { t[k] = v; return true; },
  });
}
const listeners = {};
const sandbox = {
  console, Math, JSON, Date, setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
  performance: { now: () => Date.now() },
  requestAnimationFrame() {},
  localStorage: { _d: {}, getItem(k) { return this._d[k] ?? null; }, setItem(k, v) { this._d[k] = String(v); } },
  navigator: { getGamepads: () => [] },
  document: {
    createElement: () => ({ width: 0, height: 0, getContext: () => makeCtx(), style: {} }),
    addEventListener() {}, hidden: false,
  },
};
// --- stand-in for the 3D renderer: paints nothing, but checks that the fight hands it a camera and fighters that make sense
const num = (o, ...k) => { for (const q of k) if (!Number.isFinite(o[q])) throw new Error(`the renderer was given ${q} = ${o[q]}`); };
sandbox.G3 = {
  ok: true, drawn: 0, portrait: () => null, preload: () => Promise.resolve(), stage: () => Promise.resolve(), loaded: () => true,
  fight(g, v) { this.drawn++; num(v, 'W', 'H', 'GROUND'); num(g, 'camX', 'zoom', 'fx', 'frame'); for (const f of g.fighters) { num(f, 'x', 'y', 's'); const q = f.currentPose(g.frame); num(q, 'lean', 'head', 'rot', 'dx', 'dy'); for (const l of ['fa', 'ba', 'fl', 'bl']) num(q[l], 0, 1); } },
};
sandbox.window = { addEventListener(n, f) { (listeners[n] = listeners[n] || []).push(f); }, devicePixelRatio: 1 };
vm.createContext(sandbox);
const code = files.map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n;\n') + `
;globalThis.__api = { FightScene, ROSTER, CHARS, STAGES, Game, Settings, Fighter, CPU, Input, SKINS, skinDef, agiDef, PERKS, PERK, applyPerks, baseMods, offerPerks, seededRng, SIM, RuleRng, packInput, unpackInput, saveSim, loadSim, hashSim, packWords, unpackWords, KITS, NORMALS, moveList, applyHit, resolveCombat, packReplay, openReplay };`;
vm.runInContext(code, sandbox, { filename: 'game-bundle.js' });
const api = sandbox.__api;
const ctx = makeCtx();

api.Settings.announcer = false;
module.exports = { api, ctx, G3: sandbox.G3 };
