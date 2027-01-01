'use strict';
// ---------- The rules core ----------
// Everything that decides a fight is fixed here and is the same on every screen: the arena, the random numbers,
// one input word per player per frame, and saving, rewinding and fingerprinting a fight.
// Rules code must never call Math.random, Date, or browser maths that may differ between engines (sin, cos, pow).
const SIM = {
  L: 40, R: STAGE_W - 40, SEP: 900,   // walls, and the furthest two fighters can ever be apart
  METER_EX: 33,                       // one of the three segments of the Super bar
  OC: 480,                            // Overclock lasts eight seconds
  VERSION: 4,                         // replays only play back on the rules they were made with
};
const BTN = ['lp', 'hp', 'lk', 'hk', 'sp', 'gd', 'su'];
// what a CPU may ask for. Each is something a person can do with one direction and one button
const REQS = ['', 'sLP', 'sHP', 'sLK', 'sHK', 'cLP', 'cHP', 'cLK', 'cHK', 'jLP', 'jHP', 'jLK', 'jHK', 'fHP', 'fHK', 'fLK', 'bHP', 'bHK', 'qcf', 'dp', 'qcb', 'super', 'qcfH', 'dpH', 'qcbH', 'qcfX', 'dpX', 'qcbX',
  'throw', 'bthrow', 'sig', 'oc', 'slip', 'gcan', 'n:lp', 'n:hp', 'n:lk', 'n:hk', 'parry', 'wake', 'dash', 'bdash', 'tech'];
const REQ_ID = {}; REQS.forEach((r, i) => { REQ_ID[r] = i; });

// intent { dir (numpad, relative to facing), press, hold, guard, assist, req, ok } <-> one integer
function packInput(it, facing) {
  const d = it.dir || 5, up = d >= 7, down = d <= 3, fwd = d % 3 === 0, back = d % 3 === 1, L = facing > 0 ? back : fwd, R = facing > 0 ? fwd : back;
  let w = (up ? 1 : 0) | (down ? 2 : 0) | (L ? 4 : 0) | (R ? 8 : 0);
  for (let i = 0; i < 7; i++) { if (it.press && it.press[BTN[i]]) w |= 1 << (4 + i); if (it.hold && it.hold[BTN[i]] || BTN[i] === 'gd' && it.guard) w |= 1 << (11 + i); }
  if (it.assist) w |= 1 << 18; if (it.ok) w |= 1 << 19;
  return w | (REQ_ID[it.req] || 0) << 20;
}
function unpackInput(w, facing) {
  const v = (w & 1 ? 1 : 0) - (w & 2 ? 1 : 0), h = ((w & 8 ? 1 : 0) - (w & 4 ? 1 : 0)) * facing, press = {}, hold = {};
  for (let i = 0; i < 7; i++) { press[BTN[i]] = !!(w & 1 << (4 + i)); hold[BTN[i]] = !!(w & 1 << (11 + i)); }
  return { dir: 5 + v * 3 + h, press, hold, guard: hold.gd, assist: !!(w & 1 << 18), ok: !!(w & 1 << 19), req: REQS[w >> 20 & 127] || null };
}

// ---------- random numbers that belong to the fight ----------
class RuleRng {
  constructor(seed) { this.s = (seed >>> 0) || 1; }
  next() { let s = this.s; s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; this.s = s; return s / 4294967296; }
  range(a, b) { return a + this.next() * (b - a); }
  int(a, b) { return Math.floor(a + this.next() * (b - a + 1)); }
  chance(p) { return this.next() < p; }
  pick(a) { return a[Math.floor(this.next() * a.length)]; }
}

// ---------- save, load, fingerprint ----------
const SIM_FIELDS = ['rng', 'mid', 'round', 'frame', 'pt', 'phase', 'timer', 'timerF', 'slow', 'freeze', 'freezeMax', 'freezeBy', 'freezeMove', 'koInfo', 'endInfo', 'matchFrames', 'hpLeft', 'projs'];
const SHARED = { def: 1, mods: 1, sp: 1, _holder: 1, kit: 1 }; // fixed data, never copied
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
function simClone(v, map) {
  if (v === null || typeof v !== 'object') return v;
  const m = map.get(v); if (m) return m;
  if (Array.isArray(v)) { const a = new Array(v.length); map.set(v, a); for (let i = 0; i < v.length; i++) a[i] = simClone(v[i], map); return a; }
  const o = Object.create(Object.getPrototypeOf(v)); map.set(v, o);
  for (const k in v) if (has(v, k)) o[k] = SHARED[k] ? v[k] : simClone(v[k], map);
  return o;
}
function saveSim(g) { const map = new Map(), s = { f: g.fighters.map(f => simClone(f, map)) }; for (const k of SIM_FIELDS) s[k] = simClone(g[k], map); return s; }
function loadSim(g, s) {
  const map = new Map(); s.f.forEach((q, i) => map.set(q, g.fighters[i]));
  s.f.forEach((q, i) => { const f = g.fighters[i]; for (const k in f) if (has(f, k) && !has(q, k)) delete f[k]; for (const k in q) if (has(q, k)) f[k] = SHARED[k] ? q[k] : simClone(q[k], map); });
  for (const k of SIM_FIELDS) g[k] = simClone(s[k], map);
}
const _f64 = new Float64Array(1), _u32 = new Uint32Array(_f64.buffer), _keyHash = {};
const mix = (h, n) => Math.imul(h ^ n, 16777619);
function strHash(s) { let h = _keyHash[s]; if (h === undefined) { h = 2166136261; for (let i = 0; i < s.length; i++) h = mix(h, s.charCodeAt(i)); _keyHash[s] = h; } return h; }
function hashSim(g) { // every value the rules can read; the order of an object's fields does not matter
  const seen = new Map();
  const val = v => {
    if (typeof v === 'number') { _f64[0] = v === 0 ? 0 : v; return mix(mix(1, _u32[0]), _u32[1]); }
    if (typeof v === 'string') return strHash(v); if (v === null || v === undefined) return 7; if (typeof v === 'boolean') return v ? 3 : 5;
    if (Array.isArray(v)) { let h = v.length; for (let i = 0; i < v.length; i++) h = mix(h, val(v[i])); return h; }
    const q = seen.get(v); if (q) return q; seen.set(v, 99 + seen.size);
    let h = 0; for (const k in v) if (!SHARED[k] && v[k] !== undefined && typeof v[k] !== 'function') { const x = v[k]; h = h + mix(strHash(k), typeof x === 'object' && x !== null ? 1 : val(x)) | 0; }
    for (const k of KIDS) if (v[k] && typeof v[k] === 'object' && !SHARED[k]) h = mix(h, val(v[k])); // nested objects in a fixed order
    return h;
  };
  let h = mix(val(g.fighters[0]), val(g.fighters[1])); for (const k of SIM_FIELDS) h = mix(h, val(g[k]));
  return h >>> 0;
}
const KIDS = ['rng', 'opp', 'move', 'grab', 'lock', 'grabbedBy', 'owner', 'dirHist', 'btnBuf', 'lastP', 'inp', 'press', 'hold', 'stats', 'box', 'launch', 'inv', 'armor', 'lc', 'hc', 'squish', 'winner', 'att', 'def'];

// ---------- replays: a match is its seed, its setup and two lists of input words ----------
function packWords(a) { const out = []; for (let i = 0; i < a.length;) { let n = 1; while (a[i + n] === a[i]) n++; out.push(a[i].toString(36) + (n > 1 ? '*' + n.toString(36) : '')); i += n; } return out.join(' '); }
function unpackWords(s) { const out = []; if (!s) return out; for (const q of s.split(' ')) { const [w, n] = q.split('*'); for (let i = n ? parseInt(n, 36) : 1; i > 0; i--) out.push(parseInt(w, 36)); } return out; }
