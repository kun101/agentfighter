// A 3D fighter. The fight logic still speaks in 2D limb angles; this turns them into a full 3D performance: the torso coils and
// uncoils into strikes, the hips follow, feet stay planted, and cloth, tails and hair hang off spring chains.
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { blank, data, gltf, normals, texture, upload } from './assets.js';
import { coarse, shade, single, thin } from './far.js';
import { makeMaterial, skinLut, slotOf, surfOf, SURF, FIRE, flameCard, RIG, rigOf } from './materials.js';
import { groom, coat } from './fur.js';
import { Wind } from './grok3d.js';
import { SKIN, trueName, wearU, wear, blinkOf, gaze } from './skin.js';
import { gemi, gemiStep, gemiArm, auraMaterial } from './gemi.js';
import { claw, clawStep } from './claw.js';
import { jip, jipStep } from './jip.js';
import { seek, seekStep } from './seek.js';

const V3 = THREE.Vector3, Q4 = THREE.Quaternion, D = Math.PI / 180, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
const MODELS = new Map(), INFO = new WeakMap();
// the baked surface of a fighter: base colour, tangent normal, and occlusion / roughness / metal. Half size on weak devices
// Maps are read one fighter after the other: six at a time would fill hundreds of megabytes with unpacked pictures
const todo = []; let busy = false;
function skinMaps(id, old, m) { return new Promise((ok, no) => { todo.push({ id, old, ok, no, m }); next(); }); }
function next() { const q = !busy && todo.shift(); if (!q) return; if (q.m && q.m.cold) { q.ok(); return next(); } busy = true; readMaps(q.id, q.old).then(r => { if (q.m && q.m.cold) drop(r); return r; }).then(q.ok, q.no).finally(() => { busy = false; next(); }); }
const hurry = id => { const i = todo.findIndex(q => q.id === id); if (i > 0) todo.unshift(todo.splice(i, 1)[0]); }; // somebody waits for him on a stage: he comes next
async function readMaps(id, old) {
  await data(id); const d = window.A3D[id + '_tex']; if (!d) return null; const W = quality.texW, o = { aniso: 4, up: false }, w = 'image/webp', m = old || {}; // the third map holds soft things only, half the size is enough
  const [c, r, n] = await Promise.all([texture(d.c, w, { ...o, maxW: W, srgb: true }, m.c).then(upload), texture(d.o, w, { ...o, maxW: W >> 1 }, m.o).then(upload), d.xy ? normals(d.xy, w, W, m.rt) : texture(d.n, w, { ...o, maxW: W }, m.n).then(upload)]);
  return Object.assign(m, { c, o: r, n: d.xy ? n.texture : n, rt: d.xy ? n : null, W });
}
export const quality = { texW: 0 };
// phones get half-size maps (500 texels a metre, as many as they have pixels for in the closest shot), and a quarter when the player himself chose light graphics. True when that changed
export function fit(touch) { const low = typeof Settings !== 'undefined' && Settings.gfx === 2, w = touch ? low ? 512 : 1024 : low ? 1024 : 2048, was = quality.texW; quality.texW = w; return was !== w; }
// all maps again, into the same textures: after the graphics chip was taken away (lost), or when the size changed
export function remap(lost) { for (const [id, m] of MODELS) if (!m.cold) m.p = m.p.then(async g => { const q = g.maps; if (!q || m.cold || !lost && q.W === quality.texW) return g; if (lost) blank(q.rt ? [q.c, q.o] : [q.c, q.o, q.n], q.rt); await skinMaps(id, q, m).catch(e => console.error('[3D] maps', e)); return g; }); }
// a fight needs the maps of two fighters only: the others give theirs back (10 MB each on a phone, 33 on a computer). model() reads them again, in the background as soon as a menu is up
const drop = q => { q.c.dispose(); q.o.dispose(); (q.rt || q.n).dispose(); }; let kept = null; export function keep(ids) { kept = ids; for (const [id, m] of MODELS) { const q = m.g && m.g.maps; if (!q || ids.includes(id)) continue; drop(q); m.cold = m.g; m.g = null; } }
export function warm() { kept = null; for (const [id, m] of MODELS) if (m.cold && !m.again) model(id).then(() => kept && keep(kept)).catch(e => console.error('[3D] maps', e)); }
export function model(id) { const c = MODELS.get(id); if (c && c.cold && !c.again) { c.again = c.p = skinMaps(id, c.cold.maps).then(() => { c.g = c.cold; c.cold = c.again = null; return c.g; }, e => { c.again = null; throw e; }); return c.p; } if (!MODELS.has(id)) MODELS.set(id, { p: Promise.all([gltf(id), skinMaps(id)]).then(async ([g, maps]) => { g.maps = maps; limber(g, id); prepare(g); await thin(g, o => INFO.get(o.geometry).rest, id === 'gemini').catch(e => console.warn('[3D] thin', e)); MODELS.get(id).g = g; return g; }).catch(e => { MODELS.delete(id); throw e; }) }); else hurry(id); return MODELS.get(id).p; }
export function modelReady(id) { const m = MODELS.get(id); if (m && m.cold && !m.again) model(id).catch(e => console.error('[3D] maps', e)); return m && m.g; }
function prepare(g) {
  g.scene.updateMatrixWorld(true); let rest;
  g.scene.traverse(o => { if (o.isSkinnedMesh) { rest = new THREE.Matrix4().multiplyMatrices(o.skeleton.bones[0].matrixWorld, o.skeleton.boneInverses[0]); INFO.set(o.geometry, { rest, src: { name: o.material.name, color: o.material.color.clone(), roughness: o.material.roughness, metalness: o.material.metalness } }); o.frustumCulled = false; } });
}
// frame whose Y runs along d and whose X is the hinge n
function frame(out, d, n, m = new THREE.Matrix4()) { const y = d.clone().normalize(), x = n.clone().addScaledVector(y, -n.dot(y)); if (x.lengthSq() < 1e-6) x.set(1, 0, 0).addScaledVector(y, -y.x); x.normalize(); const z = new V3().crossVectors(x, y); m.makeBasis(x, y, z); return out.setFromRotationMatrix(m); }

// the skin's own shader reads the normal map itself and does not know that Z is left to work out
const MAPN = 'vec3 mapN = texture2D(normalMap, vNormalMapUv).xyz * 2. - 1.;';
function packed(m) { const f = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { f(s, r); s.fragmentShader = s.fragmentShader.replace(MAPN, MAPN + ' mapN.z = sqrt(max(0., 1. - dot(mapN.xy, mapN.xy)));'); }; }
// how each fighter carries itself in 3D: chest = how far the chest opens to the camera, fist/palm hands, arm twist, scale over the sculpt
// look / lookA = where the head points at rest / while striking (90 = at the foe), lookMax = never turned further away than this (her hair would hide the face), spot = finds the foe again first in a spin, knee = how much of a foot's pivot the knee follows, flat = soles never leave the floor, react = how far a blow moves him, room = how far he reaches forward from his middle, in metres
export const BUILD = {
  claude: { k: 1.02, chest: 50, hands: 'open', look: 36, spot: 1, lookA: 54, thick: .15, out: .50 }, gpt: { k: 1.095, chest: 38, hands: 'fist', look: 42, lookA: 58, lookMax: 58, spot: 1 }, gemini: { k: 1.08, chest: 58, hands: 'fist', look: 50, lookA: 62, spot: 1, react: .9, claw: 1, shut: 6, near: .6 }, grok: { k: 1.04, chest: 58, hands: 'fist', look: 26, wind: 1 }, deepseek: { k: 1.37, chest: 40, out: .62, hands: 'fist', look: 64, lookA: 66, spot: 1, knee: 1, flat: 1, react: .7, thick: .24, pec: 1, lid: 62, lidYaw: 36, room: 1.05 }, muse: { k: 1.12, chest: 26, hands: 'fist', stiff: 1, stub: 1, react: 1.25, fur: .040, lean: .7, look: 24, room: .52 },
};
const RAWS = /^(eye|aura|glow|flame|void|crystal|holo|fur|plush)$/;
const KEYS = ['lean', 'head', 'fa0', 'fa1', 'ba0', 'ba1', 'fl0', 'fl1', 'bl0', 'bl1', 'dy', 'dx', 'hf', 'hb', 'zf', 'zb', 'grip', 'rot', 'tw', 'fit', 'yh', 'yc', 'yw', 'sd', 'ro', 'lk', 'tip', 'rl', 'tl', 'hl', 'hr', 'pl', 'pr', 'ul', 'ur', 'wl', 'wr', 'vl', 'vr', 'kl', 'kr', 'go', 'pf', 'pb', 'jn'];
// --- how a body follows its pose: exactly. Only when the move or state changes, the difference to the old pose stays behind and fades. Hips settle first, hands and head last
const PART = { lean: .8, dy: .8, dx: .8, fl0: .8, fl1: .9, bl0: .8, bl1: .9, zf: .8, zb: .8, yh: .8, head: 1.4, lk: 1.4, fa0: 1.15, ba0: 1.15, fa1: 1.3, ba1: 1.3, go: .7, grip: .7 }, TURN = { rot: 1, tw: 1 }, SWAP = [['fa0', 'ba0'], ['fa1', 'ba1'], ['fl0', 'bl0'], ['fl1', 'bl1'], ['hf', 'hb'], ['zf', 'zb'], ['hl', 'hr'], ['pl', 'pr'], ['ul', 'ur'], ['wl', 'wr'], ['pf', 'pb']];
const FADE = { attack: 1.5, hit: .8, juggle: .9, locked: 1, splat: .8, block: .8, stand: 3, crouch: 2, dash: 1.4, getup: 2, down: 1.5, ko: 1.5, run: 2.5, land: 1.5, air: 1.8, slip: 1.6, throwing: 1.8, thrown: 1.5, superlock: 1.5, win: 6, lose: 8, timeout: 8, intro: 6 };
// --- hands: how far thumb, index, middle, ring and little finger are closed (1 = hard fist), and the spread between them in degrees
const HANDS = { rest: [.25, .22, .28, .34, .40, 4], loose: [.80, .80, .85, .90, .92, 1], fist: [1, 1, 1, 1, 1, 0], palm: [.35, .12, .10, .12, .16, 7], blade: [.50, .05, .05, .07, .10, 0], grab: [.30, .45, .45, .50, .50, 12], claw: [.20, .25, .20, .13, .07, 15], pain: [.10, .08, .10, .14, .20, 14], limp: [.30, .38, .45, .52, .58, 3], clutch: [.72, .76, .82, .86, .88, 1], floor: [0, 0, 0, 0, 0, 10] }, QUICK = [1.9, 1.7, 1.5, 1.3, 1.1];
// --- faces: how open the eyes are, brow angle (+ = frown), jaw in degrees, width of a mouth without a jaw
const MOOD = { normal: [.92, 4, 2, 1], angry: [.72, 15, 6, 1], shout: [.60, 18, 20, 1.18], strain: [.45, 10, 4, .88], shut: [.05, -14, 18, .8], hurt: [.35, -12, 10, .8], ko: [.06, -2, 9, .8], happy: [.50, -8, 11, 1.25], tired: [.78, -4, 7, 1], brace: [.22, 17, 3, .86], laugh: [.48, -9, 13, 1.3] };
// --- hanging things by the name of their bones: pull to the sewn shape, weight, air (1 = none), slow float
const CLOTH = [[/^(fin|ear|antenna|ring)/, .22, .0006, .80], [/^tail$/, .16, .0006, .86], [/^(hair|lock|bang|fringe)/, .10, .0035, .86], [/^(braid|pony|chain)/, .024, .0058, .93], [/^(cape|cloak|skirt|apron)/, .032, .0050, .92], [/^(coat|flap|tail[LR])/, .050, .0050, .88], [/^(scarf|sash|streamer)/, .016, .0042, .94], [/^aura/, .034, .0003, .955, .0014], [/^(rib|ribbon)/, .012, .0012, .95, .0011], [/^(badge|card)/, .05, .006, .9], [/^/, .024, .0058, .92]];
// --- joints that keep their volume. At load every soft surface gets a few helper bones: one in each bend that takes half the angle, two along the forearm that share out its twist,
// and muscles where skin is bare. Hard parts and whatever hangs on a single bone stay as they are; a model that brings its own bones of that name keeps them
const HARD = /^(metal|enamel|glass|crystal|glow|tooth|void|holo|flame|eye|paint)$/, BARE = /^(skin|flesh|hide)$/, KNIT = /^(skin|flesh|hide|gi|linen|jersey|knit|chunky|wool|suit|twill|canvas|satin|ripstop)$/, BENDS = [['elb', 'uarm', 'farm'], ['kne', 'thigh', 'shin']];
function limber(g, id) {
  const B = BUILD[id] || {}, M = []; g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if (o.isSkinnedMesh) M.push(o); }); if (B.stub || !M.length) return; const bones = M[0].skeleton.bones.slice(), n0 = bones.length, ix = {}; bones.forEach((b, i) => { ix[b.name.replace(/[.\s]/g, '')] = i; });
  if (ix.elbL != null || !M.every(o => { const a = o.geometry.attributes; return o.skeleton.bones.length === n0 && o.skeleton.bones.every((b, i) => b === bones[i]) && a.skinIndex.array instanceof Uint8Array && a.skinWeight.array instanceof Uint8Array; })) return;
  const at = bones.map(b => new V3().setFromMatrixPosition(b.matrixWorld)), P = k => at[ix[k]], v = new V3(), used = {}, off = [];
  const add = (n, par, p) => { const b = new THREE.Bone(), i = ix[par], l = bones[i].worldToLocal(p.clone()); b.name = n; b.position.copy(l); bones[i].add(b); off.push([i, l]); return bones.push(b) - 1; };
  const H = []; for (const s of ['L', 'R']) {
    if (!ix['hand' + s] || !ix['foot' + s]) return; const S = {}; H.push(S); S.j = BENDS.map(([n, a, b]) => [add(n + '.' + s, a + s, P(b + s)), ix[a + s], ix[b + s], P(b + s).z, n === 'elb' ? -1 : 1]);
    S.farm = ix['farm' + s]; S.a = P('farm' + s); S.d = P('hand' + s).clone().sub(S.a); S.dd = S.d.lengthSq(); S.twa = add('twa.' + s, 'farm' + s, S.a); S.twb = add('twb.' + s, 'farm' + s, S.a);
    S.uarm = ix['uarm' + s]; S.ua = P('uarm' + s); S.ud = S.a.clone().sub(S.ua); S.ul = S.ud.lengthSq(); S.bic = add('bic.' + s, 'uarm' + s, S.ua.clone().addScaledVector(S.ud, .5)); S.thigh = ix['thigh' + s]; S.shin = ix['shin' + s]; S.sa = P('shin' + s); S.sd = P('foot' + s).clone().sub(S.sa); S.sl = S.sd.lengthSq(); S.clf = add('clf.' + s, 'shin' + s, S.sa.clone().addScaledVector(S.sd, .35));
    if (B.pec) { const c = P('chest'), w = Math.abs(S.ua.x); S.pr = .46 * w; S.pc = new V3(S.ua.x * .5, lerp(c.y, P('neck').y, .36), c.z); S.pec = add('pec.' + s, 'chest', S.pc); }
  }
  const W = new Float32Array(bones.length), hot = new Uint8Array(bones.length), I = [], chest = ix.chest, done = new Set(), put = (b, w) => { if (w > 0) { if (!W[b]) I.push(b); W[b] += w; } }; for (const S of H) hot[S.farm] = hot[S.uarm] = hot[S.shin] = hot[S.thigh] = 1;
  for (const o of M) {
    const sf = surfOf(o.material.name), geo = o.geometry, pa = geo.attributes.position, A = geo.attributes.skinIndex.array, G = geo.attributes.skinWeight.array, n = pa.count, bare = BARE.test(sf); if (HARD.test(sf) || done.has(G)) continue; done.add(G);
    const X0 = new Float32Array(n * 3), m4 = new THREE.Matrix4().multiplyMatrices(bones[0].matrixWorld, o.skeleton.boneInverses[0]); for (let i = 0; i < n; i++) v.fromBufferAttribute(pa, i).applyMatrix4(m4).toArray(X0, i * 3);
    let one = null; if (!KNIT.test(sf) && geo.index) { // a piece that hangs on one bone only is a buckle, a plate, a strap end: leave it alone
      const up = new Int32Array(n).map((_, i) => i), find = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, seen = new Map(), q = geo.index.array; for (let i = 0; i < n; i++) { const k = (Math.round(X0[i * 3] * 2e3) + 4096) * 67108864 + (Math.round(X0[i * 3 + 1] * 2e3) + 4096) * 8192 + Math.round(X0[i * 3 + 2] * 2e3) + 4096, w = seen.get(k); if (w == null) seen.set(k, i); else up[find(i)] = find(w); }
      for (let i = 0; i < q.length; i += 3) { const a = find(q[i]); up[find(q[i + 1])] = a; up[find(q[i + 2])] = a; } const root = new Int32Array(n).fill(-1); for (let i = 0; i < n; i++) { const r = find(i), b = G[i * 4] > 250 ? A[i * 4] : -2; root[r] = root[r] === -1 || root[r] === b ? b : -2; } one = i => root[find(i)] >= 0;
    }
    for (let i = 0, i4 = 0; i < n; i++, i4 += 4) {
      const x = X0[i * 3], y = X0[i * 3 + 1], z = X0[i * 3 + 2], S = H[x > 0 ? 0 : 1], pec = bare && S.pec && z > S.pc.z + .02 && Math.abs(y - S.pc.y) < .3; if (!pec && !(hot[A[i4]] && G[i4] || hot[A[i4 + 1]] && G[i4 + 1] || hot[A[i4 + 2]] && G[i4 + 2] || hot[A[i4 + 3]] && G[i4 + 3]) || one && one(i)) continue;
      I.length = 0; for (let k = 0; k < 4; k++) put(A[i4 + k], G[i4 + k] / 255);
      if (bare && W[S.uarm] > .05) { const t = ((x - S.ua.x) * S.ud.x + (y - S.ua.y) * S.ud.y + (z - S.ua.z) * S.ud.z) / S.ul, m = W[S.uarm] * .85 * sm(.08, .45, t) * (1 - sm(.55, .95, t)); W[S.uarm] -= m; put(S.bic, m); }
      if (bare && W[S.shin] > .05) { const t = ((x - S.sa.x) * S.sd.x + (y - S.sa.y) * S.sd.y + (z - S.sa.z) * S.sd.z) / S.sl, m = W[S.shin] * .8 * sm(.02, .3, t) * (1 - sm(.35, .75, t)) * sm(.02, -.03, z - S.sa.z - S.sd.z * t); W[S.shin] -= m; put(S.clf, m); }
      if (pec && W[chest] > .1) { const r = ((x - S.pc.x) ** 2 + (y - S.pc.y) ** 2) / (S.pr * S.pr), m = W[chest] * .8 * Math.exp(-r * 1.6) * sm(1.9, 1, r); W[chest] -= m; put(S.pec, m); }
      for (const [h, a, b, jz, sg] of S.j) { const u = W[a], f = W[b]; if (u < .02 || f < .02) continue; const m = 3.3 * u * f / (u + f) * lerp(.2, 1, sm(-.03, .03, (z - jz) * sg)), k = 1 - m / (u + f); W[a] *= k; W[b] *= k; put(h, m); }
      const w = W[S.farm]; if (w > .01) { const t = clamp(((x - S.a.x) * S.d.x + (y - S.a.y) * S.d.y + (z - S.a.z) * S.d.z) / S.dd, 0, 1), a = w * Math.max(0, 1 - 2 * t), b = w * Math.max(0, 2 * t - 1); W[S.farm] -= a + b; put(S.twa, a); put(S.twb, b); }
      if (I.length > 1) I.sort((a, b) => W[b] - W[a]); const N = Math.min(4, I.length); let s = 0, r = 255; for (let k = 0; k < N; k++) s += W[I[k]]; for (let k = 3; k >= 0; k--) { const q = k ? k < N ? Math.round(W[I[k]] / s * 255) : 0 : r; A[i4 + k] = q ? I[k] : 0; G[i4 + k] = q; r -= q; if (q) used[I[k]] = 1; } for (const b of I) W[b] = 0;
    }
  }
  while (bones.length > n0 && !used[bones.length - 1]) { bones.pop().removeFromParent(); off.pop(); } // the last ones, if nobody needs them
  for (const o of M) { const inv = o.skeleton.boneInverses.slice(); for (const [i, l] of off) inv.push(new THREE.Matrix4().makeTranslation(-l.x, -l.y, -l.z).multiply(inv[i])); o.bind(new THREE.Skeleton(bones, inv), o.bindMatrix); }
}
// --- a blow: each part is thrown to its peak 1 / w frames after the hit and is home again about 6 / w frames after
// the two of them, so that each knows where the other one's body really is
const PAIR = [null, null], REACH = new Map(), FALL = /^(juggle|down|ko|getup|splat)$/, SG = new Float32Array(64), PT = new Float32Array(64);
const IMP = { cp: .34, cy: .34, cr: .34, hp: .46, hy: .46, hr: .40, pp: .38, ar: .30, dy: .32, sh: .4 }, wrap = a => a - 360 * Math.round(a / 360);

export class Actor3D {
  constructor(def, opts = {}) {
    this.def = def; this.id = (def.base || def).id; this.b = Object.assign({ k: 1, chest: 45, hands: 'fist' }, BUILD[this.id]); this.opts = opts;
    this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.ready = false; this.s = null; this.v = {}; this.rot = 0; this.face = 1; this.t = Math.random() * 100;
    this.sway = { value: new V3() }; this.time = { value: Math.random() * 500 }; this.flash = 0; this.glow = 0;
    const g = modelReady(this.id); if (g) this.attach(g); else model(this.id).then(m => this.attach(m)).catch(e => console.error('[3D]', e));
  }
  attach(g) {
    if (this.dead) return; this.body.updateWorldMatrix(true, false);
    const sc = clone(g.scene); this.body.add(sc); this.bones = {}; this.meshes = []; this.mats = []; const lite = this.opts.lite;
    sc.traverse(o => { if (o.isBone) this.bones[o.name.replace(/[.\s]/g, '')] = o; if (o.isSkinnedMesh) this.meshes.push(o); });
    const extra = []; let hot = 0; this.wearU = wearU();
    for (const o of this.meshes) {
      const info = INFO.get(o.geometry), src = Object.assign({}, info.src, { color: info.src.color.clone(), name: trueName(this.id, info.src.name, this.meshes.map(q => q.material.name), o, info.rest) }), rest = info.rest, maps = g.maps && o.geometry.attributes.uv && !RAWS.test(surfOf(src.name)) ? g.maps : null; let lut = null; const fur = (SURF[surfOf(src.name)] || {}).fur; if (fur) groom(o.geometry, rest, o.skeleton); if (maps) lut = this.lutFor(src.name); else this.recolor(o, src);
      const fire = /^(flame|aura)$/.test(surfOf(src.name)); o.material = /aura$/.test(src.name) ? auraMaterial(this) : makeMaterial(src, rest, { lite, time: this.time, sway: this.sway, fire: fire && this.firePal(), maps, lut, mesh: o, id: this.id, wear: this.wearU, gold: this.def.skin === 'gold' }); if (maps && this.def.skin === 'gold' && slotOf(src.name) !== 'face' && !/glass/.test(surfOf(src.name))) { o.material.metalnessMap = null; o.material.metalness = .85; }; o.castShadow = !fire; if (maps) packed(o.material); if (fire && !/aura$/.test(src.name)) hot = 1; o.receiveShadow = !lite; o.frustumCulled = false; this.mats.push(o.material);
      if (fur) { this.fur = coat(this, o, src, rest, { lite, shells: this.opts.shells, len: this.b.fur || .026, sway: this.sway, RIG, rig: rigOf(this.sway) }); this.mats.push(o.material); for (const q of this.fur.layers) { this.mats.push(q.material); extra.push([o.parent, q]); } }
    }
    // all pieces of a fighter share one set of bones, so it is worked out and sent to the graphics chip once and not once per material. What differs between them (how each was packed) moves into the bind matrix
    if (!this.fur) { const a = this.meshes[0].skeleton, r = o => INFO.get(o.geometry).rest, iv = r(this.meshes[0]).clone().invert(), sk = new THREE.Skeleton(a.bones, a.boneInverses.map(m => m.clone().multiply(iv))); if (this.meshes.every(o => INFO.get(o.geometry) && o.skeleton.bones.length === a.bones.length && o.skeleton.bones.every((b, i) => b === a.bones[i]))) { for (const o of this.meshes) o.bind(sk, r(o).clone()); if (g.hull) { for (const o of this.meshes) if (o.geometry.userData.hull) o.castShadow = false; this.hull = shade(g.hull, sk, this.meshes[0].parent); } } }
    if (this.fur) for (const o of this.meshes) if (!/_fur$/.test(INFO.get(o.geometry).src.name)) o.castShadow = false; // eyes, nose and mouth lie inside the shadow of the plush
    for (const [p, q] of extra) { p.add(q); this.meshes.push(q); }
    // rest pose in character space (facing +Z, left = +X)
    sc.updateMatrixWorld(true); this.R = {}; const inv = new THREE.Matrix4().copy(this.body.matrixWorld).invert();
    for (const k in this.bones) { const b = this.bones[k], m = new THREE.Matrix4().multiplyMatrices(inv, b.matrixWorld), p = new V3(), q = new Q4(), s = new V3(); m.decompose(p, q, s); this.R[k] = { p, q, lp: b.position.clone(), lq: b.quaternion.clone() }; }
    const R = this.R, d = (a, b) => R[b].p.clone().sub(R[a].p), L = {}; this.dir = {}; this.hinge = {};
    for (const s of ['L', 'R']) {
      this.dir['uarm' + s] = d('uarm' + s, 'farm' + s); this.dir['farm' + s] = d('farm' + s, 'hand' + s); this.dir['thigh' + s] = d('thigh' + s, 'shin' + s); this.dir['shin' + s] = d('shin' + s, 'foot' + s); this.dir['foot' + s] = d('foot' + s, 'toe' + s);
      for (const k of ['uarm', 'farm', 'thigh', 'shin', 'foot']) L[k] = this.dir[k + s].length();
      this.hinge['arm' + s] = new V3().crossVectors(this.dir['uarm' + s], Z).normalize(); this.hinge['leg' + s] = new V3(1, 0, 0);
    }
    this.tuck = {}; this.L = L; this.ankleH = R.footL.p.y; this.legLen = L.thigh + L.shin + this.ankleH;
    // spring chains: every bone outside the humanoid set, grouped by name
    const core = /^(hips|spine|chest|neck|head|clav|uarm|farm|hand|thigh|shin|foot|toe|f\d\d|eye|brow|mouth|lid|jaw|lip|cheek|belly|ring)/; this.chains = {};
    for (const k in this.bones) if (!core.test(k)) { const m = /^(.*?)(\d+)$/.exec(k); if (m) (this.chains[m[1]] = this.chains[m[1]] || [])[+m[2]] = k; }
    this.up = {}; for (const k in this.bones) { const b = this.bones[k].parent; this.up[k] = b && b.isBone ? b.name.replace(/[.\s]/g, '') : null; } this.cs = Object.entries(this.chains).map(([n, ks]) => ({ n, ks, pts: null, parent: this.up[ks[0]], P: CLOTH.find(q => q[0].test(n)) }));
    for (const c of this.cs) { c.len = c.ks.map((k, i) => { const nx = c.ks[i + 1]; return nx ? R[nx].p.distanceTo(R[k].p) : (i ? R[k].p.distanceTo(R[c.ks[i - 1]].p) : .1); }); c.rd = c.ks.map((k, i) => { const nx = c.ks[i + 1]; return nx ? d(k, nx).normalize() : new V3(0, 1, 0).applyQuaternion(R[k].q).normalize(); }); }
    this.bodies(); this.fingers(); if (this.id === 'grok') this.gale = new Wind(this);
    if (hot) { this.fire = flameCard(this.time, this.firePal()); this.root.add(this.fire); this.mats.push(this.fire.material); this.fireL = this.bones.head.worldToLocal(this.body.localToWorld(new V3(0, 1.655, -.03))); { const e = this.bones.head.matrixWorld.elements; this.fireS = 1 / Math.hypot(e[0], e[1], e[2]); } }
    if (this.id === 'gemini') gemi(this); if (this.id === 'claude') claw(this); if (this.id === 'gpt') jip(this); if (this.id === 'deepseek') seek(this);
    if (this.gemi && this.hull && g.body && this.gemi.twin.length) this.gemi.twin = single(this.gemi.twin, g.body, this.hull.skeleton); // 24 draws become 2
    this.ready = true; this.sc = sc; this.W = {}; this.bare = this.mats.some(m => m.userData.u && m.userData.u.uSt); this.eyeU = (this.mats.find(m => m.userData.u && m.userData.u.uLookL) || { userData: {} }).userData.u;
  }
  firePal() { // the blaze follows the skin too
    const S = window.SKIN && window.SKIN[this.def.skin]; if (!S || !S.fn) return FIRE;
    return FIRE.map(x => { const h = {}; new THREE.Color(x).getHSL(h, THREE.SRGBColorSpace); const r = S.fn(h.h * 360, h.s, h.l, this.id); return new THREE.Color().setHSL(((r[0] % 360) + 360) % 360 / 360, clamp(r[1], 0, 1), clamp(r[2], .2, .8), THREE.SRGBColorSpace); });
  }
  lutFor(nm) { const sk = this.def.skin, fn = window.SKIN && window.SKIN[sk] && window.SKIN[sk].fn; if (!fn || slotOf(nm) === 'face' && sk === 'remix') return null; return skinLut(sk + this.id, (h, s, l) => fn(h, s, l, this.id)); }
  // a skin rewrites the finished colours (material x painted vertex colour) once, on load
  recolor(o, src) {
    const sk = this.def.skin, fn = window.SKIN && window.SKIN[sk] && window.SKIN[sk].fn; if (!fn) return;
    const nm = src.name; if (/void|flame|aura|^eye$/.test(surfOf(nm)) || slotOf(nm) === 'face' && sk === 'remix') return; // skin and hair keep their colour in a recoloured suit
    const was = INFO.get(o.geometry), geo = o.geometry = o.geometry.clone(); INFO.set(geo, was); (this.ownGeo = this.ownGeo || []).push(geo); const c = geo.attributes.color, n = c.count, out = new Float32Array(n * 3), k = new THREE.Color(), cache = new Map();
    for (let i = 0; i < n; i++) {
      const ao = Math.max(c.getX(i), c.getY(i), c.getZ(i)) || 1e-4; k.setRGB(src.color.r * c.getX(i) / ao, src.color.g * c.getY(i) / ao, src.color.b * c.getZ(i) / ao);
      const key = Math.round(k.r * 60) + ',' + Math.round(k.g * 60) + ',' + Math.round(k.b * 60); let q = cache.get(key);
      if (!q) { const h = {}; k.getHSL(h, THREE.SRGBColorSpace); const r = fn(h.h * 360, h.s, h.l, this.id); q = new THREE.Color().setHSL(((r[0] % 360) + 360) % 360 / 360, clamp(r[1], 0, 1), clamp(r[2], 0, .96), THREE.SRGBColorSpace); cache.set(key, q); }
      out[i * 3] = q.r * ao; out[i * 3 + 1] = q.g * ao; out[i * 3 + 2] = q.b * ao;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(out, 3)); src.color.setRGB(1, 1, 1);
    if (sk === 'gold' && slotOf(nm) !== 'face' && !/fur|glow|glass|plush/.test(surfOf(nm))) { src.metalness = Math.max(src.metalness, .85); src.roughness = Math.min(src.roughness, .34); }
    if (sk === 'ink') src.roughness = Math.max(src.roughness, .6);
  }
  hit() { } // blows are read from the fighter himself, see live()
  ease(T, c) {
    const S = this.s, O = this.of, V = this.ov, dt = c.dt, fresh = this.ok !== c.key; this.ok = c.key; if (fresh) this.hl = c.hl || 2;
    for (const k of KEYS) {
      let x = O[k] || 0, v = V[k] || 0;
      if (fresh) { x = S[k] - T[k]; if (TURN[k]) x = wrap(x); else if (Math.abs(x) > 200) x -= 360 * Math.round(x / 360); v = .5 * (this.v[k] || 0); if (v * x > 0) v = 0; } // a speed that would carry it further away is dropped
      if (dt) { const y = 1.386 / (this.hl * (PART[k] || 1)), e = Math.exp(-y * dt), j = v + x * y; x = e * (x + j * dt); v = e * (v - j * y * dt); const n = T[k] + x; this.v[k] = clamp((n - S[k]) / Math.max(1, dt), -40, 40); S[k] = n; }
      O[k] = x; V[k] = v;
    }
  }
  impact(o, k) { const I = this.im; for (const q in o) (I[q] = I[q] || [0, 0])[1] += o[q] * k * IMP[q] * 2.718; }
  recoil(dt) { const I = this.im, r = this.ir; for (const k in IMP) { const q = I[k]; if (!q) { r[k] = 0; continue; } const w = IMP[k], e = Math.exp(-w * dt), j = q[1] + q[0] * w; q[0] = e * (q[0] + j * dt); q[1] = e * (q[1] - j * w * dt); r[k] = q[0]; } return r; }
  // In a fight the pose brings its fighter along. Reads him (and never writes): how much time passes for this body, when a blow lands, which state he is in, and what his feet may do
  live(f, p, c) {
    const S = f.state, m = f.move, t = c.t, df = clamp(t - (this.lt == null ? t : this.lt), 0, 4), hs = f.hitstop, E = f.opp, hurt = /^(hit|juggle|locked|block|splat|down|ko|thrown)$/.test(S); this.lt = t;
    // a blow lands: the body goes through 90 % of its reaction in the first three frames of the hit-stop, then creeps. The attacker holds his reach
    if (hs > 0) { if (!this.hs || hs > this.hs) { this.hn = 0; if (hurt) this.struck(f, E && E.move, hs); else if (S === 'attack') this.gust = .5; } this.hn += df || (this.hn ? 0 : 1); c.dt = hurt && this.hn <= 3 ? df || 1 : .05 * df; c.cdt = .35 * df; }
    else { this.hn = 0; c.cdt = c.dt || .35 * df; } this.hs = hs;
    const g = f.grab, go = S === 'stand' && Math.abs(f.vx) > .5, tt = S === 'attack' ? f.mt : f.t; if (S !== this.ls || tt < this.ltt) this.epoch = (this.epoch || 0) + 1; this.ls = S; this.ltt = tt;
    c.key = this.epoch + S + (m ? m.id : '') + (f.guarding ? 'g' : '') + (go ? f.vx * f.facing > 0 ? 'w' : 'b' : '') + (f.bounced ? 'u' : '') + (f.hitFrozen ? 'z' : '') + (f.spinT > 0 ? 's' : '') + (g ? g.t < 15 ? 1 : g.t < 26 ? 2 : g.t < 36 ? 3 : 4 : '') + (f.lock && !this.ownLock() ? Math.floor(f.lock.t / 6) % 3 : '') + (S === 'hit' && f.crumpled ? 'c' : '');
    c.hl = (S === 'attack' && m ? Math.min(1.5, m.su / 6) : p.blend || (S === 'juggle' && E && E.state === 'throwing' ? 2.5 : FADE[S]) || 2) + (go ? -.5 : 0);
    if (S === 'down' && this.slid) c.hl = 4.5; c.frozen = f.hitFrozen; c.air = (S === 'juggle' || S === 'splat') && !c.frozen; c.fall = S === 'juggle' ? f.bounced ? 1 : clamp((f.vy + 6) / 10, 0, 1) : 0; c.hurt = hurt; c.up = S === 'getup'; c.ko = f.koed;
    if (S === 'attack' || S === 'superlock') { // turned moves really turn now, they are no longer mirrored. Poses without a twist of their own get half a turn
      c.face = f.facing; if (f.drawFacing !== f.facing && !(m && m.flip)) { const A = m && [].concat(f.def.poses[m.anim] || [])[1]; if (Math.max(Math.abs(p.twist || 0), Math.abs(A && A.twist || 0)) < 90) c.spin = (c.spin || 0) + 180 * (S === 'attack' ? sm(0, m.su * .75, f.mt) : 1); }
    }
    if (hs > 0 && f.shakeT > 0) { c.x = f.x / 100 + (Math.floor(t) % 2 ? 1 : -1) * Math.min(.025, .008 + hs * .002) * clamp(1 - this.hn / f.shakeT, 0, 1); } else c.x = f.x / 100;
    if (S === 'throwing' && g && g.back) c.face = this.bf || (this.bf = f.drawFacing); else this.bf = 0; // the rules turn him round and back again within half a second when he throws over his back: he stays as he stands
    c.lim = go || S === 'run' ? .34 : S === 'stand' ? .10 : S === 'attack' || S === 'superlock' ? .30 : S === 'getup' ? .14 : .25; c.stepN = S === 'getup' ? 5 : go || S === 'run' ? 6 : 8; c.slide = (S === 'hit' || S === 'block') && Math.abs(f.pushV) > 3 || S === 'dash';
    if (c.strike && m) { const A = f.def.poses[m.anim]; c.n1 = f.poseAhead(1); c.n2 = A && (A.tr || A[2]) ? c.n1 : f.poseAhead(3); } // moves with their own follow-through or key track bring their own lead
    c.low = f.hp < f.maxHp * .25; this.puff = clamp((this.puff || 0) * Math.pow(.9975, df) + (S === 'attack' ? .0035 : Math.abs(f.vx) > .5 ? .0006 : 0) * df, 0, .45); c.tired = clamp((1 - f.hp / f.maxHp) * .85 + this.puff, 0, 1); // out of breath after a long exchange, and for good when he is nearly beaten
    // his face and his hands know what is going on
    if (hurt && S !== 'block') this.pain = Math.max(0, (this.pain || 0) - Math.max(c.cdt, df * .5)); else this.pain = 0; if (S === 'attack' && m && !m.light && f.mt >= m.su - 2 && f.mt <= m.su + m.ac + 6) c.mood = 'shout'; else if (hurt && !c.ko && this.pain > 0) c.mood = 'shut'; else if (S === 'block' && hs > 0) c.mood = 'brace'; else if (S === 'win' && f.t > 12 && f.t < 96) c.mood = 'laugh'; else if (S === 'stand' && c.low && !f.guarding) c.mood = 'tired';
    const held = E && E.grab && (S === 'thrown' || S === 'juggle' && f.t < 2); // whoever is held grips the arms that hold him: no finger sticks out on the far side
    c.hand = held ? 'clutch' : c.ko || S === 'down' || S === 'juggle' || S === 'thrown' ? this.pain > 2 ? 'pain' : 'limp' : hurt && S !== 'block' && this.pain > 2 ? 'pain' : S === 'throwing' && f.t < 30 || S === 'attack' && m.anim === 'grab' ? 'grab' : S === 'attack' && f.mt < m.su - 3 || S === 'stand' || S === 'crouch' || S === 'dash' || S === 'run' ? 'loose' : S === 'lose' || S === 'timeout' ? 'rest' : null; c.palmR = c.up && f.t < 14;
    PAIR[f.side] = this; const O = PAIR[1 - f.side], on = E && O && O !== this && O.ready && !O.dead && O.root.parent && O.def === E.def ? O : null, far = Math.max(.6, Math.abs(E ? E.x - f.x : 0) / 100), K = this.b.k * (c.scale || 1), up = on ? on.R.head.p.y * on.body.scale.y : 0;
    c.lp = !E || hurt || p.twist || /win|lose|intro|timeout/.test(S) ? 0 : clamp(on ? Math.atan2(on.bones.head.matrixWorld.elements[13] - up - c.y, far) * 28.6 + Math.atan2(up - this.R.head.p.y * K, far) * 11 : Math.atan2(f.y - E.y, far * 100) * 28.6, -20, 22); // his head follows the other one's: up into the air, down to the floor, a little up to a giant
    // big bodies need more room than the rules give them: a snout or a belly does not stand inside the other one
    { const cl = on && !/^(juggle|down|ko|air|superlock|win|lose|intro|timeout)$/.test(S) && !(f.grab && f.grab.t > 12 || E.grab && E.grab.t > 12) ? clamp(((this.b.room || .37) + (on.b.room || .37) - Math.abs(E.x - f.x) / 100) / 2, 0, S === 'locked' ? .3 : .22) : 0, w = (f.x < E.x ? -1 : 1) * cl; this.crowd = c.reset ? w : (this.crowd || 0) + (w - (this.crowd || 0)) * (1 - Math.pow(.86, df)); c.x += this.crowd; }
    this.lunge(f, c, m, S, on, df); this.apart(f, c, S, E, on, df); return this.limp(f, p, S);
  }
  // what the rules do not say: a man who was hit gives in his knees and fights his way back up, and a body in the air hangs over the blow, then folds as it comes down. Each further hit lays him differently
  limp(f, p, S) {
    if (typeof poseOf === 'undefined') return p; const t = f.t, off = (q, o) => { for (const k in o) q[k] = Array.isArray(q[k]) ? [q[k][0] + o[k], q[k][1] + o[k] * 1.3] : (q[k] || 0) + o[k]; return q; };
    if (S === 'hit' && !f.crumpled && !f.crouching && !(f.hitstop > 0)) { const st = poseOf(f.def, 'stance'), k = .42 * sm(1, 15, t), q = lerpPose(p, st, k); q.fl = lerpPose(p, st, k * .5).fl; q.bl = lerpPose(p, st, k * .5).bl; return off(q, { dy: 4.5 * Math.sin(Math.PI * clamp(t / 18, 0, 1)), sd: 5 * Math.sin(t * .32) * Math.exp(-t / 14) }); }
    if (S === 'juggle' && !f.hitFrozen && !f.bounced && !(f.spinT > 0) && !this.b.stub && !(f.opp && f.opp.state === 'throwing')) {
      const v = f.vy, w = sm(-10, -4, v) * sm(7, 1, v) * (this.b.thick ? .5 : .85) * sm(0, 9, t), j = (f.jug || 0) % 4, u = sm(0, 8, t), q = lerpPose(p, poseOf(f.def, 'airTop'), w);
      return off(q, { rl: [0, 13, -15, 8][j] * u, rot: [0, -7, 6, -12][j] * u, fa: 7 * Math.sin(t * .31) * u, ba: 7 * Math.sin(t * .27 + 2) * u, fl: 5 * Math.sin(t * .24 + 1) * u, bl: 5 * Math.sin(t * .29 + 3) * u }); }
    const g = f.grab, h = f.opp && f.opp.grab;
    if (S === 'ko' && !this.b.stub && !this.b.thick) { const k = sm(2, 22, t), d = poseOf(f.def, 'down'), o = [20, 30]; p.ba = [0, 1].map(i => lerp(d.ba[i], o[i], k)); p.hb = lerp(d.hb, .92, k); return p; } // out cold: the near arm lies across the belly
    if (S === 'throwing' && g && !g.cmd && g.t < 15) { const k = sm(0, 5, g.t) * (1 - sm(11, 15, g.t)); return off(p, { lean: -8 * k, head: 6 * k, dy: 6 * k, yc: -9 * k }); }                  // takes hold, sinks and heaves
    if (S === 'thrown' && h && !h.cmd) { const k = 1 - sm(13, 18, h.t), u = sm(0, 4, h.t) * k, q = off(p, { lean: 7 * Math.sin(h.t * .5) * u, sd: 6 * Math.sin(h.t * .36) * u, fa: 14 * Math.sin(h.t * .6) * u, ba: 12 * Math.sin(h.t * .6 + 2.4) * u }); // the other one fights the grip; once he flies his limbs drag behind
      if (this.b.stub || k > .99) return q; const w = .8 * (1 - k), o = lerpPose(q, poseOf(f.def, 'airTop'), w); o.rot = q.rot; o.lean = lerp(q.lean, -18, w); return o; }
    this.slid = S === 'splat' ? 1 : (S === 'juggle' || S === 'down') && this.slid ? 1 : 0; const sit = this.b.stub ? 'crumple' : 'slump';
    if (S === 'splat') { const e = 40 - f.wallN * 5; return off(lerpPose(p, poseOf(f.def, sit), sm(e - 22, e - 3, t)), { head: 16 * sm(3, 9, t) * (1 - sm(e - 22, e - 10, t)) }); } // stuck to the wall for a moment, then his knees go and he slides down it
    if (S === 'juggle' && this.slid && f.vy >= 0) return lerpPose(p, poseOf(f.def, sit), 1);
    return p;
  }
  // trunk, head and legs as thick lines: x y z, x y z, radius. Returns how many
  bulk(A, dx = 0) {
    const B = this.b, t = B.stub ? .35 : B.thick || .15, h = B.stub ? .33 : B.thick ? .20 : .12, l = B.stub ? .11 : B.thick ? .13 : .08, k = Math.abs(this.body.scale.y); let n = 0;
    const put = (a, b, r, q) => { const e = this.bones[a].matrixWorld.elements, g = this.bones[b].matrixWorld.elements; A[n] = e[12] + dx; A[n + 1] = e[13]; A[n + 2] = e[14]; A[n + 3] = (g[12] - e[12]) * q; A[n + 4] = (g[13] - e[13]) * q; A[n + 5] = (g[14] - e[14]) * q; A[n + 6] = r * k; n += 7; };
    put('hips', 'chest', t, 1); put('chest', 'head', h, 1.4); put('thighL', 'shinL', l, 1); put('thighR', 'shinR', l, 1); put('shinL', 'footL', l * .75, 1.1); put('shinR', 'footR', l * .75, 1.1); return n / 7;
  }
  // Two bodies cannot be in one place. The rules let them pass through each other, so in the picture whoever falls, lies, tumbles over or is swung about goes by on the far side. From the front that hardly moves him
  apart(f, c, S, E, O, df) {
    const gr = E && E.state === 'throwing' && E.grab, fling = gr && !gr.back && !gr.cmd && (S === 'thrown' || S === 'juggle' && f.t < 2) ? (O && O.b.stub ? .95 : .78) * sm(O && O.b.stub ? gr.dur - 8 : 18, gr.dur, gr.t) : 0; // a forward throw lets go at arm's length, not inside the thrower
    const roll = gr && gr.back && !gr.cmd && S === 'juggle' ? (f.x < E.x ? -1 : 1) * Math.max(0, (this.b.thick || O && O.b.stub ? 1.5 : 1.2) - Math.abs(f.x - E.x) / 100) : 0; // and a back throw sends him tumbling clear of the other one's feet
    const leap = f.x - (this.fx == null ? f.x : this.fx), o0 = this.out || 0; this.fx = f.x; this.out = c.reset ? 0 : fling ? (f.x < E.x ? -1 : 1) * Math.max(fling, Math.abs(o0)) : roll + (o0 - roll) * Math.pow(gr && gr.back ? .8 : S === 'juggle' ? .975 : S === 'down' || S === 'ko' ? 1 : S === 'getup' ? .97 : .9, f.hitstop > 0 ? 0 : df); if (gr && gr.back && S === 'juggle' && Math.abs(leap) > 40) this.out = -leap / 100; // after a back throw the rules set him down in front again: he tumbles there, he does not jump
    if (Math.abs(this.out) > .002) c.x += this.out;
    const was = this.side || 0; let need = 0, cap = 0; if (c.reset) this.side = 0;
    if (O && !c.reset) { const g = E.grab; if (FALL.test(S) && !f.hitFrozen) cap = FALL.test(E.state) && f.side === 0 ? 0 : 1; else if (S === 'thrown' && g && !g.cmd && g.t > (O.b.stub && !g.back ? g.dur - 7 : 15)) cap = 1; else if (S === 'air') cap = .5; else if (S === 'hit' || S === 'juggle') cap = .25; else if (S === 'locked') cap = .24; }
    if (cap) {
      const n = this.bulk(PT, c.x - this.root.position.x), m = O.bulk(SG), far = cap < .3 ? 2 : n; // a man who doubles over only has trunk and head in the way
      for (let i = 0; i < far; i++) for (let u = 0; u < 4; u++) { const a = i * 7, x = PT[a] + PT[a + 3] * u / 3, y = PT[a + 1] + PT[a + 4] * u / 3, z = PT[a + 2] + PT[a + 5] * u / 3 + was;
        for (let j = 0; j < m; j++) { const b = j * 7, ux = SG[b + 3], uy = SG[b + 4], t = clamp(((x - SG[b]) * ux + (y - SG[b + 1]) * uy) / (ux * ux + uy * uy + 1e-6), 0, 1), dx = x - SG[b] - ux * t, dy = y - SG[b + 1] - uy * t, R = (PT[a + 6] + SG[b + 6]) * .88, d = Math.hypot(dx, dy); if (d >= R) continue;
          const q = (Math.sqrt(R * R - d * d) + z - SG[b + 2] - SG[b + 5] * t) * sm(0, .10, R - d); if (q > need) need = q; } }
    }
    need = Math.min(need, cap); const q = this.side || 0; this.side = q + (need - q) * (1 - Math.pow(need > q ? .66 : .92, df)); if (this.side < .001) this.side = 0; c.z = (c.z || 0) - this.side; this.dz = was - this.side;
  }
  // The rules reach a little further than some arms and legs do. In the last frames before contact the whole body goes those few centimetres along, feet and all, so that the blow lands on him and not in front of him
  lunge(f, c, m, S, O, df) {
    const hit = S === 'attack' && m && m.box && !m.proj && !m.cmdgrab, key = hit ? this.id + m.anim + (m.id || m.key || '') : 0, left = hit ? m.su + 1 - f.mt : -1; let want = null; this.learn = hit && Math.abs(left) < .51 ? key : 0;
    if (hit && O && left < 5 && left > -2 && REACH.has(key)) { const d = c.face || f.facing, n = O.bulk(SG), [rx, ry0] = REACH.get(key), ry = Math.min(ry0 + c.y, O.bones.head.matrixWorld.elements[13]); let near = 9;
      for (let i = 0; i < n; i++) for (let u = 0; u < 4; u++) { const a = i * 7, R = SG[a + 6] + .12, y = SG[a + 1] + SG[a + 4] * u / 3 - ry; if (Math.abs(y) < R) near = Math.min(near, (SG[a] + SG[a + 3] * u / 3 - c.x) * d - Math.sqrt(R * R - y * y) + .12); }
      const gap = near - rx + .06 - (m.step || 0) * Math.max(0, left) / 100; want = gap < .6 ? clamp(gap, 0, .25) : 0; }
    const q = this.lun || 0; this.lun = c.reset ? 0 : want == null ? q * Math.pow(S === 'attack' && left > -3 ? 1 : .88, f.hitstop > 0 ? 0 : df) : want > q ? q + (want - q) * Math.min(1, df / Math.max(1, left)) : q; if (this.lun < .001) this.lun = 0; c.x += this.lun * (c.face || f.facing);
  }
  learnReach(f, c) { // how far this blow reaches at full stretch, seen once and kept
    const m = f.move; if (!m || !m.box) return; const top = -m.box[1] / 100 * f.s + .25, low = top - m.box[3] / 100 * f.s - .5, x0 = this.root.position.x; let r = .2, y = 1; for (const k of this.ends || (this.ends = ['f21L', 'f21R', 'handL', 'handR', 'toeL', 'toeR', 'footL', 'footR', 'shinL', 'shinR'].filter(k => this.bones[k]))) { const e = this.bones[k].matrixWorld.elements; const q = (e[12] - x0) * c.face; if (e[13] > low && e[13] < top && q > r) { r = q; y = e[13] - c.y; } } REACH.set(this.learn, [r, y]);
  }
  ownLock() { const S = typeof STYLES !== 'undefined' && STYLES[this.def.style]; return S && S.seq && S.seq.lock; }
  // where he was hit decides where he goes
  struck(f, m, hs) {
    const K = (hs < 11 ? .6 : hs < 15 ? 1 : 1.35) * (this.b.react || 1) * (f.hitPose === 'hitHard' || f.hitPose === 'hitGut' ? .7 : 1), a = m && m.anim || '', A = m && f.opp && f.opp.def.poses[a], q = A && A[1], H = f.hitPose; let o;
    if (f.state === 'block') return this.impact({ cp: -8, pp: -4, ar: 9 }, hs < 9 ? 1 : 1.5); this.pain = 8 * (hs < 11 ? .6 : 1); this.wince = Math.random() < .5 ? 'L' : 'R'; this.gust = -(hs < 11 ? .5 : hs < 15 ? 1 : 1.5) * (f.koed ? 1.5 : 1); this.slap = (H === 'hitLow' || H === 'hitGut' ? .020 : .010) * K; if (f.state === 'juggle' && f.jug > 0 && f.y < 466) { this.rotK = -16; return this.impact({ cp: 30, hp: 26, ar: 20 }, K); }
    if (/^(slam|astraight|ahkick|crush)$/.test(a)) o = { cp: 20, hp: 30, dy: 14, ar: 12 }; else if (/cupper|upper|hop/.test(a)) o = { hp: -38, cp: -18, dy: -5, ar: 30 };
    else if (H === 'hitLeg' || /sweep|short/.test(a)) { o = { cr: 14, pp: 8, dy: 8, sh: -25 }; } else if (H === 'hitLow' || H === 'hitGut') { o = { cp: 24, pp: -10, ar: 26 }; this.late = [2, { hp: 22 }, K]; }
    else if (q && (q.hf > .1 || q.hb > .1 || q.turn || q.vl || q.vr) || /roundhouse/.test(a)) { const s = q && Math.max(q.fl[0], q.fa[0]) >= Math.max(q.bl[0], q.ba[0]) ? 1 : -1; o = { hy: 46 * s, hr: 16 * s, hp: -6, cy: 22 * s, cr: 8 * s, ar: 24 }; }
    else o = { hp: -26, hy: -10, cp: -12, cy: -14, ar: 18 };
    this.impact(o, K);
  }
  // A planted foot owns its spot on the floor. When the body has moved too far, or the cycle lifts the foot, it takes a real step. Returns how high the foot is off the floor
  lock(side, tg, c, s, K) {
    const F = this.ft[side] || (this.ft[side] = { on: 0 }), E = this.ft[side === 'L' ? 'R' : 'L'], f = c.face * K, wx = c.x + (s.dx || 0) * .01 * c.face + f * tg.x, wz = K * tg.z, lifted = (side === 'L' ? s.ul : s.ur) > .5; let up = 0;
    if (!F.on) { F.on = 1; F.x = wx + (F.dx || 0); F.z = wz + (F.dz || 0); } if (c.slide && F.on === 1) { const q = Math.pow(.6, c.dt); F.x = wx + (F.x - wx) * q; F.z = wz + (F.z - wz) * q; }
    let dx = F.x - wx, dz = F.z - wz; const d = Math.hypot(dx, dz), lim = c.lim || .12;
    if (F.on === 1 && (lifted || d > lim && !(E && E.on === 2 && E.u < .6) || d > lim * 2.2)) { F.on = 2; F.u = 0; F.sx = F.x; F.sz = F.z; F.h = lifted ? 0 : Math.min(1, d / .1 + .4); }
    if (F.on === 2) { F.u = Math.min(1, F.u + c.dt / (c.stepN || 8)); const e = F.u * F.u * (3 - 2 * F.u); dx = (F.sx - wx) * (1 - e); dz = (F.sz - wz) * (1 - e); up = .06 * Math.sin(Math.PI * F.u) * F.h; F.x = wx + dx; F.z = wz + dz; if (F.u >= 1 && !lifted) F.on = 1; }
    F.dx = dx; F.dz = dz; tg.x += dx / f; tg.z += dz / K; return up / K;
  }
  // two-bone reach: brings a hand to h (hips at the origin, already turned with the body by rs) by the share k. The elbow keeps to the side it is on
  reach(side, h, k, rs, pos, W, step) {
    const Rb = this.R, L = this.L, ua = 'uarm' + side, fo = 'farm' + side, ha = 'hand' + side, iv = rs.clone().invert(), o = pos[ua].clone().applyQuaternion(rs), el = pos[fo].clone().applyQuaternion(rs).sub(o), h0 = pos[ha].clone().applyQuaternion(rs).lerp(h, k);
    const dv = h0.sub(o), dl = clamp(dv.length(), .2, (L.uarm + L.farm) * .998), dn = dv.normalize(), an = Math.acos(clamp((L.uarm ** 2 + dl ** 2 - L.farm ** 2) / (2 * L.uarm * dl), -1, 1)), pole = el.addScaledVector(dn, -dn.dot(el));
    if (pole.lengthSq() < 1e-4) pole.set(-.3, 0, side === 'L' ? -1 : 1).addScaledVector(dn, -dn.dot(pole)); pole.normalize();
    const u = dn.clone().multiplyScalar(Math.cos(an)).addScaledVector(pole, Math.sin(an)).applyQuaternion(iv).normalize(), f = o.clone().addScaledVector(dn, dl).applyQuaternion(iv).sub(pos[ua].clone().addScaledVector(u, L.uarm)).normalize(), n = new V3().crossVectors(u, f); if (n.lengthSq() < 1e-5) n.copy(Z); n.normalize();
    const H = this.hinge['arm' + side], fr = (b, dd) => frame(new Q4(), dd, n).multiply(frame(new Q4(), this.dir[b], H).invert()), RU = fr(ua, u), RF = fr(fo, f), q0 = W[fo].R.clone().invert(); W[ua] = { R: RU, q: RU.clone().multiply(Rb[ua].q) }; W[fo] = { R: RF, q: RF.clone().multiply(Rb[fo].q) };
    const RH = RF.clone().multiply(q0).multiply(W[ha].R); W[ha] = { R: RH, q: RH.clone().multiply(Rb[ha].q) }; step(fo, ua, RU); step(ha, fo, RF);
  }

  // p: 2D pose, c: { dt frames, speed 0..1 (1 = snap), face, x, y (metres), grounded, strike, expr, t }
  update(p, c) {
    if (!this.ready) return; const src = p.src; c = Object.assign({}, c); c.cdt = c.dt; if (src) p = this.live(src, p, c) || p;
    const S = this.s, T = { lean: p.lean, head: p.head, fa0: p.fa[0], fa1: p.fa[1], ba0: p.ba[0], ba1: p.ba[1], fl0: p.fl[0], fl1: p.fl[1], bl0: p.bl[0], bl1: p.bl[1], dy: p.dy || 0, dx: p.dx || 0, hf: p.hf || 0, hb: p.hb || 0, zf: p.zf || 0, zb: p.zb || 0, grip: c.grip == null ? (this.b.hands === 'fist' ? 1 : c.strike && !p.go ? 1 : this.b.hands === 'blade' ? .25 : .35) : c.grip, rot: p.rot || 0, tw: c.spin || 0, fit: p.fit == null ? 1 : clamp(+p.fit, 0, 1) };
    for (const k of KEYS) if (T[k] === undefined) T[k] = p[k] || 0; for (const l of ['fl', 'bl']) if (T[l + 0] > 15 || !c.grounded && !c.frozen) T[l + 1] = Math.min(T[l + 1], T[l + 0] + 1); // knees only bend one way (a planted leg may point its knee out to the side, its foot decides)
    for (const a of ['fa', 'ba']) { const d = T[a + 0] - T[a + 1]; if (d > 0 && d < 32) T[a + 1] = T[a + 0] - Math.max(0, d - 8) * 32 / 24; }    // an almost straight arm is straight, it never gives the wrong way
    if (!S || c.reset) { this.s = Object.assign({}, T); this.v = {}; this.of = {}; this.ov = {}; this.im = {}; this.ir = {}; this.ft = {}; for (const k of KEYS) this.v[k] = 0; this.cy = this.yaw = this.lastH = null; this.hOff = this.hVel = this.sink = this.br = this.lpS = this.hx = 0; this.sq = [p.sq || 0, 0]; this.sw = [0, 0, 0]; this.late = null; this.rotK = 0; this.ok = c.key; this.hl = 2; for (const q of this.cs) q.pts = null; }
    else if (c.key != null) this.ease(T, c);
    else if (c.dt) { // menus: a stable, critically damped chase
      const w = lerp(.16, .95, c.speed), dt = c.dt; for (const k of KEYS) { const ww = w * (/^[fb]a/.test(k) ? 1 : .85), x = TURN[k] ? wrap(S[k] - T[k]) : S[k] - T[k], e = Math.exp(-ww * dt), v = this.v[k], j = v + ww * x; S[k] = T[k] + (x + j * dt) * e; this.v[k] = (v - j * ww * dt) * e; }
    }
    const s = this.s, dt = c.dt, im = this.recoil(dt); if (this.late && (this.late[0] -= dt) <= 0) { this.impact(this.late[1], this.late[2]); this.late = null; } this.rotK *= Math.pow(.8, dt);
    if (c.face !== this.face) { const s0 = s; // he turns round. Loose cloth stays where it hangs
      this.face = c.face; this.ft = {}; for (const q of this.cs) if (q.pts) for (const a of q.pts) { a.x *= -1; a.a *= -1; } if (this.pc) this.pc.x *= -1; if (this.pv) this.pv.x *= -1;
      // the mirror image, turned half round and with left and right exchanged, looks just like him a moment ago. From there he comes about, chest past the camera
      if (src && !c.hurt && !c.reset && this.yaw && (!c.strike || src.mt < 4)) {
        for (const [a, b] of SWAP) { const x = s0[a]; s0[a] = s0[b]; s0[b] = x; } for (const k of ['lean', 'head', 'dx', 'tip']) s0[k] = -s0[k]; s0.yh += 180 - 2 * (this.yaw[0] + s0.yh - s0.yw); s0.yc += 180 - 2 * (this.yaw[1] + s0.yc - s0.yw); s0.tw = T.tw - 179;
        for (const k of KEYS) { this.of[k] = s0[k] - T[k]; this.ov[k] = this.v[k] = 0; } this.hx = 75; this.about = 1; this.hl = Math.max(this.hl || 0, c.strike ? 1.6 : 2.2); }
    }
    this.rot = s.rot + this.rotK; const spin = s.tw, tip = s.tip, flatRot = Math.abs(wrap(this.rot)), fresh = this.hk !== c.key; this.hk = c.key;
    this.t += c.dt; this.time.value = this.t; const B = this.b, Rb = this.R, W = this.W, L = this.L;
    // --- how committed each limb is
    const ext = (a, b) => clamp(((Math.sin(a * D) + Math.sin(b * D)) / 2 - .58) / .36, 0, 1), eL = ext(s.fa0, s.fa1), eR = ext(s.ba0, s.ba1), kick = (a, b) => clamp(((a + b) / 2 - 48) / 42, 0, 1) * clamp((b + 20) / 60, 0, 1), kL = kick(s.fl0, s.fl1), kR = kick(s.bl0, s.bl1);
    const back = clamp(-Math.sin(s.ba0 * D) * .9, 0, 1), st = B.stiff ? .45 : 1, still = c.ko || c.strike ? 0 : c.key != null && !c.hurt ? 1 : .6, F = c.tired || 0; this.bp = (this.bp || 0) + dt * (.045 + .055 * F); this.brk = lerp(this.brk == null ? still : this.brk, still, 1 - Math.pow(.9, dt)); const bs = Math.sin(this.bp), ha = this.ha = (this.ha || 0) + ((c.mood === 'laugh' ? 1 : 0) - (this.ha || 0)) * (1 - Math.pow(.85, dt)), br = (bs + .18 * Math.sin(this.bp * 2)) * this.brk * (1 + 2.2 * F) + ha * .8 * Math.sin(this.t * .55); this.air = br; // in is quicker than out; a winner's laugh shakes his shoulders
    const now = [eL + s.hf * 1.5, eR + s.hb * 1.1, kL, kR], ahead = q => q ? [ext(q.fa[0], q.fa[1]) + (q.hf || 0) * 1.5, ext(q.ba[0], q.ba[1]) + (q.hb || 0) * 1.1, kick(q.fl[0], q.fl[1]), kick(q.bl[0], q.bl[1])] : now, qc = ahead(c.n1), qh = ahead(c.n2); // hips from three frames ahead, chest from one, the arm is now
    let chest = 90 - B.chest - (qc[0] * 24 - qc[1] * 62 + back * 14) * st + qc[2] * 14 + qc[3] * 34, hips = 90 - B.chest * .8 - (qh[0] * 8 - qh[1] * 34) * st - qh[2] * 26 * st + qh[3] * 46;
    if (c.hurt || c.up) { const q = sm(20, 75, Math.abs(Math.sin(this.rot * D)) * 90); chest = lerp(90 - B.chest, 80, q); hips = lerp(90 - B.chest * .8, 84, q); } // no commitment in a falling body: it lands on its back, chest up
    if (c.key != null) { const a = this.yaw || (this.yaw = [hips, chest]), q = 1 - Math.exp(-.9 * dt); a[0] += (hips - a[0]) * q; a[1] += (chest - a[1]) * q; hips = a[0]; chest = a[1]; } chest += im.cy;
    if (c.yaw != null) { chest = lerp(chest, 90 - c.yaw, c.yawK == null ? 1 : c.yawK); hips = lerp(hips, 90 - c.yaw, c.yawK == null ? 1 : c.yawK); }
    chest += s.yc - s.yw; hips += s.yh - s.yw; if (c.hurt && !spin) chest = Math.min(chest, 78 + (chest - 78) * .3);
    const q1 = new Q4(), q2 = new Q4(), zr = (q, a) => q.setFromAxisAngle(Z, -a * D), yr = (q, a) => q.setFromAxisAngle(Y, a * D);
    const lag = B.stub && src ? this.softLag(c, s) : 0, tireD = c.low && src.state === 'stand' ? 3 : 0, lean0 = s.lean * (B.lean || 1) + lag * .6 + tireD, soft = (x, l) => c.hurt && flatRot < 30 && x < -l ? -l + (x + l) * .35 : x, lean = soft(lean0 + im.cp, 30), // a spine and a neck only go so far back
       set = (k, yaw, pitch, roll = 0) => { const q = zr(new Q4(), pitch).multiply(yr(q1, yaw)); if (roll) q.multiply(q2.setFromAxisAngle(Z, roll * D)); if (s.ro) q.premultiply(q2.setFromAxisAngle(X, s.ro * D * (k === 'hips' ? .45 : k === 'spine' ? .8 : k === 'head' ? .5 : 1))); W[k] = { R: q.clone(), q: q.clone().multiply(Rb[k].q) }; return W[k].R; };
    const RH = set('hips', hips, lean0 * .42 + im.pp + kL * 4, s.sd * .3), RS = set('spine', lerp(hips, chest, .45), lean0 * .72 + im.cp * .65 + br * .5, s.sd * .65 + im.cr * .5), RC = set('chest', chest, lean + br * 1.1, (eR - eL) * 4 + s.sd + im.cr);
    const lt = Math.min(B.lookMax || 180, c.look != null ? c.look : c.strike && B.lookA ? B.lookA : B.look || 46); this.lk = this.lk == null || c.reset ? lt : lerp(this.lk, lt, 1 - Math.pow(.7, dt)); this.lpS += ((c.lp || 0) - this.lpS) * (1 - Math.pow(.85, dt));
    const sw = wrap(spin), spot = (B.spot || this.about) && Math.abs(sw) > 1 && c.key != null ? -clamp(sw, -75, 75) : 0; if (Math.abs(sw) < 2) this.about = 0; this.hx += (spot - this.hx) * (1 - Math.pow(.55, dt)); // in a spin he holds the foe, loses him, and whips round ahead of the body
    const look0 = lerp(chest - im.cy * .6, this.lk, .8), lk1 = look0 + s.lk + this.hx, look1 = (c.strike || spin || B.stub ? lk1 : chest + clamp(lk1 - chest, -68, 68)) + im.hy, look = c.hurt && !spin && look1 > 72 ? 72 + (look1 - 72) * .3 : look1, // his face never turns away from the picture
      hp = soft(lean0 + im.cp * .5 + s.head * 1.1 + im.hp - this.lpS + lag * .6 - br * .6 + (c.low && src.state === 'stand' ? 4 : 0), 48), RN = set('neck', lerp(chest, look, B.stub ? .6 : .5), lerp(lean, hp, .5), s.sd * .6), RD = set('head', look, hp, s.sd * .35 + im.hr);
    // --- positions down the trunk, hips at the origin
    const pos = { hips: new V3() }, step = (k, par, RR) => { pos[k] = Rb[k].p.clone().sub(Rb[par].p).applyQuaternion(RR).add(pos[par]); }; step('spine', 'hips', RH); step('chest', 'spine', RS); step('neck', 'chest', RC); step('head', 'neck', RN);
    const limb = (ang, z) => { const a = ang * D; return new V3(Math.sin(a) * Math.sqrt(1 - z * z), -Math.cos(a) * Math.sqrt(1 - z * z), z); };
    const arm = (side, a0, a1, e, sg, hk) => { // sg: -1 far arm, +1 near arm
      const cl = 'clav' + side, ua = 'uarm' + side, fo = 'farm' + side, ha = 'hand' + side; step(cl, 'chest', RC);
      const raise = clamp((a0 - 70) / 90, 0, 1), fw = e * .5, go = clamp(s.go, -1, 1); W[cl] = { R: RC.clone().multiply(q1.setFromAxisAngle(Y, (sg < 0 ? -1 : 1) * fw * 22 * D)).multiply(q2.setFromAxisAngle(Z, (sg < 0 ? 1 : -1) * (raise * 18 + br * 1.35) * D)) }; W[cl].q = W[cl].R.clone().multiply(Rb[cl].q); step(ua, cl, W[cl].R);
      const sz = pos[ua].z, lo = B.near && sg > 0 ? 1 - sm(125, 160, a1) : 0, zu = lerp(sg * lerp(B.out || (B.stiff ? .34 : .30), B.near || 0, lo) * (1 - .4 * raise), -sz * .9 / (L.uarm + L.farm), e), zf = lerp(sg * lo * .34 - sg * (B.stiff ? .1 : .38) * (1 - lo) * clamp((a1 - 60) / 60, 0, 1), -sz * .9 / (L.uarm + L.farm), e);
      const u = limb(a0, clamp(lerp(zu, sg * .66, hk), -.9, .9)), f = limb(a1, clamp(lerp(zf, -sg * .74, hk), -.9, .9)); if (this.gemi && sg > 0) gemiArm(this.gemi, u, f, lo * (1 - e) * (1 - hk)); let n = new V3().crossVectors(u, f); const def = new V3().crossVectors(u, new V3(.35, .9, 0).normalize()), nl = n.length(); if (def.lengthSq() < 1e-4) def.set(0, 0, 1); def.normalize(); n = nl < 1e-4 ? def : n.normalize().lerp(def, 1 - sm(.08, .35, nl)); if (n.lengthSq() < 1e-5) n.copy(def); n.normalize();
      const H = this.hinge['arm' + side], fr = (k, dd) => { const a = frame(new Q4(), this.dir[k], H), b = frame(new Q4(), dd, n); return b.multiply(a.invert()); };
      const RU = fr(ua, u), RF = fr(fo, f), grip = go >= 0 ? s.grip * (1 - Math.max(go, sg < 0 ? s.pf : s.pb)) : lerp(s.grip, 1, -go), open = B.hands === 'open' ? 1 - grip : Math.max(0, go) * .7, tw = (e * 78) * (sg < 0 ? -1 : 1) * lerp(1, -.15, open); W[ua] = { R: RU, q: RU.clone().multiply(Rb[ua].q) };
      const RF2 = new Q4().setFromAxisAngle(f.clone().normalize(), tw * .5 * D).multiply(RF); W[fo] = { R: RF2, q: RF2.clone().multiply(Rb[fo].q) }; const bend = lerp(lerp(6, 0, e), lerp(18, 62, e), open), hn = n; const RW = new Q4().setFromAxisAngle(hn, bend * D).multiply(new Q4().setFromAxisAngle(f.clone().normalize(), tw * D)).multiply(RF); W[ha] = { R: RW, q: RW.clone().multiply(Rb[ha].q) };
      step(fo, ua, RU); step(ha, fo, RF2); this.hand(side, lerp(grip, sg < 0 ? 0 : 1, s.jn), sg < 0 ? s.pf : s.pb, c, s);
    };
    const sag = c.low && src.state === 'stand' ? 4 : 0; arm('L', s.fa0 + im.ar - sag, s.fa1 + im.ar * 1.4 - sag, eL * clamp(1 - s.hf, 0, 1), -1, s.hf); arm('R', s.ba0 + im.ar * .8 - sag, s.ba1 + im.ar * 1.2 - sag, eR * clamp(1 - s.hb, 0, 1), 1, s.hb);
    // --- legs: aim by angle, then settle both feet on the floor
    const K = B.k * (c.scale || 1), rt = new Q4().setFromAxisAngle(Z, -(this.rot + tip) * D); if (s.rl) rt.multiply(new Q4().setFromAxisAngle(X, s.rl * D)); const rs = spin ? rt.clone().multiply(new Q4().setFromAxisAngle(Y, spin * D)) : rt, heels = {}; // minus: a negative rot falls backwards
    { const q = Math.min(1, dt), x = this.sq[0] - clamp(p.sq || 0, -.32, .2); this.sq[1] += (-.176 * x - .42 * this.sq[1]) * q; this.sq[0] += this.sq[1] * q; } const sqy = 1 + clamp(this.sq[0], -.36, .26), sqh = 1 / Math.sqrt(sqy); // squash keeps the volume and wobbles home
    const legs = {}; for (const [side, a0, a1, sg, k, z, w, ua0] of [['L', s.fl0, s.fl1, -1, kL, s.zf, s.wl, 76], ['R', s.bl0, s.bl1, 1, kR, s.zb, s.wr, 38]]) {
      const th = 'thigh' + side; step(th, 'hips', RH); const wide = (B.stiff ? .05 : .13) * (1 - k) + z, ta = B.stub ? tip * Math.cos(spin * D) * (1 - k) : 0, u = limb(a0 + ta, clamp(sg * wide, -.9, .9)), f = limb(a1 + ta + (sg < 0 ? im.sh : 0), clamp(sg * (wide * .9 + w), -.97, .97));
      legs[side] = { u, f, k, sg, a: pos[th].clone().addScaledVector(u, L.thigh).addScaledVector(f, L.shin), dir: ua0 - s.yw + (k < .5 ? side === 'L' ? s.pl : s.pr : 0), d0: ua0 - s.yw, pv: k < .5 ? side === 'L' ? s.pl : s.pr : 0 };
    }
    const low = (q, r) => q.clone().applyQuaternion(rs).y - r, fw = c.air ? 0 : s.fit, ground = (c.grounded || c.frozen) && fw > .5, free = this.legLen * .88 - s.dy * .01; let base, base0 = 0;
    if (B.stub) { // the toy sits on its belly
      const a = (this.rot + tip) * D, cs = Math.cos(a), sn = Math.sin(a); base = Math.max(-Math.min(low(legs.L.a, this.ankleH), low(legs.R.a, this.ankleH)), base0 = Math.max(Math.hypot(.335 * cs, .43 * sn) - .02 * cs, Math.abs(wrap(this.rot + tip)) > 45 ? .36 - low(pos.head, 0) : -9)) - s.dy * .01;
    } else {
      base = Math.min(low(legs.L.a, this.ankleH), low(legs.R.a, this.ankleH)); if (flatRot > 20 || s.lean > 70) { const hc = new V3(0, .14, 0).applyQuaternion(RD).add(pos.head); base = Math.min(base, low(hc, .13)); for (const k of ['hips', 'chest', 'farmL', 'farmR', 'handL', 'handR']) base = Math.min(base, low(pos[k], k === 'hips' || k === 'chest' ? (B.thick || .15) : .075)); }
      base = -base - s.dy * .01;
    }
    const lie = lerp(free, B.stub ? .38 : .2, (c.fall || 0) * (1 - sm(0, .9, c.y)) * Math.min(1, Math.abs(Math.sin(this.rot * D)))); base = lerp(lie, base, fw);
    if (this.cy == null || !ground) this.cy = base; else this.cy += (base - this.cy) * (1 - Math.pow(.3, dt)); let hy = ground && B.stub ? Math.max(this.cy, base) : ground ? Math.min(this.cy, base + .05) : base;
    // the height of the hips never jumps: what is left of the old height when the state changes fades out like the limbs do
    if (c.key != null) { const H = c.y / K + hy; if (fresh && this.lastH != null) { this.hOff = clamp(this.lastH + (this.hVel || 0) - H, -.9, .9); } else if (!fresh) this.hOff *= Math.exp(-dt / (c.air || flatRot > 20 ? 1.5 : 2.2)); hy += this.hOff; this.hVel = this.lastH == null || !dt || fresh ? 0 : clamp(c.y / K + hy - this.lastH, -.12, .12) * .6; this.lastH = c.y / K + hy; }
    hy -= im.dy * .01;
    if (B.stub) hy = Math.max(hy, ground ? base : base0 - c.y / K);
    // targets of the standing feet, and how far the hips must sink so that both legs can reach
    let need = 0; for (const side of ['L', 'R']) {
      const G = legs[side], tg = G.tg = G.a.clone(); G.plant = ground && flatRot < 8 && G.k < .5; G.fy = 0; if (!G.plant) { if (this.ft[side]) this.ft[side] = { on: 0 }; continue; }
      if (src || B.stub && c.key != null) { if (Math.abs(spin - (this.psp || 0)) > 4 * Math.max(.3, dt)) { const F = this.ft[side]; G.up = 0; if (F) { const q = Math.pow(.62, dt); F.on = 0; F.dx = (F.dx || 0) * q; F.dz = (F.dz || 0) * q; tg.x += F.dx / (c.face * K); tg.z += F.dz / K; G.up = .05 * Math.min(1, Math.hypot(F.dx, F.dz) / .3) / K; } } // let go in a spin: what is left of the old spot fades
        else { const x0 = tg.x, z0 = tg.z, F = this.ft[side], q0 = B.stub ? 0 : sm(.05, .24, tg.y + hy - this.ankleH), q = F && F.r != null && q0 > F.r ? Math.min(q0, F.r + .27 * dt) : q0; G.up = this.lock(side, tg, c, s, K) * (1 - q); if (q > 0) { tg.x = lerp(tg.x, x0, q); tg.z = lerp(tg.z, z0, q); if (q > .95) this.ft[side] = { on: 0 }; } this.ft[side].r = q; } } // a knee pulled up for a kick leaves its old spot within four frames, never in one else G.up = 0;
      if (B.stub) { G.a = tg; continue; }
      const trail = B.flat ? 0 : 34 * sm(.34, .6, -tg.x) * (G.up || (side === 'L' ? s.ul : s.ur) > .5 ? 0 : 1), heel = heels[side] = Math.max(trail, side === 'L' ? s.hl : s.hr, 0) * D, v = this.dir['foot' + side], sh = v.clone().applyQuaternion(yr(q1, G.d0)).sub(v.clone().applyQuaternion(q2.setFromAxisAngle(X, heel)).applyQuaternion(yr(q1, G.dir))); // the ball of the foot stays put while the ankle swings round it
      if (Math.abs(G.pv) > 60) { const l = Math.hypot(sh.x, sh.z); if (l > .06) { sh.x *= .06 / l; sh.z *= .06 / l; } } tg.x += sh.x; tg.z += sh.z;
      G.lift = Math.max(0, sh.y) + (G.up || 0) + (side === 'L' ? s.ul : s.ur) * .01; const fy = G.fy = tg.y + hy - this.ankleH - G.lift; tg.y -= fy * (1 - sm(.14, .28, fy));
      const o = pos['thigh' + side], mx = (L.thigh + L.shin) * .9985, h = Math.hypot(tg.x - o.x, tg.z - o.z), dy = o.y - tg.y; if (fy < .2) need = Math.max(need, dy - Math.sqrt(Math.max(.01, mx * mx - h * h)));
    }
    this.psp = spin; if (!B.stub) { need = clamp(need, 0, .08); this.sink += (need - this.sink) * (need > this.sink ? 1 - Math.pow(.5, dt) : 1 - Math.pow(.8, dt)); hy -= this.sink; for (const side of ['L', 'R']) if (legs[side].plant) legs[side].tg.y += this.sink; }
    for (const side of ['L', 'R']) {
      const G = legs[side], th = 'thigh' + side, sh = 'shin' + side, fo = 'foot' + side, plant = G.plant, dir = G.dir; let { u, f } = G;
      if (B.stub) { // plush legs: one soft piece that swings from the hip and tucks up into the belly when the body sinks
        const d = G.a.clone().sub(pos[th]); let len = d.length() || 1e-4; d.multiplyScalar(1 / len); len = Math.min(len, (L.thigh + L.shin) * 1.35); len *= 1 + .25 * G.k; if (ground) { const dy = d.clone().applyQuaternion(rs).y, H = low(pos[th], 0) + hy - lerp(this.ankleH, .21, Math.sqrt(Math.max(0, 1 - dy * dy))) - (side === 'L' ? s.ul : s.ur) * .01 - (G.up || 0); if (dy < -.05) len = clamp(H / -dy, .02, Math.max(len, .02)); }
        const Yw = yr(new Q4(), hips), R1 = new Q4().setFromUnitVectors(new V3(0, -1, 0), d).multiply(Yw); this.tuck[side] = d.clone().multiplyScalar(len - L.thigh - L.shin);
        for (const k of [th, sh]) W[k] = { R: R1, q: R1.clone().multiply(Rb[k].q) }; pos[th].add(this.tuck[side]); step(sh, th, R1); step(fo, sh, R1);
        const RT = R1.clone().slerp(Yw, plant ? 1 - sm(.05, .25, pos[fo].y + hy - this.ankleH) : 0); W[fo] = { R: RT, q: RT.clone().multiply(Rb[fo].q) }; continue;
      }
      if (plant) { // two-bone reach to the planted spot, the knee over the toes
        const o = pos[th], dv = G.tg.clone().sub(o); let dl = dv.length(); const mx = (L.thigh + L.shin) * .9985; if (dl > mx) { dv.multiplyScalar(mx / dl); dl = mx; } const ca = clamp((L.thigh ** 2 + dl ** 2 - L.shin ** 2) / (2 * L.thigh * dl), -1, 1), an = Math.acos(ca), dn = dv.clone().normalize(), ka = (G.d0 + 2 + G.pv * (B.knee || .7)) * D, pole = new V3(Math.sin(ka), .25, Math.cos(ka)); pole.addScaledVector(dn, -dn.dot(pole)).normalize(); if (G.fy > .06) { const q = G.u.clone().addScaledVector(dn, -dn.dot(G.u)); if (q.lengthSq() > .002) pole.lerp(q.normalize(), sm(.06, .25, G.fy)).normalize(); } // off the floor the knee goes where the pose wants it
        u = dn.clone().multiplyScalar(Math.cos(an)).addScaledVector(pole, Math.sin(an)).normalize(); f = o.clone().add(dv).sub(o.clone().addScaledVector(u, L.thigh)).normalize();
      }
      let n = new V3().crossVectors(u, f); const ka = (plant ? G.d0 + G.pv * (B.knee || .7) : dir) * D, fwd = new V3(Math.sin(ka), 0, Math.cos(ka)), kn = new V3().crossVectors(Y, fwd).normalize(), nl = n.length(), roll = (side === 'L' ? s.vl : -s.vr) * sm(.15, .45, G.k); if (roll) kn.addScaledVector(u, -kn.dot(u)).normalize().applyAxisAngle(u, roll * D); n = nl < .02 ? kn : n.normalize().lerp(kn, 1 - sm(.03, .22, nl)); n.normalize();
      const H = this.hinge['leg' + side].clone(), fr = (k, dd) => { const a = frame(new Q4(), this.dir[k], H), b = frame(new Q4(), dd, n); return b.multiply(a.invert()); };
      const RU = fr(th, u), RF = fr(sh, f); W[th] = { R: RU, q: RU.clone().multiply(Rb[th].q) }; W[sh] = { R: RF, q: RF.clone().multiply(Rb[sh].q) }; step(sh, th, RU); step(fo, sh, RF);
      // foot: flat when planted, otherwise trailing the shin; kicks drive the heel, the ball or the instep through
      const heel = heels[side] || 0, flat = yr(new Q4(), dir).multiply(q2.setFromAxisAngle(X, heel)), hang = RF.clone().multiply(q1.setFromAxisAngle(X, ((G.k > .4 ? 10 : 24) + (side === 'L' ? s.kl : s.kr)) * D)), h = pos[fo].y + hy - this.ankleH - (G.lift || 0) * .7, fl2 = plant || ground && flatRot < 8 ? 1 - sm(.03, .2, h) : 0, RT = hang.slerp(flat, fl2); heels[side] = heel * fl2; W[fo] = { R: RT, q: RT.clone().multiply(Rb[fo].q) };
      G.toe = pos[fo].clone().add(this.dir[fo].clone().applyQuaternion(RT)); pos['toe' + side] = G.toe;
    }
    // nothing goes through the floor: whatever part of a falling, rolling or kicking body is lowest lifts the rest
    if (!B.stub && (flatRot > 8 || !ground || s.lean > 60)) { const at = c.y / K; let lo = 0; for (const [k, r] of [['toeL', .02], ['toeR', .02], ['footL', .06], ['footR', .06], ['shinL', .07], ['shinR', .07], ['handL', s.pf > .5 ? -1 : .05], ['handR', s.pb > .5 ? -1 : .05], ['farmL', .05], ['farmR', .05], ['hips', B.thick || .14], ['chest', B.thick || .15], ['head', B.thick ? .18 : .06]]) lo = Math.min(lo, low(pos[k], r) + hy + at); hy -= lo; }
    // palms on the floor, and joined hands
    for (const [side, k] of [['L', s.pf], ['R', s.pb]]) if (k > .02 && !B.stub) {
      const ha = 'hand' + side, h = pos[ha].clone().applyQuaternion(rs); h.y = .075 - hy - c.y / K; this.reach(side, h, k, rs, pos, W, step);
      const iv = rs.clone().invert(), F = pos[ha].clone().applyQuaternion(rs).setY(0), dn = new V3(0, -1, 0).applyQuaternion(iv); if (F.lengthSq() < .01) F.set(1, 0, 0); F.normalize().applyQuaternion(iv);
      if (Rb['f20' + side]) { const d0 = Rb['f20' + side].p.clone().sub(Rb[ha].p), RW = frame(new Q4(), F, dn).multiply(frame(new Q4(), d0, this.palm && this.palm[side] || Z).invert()); W[ha] = { R: RW, q: W[ha].q.clone().slerp(RW.clone().multiply(Rb[ha].q), sm(.3, 1, k)) }; }
    }
    if (s.jn > .02) for (const side of ['L', 'R']) { const h = new V3(.34, 1.45 - hy * K, side === 'L' ? -.035 : .045).multiplyScalar(1 / K); this.reach(side, h, s.jn, rs, pos, W, step); }
    // --- write bones
    const wq = {}; for (const k in W) wq[k] = W[k].q;
    for (const k in W) { const b = this.bones[k], pk = this.up[k]; if (pk && wq[pk]) b.quaternion.copy(wq[pk]).invert().multiply(wq[k]); else if (!pk) b.quaternion.copy(this.armQ(b)).invert().multiply(wq[k]); }
    if (B.stub) for (const side of ['L', 'R']) { const k = 'thigh' + side; this.bones[k].position.copy(Rb[k].lp).add(this.tuck[side].clone().applyQuaternion(wq.hips.clone().invert())); }
    for (const side of ['L', 'R']) { const t = this.bones['toe' + side], r = Rb['toe' + side]; if (!t) continue; if (heels[side]) t.quaternion.copy(W['foot' + side].q).invert().multiply(W['foot' + side].R.clone().multiply(new Q4().setFromAxisAngle(X, -heels[side])).multiply(r.q)); else t.quaternion.copy(r.lq); } // the toes stay flat under a lifted heel
    // --- place
    this.body.scale.set(c.face * K * sqh, K * sqy, K * sqh); this.sc.position.copy(Rb.hips.p).negate(); this.pivot(rs, hy); this.root.position.set(c.x + (s.dx || 0) * .01 * c.face, c.y, c.z || 0);
    this.expr(c, blinkOf(this, c)); this.root.updateMatrixWorld(true); if (src && this.learn) this.learnReach(src, c); if (this.gale) this.gale.roll(); this.flesh(c, heels, K); if (this.gale) this.gale.step(c); this.springs(c, K); if (this.bare) wear(this, src, c); if (this.eyeU) gaze(this, src, c); if (this.fire) this.burn(); if (this.gemi) gemiStep(this, src, c, K); if (this.claw) clawStep(this, src, c, K); if (this.jip) jipStep(this, src, c); if (this.seek) seekStep(this, src, c, window.G3 && G3.tier); if (this.fur) this.fur.step(c.key == null || window.G3 && G3.cine > 0, K);
    const fl = c.flash || 0; if (fl !== this.flash || c.glow !== this.glow) { this.flash = fl; this.glow = c.glow || 0; for (const m of this.mats) { const u = m.userData.u; if (u) { u.uFlash.value.w = fl; u.uGlow.value = this.glow; if (c.glowC) u.uRimC.value.set(c.glowC); } } }
    this.root.visible = c.alpha == null || c.alpha > .4;
  }
  // the soft toy: head and belly arrive a moment after the body that carries them
  softLag(c, s) { const w = this.sw, x = c.x * c.face + s.dx * .01, v = this.px == null || Math.abs(x - this.px) > .8 ? 0 : x - this.px; this.px = x; if (!c.dt) return w[0]; const dv = clamp(v - w[2], -.06, .06); w[2] = v; w[1] -= dv * 60; for (let i = Math.ceil(c.dt); i > 0; i--) { w[1] += -.10 * w[0] - .20 * w[1]; w[0] = clamp(w[0] + w[1], -12, 12); } return w[0]; }
  pivot(rt, hy) { const b = this.body, h = this.R.hips.p; this.sc.position.set(-h.x, -h.y, -h.z).applyQuaternion(rt); this.sc.quaternion.copy(rt); b.position.set(0, hy * b.scale.y, 0); }
  armQ(b) { const q = new Q4(); let p = b.parent; const st = []; while (p && p !== this.sc) { st.push(p); p = p.parent; } while (st.length) q.multiply(st.pop().quaternion); return q; }
  // the fingers curl about the knuckle line, and toward the palm. Worked out once from how the hand was sculpted
  fingers() {
    this.palm = {}; this.fin = {}; this.fg = {}; const R = this.R;
    for (const side of ['L', 'R']) {
      const a = R['f10' + side], b = R['f40' + side], F = []; if (!a || !b) continue; const kn = a.p.clone().sub(b.p).normalize(), w = R['hand' + side].p, m = a.p.clone().add(b.p).multiplyScalar(.5).sub(w).normalize(), nrm = new V3().crossVectors(kn, m), th = R['f02' + side].p.clone().sub(a.p), palm = this.palm[side] = nrm.dot(th) > 0 ? nrm : nrm.negate();
      for (let f = 0; f < 5; f++) for (let j = 0; j < 3; j++) {
        const k = 'f' + f + j + side, o = this.bones[k], r = R[k]; if (!o) continue; let ax = kn.clone(); const dir = new V3(0, 1, 0).applyQuaternion(r.q); if (f === 0) ax = new V3().crossVectors(dir, b.p.clone().sub(r.p).normalize()).normalize(); else if (new V3().crossVectors(ax, dir).dot(palm) < 0) ax.negate();
        const iv = R[this.up[k]].q.clone().invert(), sp = new V3().crossVectors(dir, kn), sg = f && sp.dot(palm) < 0 ? -1 : 1; F.push({ o, f, r, ax: ax.applyQuaternion(iv), an: (f ? [72, 92, 58] : [18, 34, 38])[j] * D, sp: j || !f ? null : palm.clone().applyQuaternion(iv), sk: (2.5 - f) * sg * D, c: 9 });
      }
      this.fin[side] = F; this.fg[side] = [1, 1, 1, 1, 1, 0];
    }
  }
  // g: 0 open .. 1 fist as the pose asks. What the fighter is going through decides how the hand looks on the way there; each finger has its own speed, the little one first
  hand(side, g, floor, c, s) {
    const F = this.fin[side]; if (!F) return; const G = this.fg[side], B = this.b, fist = B.hands === 'fist', H = HANDS; let T, q = null;
    if (floor > .3 || c.palmR && side === 'R') T = H.floor; else if (c.hand === 'pain' || c.hand === 'limp' || c.hand === 'grab' || c.hand === 'clutch') T = H[c.hand]; else if (c.hand === 'rest' && Math.abs(s.go) < .1) T = H.rest;
    else if (g > .35) { T = H.rest; q = c.hand === 'loose' && fist && s.go > -.2 && s.jn < .1 ? H.loose : H.fist; g = (g - .35) / .65; } else { T = s.go > .1 || !fist ? c.strike ? H.palm : H.blade : H.palm; if (!c.strike && !fist && s.go < .6) T = H.palm; q = H.rest; g = g / .35; }
    if (B.claw && side === 'L' && !c.strike && floor < .3 && (!c.hand || c.hand === 'loose') && s.jn < .1) { T = H.claw; q = null; } // the mechanical hand stays open
    const dt = c.cdt == null ? c.dt : c.cdt, lively = c.key == null || !c.strike && !c.hurt ? .035 : 0; let d = 0;
    for (let i = 0; i < 6; i++) { const w = (q ? lerp(T[i], q[i], g) : T[i]) + (i < 5 && lively ? lively * Math.sin(this.t * .045 + i * 1.9 + (side === 'L' ? 0 : 2.6)) * (1 - T[i] * .5) : 0), k = c.reset || !c.key && !dt ? 1 : 1 - Math.pow(.5, dt / (i < 5 ? QUICK[i] : 2)); G[i] += (w - G[i]) * k; }
    for (const e of F) { const x = G[e.f]; d = Math.abs(x - e.c) + (e.sp ? Math.abs(G[5] - (e.s || 0)) * .02 : 0); if (d < .004) continue; e.c = x; e.o.quaternion.setFromAxisAngle(e.ax, e.an * clamp(x, -.1, 1)); if (e.sp) { e.s = G[5]; e.o.quaternion.premultiply(this.q0.setFromAxisAngle(e.sp, e.sk * G[5])); } e.o.quaternion.multiply(e.r.lq); }
  }
  // helper bones made at load, and what swings by its own weight
  bodies() {
    this.q0 = new Q4(); this.q1 = new Q4(); this.q2 = new Q4(); this.q3 = new Q4(); this.v0 = new V3(); this.v1 = new V3(); this.v2 = new V3(); this.soft = []; this.half = []; const R = this.R, b = this.bones;
    for (const s of ['L', 'R']) { for (const [n, , ch] of BENDS) if (b[n + s]) this.half.push({ o: b[n + s], ch: b[ch + s], r: R[ch + s], n, lp: R[n + s].lp, sg: 1, pa: this.up[n + s], a: n === 'elb' ? this.dir['farm' + s].clone().normalize().applyQuaternion(R['uarm' + s].q.clone().invert()) : null, s });
      if (b['twa' + s]) { this.tw = this.tw || {}; this.tw[s] = this.dir['farm' + s].clone().normalize().applyQuaternion(R['farm' + s].q.clone().invert()); } if (b['pec' + s]) this.soft.push({ k: 'pec' + s, st: .10, c: .30, max: .009, sg: s === 'L' ? 1 : -1, s }); }
    if (b.belly) this.soft.push({ k: 'belly', st: .045, c: .15, max: .026 });
  }
  twist(q, a) { const t = 2 * Math.atan2(q.x * a.x + q.y * a.y + q.z * a.z, q.w); return t > Math.PI ? t - 2 * Math.PI : t < -Math.PI ? t + 2 * Math.PI : t; }
  flesh(c, heels, K) {
    const { q0, q1, q2, q3, v0, v1, v2, W } = this, b = this.bones, R = this.R; this.bendy = this.bendy || {}; if (c.reset) this.slap = this.gust = 0;
    for (const s of ['L', 'R']) if (this.tw && this.tw[s]) { // the skin of the forearm turns evenly from the elbow to the wrist
      const a = this.tw[s], f = b['farm' + s], h = b['hand' + s]; q0.copy(R['farm' + s].lq).invert().multiply(f.quaternion); const e = this.twist(q0, a); q0.copy(h.quaternion).multiply(q1.copy(R['hand' + s].lq).invert()); const d = this.twist(q0, a); b['twa' + s].quaternion.setFromAxisAngle(a, -e); if (b['twb' + s]) b['twb' + s].quaternion.setFromAxisAngle(a, d); this.bendy[s] = e;
    }
    for (const h of this.half) { // the bone in a bend takes half the angle; elbow and knee also push their point out
      q0.copy(h.ch.quaternion).multiply(q1.copy(h.r.lq).invert()); if (h.a) q0.multiply(q1.setFromAxisAngle(h.a, -(this.bendy[h.s] || 0))); if (q0.w * h.sg < 0 && Math.abs(q0.w) > .3) h.sg = -h.sg; if (h.sg < 0) q0.set(-q0.x, -q0.y, -q0.z, -q0.w);
      const an = 2 * Math.acos(clamp(q0.w, -1, 1)); h.o.quaternion.copy(q0); h.o.quaternion.w += 1; h.o.quaternion.normalize(); const k = h.n === 'elb' ? .008 : h.n === 'kne' ? .010 : 0; if (k && W[h.pa]) { const up = h.n === 'elb' ? 'uarm' : 'thigh', lo = h.n === 'elb' ? 'farm' : 'shin'; v0.copy(this.dir[up + h.s]).normalize().applyQuaternion(W[up + h.s].R).sub(v1.copy(this.dir[lo + h.s]).normalize().applyQuaternion(W[lo + h.s].R)); const l = v0.length(); if (l > .3) h.o.position.copy(h.lp).addScaledVector(v0.multiplyScalar(1 / l).applyQuaternion(q1.copy(W[up + h.s].q).invert()), k * sm(50, 135, an / D)); else h.o.position.copy(h.lp); }
      if (h.n === 'elb' && b['bic' + h.s]) { const x = 1 + .10 * sm(35, 125, an / D) + (c.strike ? .035 : 0) * (this.hs > 0 ? 1 : .5); b['bic' + h.s].scale.set(x, 1, x); }
    }
    for (const s of ['L', 'R']) if (b['clf' + s]) { const x = 1 + .07 * clamp((heels[s] || 0) / (30 * D), 0, 1) + (c.strike ? .02 : 0); b['clf' + s].scale.set(x, 1, x); }
    // flesh that arrives a moment after the bone that carries it. Worked out in space, given back in the bone's own frame
    const n = Math.min(4, c.cdt == null ? c.dt : c.cdt); for (const j of this.soft) {
      const pk = this.up[j.k], o = b[j.k], p = v0.setFromMatrixPosition(b[pk].matrixWorld); p.x *= c.face; if (!j.p || c.reset || Math.abs(p.x - j.p.x) > .6) { j.p = p.clone(); j.v = new V3(); j.x = new V3(); j.u = new V3(); } q0.copy(this.sc.quaternion).multiply(W[pk].q).invert();
      if (n > 0) { v1.copy(p).sub(j.p).multiplyScalar(1 / n); j.p.copy(p); v2.copy(v1).sub(j.v).clampLength(0, .05); j.v.copy(v1); j.u.addScaledVector(v2, c.air ? -.1 : -.55); if (this.slap) j.u.x -= this.slap * (j.sg ? .5 : 1); for (let r = n; r > 0; r -= 1) { const h = Math.min(1, r); j.u.addScaledVector(j.x, -j.st * h).multiplyScalar(Math.pow(1 - j.c, h)); j.x.addScaledVector(j.u, h); } }
      const l = j.x.length(), k = l > 1e-5 ? j.max * Math.tanh(l / j.max) / l : 0; v1.copy(j.x).multiplyScalar(k / K).applyQuaternion(q0); o.position.copy(R[j.k].lp).add(v1);
      if (j.sg) { const r = clamp(((j.s === 'L' ? this.s.fa0 : this.s.ba0) - 20) / 100, 0, 1); v1.set(j.sg * .007, .010, 0).multiplyScalar(r).applyQuaternion(q0.copy(R.chest.q).invert()); o.position.add(v1); } else { const q = 1 + .018 * (this.air || 0); o.scale.set(q, q, q); } // a raised arm takes the chest muscle with it; the belly fills with air
    }
    this.slap = 0;
  }
  burn() { // keep the sheet of fire on the head and trail it behind the movement
    const u = this.fire.userData.u, b = this.bones.head; b.updateWorldMatrix(true, false); const p = this.fireP = (this.fireP || new V3()).copy(this.fireL).applyMatrix4(b.matrixWorld), e = b.matrixWorld.elements; u.uC.value.copy(p); u.uK.value = Math.hypot(e[0], e[1], e[2]) * this.fireS; u.uGlow.value = this.glow;
    if (this.fq) { const dx = clamp((this.fq.x - p.x) * 5, -.5, .5), dy = clamp((this.fq.y - p.y) * 3, -.3, .3); u.uLean.value.x += (dx - u.uLean.value.x) * .2; u.uLean.value.y += (dy - u.uLean.value.y) * .2; } this.fq = (this.fq || new V3()).copy(p);
  }
  expr(c, blink) {
    const e = c.expr, m = MOOD[c.mood && e !== 'ko' ? c.mood : e] || MOOD.normal, X0 = this.ex || (this.ex = m.slice()), dt = c.cdt == null ? c.dt : c.cdt, go = (i, t, up, dn) => { X0[i] = c.reset ? t : X0[i] + (t - X0[i]) * (1 - Math.pow(.5, dt / (t > X0[i] ? up : dn))); };
    if (blink) X0[0] += (.05 - X0[0]) * .6; else go(0, m[0], 2, 1); go(1, m[1], 1.2, 5); go(2, m[2] + (c.mood === 'tired' ? 4 * (.5 + .5 * Math.sin(this.bp)) : c.mood === 'laugh' ? 6 * Math.sin(this.t * .55) : 0), 1, c.mood === 'laugh' ? 1.5 : 5); go(3, m[3], 1, 4); const ex = X0, { q0, q1, v0 } = this;
    for (const s of ['L', 'R']) { const b = this.bones['eye' + s + '0'], sg = s === 'L' ? 1 : -1, open = c.mood === 'shut' && s === this.wince ? Math.max(ex[0], .30) : ex[0], lid = this.bones['lid' + s + '0'], w = this.bones['brow' + s + '0'];
      if (lid) { const r = this.R['lid' + s + '0']; lid.quaternion.copy(r.lq).multiply(q0.setFromAxisAngle(v0.copy(X).applyAxisAngle(Y, sg * (this.b.lidYaw || 0) * D).applyQuaternion(q1.copy(r.q).invert()), (1 - open) * (this.b.lid || 62) * D)); } // eyelids close over the eye, which then keeps its shape
      if (b && !lid) b.scale.set(1, open, 1);
      if (w) { const r = this.R['brow' + s + '0']; w.quaternion.copy(r.lq).multiply(q0.setFromAxisAngle(Z, sg * (ex[1] + (open > ex[0] ? 16 : 0)) * 1.6 * D)); } }
    const j = this.bones.jaw || this.bones.jaw0; if (j) { const r = this.R[j === this.bones.jaw ? 'jaw' : 'jaw0']; j.quaternion.copy(r.lq).multiply(q0.setFromAxisAngle(v0.copy(X).applyQuaternion(q1.copy(r.q).invert()), Math.max(0, ex[2] - (this.b && this.b.shut || 0)) * D)); } else if (this.bones.mouth0) this.bones.mouth0.scale.setScalar(ex[3]);
  }
  // what the cloth runs into: trunk, thighs, shins and upper arms as thick lines [bone, bone, radius]. A point that was sewn closer to the body than that may stay as close as it was
  hulls() { const r = this.b.thick || .15, R = this.R, A = [['hips', 'chest', r + .01], ['chest', 'neck', r - .02]]; for (const s of ['L', 'R']) A.push(['thigh' + s, 'shin' + s, this.b.thick ? .15 : .115], ['shin' + s, 'foot' + s, .08], ['uarm' + s, 'farm' + s, .07]); this.hl_ = A.filter(a => this.bones[a[0]] && this.bones[a[1]]).map(a => [...a, 0, 0, 0, 0, 0, 0]);
    for (const c of this.cs) c.near = c.ks.map((k, i) => { const p = c.ks[i + 1] ? R[c.ks[i + 1]].p : R[k].p.clone().addScaledVector(c.rd[i], c.len[i]); return this.hl_.map(([a, b, r]) => { const A = R[a].p, d = R[b].p.clone().sub(A), t = clamp(p.clone().sub(A).dot(d) / d.lengthSq(), 0, 1); return Math.max(.015, Math.min(r, p.distanceTo(A.clone().addScaledVector(d, t)) - .004)); }); }); }
  springs(c, K) {
    const face = c.face, { q0, q1, q2, v0, v1, v2, W } = this, e0 = b => { const e = b.matrixWorld.elements; return [e[12] * face, e[13], e[14]]; }, rs = this.sc.quaternion;
    if (this.cs.length) {
      if (this.dz) for (const q of this.cs) if (q.pts) for (const a of q.pts) { a.z += this.dz; a.c += this.dz; } this.dz = 0; // a step aside is not wind
      if (!this.hl_) this.hulls(); for (const h of this.hl_) { const a = this.bones[h[0]].matrixWorld.elements, b = this.bones[h[1]].matrixWorld.elements; h[3] = a[12] * face; h[4] = a[13]; h[5] = a[14]; h[6] = b[12] * face - h[3]; h[7] = b[13] - h[4]; h[8] = b[14] - h[5]; }
      // cloth has its own clock: it runs on, slowly, while a hit holds the bodies still
      const wind = (this.b.wind || 1) * (Math.sin(this.t * .031) * .5 + .5 + Math.sin(this.t * .083) * .25), n0 = Math.floor(this.cd = (this.cd || 0) + Math.min(4, c.cdt == null ? c.dt : c.cdt)), sub = Math.min(3, n0); this.cd -= n0; const fr = this.cd, mv = this.pv ? c.x * face - this.pv.x : 0; (this.pv || (this.pv = {})).x = c.x * face; if (Math.abs(mv) > .8) for (const q of this.cs) q.pts = null;
      const gust = (this.gust || 0) * .030; this.gust = 0;
      for (const ch of this.cs) {
        const [, st0, g, d, fl] = ch.P, par = W[ch.parent], root = this.bones[ch.ks[0]], [ox, oy, oz] = e0(root), N = ch.ks.length, delta = q0; let st = st0; if (par) delta.copy(rs).multiply(par.R); else delta.identity();
        if (this.s.tl && ch.n === 'tail') { delta.multiply(q1.setFromAxisAngle(X, this.s.tl * D)); st = .22 + .4 * Math.min(1, Math.abs(this.s.tl) / 40); } // a tail that is meant to strike gets there on time
        const rx = ch.rx || (ch.rx = new Float32Array(N * 3)); for (let i = 0; i < N; i++) { v0.copy(ch.rd[i]).applyQuaternion(delta).multiplyScalar(ch.len[i] * K); rx[i * 3] = v0.x; rx[i * 3 + 1] = v0.y; rx[i * 3 + 2] = v0.z; }
        if (this.gale) this.gale.cloth(ch, rx, delta, K);
        if (!ch.pts) { ch.pts = []; let x = ox, y = oy, z = oz; for (let i = 0; i < N; i++) { x += rx[i * 3]; y += rx[i * 3 + 1]; z += rx[i * 3 + 2]; ch.pts.push({ x, y, z, a: x, b: y, c: z }); } } // x y z now, a b c one step ago
        if (gust) for (const p of ch.pts) { p.a -= gust; p.b -= Math.abs(gust) * .25; }
        for (let s = 0; s < sub; s++) { let ax = ox, ay = oy, az = oz; for (let i = 0; i < N; i++) {
          const p = ch.pts[i], L = ch.len[i] * K; let vx = (p.x - p.a) * d, vy = (p.y - p.b) * d, vz = (p.z - p.c) * d; const v = Math.hypot(vx, vy, vz); if (v > .2) { vx *= .2 / v; vy *= .2 / v; vz *= .2 / v; } p.a = p.x; p.b = p.y; p.c = p.z;
          let x = p.x + vx - wind * .0007 * (i + 1), y = p.y + vy - g, z = p.z + vz; if (fl) { z += fl * Math.sin(this.t * .07 - i * 1.1); y += fl * Math.sin(this.t * .05 - i * .9 + 1); } const k = Math.min(1, st * (i ? 1 : 2.2)); x += (ax + rx[i * 3] - x) * k; y += (ay + rx[i * 3 + 1] - y) * k; z += (az + rx[i * 3 + 2] - z) * k;
          for (let h = 0; h < this.hl_.length; h++) { const q = this.hl_[h], r = ch.near[i][h] * K, px = x - q[3], py = y - q[4], pz = z - q[5], l2 = q[6] * q[6] + q[7] * q[7] + q[8] * q[8], t = clamp((px * q[6] + py * q[7] + pz * q[8]) / (l2 || 1), 0, 1), dx = px - q[6] * t, dy = py - q[7] * t, dz = pz - q[8] * t, l = Math.hypot(dx, dy, dz); if (l < r && l > 1e-5) { const m = r / l - 1; x += dx * m; y += dy * m; z += dz * m; } }
          if (y < .03) { y = .03; p.a += (x - p.a) * .4; p.c += (z - p.c) * .4; } const l = L / (Math.hypot(x - ax, y - ay, z - az) || 1); p.x = ax = ax + (x - ax) * l; p.y = ay = ay + (y - ay) * l; p.z = az = az + (z - az) * l; } }
        // the bones follow the points; between two steps they run on a little, so nothing stutters while time is slow
        let ax = ox, ay = oy, az = oz; const acc = delta, pq = q1; if (par) pq.copy(rs).multiply(par.q); else pq.identity(); for (let i = 0; i < N; i++) { const p = ch.pts[i], k = ch.ks[i], b = this.bones[k]; const x = p.x + (p.x - p.a) * fr, y = p.y + (p.y - p.b) * fr, z = p.z + (p.z - p.c) * fr; v0.set(x - ax, y - ay, z - az).normalize(); v1.copy(ch.rd[i]).applyQuaternion(acc); acc.premultiply(q2.setFromUnitVectors(v1, v0)); q2.copy(acc).multiply(this.R[k].q); b.quaternion.copy(pq.invert()).multiply(q2); pq.copy(q2); ax = x; ay = y; az = z; }
      }
    }
    const sw = this.sway.value; if (this.bones.chest) { const o = e0(this.bones.chest), p = this.pc; if (p) { v2.set(p.x - o[0], p.y - o[1], p.z - o[2]).clampLength(0, .12); sw.lerp(v2.multiplyScalar(14), .25); } (this.pc || (this.pc = new V3())).set(o[0], o[1], o[2]); sw.applyQuaternion(q0.copy(rs).multiply(W.chest.q).invert().premultiply(this.R.chest.q)); }
  }
  // low: the short triangle lists, for the lightest graphics level. mirror: the floor shows him upside down and soft, so the smallest pieces and the shadow's hull stay out of it
  detail(low, mirror) {
    if (!this.ready) return; this.low = low; coarse(this.meshes, low); if (mirror) { this.out3 = this.meshes.filter(o => o.visible && o.geometry.userData.solo); if (this.hull) this.out3.push(this.hull); for (const o of this.out3) o.visible = false; } else if (this.out3) { for (const o of this.out3) o.visible = true; this.out3 = null; }
  }
  dispose() {
    this.dead = true; for (const i of [0, 1]) if (PAIR[i] === this) PAIR[i] = null; if (this.gale) this.gale.dispose(); this.root.removeFromParent(); for (const m of this.mats || []) m.dispose();
    this.root.traverse(o => { if (o.skeleton) o.skeleton.dispose(); }); for (const g of this.ownGeo || []) g.dispose(); // bone textures and skin colours belong to this copy only
  }
}
