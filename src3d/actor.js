// A 3D fighter. The fight logic still speaks in 2D limb angles; this turns them into a full 3D performance: the torso coils and
// uncoils into strikes, the hips follow, feet stay planted, and cloth, tails and hair hang off spring chains.
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { data, gltf, image, texture } from './assets.js';
import { makeMaterial, skinLut, slotOf, surfOf, SURF, FIRE, flameCard, RIG, rigOf } from './materials.js';
import { groom, coat } from './fur.js';
import { SKIN, trueName, wearU, wear, blinkOf, gaze } from './skin.js';

const V3 = THREE.Vector3, Q4 = THREE.Quaternion, D = Math.PI / 180, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
const MODELS = new Map(), INFO = new WeakMap();
// the baked surface of a fighter: base colour, tangent normal, and occlusion / roughness / metal. Half size on weak devices
// the normal map comes as one grey picture, X left and Y right (grey keeps full sharpness in WebP); Z is worked out here
function normalXY(im) {
  const w = im.width >> 1, h = im.height, cv = document.createElement('canvas'); cv.width = w * 2; cv.height = h; const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); if (im.close) im.close();
  const A = g.getImageData(0, 0, w, h).data, B = g.getImageData(w, 0, w, h).data, O = new Uint8Array(w * h * 4); cv.width = cv.height = 0;
  for (let i = 0; i < O.length; i += 4) { const x = A[i] / 127.5 - 1, y = B[i] / 127.5 - 1; O[i] = A[i]; O[i + 1] = B[i]; O[i + 2] = 127.5 + 127.5 * Math.sqrt(Math.max(0, 1 - x * x - y * y)); O[i + 3] = 255; }
  const t = new THREE.DataTexture(O, w, h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
async function skinMaps(id) {
  await data(id); const d = window.A3D[id + '_tex']; if (!d) return null; const o = { maxW: quality.texW || 0, aniso: 4, up: false }, w = 'image/webp';
  const [c, n, r] = await Promise.all([texture(d.c, w, { ...o, srgb: true }), d.xy ? normalXY(await image(d.xy, w, o.maxW * 2, false)) : texture(d.n, w, o), texture(d.o, w, o)]); return { c, n, o: r };
}
export const quality = { texW: 0 };
export function model(id) { if (!MODELS.has(id)) MODELS.set(id, { p: Promise.all([gltf(id), skinMaps(id)]).then(([g, maps]) => { g.maps = maps; prepare(g); MODELS.get(id).g = g; return g; }).catch(e => { MODELS.delete(id); throw e; }) }); return MODELS.get(id).p; }
export function modelReady(id) { const m = MODELS.get(id); return m && m.g; }
function prepare(g) {
  g.scene.updateMatrixWorld(true); let rest;
  g.scene.traverse(o => { if (o.isSkinnedMesh) { rest = new THREE.Matrix4().multiplyMatrices(o.skeleton.bones[0].matrixWorld, o.skeleton.boneInverses[0]); INFO.set(o.geometry, { rest, src: { name: o.material.name, color: o.material.color.clone(), roughness: o.material.roughness, metalness: o.material.metalness } }); o.frustumCulled = false; } });
}
// frame whose Y runs along d and whose X is the hinge n
function frame(out, d, n, m = new THREE.Matrix4()) { const y = d.clone().normalize(), x = n.clone().addScaledVector(y, -n.dot(y)); if (x.lengthSq() < 1e-6) x.set(1, 0, 0).addScaledVector(y, -y.x); x.normalize(); const z = new V3().crossVectors(x, y); m.makeBasis(x, y, z); return out.setFromRotationMatrix(m); }

// how each fighter carries itself in 3D: chest = how far the chest opens to the camera, fist/palm hands, arm twist, scale over the sculpt
// look / lookA = where the head points at rest / while striking (90 = at the foe), spot = finds the foe again first in a spin, knee = how much of a foot's pivot the knee follows, flat = soles never leave the floor, react = how far a blow moves him
export const BUILD = {
  claude: { k: 1.02, chest: 50, hands: 'open', look: 36, spot: 1, lookA: 54 }, gpt: { k: 1.045, chest: 38, hands: 'fist', look: 44, lookA: 64, spot: 1 }, gemini: { k: 1.2, chest: 62, hands: 'fist', look: 50, lookA: 62, spot: 1, react: .85 }, grok: { k: 1.04, chest: 46, hands: 'fist', look: 30 }, deepseek: { k: 1.08, chest: 40, out: .62, hands: 'fist', look: 52, lookA: 58, spot: 1, knee: 1, flat: 1, react: .7, thick: .24, lid: 62, lidYaw: 36 }, muse: { k: 1.12, chest: 26, hands: 'fist', stiff: 1, stub: 1, react: 1.25, fur: .040, lean: .7, look: 24 },
};
const RAWS = /^(eye|glow|flame|void|crystal|holo|fur|plush)$/;
const KEYS = ['lean', 'head', 'fa0', 'fa1', 'ba0', 'ba1', 'fl0', 'fl1', 'bl0', 'bl1', 'dy', 'dx', 'hf', 'hb', 'zf', 'zb', 'grip', 'rot', 'tw', 'fit', 'yh', 'yc', 'yw', 'sd', 'ro', 'lk', 'tip', 'rl', 'tl', 'hl', 'hr', 'pl', 'pr', 'ul', 'ur', 'wl', 'wr', 'vl', 'vr', 'kl', 'kr', 'go', 'pf', 'pb', 'jn'];
// --- how a body follows its pose: exactly. Only when the move or state changes, the difference to the old pose stays behind and fades. Hips settle first, hands and head last
const PART = { lean: .8, dy: .8, dx: .8, fl0: .8, fl1: .9, bl0: .8, bl1: .9, zf: .8, zb: .8, yh: .8, head: 1.4, lk: 1.4, fa0: 1.15, ba0: 1.15, fa1: 1.3, ba1: 1.3, go: .7, grip: .7 }, TURN = { rot: 1, tw: 1 };
const FADE = { attack: 1.5, hit: .8, juggle: .9, locked: 1, splat: .8, block: .8, stand: 3, crouch: 2, dash: 1.4, getup: 2, down: 1.5, ko: 1.5, run: 2.5, land: 1.5, air: 1.8, slip: 1.6, throwing: 1.8, thrown: 1.5, superlock: 1.5, win: 6, lose: 8, timeout: 8, intro: 6 };
// --- a blow: each part is thrown to its peak 1 / w frames after the hit and is home again about 6 / w frames after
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
      const info = INFO.get(o.geometry), src = Object.assign({}, info.src, { color: info.src.color.clone(), name: trueName(this.id, info.src.name, this.meshes.map(q => q.material.name)) }), rest = info.rest, maps = g.maps && o.geometry.attributes.uv && !RAWS.test(surfOf(src.name)) ? g.maps : null; let lut = null; const fur = (SURF[surfOf(src.name)] || {}).fur; if (fur) groom(o.geometry, rest, o.skeleton); if (maps) lut = this.lutFor(src.name); else this.recolor(o, src);
      const fire = surfOf(src.name) === 'flame'; o.material = makeMaterial(src, rest, { lite, time: this.time, sway: this.sway, fire: fire && this.firePal(), maps, lut, mesh: o, id: this.id, wear: this.wearU, gold: this.def.skin === 'gold' }); if (maps && this.def.skin === 'gold' && slotOf(src.name) !== 'face' && !/glass/.test(surfOf(src.name))) { o.material.metalnessMap = null; o.material.metalness = .85; }; o.castShadow = !fire; if (fire) hot = 1; o.receiveShadow = !lite; o.frustumCulled = false; this.mats.push(o.material);
      if (fur) { this.fur = coat(this, o, src, rest, { lite, shells: this.opts.shells, len: this.b.fur || .026, sway: this.sway, RIG, rig: rigOf(this.sway) }); this.mats.push(o.material); for (const q of this.fur.layers) { this.mats.push(q.material); extra.push([o.parent, q]); } }
    }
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
    const core = /^(hips|spine|chest|neck|head|clav|uarm|farm|hand|thigh|shin|foot|toe|f\d\d|eye|brow|mouth|lid|ring)/; this.chains = {};
    for (const k in this.bones) if (!core.test(k)) { const m = /^(.*?)(\d+)$/.exec(k); if (m) (this.chains[m[1]] = this.chains[m[1]] || [])[+m[2]] = k; }
    this.cs = Object.entries(this.chains).map(([n, ks]) => ({ n, ks, pts: null, parent: this.bones[ks[0]].parent.name.replace(/[.\s]/g, '') }));
    for (const c of this.cs) { c.len = c.ks.map((k, i) => { const nx = c.ks[i + 1]; return nx ? R[nx].p.distanceTo(R[k].p) : (i ? R[k].p.distanceTo(R[c.ks[i - 1]].p) : .1); }); c.rd = c.ks.map((k, i) => { const nx = c.ks[i + 1]; return nx ? d(k, nx).normalize() : new V3(0, 1, 0).applyQuaternion(R[k].q).normalize(); }); }
    if (hot) { this.fire = flameCard(this.time, this.firePal()); this.root.add(this.fire); this.mats.push(this.fire.material); this.fireL = this.bones.head.worldToLocal(this.body.localToWorld(new V3(0, 1.655, -.03))); { const e = this.bones.head.matrixWorld.elements; this.fireS = 1 / Math.hypot(e[0], e[1], e[2]); } }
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
    const nm = src.name; if (/void|flame|^eye$/.test(surfOf(nm)) || slotOf(nm) === 'face' && sk === 'remix') return; // skin and hair keep their colour in a recoloured suit
    const geo = o.geometry = o.geometry.clone(); (this.ownGeo = this.ownGeo || []).push(geo); const c = geo.attributes.color, n = c.count, out = new Float32Array(n * 3), k = new THREE.Color(), cache = new Map();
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
    if (hs > 0) { if (!this.hs || hs > this.hs) { this.hn = 0; if (hurt) this.struck(f, E && E.move, hs); } this.hn += df || (this.hn ? 0 : 1); c.dt = hurt && this.hn <= 3 ? df || 1 : .05 * df; c.cdt = .35 * df; }
    else { this.hn = 0; c.cdt = c.dt || .35 * df; } this.hs = hs;
    const g = f.grab, go = S === 'stand' && Math.abs(f.vx) > .5, tt = S === 'attack' ? f.mt : f.t; if (S !== this.ls || tt < this.ltt) this.epoch = (this.epoch || 0) + 1; this.ls = S; this.ltt = tt;
    c.key = this.epoch + S + (m ? m.id : '') + (f.guarding ? 'g' : '') + (go ? f.vx * f.facing > 0 ? 'w' : 'b' : '') + (f.bounced ? 'u' : '') + (f.hitFrozen ? 'z' : '') + (f.spinT > 0 ? 's' : '') + (g ? g.t < 15 ? 1 : g.t < 26 ? 2 : g.t < 36 ? 3 : 4 : '') + (f.lock ? Math.floor(f.lock.t / 6) % 3 : '') + (S === 'hit' && f.crumpled ? 'c' : '');
    c.hl = (S === 'attack' && m ? Math.min(1.5, m.su / 6) : p.hl || (S === 'juggle' && E && E.state === 'throwing' ? 2.5 : FADE[S]) || 2) + (go ? -.5 : 0);
    c.frozen = f.hitFrozen; c.air = (S === 'juggle' || S === 'splat') && !c.frozen; c.fall = S === 'juggle' ? f.bounced ? 1 : clamp((f.vy + 6) / 10, 0, 1) : 0; c.hurt = hurt; c.up = S === 'getup'; c.ko = f.koed;
    if (S === 'attack' || S === 'superlock') { // turned moves really turn now, they are no longer mirrored. Poses without a twist of their own get half a turn
      c.face = f.facing; if (f.drawFacing !== f.facing && !(m && m.flip)) { const A = m && [].concat(f.def.poses[m.anim] || [])[1]; if (Math.max(Math.abs(p.twist || 0), Math.abs(A && A.twist || 0)) < 90) c.spin = (c.spin || 0) + 180 * (S === 'attack' ? sm(0, m.su * .75, f.mt) : 1); }
    }
    if (hs > 0 && f.shakeT > 0) { c.x = f.x / 100 + (Math.floor(t) % 2 ? 1 : -1) * Math.min(.025, .008 + hs * .002) * clamp(1 - this.hn / f.shakeT, 0, 1); } else c.x = f.x / 100;
    c.lim = go || S === 'run' ? .34 : S === 'stand' ? .10 : S === 'attack' || S === 'superlock' ? .30 : S === 'getup' ? .14 : .25; c.stepN = S === 'getup' ? 5 : go || S === 'run' ? 6 : 8; c.slide = (S === 'hit' || S === 'block') && Math.abs(f.pushV) > 3 || S === 'dash';
    if (c.strike && m) { const A = f.def.poses[m.anim]; c.n1 = f.poseAhead(1); c.n2 = A && (A.tr || A[2]) ? c.n1 : f.poseAhead(3); } // moves with their own follow-through or key track bring their own lead
    c.tired = clamp(1 - f.hp / f.maxHp, 0, 1); c.low = f.hp < f.maxHp * .25;
    c.lp = E && !hurt && !p.twist && !/win|lose|intro|timeout/.test(S) ? clamp(Math.atan2(f.y - E.y, Math.max(60, Math.abs(E.x - f.x))) * 28.6, -18, 22) : 0; // his eyes follow a body in the air
  }
  // where he was hit decides where he goes
  struck(f, m, hs) {
    const K = (hs < 11 ? .6 : hs < 15 ? 1 : 1.35) * (this.b.react || 1) * (f.hitPose === 'hitHard' || f.hitPose === 'hitGut' ? .7 : 1), a = m && m.anim || '', A = m && f.opp && f.opp.def.poses[a], q = A && A[1], H = f.hitPose; let o;
    if (f.state === 'block') return this.impact({ cp: -8, pp: -4, ar: 9 }, hs < 9 ? 1 : 1.5); if (f.state === 'juggle' && f.jug > 0 && f.y < 466) { this.rotK = -16; return this.impact({ cp: 30, hp: 26, ar: 20 }, K); }
    if (/^(slam|astraight|ahkick|crush)$/.test(a)) o = { cp: 20, hp: 30, dy: 14, ar: 12 }; else if (/cupper|upper|hop/.test(a)) o = { hp: -38, cp: -18, dy: -5, ar: 30 };
    else if (H === 'hitLeg' || /sweep|short/.test(a)) { o = { cr: 14, pp: 8, dy: 8, sh: -25 }; } else if (H === 'hitLow' || H === 'hitGut') { o = { cp: 24, pp: -10, ar: 26 }; this.late = [2, { hp: 22 }, K]; }
    else if (q && (q.hf > .1 || q.hb > .1 || q.turn || q.vl || q.vr) || /roundhouse/.test(a)) { const s = q && Math.max(q.fl[0], q.fa[0]) >= Math.max(q.bl[0], q.ba[0]) ? 1 : -1; o = { hy: 46 * s, hr: 16 * s, hp: -6, cy: 22 * s, cr: 8 * s, ar: 24 }; }
    else o = { hp: -26, hy: -10, cp: -12, cy: -14, ar: 18 };
    this.impact(o, K);
  }
  // A planted foot owns its spot on the floor. When the body has moved too far, or the cycle lifts the foot, it takes a real step. Returns how high the foot is off the floor
  lock(side, tg, c, s, K) {
    const F = this.ft[side] || (this.ft[side] = { on: 0 }), E = this.ft[side === 'L' ? 'R' : 'L'], f = c.face * K, wx = c.x + (s.dx || 0) * .01 * c.face + f * tg.x, wz = K * tg.z, lifted = (side === 'L' ? s.ul : s.ur) > .5; let up = 0;
    if (!F.on) { F.on = 1; F.x = wx; F.z = wz; } if (c.slide && F.on === 1) { const q = Math.pow(.6, c.dt); F.x = wx + (F.x - wx) * q; F.z = wz + (F.z - wz) * q; }
    let dx = F.x - wx, dz = F.z - wz; const d = Math.hypot(dx, dz), lim = c.lim || .12;
    if (F.on === 1 && (lifted || d > lim && !(E && E.on === 2 && E.u < .6) || d > lim * 2.2)) { F.on = 2; F.u = 0; F.sx = F.x; F.sz = F.z; F.h = lifted ? 0 : Math.min(1, d / .1 + .4); }
    if (F.on === 2) { F.u = Math.min(1, F.u + c.dt / (c.stepN || 8)); const e = F.u * F.u * (3 - 2 * F.u); dx = (F.sx - wx) * (1 - e); dz = (F.sz - wz) * (1 - e); up = .06 * Math.sin(Math.PI * F.u) * F.h; F.x = wx + dx; F.z = wz + dz; if (F.u >= 1 && !lifted) F.on = 1; }
    tg.x += dx / f; tg.z += dz / K; return up / K;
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
    if (!this.ready) return; const src = p.src; c = Object.assign({}, c); c.cdt = c.dt; if (src) this.live(src, p, c);
    const S = this.s, T = { lean: p.lean, head: p.head, fa0: p.fa[0], fa1: p.fa[1], ba0: p.ba[0], ba1: p.ba[1], fl0: p.fl[0], fl1: p.fl[1], bl0: p.bl[0], bl1: p.bl[1], dy: p.dy || 0, dx: p.dx || 0, hf: p.hf || 0, hb: p.hb || 0, zf: p.zf || 0, zb: p.zb || 0, grip: c.grip == null ? (this.b.hands === 'fist' ? 1 : c.strike && !p.go ? 1 : this.b.hands === 'blade' ? .25 : .35) : c.grip, rot: p.rot || 0, tw: c.spin || 0, fit: p.fit == null ? 1 : clamp(+p.fit, 0, 1) };
    for (const k of KEYS) if (T[k] === undefined) T[k] = p[k] || 0; for (const l of ['fl', 'bl']) if (T[l + 0] > 15 || !c.grounded && !c.frozen) T[l + 1] = Math.min(T[l + 1], T[l + 0] + 1); // knees only bend one way (a planted leg may point its knee out to the side, its foot decides)
    for (const a of ['fa', 'ba']) { const d = T[a + 0] - T[a + 1]; if (d > 0 && d < 32) T[a + 1] = T[a + 0] - Math.max(0, d - 8) * 32 / 24; }    // an almost straight arm is straight, it never gives the wrong way
    if (!S || c.reset) { this.s = Object.assign({}, T); this.v = {}; this.of = {}; this.ov = {}; this.im = {}; this.ir = {}; this.ft = {}; for (const k of KEYS) this.v[k] = 0; this.cy = this.yaw = this.lastH = null; this.hOff = this.hVel = this.sink = this.br = this.lpS = this.hx = 0; this.sq = [p.sq || 0, 0]; this.sw = [0, 0, 0]; this.late = null; this.rotK = 0; this.ok = c.key; this.hl = 2; for (const q of this.cs) q.pts = null; }
    else if (c.key != null) this.ease(T, c);
    else if (c.dt) { // menus: a stable, critically damped chase
      const w = lerp(.16, .95, c.speed), dt = c.dt; for (const k of KEYS) { const ww = w * (/^[fb]a/.test(k) ? 1 : .85), x = TURN[k] ? wrap(S[k] - T[k]) : S[k] - T[k], e = Math.exp(-ww * dt), v = this.v[k], j = v + ww * x; S[k] = T[k] + (x + j * dt) * e; this.v[k] = (v - j * ww * dt) * e; }
    }
    const s = this.s, dt = c.dt, im = this.recoil(dt); if (this.late && (this.late[0] -= dt) <= 0) { this.impact(this.late[1], this.late[2]); this.late = null; } this.rotK *= Math.pow(.8, dt);
    if (c.face !== this.face) { // he turns round: the model is mirrored at once, so he starts from where he was facing and comes about. Loose cloth stays where it hangs
      this.face = c.face; this.ft = {}; for (const q of this.cs) if (q.pts) for (const a of q.pts) { a.p.x *= -1; a.o.x *= -1; } if (this.pc) this.pc.x *= -1; if (this.pv) this.pv.x *= -1;
      if (src && !c.hurt && !c.strike && !c.reset) { const q = this.yaw ? clamp(this.yaw[0] + this.yaw[1], 60, 150) : 85; this.of.tw = (this.of.tw || 0) - q; s.tw -= q; this.hl = Math.max(this.hl || 0, 2.2); }
    }
    this.rot = s.rot + this.rotK; const spin = s.tw, tip = s.tip, flatRot = Math.abs(wrap(this.rot)), fresh = this.hk !== c.key; this.hk = c.key;
    this.t += c.dt; this.time.value = this.t; const B = this.b, Rb = this.R, W = this.W, L = this.L;
    // --- how committed each limb is
    const ext = (a, b) => clamp(((Math.sin(a * D) + Math.sin(b * D)) / 2 - .58) / .36, 0, 1), eL = ext(s.fa0, s.fa1), eR = ext(s.ba0, s.ba1), kick = (a, b) => clamp(((a + b) / 2 - 48) / 42, 0, 1) * clamp((b + 20) / 60, 0, 1), kL = kick(s.fl0, s.fl1), kR = kick(s.bl0, s.bl1);
    const back = clamp(-Math.sin(s.ba0 * D) * .9, 0, 1), st = B.stiff ? .45 : 1, still = c.ko || c.strike ? 0 : c.key != null && !c.hurt ? 1 : .6, F = c.tired || 0; this.bp = (this.bp || 0) + dt * (.045 + .055 * F); this.brk = lerp(this.brk == null ? still : this.brk, still, 1 - Math.pow(.9, dt)); const br = Math.sin(this.bp) * this.brk * (1 + 2.2 * F);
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
    const lt = c.look != null ? c.look : c.strike && B.lookA ? B.lookA : B.look || 46; this.lk = this.lk == null || c.reset ? lt : lerp(this.lk, lt, 1 - Math.pow(.7, dt)); this.lpS += ((c.lp || 0) - this.lpS) * (1 - Math.pow(.85, dt));
    const sw = wrap(spin), spot = B.spot && Math.abs(sw) > 1 && c.key != null ? -clamp(sw, -75, 75) : 0; this.hx += (spot - this.hx) * (1 - Math.pow(.55, dt)); // in a spin he holds the foe, loses him, and whips round ahead of the body
    const look0 = lerp(chest - im.cy * .6, this.lk, .8), look1 = look0 + s.lk + this.hx + im.hy, look = c.hurt && !spin && look1 > 72 ? 72 + (look1 - 72) * .3 : look1, // his face never turns away from the picture
      hp = soft(lean0 + im.cp * .5 + s.head * 1.1 + im.hp - this.lpS + lag * .6 - br * .6 + (c.low && src.state === 'stand' ? 4 : 0), 48), RN = set('neck', lerp(chest, look, B.stub ? .6 : .5), lerp(lean, hp, .5), s.sd * .6), RD = set('head', look, hp, s.sd * .35 + im.hr);
    // --- positions down the trunk, hips at the origin
    const pos = { hips: new V3() }, step = (k, par, RR) => { pos[k] = Rb[k].p.clone().sub(Rb[par].p).applyQuaternion(RR).add(pos[par]); }; step('spine', 'hips', RH); step('chest', 'spine', RS); step('neck', 'chest', RC); step('head', 'neck', RN);
    const limb = (ang, z) => { const a = ang * D; return new V3(Math.sin(a) * Math.sqrt(1 - z * z), -Math.cos(a) * Math.sqrt(1 - z * z), z); };
    const arm = (side, a0, a1, e, sg, hk) => { // sg: -1 far arm, +1 near arm
      const cl = 'clav' + side, ua = 'uarm' + side, fo = 'farm' + side, ha = 'hand' + side; step(cl, 'chest', RC);
      const raise = clamp((a0 - 70) / 90, 0, 1), fw = e * .5, go = clamp(s.go, -1, 1); W[cl] = { R: RC.clone().multiply(q1.setFromAxisAngle(Y, (sg < 0 ? -1 : 1) * fw * 22 * D)).multiply(q2.setFromAxisAngle(Z, (sg < 0 ? 1 : -1) * (raise * 18 + br * .8) * D)) }; W[cl].q = W[cl].R.clone().multiply(Rb[cl].q); step(ua, cl, W[cl].R);
      const sz = pos[ua].z, zu = lerp(sg * (B.out || (B.stiff ? .34 : .30)) * (1 - .4 * raise), -sz * .9 / (L.uarm + L.farm), e), zf = lerp(-sg * (B.stiff ? .1 : .38) * clamp((a1 - 60) / 60, 0, 1), -sz * .9 / (L.uarm + L.farm), e);
      const u = limb(a0, clamp(lerp(zu, sg * .66, hk), -.9, .9)), f = limb(a1, clamp(lerp(zf, -sg * .74, hk), -.9, .9)); let n = new V3().crossVectors(u, f); const def = new V3().crossVectors(u, new V3(.35, .9, 0).normalize()), nl = n.length(); if (def.lengthSq() < 1e-4) def.set(0, 0, 1); def.normalize(); n = nl < 1e-4 ? def : n.normalize().lerp(def, 1 - sm(.08, .35, nl)); if (n.lengthSq() < 1e-5) n.copy(def); n.normalize();
      const H = this.hinge['arm' + side], fr = (k, dd) => { const a = frame(new Q4(), this.dir[k], H), b = frame(new Q4(), dd, n); return b.multiply(a.invert()); };
      const RU = fr(ua, u), RF = fr(fo, f), grip = go >= 0 ? s.grip * (1 - Math.max(go, sg < 0 ? s.pf : s.pb)) : lerp(s.grip, 1, -go), open = B.hands === 'open' ? 1 - grip : Math.max(0, go) * .7, tw = (e * 78) * (sg < 0 ? -1 : 1) * lerp(1, -.15, open); W[ua] = { R: RU, q: RU.clone().multiply(Rb[ua].q) };
      const RF2 = new Q4().setFromAxisAngle(f.clone().normalize(), tw * .5 * D).multiply(RF); W[fo] = { R: RF2, q: RF2.clone().multiply(Rb[fo].q) }; const bend = lerp(lerp(6, 0, e), lerp(18, 62, e), open), hn = n; const RW = new Q4().setFromAxisAngle(hn, bend * D).multiply(new Q4().setFromAxisAngle(f.clone().normalize(), tw * D)).multiply(RF); W[ha] = { R: RW, q: RW.clone().multiply(Rb[ha].q) };
      step(fo, ua, RU); step(ha, fo, RF2); this.fist(side, lerp(grip, sg < 0 ? 0 : 1, s.jn));
    };
    arm('L', s.fa0 + im.ar, s.fa1 + im.ar * 1.4, eL * clamp(1 - s.hf, 0, 1), -1, s.hf); arm('R', s.ba0 + im.ar * .8, s.ba1 + im.ar * 1.2, eR * clamp(1 - s.hb, 0, 1), 1, s.hb);
    // --- legs: aim by angle, then settle both feet on the floor
    const K = B.k * (c.scale || 1), rt = new Q4().setFromAxisAngle(Z, -(this.rot + tip) * D); if (s.rl) rt.multiply(new Q4().setFromAxisAngle(X, s.rl * D)); const rs = spin ? rt.clone().multiply(new Q4().setFromAxisAngle(Y, spin * D)) : rt, heels = {}; // minus: a negative rot falls backwards
    { const q = Math.min(1, dt), x = this.sq[0] - clamp(p.sq || 0, -.32, .2); this.sq[1] += (-.176 * x - .42 * this.sq[1]) * q; this.sq[0] += this.sq[1] * q; } const sqy = 1 + clamp(this.sq[0], -.36, .26), sqh = 1 / Math.sqrt(sqy); // squash keeps the volume and wobbles home
    const legs = {}; for (const [side, a0, a1, sg, k, z, w, ua0] of [['L', s.fl0, s.fl1, -1, kL, s.zf, s.wl, 76], ['R', s.bl0, s.bl1, 1, kR, s.zb, s.wr, 38]]) {
      const th = 'thigh' + side; step(th, 'hips', RH); const wide = (B.stiff ? .05 : .13) * (1 - k) + z, ta = B.stub ? tip * Math.cos(spin * D) * (1 - k) : 0, u = limb(a0 + ta, clamp(sg * wide, -.9, .9)), f = limb(a1 + ta + (sg < 0 ? im.sh : 0), clamp(sg * (wide * .9 + w), -.97, .97));
      legs[side] = { u, f, k, sg, a: pos[th].clone().addScaledVector(u, L.thigh).addScaledVector(f, L.shin), dir: ua0 - s.yw + (k < .5 ? side === 'L' ? s.pl : s.pr : 0), d0: ua0 - s.yw, pv: k < .5 ? side === 'L' ? s.pl : s.pr : 0 };
    }
    const low = (q, r) => q.clone().applyQuaternion(rs).y - r, fw = c.air ? 0 : s.fit, ground = (c.grounded || c.frozen) && fw > .5, free = this.legLen * .88 - s.dy * .01; let base;
    if (B.stub) { // the toy sits on its belly
      const a = (this.rot + tip) * D, cs = Math.cos(a), sn = Math.sin(a); base = Math.max(-Math.min(low(legs.L.a, this.ankleH), low(legs.R.a, this.ankleH)), Math.hypot(.335 * cs, .43 * sn) - .02 * cs, Math.abs(wrap(this.rot + tip)) > 45 ? .36 - low(pos.head, 0) : -9) - s.dy * .01;
    } else {
      base = Math.min(low(legs.L.a, this.ankleH), low(legs.R.a, this.ankleH)); if (flatRot > 20 || s.lean > 70) { const hc = new V3(0, .14, 0).applyQuaternion(RD).add(pos.head); base = Math.min(base, low(hc, .13)); for (const k of ['hips', 'chest', 'farmL', 'farmR', 'handL', 'handR']) base = Math.min(base, low(pos[k], k === 'hips' || k === 'chest' ? (B.thick || .15) : .075)); }
      base = -base - s.dy * .01;
    }
    const lie = lerp(free, .2, (c.fall || 0) * (1 - sm(0, .9, c.y)) * Math.min(1, Math.abs(Math.sin(this.rot * D)))); base = lerp(lie, base, fw);
    if (this.cy == null || !ground) this.cy = base; else this.cy += (base - this.cy) * (1 - Math.pow(.3, dt)); let hy = ground && B.stub ? Math.max(this.cy, base) : ground ? Math.min(this.cy, base + .05) : base;
    // the height of the hips never jumps: what is left of the old height when the state changes fades out like the limbs do
    if (c.key != null) { const H = c.y / K + hy; if (fresh && this.lastH != null) { this.hOff = clamp(this.lastH + (this.hVel || 0) - H, -.9, .9); } else if (!fresh) this.hOff *= Math.exp(-dt / (c.air || flatRot > 20 ? 1.5 : 2.2)); hy += this.hOff; this.hVel = this.lastH == null || !dt || fresh ? 0 : clamp(c.y / K + hy - this.lastH, -.12, .12) * .6; this.lastH = c.y / K + hy; }
    hy -= im.dy * .01;
    if (B.stub && ground) hy = Math.max(hy, base);
    // targets of the standing feet, and how far the hips must sink so that both legs can reach
    let need = 0; for (const side of ['L', 'R']) {
      const G = legs[side], tg = G.tg = G.a.clone(); G.plant = ground && flatRot < 8 && G.k < .5; if (!G.plant) { if (this.ft[side]) this.ft[side].on = 0; continue; }
      if (src || B.stub && c.key != null) { if (Math.abs(spin - (this.psp || 0)) > 4 * Math.max(.3, dt)) { if (this.ft[side]) this.ft[side].on = 0; G.up = 0; } else G.up = this.lock(side, tg, c, s, K); } else G.up = 0;
      if (B.stub) { G.a = tg; continue; }
      const trail = B.flat ? 0 : 34 * sm(.34, .6, -tg.x) * (G.up || (side === 'L' ? s.ul : s.ur) > .5 ? 0 : 1), heel = heels[side] = Math.max(trail, side === 'L' ? s.hl : s.hr, 0) * D, v = this.dir['foot' + side], sh = v.clone().applyQuaternion(yr(q1, G.d0)).sub(v.clone().applyQuaternion(q2.setFromAxisAngle(X, heel)).applyQuaternion(yr(q1, G.dir))); // the ball of the foot stays put while the ankle swings round it
      if (Math.abs(G.pv) > 60) { const l = Math.hypot(sh.x, sh.z); if (l > .06) { sh.x *= .06 / l; sh.z *= .06 / l; } } tg.x += sh.x; tg.z += sh.z;
      G.lift = Math.max(0, sh.y) + (G.up || 0) + (side === 'L' ? s.ul : s.ur) * .01; const fy = tg.y + hy - this.ankleH - G.lift; tg.y -= fy * (1 - sm(.14, .28, fy));
      const o = pos['thigh' + side], mx = (L.thigh + L.shin) * .9985, h = Math.hypot(tg.x - o.x, tg.z - o.z), dy = o.y - tg.y; if (fy < .2) need = Math.max(need, dy - Math.sqrt(Math.max(.01, mx * mx - h * h)));
    }
    this.psp = spin; if (!B.stub) { need = clamp(need, 0, .08); this.sink += (need - this.sink) * (need > this.sink ? 1 - Math.pow(.5, dt) : 1 - Math.pow(.8, dt)); hy -= this.sink; for (const side of ['L', 'R']) if (legs[side].plant) legs[side].tg.y += this.sink; }
    for (const side of ['L', 'R']) {
      const G = legs[side], th = 'thigh' + side, sh = 'shin' + side, fo = 'foot' + side, plant = G.plant, dir = G.dir; let { u, f } = G;
      if (B.stub) { // plush legs: one soft piece that swings from the hip and tucks up into the belly when the body sinks
        const d = G.a.clone().sub(pos[th]); let len = d.length() || 1e-4; d.multiplyScalar(1 / len); len *= 1 + .25 * G.k; if (ground) { const dy = d.clone().applyQuaternion(rs).y, H = low(pos[th], 0) + hy - lerp(this.ankleH, .21, Math.sqrt(Math.max(0, 1 - dy * dy))) - (side === 'L' ? s.ul : s.ur) * .01 - (G.up || 0); if (dy < -.05) len = clamp(H / -dy, .02, Math.max(len, .02)); }
        const Yw = yr(new Q4(), hips), R1 = new Q4().setFromUnitVectors(new V3(0, -1, 0), d).multiply(Yw); this.tuck[side] = d.clone().multiplyScalar(len - L.thigh - L.shin);
        for (const k of [th, sh]) W[k] = { R: R1, q: R1.clone().multiply(Rb[k].q) }; pos[th].add(this.tuck[side]); step(sh, th, R1); step(fo, sh, R1);
        const RT = R1.clone().slerp(Yw, plant ? 1 - sm(.05, .25, pos[fo].y + hy - this.ankleH) : 0); W[fo] = { R: RT, q: RT.clone().multiply(Rb[fo].q) }; continue;
      }
      if (plant) { // two-bone reach to the planted spot, the knee over the toes
        const o = pos[th], dv = G.tg.clone().sub(o); let dl = dv.length(); const mx = (L.thigh + L.shin) * .9985; if (dl > mx) { dv.multiplyScalar(mx / dl); dl = mx; } const ca = clamp((L.thigh ** 2 + dl ** 2 - L.shin ** 2) / (2 * L.thigh * dl), -1, 1), an = Math.acos(ca), dn = dv.clone().normalize(), ka = (G.d0 + 2 + G.pv * (B.knee || .7)) * D, pole = new V3(Math.sin(ka), .25, Math.cos(ka)); pole.addScaledVector(dn, -dn.dot(pole)).normalize();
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
    if (!B.stub && (flatRot > 8 || !ground || s.lean > 60)) { const at = c.y / K; let lo = 0; for (const [k, r] of [['toeL', .02], ['toeR', .02], ['footL', .06], ['footR', .06], ['shinL', .07], ['shinR', .07], ['handL', s.pf > .5 ? -1 : .05], ['handR', s.pb > .5 ? -1 : .05], ['farmL', .05], ['farmR', .05], ['hips', .14], ['chest', .15], ['head', .06]]) lo = Math.min(lo, low(pos[k], r) + hy + at); hy -= lo; }
    // palms on the floor, and joined hands
    for (const [side, k] of [['L', s.pf], ['R', s.pb]]) if (k > .02 && !B.stub) {
      const ha = 'hand' + side, h = pos[ha].clone().applyQuaternion(rs); h.y = .075 - hy - c.y / K; this.reach(side, h, k, rs, pos, W, step);
      const iv = rs.clone().invert(), F = pos[ha].clone().applyQuaternion(rs).setY(0), dn = new V3(0, -1, 0).applyQuaternion(iv); if (F.lengthSq() < .01) F.set(1, 0, 0); F.normalize().applyQuaternion(iv);
      if (Rb['f20' + side]) { const d0 = Rb['f20' + side].p.clone().sub(Rb[ha].p), RW = frame(new Q4(), F, dn).multiply(frame(new Q4(), d0, this.palm && this.palm[side] || Z).invert()); W[ha] = { R: RW, q: W[ha].q.clone().slerp(RW.clone().multiply(Rb[ha].q), sm(.3, 1, k)) }; }
    }
    if (s.jn > .02) for (const side of ['L', 'R']) { const h = new V3(.34, 1.45 - hy * K, side === 'L' ? -.035 : .045).multiplyScalar(1 / K); this.reach(side, h, s.jn, rs, pos, W, step); }
    // --- write bones
    const wq = {}; for (const k in W) wq[k] = W[k].q; const par = k => { let b = this.bones[k].parent; return b && b.isBone ? b.name.replace(/[.\s]/g, '') : null; };
    for (const k in W) { const b = this.bones[k], pk = par(k); if (pk && wq[pk]) b.quaternion.copy(wq[pk]).invert().multiply(wq[k]); else if (!pk) b.quaternion.copy(this.armQ(b)).invert().multiply(wq[k]); }
    if (B.stub) for (const side of ['L', 'R']) { const k = 'thigh' + side; this.bones[k].position.copy(Rb[k].lp).add(this.tuck[side].clone().applyQuaternion(wq.hips.clone().invert())); }
    for (const side of ['L', 'R']) { const t = this.bones['toe' + side], r = Rb['toe' + side]; if (!t) continue; if (heels[side]) t.quaternion.copy(W['foot' + side].q).invert().multiply(W['foot' + side].R.clone().multiply(new Q4().setFromAxisAngle(X, -heels[side])).multiply(r.q)); else t.quaternion.copy(r.lq); } // the toes stay flat under a lifted heel
    // --- place
    this.body.scale.set(c.face * K * sqh, K * sqy, K * sqh); this.sc.position.copy(Rb.hips.p).negate(); this.pivot(rs, hy); this.root.position.set(c.x + (s.dx || 0) * .01 * c.face, c.y, c.z || 0);
    this.expr(c.expr, blinkOf(this, c)); this.springs(c, K); if (this.bare) wear(this, src, c); if (this.eyeU) gaze(this, src, c); if (this.fire) this.burn(); if (this.fur) this.fur.step(c.key == null || window.G3 && G3.cine > 0, K);
    const fl = c.flash || 0; if (fl !== this.flash || c.glow !== this.glow) { this.flash = fl; this.glow = c.glow || 0; for (const m of this.mats) { const u = m.userData.u; if (u) { u.uFlash.value.w = fl; u.uGlow.value = this.glow; if (c.glowC) u.uRimC.value.set(c.glowC); } } }
    this.root.visible = c.alpha == null || c.alpha > .4;
  }
  // the soft toy: head and belly arrive a moment after the body that carries them
  softLag(c, s) { const w = this.sw, x = c.x * c.face + s.dx * .01, v = this.px == null || Math.abs(x - this.px) > .8 ? 0 : x - this.px; this.px = x; if (!c.dt) return w[0]; const dv = clamp(v - w[2], -.06, .06); w[2] = v; w[1] -= dv * 60; for (let i = Math.ceil(c.dt); i > 0; i--) { w[1] += -.10 * w[0] - .20 * w[1]; w[0] = clamp(w[0] + w[1], -12, 12); } return w[0]; }
  pivot(rt, hy) { const b = this.body, h = this.R.hips.p; this.sc.position.set(-h.x, -h.y, -h.z).applyQuaternion(rt); this.sc.quaternion.copy(rt); b.position.set(0, hy * b.scale.y, 0); }
  armQ(b) { const q = new Q4(); let p = b.parent; const st = []; while (p && p !== this.sc) { st.push(p); p = p.parent; } while (st.length) q.multiply(st.pop().quaternion); return q; }
  fist(side, g) {
    if (this.grip === undefined) this.grip = {}; if (Math.abs((this.grip[side] ?? -1) - g) < .004) return; this.grip[side] = g; const sg = side === 'L' ? 1 : -1;
    // curl about the knuckle line, found once from the finger layout
    const R = this.R, a = R['f10' + side], b = R['f40' + side]; if (!a) return; const kn = a.p.clone().sub(b.p).normalize();
    for (let f = 0; f < 5; f++) for (let j = 0; j < 3; j++) { const k = 'f' + f + j + side, o = this.bones[k], r = R[k]; if (!o) continue; let ax = kn.clone(), an; if (f === 0) { const nx = R['f0' + Math.min(j + 1, 2) + side], dir = new V3(0, 1, 0).applyQuaternion(r.q); ax = new V3().crossVectors(dir, b.p.clone().sub(r.p).normalize()).normalize(); an = [18, 34, 38][j] * g; } else an = [72, 92, 58][j] * g * (f === 1 && this.b.hands === 'blade' ? .9 : 1);
      // decide the curl direction from the palm side: fingers fold toward the thumb side of the hand
      const palm = this.palm || (this.palm = {}); if (!palm[side]) { const w = R['hand' + side].p, m = a.p.clone().add(b.p).multiplyScalar(.5).sub(w).normalize(), nrm = new V3().crossVectors(kn, m), th = R['f02' + side].p.clone().sub(a.p); palm[side] = nrm.dot(th) > 0 ? nrm : nrm.negate(); }
      if (f) { const dir = new V3(0, 1, 0).applyQuaternion(r.q), t = new V3().crossVectors(ax, dir); if (t.dot(palm[side]) < 0) ax.negate(); }
      const par = R[o.parent.name.replace(/[.\s]/g, '')].q, loc = ax.applyQuaternion(par.clone().invert()); o.quaternion.setFromAxisAngle(loc, an * D).multiply(r.lq); }
  }
  burn() { // keep the sheet of fire on the head and trail it behind the movement
    const u = this.fire.userData.u, b = this.bones.head; b.updateWorldMatrix(true, false); const p = this.fireP = (this.fireP || new V3()).copy(this.fireL).applyMatrix4(b.matrixWorld), e = b.matrixWorld.elements; u.uC.value.copy(p); u.uK.value = Math.hypot(e[0], e[1], e[2]) * this.fireS; u.uGlow.value = this.glow;
    if (this.fq) { const dx = clamp((this.fq.x - p.x) * 5, -.5, .5), dy = clamp((this.fq.y - p.y) * 3, -.3, .3); u.uLean.value.x += (dx - u.uLean.value.x) * .2; u.uLean.value.y += (dy - u.uLean.value.y) * .2; } this.fq = (this.fq || new V3()).copy(p);
  }
  expr(e, blink) {
    const m = { normal: [.9, 5], angry: [.72, 15], strain: [.5, 8], hurt: [.35, -12], ko: [.12, 0], happy: [.45, -8] }[e] || [1, 0], k = blink ? .08 : m[0]; this.ex = this.ex || [1, 0]; this.ex[0] += (k - this.ex[0]) * .45; this.ex[1] += (m[1] - this.ex[1]) * .3;
    for (const s of ['L', 'R']) { const b = this.bones['eye' + s + '0'], sg = s === 'L' ? 1 : -1, lid = this.bones['lid' + s + '0'];
      if (lid) { const r = this.R['lid' + s + '0']; lid.quaternion.copy(r.lq).multiply(new Q4().setFromAxisAngle(X.clone().applyAxisAngle(Y, sg * (this.b.lidYaw || 0) * D).applyQuaternion(r.q.clone().invert()), (1 - this.ex[0]) * (this.b.lid || 62) * D)); } // eyelids close over the eye, which then keeps its shape
       if (b) { b.scale.set(1, 1, 1); if (!lid) b.scale[this.eyeAxis || 'y'] = this.ex[0]; b.quaternion.copy(this.R['eye' + s + '0'].lq).multiply(new Q4().setFromAxisAngle(Z, 0)); } const w = this.bones['brow' + s + '0']; if (w) { const r = this.R['brow' + s + '0']; w.quaternion.copy(new Q4().setFromAxisAngle(Z, sg * this.ex[1] * 1.6 * D)).premultiply(r.lq); } }
    const mo = this.bones.mouth0; if (mo) mo.scale.setScalar(e === 'happy' ? 1.25 : e === 'hurt' || e === 'ko' ? .8 : 1);
  }
  springs(c, K) {
    if (!c.dt && this.cs.length && this.cs[0].pts) { /* hitstop: hold */ }
    this.root.updateMatrixWorld(true); const face = c.face, tw = new V3(), q = new Q4(), q2 = new Q4(), m = new V3();
    const wpos = (b, o) => { b.getWorldPosition(o); o.x *= face; return o; }; const rq = (b, o) => { // world rotation without the mirror
      const ch = []; let p = b; o.identity(); while (p && p !== this.body) { ch.push(p); p = p.parent; } while (ch.length) o.multiply(ch.pop().quaternion); return o; };
    const col = []; for (const k of ['hips', 'spine', 'chest', 'shinL', 'shinR', 'thighL', 'thighR']) { const b = this.bones[k]; if (b) { const o = wpos(b, new V3()); col.push([o, (k === 'hips' || k === 'spine' || k === 'chest' ? .15 : .1) * K]); } } for (const s of ['L', 'R']) { const a = wpos(this.bones['thigh' + s], new V3()), b = wpos(this.bones['shin' + s], new V3()); col.push([a.lerp(b, .5), .105 * K]); }
    const wind = Math.sin(this.t * .031) * .5 + .5 + Math.sin(this.t * .083) * .25, n0 = Math.floor(this.cd = (this.cd || 0) + Math.min(4, c.cdt == null ? c.dt : c.cdt)), sub = Math.min(3, n0); this.cd -= n0; const mv = this.pv ? c.x * face - this.pv.x : 0; this.pv = { x: c.x * face }; if (Math.abs(mv) > .8) for (const q3 of this.cs) q3.pts = null;
    for (const ch of this.cs) {
      const pb = this.bones[ch.parent], P = (/^(tail|fin|ear|antenna|ring)/.test(ch.n)) ? { st: .22, g: .0006, d: .8 } : /^(cape|skirt|tab)/.test(ch.n) ? { st: .045, g: .0042, d: .88 } : { st: .03, g: .0045, d: .9 }; rq(pb, q); const pr = this.R[ch.parent].q.clone().invert(), root = this.bones[ch.ks[0]]; const o = wpos(root, new V3());
      const delta = q.clone().multiply(pr); // how far the parent has turned from rest
      if (this.s.tl && /^tail\d*$/.test(ch.n)) { delta.multiply(new Q4().setFromAxisAngle(X, this.s.tl * D)); P.st = .22 + .4 * Math.min(1, Math.abs(this.s.tl) / 40); } // a tail that is meant to strike gets there on time
      if (!ch.pts) { ch.pts = []; let a = o.clone(); ch.ks.forEach((k, i) => { a = a.clone().addScaledVector(m.copy(ch.rd[i]).applyQuaternion(delta), ch.len[i] * K); ch.pts.push({ p: a.clone(), o: a.clone() }); }); }
      for (let s = 0; s < sub; s++) { let a = o; ch.pts.forEach((pt, i) => { const v = pt.p.clone().sub(pt.o).multiplyScalar(P.d); if (v.length() > .2) v.setLength(.2); pt.o.copy(pt.p); pt.p.add(v); pt.p.y -= P.g; pt.p.x -= wind * .0007 * (i + 1); const tg = m.copy(ch.rd[i]).applyQuaternion(delta).multiplyScalar(ch.len[i] * K).add(a); pt.p.lerp(tg, P.st * (i ? 1 : 2.2));
          for (const [cc, r] of col) { tw.copy(pt.p).sub(cc); const l = tw.length(); if (l < r + .03) pt.p.copy(cc).addScaledVector(tw.normalize(), r + .03); } if (pt.p.y < .03) pt.p.y = .03; tw.copy(pt.p).sub(a).setLength(ch.len[i] * K); pt.p.copy(a).add(tw); a = pt.p; }); }
      let a = o, pq = q.clone(), acc = delta.clone(); ch.ks.forEach((k, i) => { const b = this.bones[k], r = this.R[k], want = tw.copy(ch.pts[i].p).sub(a).normalize(), cur = ch.rd[i].clone().applyQuaternion(acc); q2.setFromUnitVectors(cur, want); acc = q2.clone().multiply(acc); const w = acc.clone().multiply(r.q); b.quaternion.copy(pq.clone().invert().multiply(w)); pq = w; a = ch.pts[i].p; });
    }
    const sw = this.sway.value; if (this.bones.chest) { const o = wpos(this.bones.chest, new V3()); if (this.pc) { m.copy(this.pc).sub(o).clampLength(0, .12); sw.lerp(m.multiplyScalar(14), .25); } this.pc = o; sw.applyQuaternion(rq(this.bones.chest, q).invert().premultiply(this.R.chest.q)); }
  }
  dispose() {
    this.dead = true; this.root.removeFromParent(); for (const m of this.mats || []) m.dispose();
    this.root.traverse(o => { if (o.skeleton) o.skeleton.dispose(); }); for (const g of this.ownGeo || []) g.dispose(); // bone textures and skin colours belong to this copy only
  }
}
