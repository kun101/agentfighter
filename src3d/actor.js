// A 3D fighter. The fight logic still speaks in 2D limb angles; this turns them into a full 3D performance: the torso coils and
// uncoils into strikes, the hips follow, feet stay planted, and cloth, tails and hair hang off spring chains.
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { data, gltf, texture } from './assets.js';
import { makeMaterial, skinLut, slotOf, surfOf, SURF, FIRE, flameCard } from './materials.js';

const V3 = THREE.Vector3, Q4 = THREE.Quaternion, D = Math.PI / 180, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
const MODELS = new Map(), INFO = new WeakMap();
// the baked surface of a fighter: base colour, tangent normal, and occlusion / roughness / metal. Half size on weak devices
async function skinMaps(id) {
  await data(id); const d = window.A3D[id + '_tex']; if (!d) return null; const o = { maxW: quality.texW || 0, aniso: 4, up: false }, w = 'image/webp';
  const [c, n, r] = await Promise.all([texture(d.c, w, { ...o, srgb: true }), texture(d.n, w, o), texture(d.o, w, o)]); return { c, n, o: r };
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
export const BUILD = {
  claude: { k: 1.02, chest: 50, hands: 'open' }, gpt: { k: 1.02, chest: 38, hands: 'fist', look: 44 }, gemini: { k: 1.2, chest: 62, hands: 'fist', look: 34 }, grok: { k: 1.04, chest: 46, hands: 'fist', look: 30 }, deepseek: { k: 1.08, chest: 40, out: .62, hands: 'fist', look: 52 }, muse: { k: 1.12, chest: 26, hands: 'fist', stiff: 1, stub: 1, fur: .040, face: [0, 1.239, .01], lean: .7, look: 24 },
};
const RAWS = /^(glow|flame|void|crystal|holo|fur|plush)$/;
const KEYS = ['lean', 'head', 'fa0', 'fa1', 'ba0', 'ba1', 'fl0', 'fl1', 'bl0', 'bl1', 'dy', 'dx', 'hf', 'hb', 'zf', 'zb', 'grip'];

export class Actor3D {
  constructor(def, opts = {}) {
    this.def = def; this.id = (def.base || def).id; this.b = Object.assign({ k: 1, chest: 45, hands: 'fist' }, BUILD[this.id]); this.opts = opts;
    this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.ready = false; this.s = null; this.v = {}; this.rot = 0; this.jolt = new V3(); this.joltV = new V3(); this.face = 1; this.t = Math.random() * 100;
    this.sway = { value: new V3() }; this.time = { value: Math.random() * 500 }; this.flash = 0; this.glow = 0;
    const g = modelReady(this.id); if (g) this.attach(g); else model(this.id).then(m => this.attach(m)).catch(e => console.error('[3D]', e));
  }
  attach(g) {
    if (this.dead) return; this.body.updateWorldMatrix(true, false);
    const sc = clone(g.scene); this.body.add(sc); this.bones = {}; this.meshes = []; this.mats = []; const lite = this.opts.lite;
    sc.traverse(o => { if (o.isBone) this.bones[o.name.replace(/[.\s]/g, '')] = o; if (o.isSkinnedMesh) this.meshes.push(o); });
    const extra = []; let hot = 0;
    for (const o of this.meshes) {
      const info = INFO.get(o.geometry), src = Object.assign({}, info.src, { color: info.src.color.clone() }), rest = info.rest, maps = g.maps && o.geometry.attributes.uv && !RAWS.test(surfOf(src.name)) ? g.maps : null; let lut = null; if (maps) lut = this.lutFor(src.name); else this.recolor(o, src);
      const fire = surfOf(src.name) === 'flame'; o.material = makeMaterial(src, rest, { lite, time: this.time, sway: this.sway, fire: fire && this.firePal(), maps, lut }); if (maps && this.def.skin === 'gold' && slotOf(src.name) !== 'face' && !/glass/.test(surfOf(src.name))) { o.material.metalnessMap = null; o.material.metalness = .85; }; o.castShadow = !fire; if (fire) hot = 1; o.receiveShadow = !lite; o.frustumCulled = false; this.mats.push(o.material);
      if (SURF[surfOf(src.name)] && SURF[surfOf(src.name)].fur) {
        const n = this.opts.shells || (lite ? 7 : 16), len = this.b.fur || .026;
        for (let i = 1; i <= n; i++) { const q = new THREE.SkinnedMesh(o.geometry, makeMaterial(src, rest, { lite, shell: i / n, furLen: len, face: this.b.face, sway: this.sway })); q.bind(o.skeleton, o.bindMatrix); q.frustumCulled = false; q.castShadow = false; q.receiveShadow = false; this.mats.push(q.material); extra.push([o.parent, q]); }
      }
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
    this.ready = true; this.sc = sc; this.W = {};
  }
  firePal() { // the blaze follows the skin too
    const S = window.SKIN && window.SKIN[this.def.skin]; if (!S || !S.fn) return FIRE;
    return FIRE.map(x => { const h = {}; new THREE.Color(x).getHSL(h, THREE.SRGBColorSpace); const r = S.fn(h.h * 360, h.s, h.l, this.id); return new THREE.Color().setHSL(((r[0] % 360) + 360) % 360 / 360, clamp(r[1], 0, 1), clamp(r[2], .2, .8), THREE.SRGBColorSpace); });
  }
  lutFor(nm) { const sk = this.def.skin, fn = window.SKIN && window.SKIN[sk] && window.SKIN[sk].fn; if (!fn || slotOf(nm) === 'face' && sk === 'remix') return null; return skinLut(sk + this.id, (h, s, l) => fn(h, s, l, this.id)); }
  // a skin rewrites the finished colours (material x painted vertex colour) once, on load
  recolor(o, src) {
    const sk = this.def.skin, fn = window.SKIN && window.SKIN[sk] && window.SKIN[sk].fn; if (!fn) return;
    const nm = src.name; if (/void|flame/.test(surfOf(nm)) || slotOf(nm) === 'face' && sk === 'remix') return; // skin and hair keep their colour in a recoloured suit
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
  hit(dir, power) { this.joltV.x += dir * power; this.joltV.y += (Math.random() - .5) * power; this.joltV.z += (Math.random() - .5) * power * .6; }

  // p: 2D pose, c: { dt frames, speed 0..1 (1 = snap), face, x, y (metres), grounded, strike, expr, t }
  update(p, c) {
    if (!this.ready) return;
    const S = this.s, T = { lean: p.lean, head: p.head, fa0: p.fa[0], fa1: p.fa[1], ba0: p.ba[0], ba1: p.ba[1], fl0: p.fl[0], fl1: p.fl[1], bl0: p.bl[0], bl1: p.bl[1], dy: p.dy || 0, dx: p.dx || 0, hf: p.hf || 0, hb: p.hb || 0, zf: p.zf || 0, zb: p.zb || 0, grip: c.grip == null ? (this.b.hands === 'fist' ? 1 : c.strike ? 1 : this.b.hands === 'blade' ? .25 : .35) : c.grip };
    if (!S || c.reset) { this.s = Object.assign({}, T); this.v = {}; for (const k of KEYS) this.v[k] = 0; this.rot = p.rot || 0; this.cy = null; for (const q of this.cs) q.pts = null; }
    else { // critically damped follow, slightly springy so limbs carry through
      const w = lerp(.16, .95, c.speed), dt = c.dt; 
      for (const k of KEYS) { if (!dt) break; const x = S[k] - T[k], ww = w * (k[0] === 'f' && k[1] === 'a' || k[0] === 'b' && k[1] === 'a' ? 1 : .85), z = 2 * ww * .86; let v = this.v[k]; v += (-ww * ww * x - z * v) * dt; v *= 1; S[k] += v * dt; this.v[k] = v; }
    }
    this.rot = p.rot || 0;
    const s = this.s, J = this.jolt, JV = this.joltV; for (let i = 0; i < c.dt; i++) { JV.addScaledVector(J, -.09).multiplyScalar(.84); J.add(JV); }
    if (c.face !== this.face) { this.face = c.face; for (const q of this.cs) q.pts = null; }
    this.t += c.dt; this.time.value = this.t; const B = this.b, Rb = this.R, W = this.W, L = this.L;
    // --- how committed each limb is
    const ext = (a, b) => clamp(((Math.sin(a * D) + Math.sin(b * D)) / 2 - .58) / .36, 0, 1), eL = ext(s.fa0, s.fa1), eR = ext(s.ba0, s.ba1), kick = (a, b) => clamp(((a + b) / 2 - 48) / 42, 0, 1) * clamp((b + 20) / 60, 0, 1), kL = kick(s.fl0, s.fl1), kR = kick(s.bl0, s.bl1);
    const back = clamp(-Math.sin(s.ba0 * D) * .9, 0, 1), st = B.stiff ? .45 : 1, br = Math.sin(this.t * .05) ;
    const tL = eL + s.hf * 1.5, tR = eR + s.hb * 1.1; let chest = 90 - B.chest - (tL * 24 - tR * 62 + back * 14) * st + kL * 14 - kR * -34 + J.y * 30, hips = 90 - B.chest * .8 - (tL * 8 - tR * 34) * st - kL * 26 * st + kR * 46;
    if (c.yaw != null) { chest = lerp(chest, 90 - c.yaw, c.yawK == null ? 1 : c.yawK); hips = lerp(hips, 90 - c.yaw, c.yawK == null ? 1 : c.yawK); }
    const q1 = new Q4(), q2 = new Q4(), zr = (q, a) => q.setFromAxisAngle(Z, -a * D), yr = (q, a) => q.setFromAxisAngle(Y, a * D);
    const lean = s.lean * (B.lean || 1) + J.x * 26, set = (k, yaw, pitch, roll = 0) => { const q = zr(new Q4(), pitch).multiply(yr(q1, yaw)); if (roll) q.multiply(q2.setFromAxisAngle(Z, roll * D)); W[k] = { R: q.clone(), q: q.clone().multiply(Rb[k].q) }; return W[k].R; };
    const RH = set('hips', hips, lean * .42 + kL * 4, c.grounded ? 0 : 0), RS = set('spine', lerp(hips, chest, .45), lean * .72 + br * .5), RC = set('chest', chest, lean + br * 1.1, (eR - eL) * 4);
    const look = lerp(chest, c.look == null ? (B.look || 46) : c.look, .8), hp = s.lean * (B.lean || 1) + s.head * 1.1 + J.x * 40, RN = set('neck', lerp(chest, look, .5), lerp(lean, hp, .5)), RD = set('head', look, hp, J.z * 30);
    // --- positions down the trunk, hips at the origin
    const pos = { hips: new V3() }, step = (k, par, RR) => { pos[k] = Rb[k].p.clone().sub(Rb[par].p).applyQuaternion(RR).add(pos[par]); }; step('spine', 'hips', RH); step('chest', 'spine', RS); step('neck', 'chest', RC); step('head', 'neck', RN);
    const limb = (ang, z) => { const a = ang * D; return new V3(Math.sin(a) * Math.sqrt(1 - z * z), -Math.cos(a) * Math.sqrt(1 - z * z), z); };
    const arm = (side, a0, a1, e, sg, hk) => { // sg: -1 far arm, +1 near arm
      const cl = 'clav' + side, ua = 'uarm' + side, fo = 'farm' + side, ha = 'hand' + side; step(cl, 'chest', RC);
      const raise = clamp((a0 - 70) / 90, 0, 1), fw = e * .5; W[cl] = { R: RC.clone().multiply(q1.setFromAxisAngle(Y, (sg < 0 ? -1 : 1) * fw * 22 * D)).multiply(q2.setFromAxisAngle(Z, (sg < 0 ? 1 : -1) * raise * 18 * D)) }; W[cl].q = W[cl].R.clone().multiply(Rb[cl].q); step(ua, cl, W[cl].R);
      const sz = pos[ua].z, zu = lerp(sg * (B.out || (B.stiff ? .34 : .30)) * (1 - .4 * raise), -sz * .9 / (L.uarm + L.farm), e), zf = lerp(-sg * (B.stiff ? .1 : .38) * clamp((a1 - 60) / 60, 0, 1), -sz * .9 / (L.uarm + L.farm), e);
      const u = limb(a0, clamp(lerp(zu, sg * .66, hk), -.9, .9)), f = limb(a1, clamp(lerp(zf, -sg * .74, hk), -.9, .9)); let n = new V3().crossVectors(u, f); const def = new V3().crossVectors(u, new V3(.35, .9, 0).normalize()), nl = n.length(); if (def.lengthSq() < 1e-4) def.set(0, 0, 1); def.normalize(); n = nl < 1e-4 ? def : n.normalize().lerp(def, 1 - sm(.08, .35, nl)); if (n.lengthSq() < 1e-5) n.copy(def); n.normalize();
      const H = this.hinge['arm' + side], fr = (k, dd) => { const a = frame(new Q4(), this.dir[k], H), b = frame(new Q4(), dd, n); return b.multiply(a.invert()); };
      const RU = fr(ua, u), RF = fr(fo, f), tw = (e * 78) * (sg < 0 ? -1 : 1) * (B.hands === 'open' ? -.15 : 1); W[ua] = { R: RU, q: RU.clone().multiply(Rb[ua].q) };
      const RF2 = new Q4().setFromAxisAngle(f.clone().normalize(), tw * .5 * D).multiply(RF); W[fo] = { R: RF2, q: RF2.clone().multiply(Rb[fo].q) }; const bend = B.hands === 'open' ? lerp(18, 62, e) : lerp(6, 0, e), hn = n; const RW = new Q4().setFromAxisAngle(hn, bend * D).multiply(new Q4().setFromAxisAngle(f.clone().normalize(), tw * D)).multiply(RF); W[ha] = { R: RW, q: RW.clone().multiply(Rb[ha].q) };
      step(fo, ua, RU); step(ha, fo, RF2); this.fist(side, s.grip);
    };
    arm('L', s.fa0, s.fa1, eL * (1 - s.hf), -1, s.hf); arm('R', s.ba0, s.ba1, eR * (1 - s.hb), 1, s.hb);
    // --- legs: aim by angle, then settle both feet on the floor
    const legs = {}; for (const [side, a0, a1, sg, k, z] of [['L', s.fl0, s.fl1, -1, kL, s.zf], ['R', s.bl0, s.bl1, 1, kR, s.zb]]) { const th = 'thigh' + side; step(th, 'hips', RH); const wide = (B.stiff ? .05 : .13) * (1 - k) + z; const u = limb(a0, clamp(sg * wide, -.9, .9)), f = limb(a1, clamp(sg * wide * .9, -.9, .9)); legs[side] = { u, f, k, sg, a: pos[th].clone().addScaledVector(u, L.thigh).addScaledVector(f, L.shin) }; }
    const rt = new Q4().setFromAxisAngle(Z, this.rot * D), low = (q, r) => q.clone().applyQuaternion(rt).y - r; let base;
    if (p.fit) {
      base = Math.min(low(legs.L.a, this.ankleH), low(legs.R.a, this.ankleH));
      if (Math.abs(this.rot) > 20) for (const k of ['hips', 'chest', 'head', 'farmL', 'farmR', 'handL', 'handR']) base = Math.min(base, low(pos[k], k === 'hips' || k === 'chest' ? (B.thick || .15) : k === 'head' ? .13 : .06));
      base = -base + s.dy * -.01;
    } else base = this.legLen * .88 - s.dy * .01;
    if (this.cy == null || !c.grounded || c.reset) this.cy = base; else this.cy += (base - this.cy) * (1 - Math.pow(.55, c.dt));
    const hy = p.fit ? Math.min(this.cy, base + .05) : base;
    for (const side of ['L', 'R']) {
      const G = legs[side], th = 'thigh' + side, sh = 'shin' + side, fo = 'foot' + side; let { u, f } = G; const plant = c.grounded && p.fit && Math.abs(this.rot) < 8 && G.k < .5;
      if (B.stub) { // plush legs: one soft piece that swings from the hip and tucks up into the belly when the body sinks
        const d = G.a.clone().sub(pos[th]), len = d.length() || 1e-4; d.multiplyScalar(1 / len); const Yw = yr(new Q4(), hips), R1 = new Q4().setFromUnitVectors(new V3(0, -1, 0), d).multiply(Yw); this.tuck[side] = d.clone().multiplyScalar(len - L.thigh - L.shin);
        for (const k of [th, sh]) W[k] = { R: R1, q: R1.clone().multiply(Rb[k].q) }; pos[th].add(this.tuck[side]); step(sh, th, R1); step(fo, sh, R1);
        const RT = R1.clone().slerp(Yw, plant ? 1 - sm(.05, .25, pos[fo].y + hy - this.ankleH) : 0); W[fo] = { R: RT, q: RT.clone().multiply(Rb[fo].q) }; continue;
      }
      if (plant) { // two-bone reach to the planted spot
        const tg = G.a.clone(), fy = tg.y + hy - this.ankleH; if (fy < .24) { tg.y -= fy * (1 - sm(.12, .24, fy)); const o = pos[th], dv = tg.clone().sub(o); let dl = dv.length(); const mx = (L.thigh + L.shin) * .9985; if (dl > mx) { dv.multiplyScalar(mx / dl); dl = mx; } const ca = clamp((L.thigh ** 2 + dl ** 2 - L.shin ** 2) / (2 * L.thigh * dl), -1, 1), an = Math.acos(ca), dn = dv.clone().normalize(), pole = new V3(Math.sin((side === 'L' ? 78 : 40) * D), .25, Math.cos((side === 'L' ? 78 : 40) * D)).addScaledVector(dn, -dn.dot(new V3(Math.sin((side === 'L' ? 78 : 40) * D), .25, Math.cos((side === 'L' ? 78 : 40) * D)))).normalize(); u = dn.clone().multiplyScalar(Math.cos(an)).addScaledVector(pole, Math.sin(an)).normalize(); f = o.clone().add(dv).sub(o.clone().addScaledVector(u, L.thigh)).normalize(); }
      }
      let n = new V3().crossVectors(f, u); const dir = side === 'L' ? 76 : 38, fwd = new V3(Math.sin(dir * D), 0, Math.cos(dir * D)), dflt = new V3().crossVectors(f, fwd).normalize().negate().multiplyScalar(-1); const kn = new V3().crossVectors(fwd, new V3(0, 1, 0)).normalize().negate(); const nl = n.length(); n = nl < .02 ? kn : n.normalize().lerp(kn, 1 - sm(.03, .22, nl)); n.normalize();
      const H = this.hinge['leg' + side].clone(), fr = (k, dd) => { const a = frame(new Q4(), this.dir[k], H), b = frame(new Q4(), dd, n); return b.multiply(a.invert()); };
      const RU = fr(th, u), RF = fr(sh, f); W[th] = { R: RU, q: RU.clone().multiply(Rb[th].q) }; W[sh] = { R: RF, q: RF.clone().multiply(Rb[sh].q) }; step(sh, th, RU); step(fo, sh, RF);
      // foot: flat when planted, otherwise trailing the shin; kicks drive the heel/ball through
      const flat = yr(new Q4(), dir), hang = RF.clone().multiply(q1.setFromAxisAngle(X, (G.k > .4 ? 10 : 24) * D)), h = pos[fo].y + hy - this.ankleH, RT = hang.slerp(flat, plant || (c.grounded && p.fit && Math.abs(this.rot) < 8) ? 1 - sm(.03, .2, h) : 0); W[fo] = { R: RT, q: RT.clone().multiply(Rb[fo].q) };
    }
    // --- write bones
    const wq = {}; for (const k in W) wq[k] = W[k].q; const par = k => { let b = this.bones[k].parent; return b && b.isBone ? b.name.replace(/[.\s]/g, '') : null; };
    for (const k in W) { const b = this.bones[k], pk = par(k); if (pk && wq[pk]) b.quaternion.copy(wq[pk]).invert().multiply(wq[k]); else if (!pk) b.quaternion.copy(this.armQ(b)).invert().multiply(wq[k]); }
    if (B.stub) for (const side of ['L', 'R']) { const k = 'thigh' + side; this.bones[k].position.copy(Rb[k].lp).add(this.tuck[side].clone().applyQuaternion(wq.hips.clone().invert())); }
    for (const side of ['L', 'R']) { const t = this.bones['toe' + side], r = Rb['toe' + side]; if (t) t.quaternion.copy(r.lq); }
    // --- place
    const K = B.k * (c.scale || 1); this.body.scale.set(c.face * K, K, K); this.sc.position.copy(Rb.hips.p).negate(); this.pivot(c.spin ? rt.clone().multiply(new Q4().setFromAxisAngle(Y, c.spin * D)) : rt, hy); this.root.position.set(c.x + (s.dx || 0) * .01 * c.face, c.y, c.z || 0);
    this.expr(c.expr, c.blink); this.springs(c, K); if (this.fire) this.burn();
    const fl = c.flash || 0; if (fl !== this.flash || c.glow !== this.glow) { this.flash = fl; this.glow = c.glow || 0; for (const m of this.mats) { const u = m.userData.u; if (u) { u.uFlash.value.w = fl; u.uGlow.value = this.glow; if (c.glowC) u.uRimC.value.set(c.glowC); } } }
    this.root.visible = c.alpha == null || c.alpha > .4;
  }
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
      if (lid) { const r = this.R['lid' + s + '0']; lid.quaternion.copy(r.lq).multiply(new Q4().setFromAxisAngle(X.clone().applyQuaternion(r.q.clone().invert()), (1 - this.ex[0]) * 62 * D)); } // human eyelids close over the eye
       if (b) { b.scale.set(1, 1, 1); b.scale[this.eyeAxis || 'y'] = this.ex[0]; b.quaternion.copy(this.R['eye' + s + '0'].lq).multiply(new Q4().setFromAxisAngle(Z, 0)); } const w = this.bones['brow' + s + '0']; if (w) { const r = this.R['brow' + s + '0']; w.quaternion.copy(new Q4().setFromAxisAngle(Z, sg * this.ex[1] * 1.6 * D)).premultiply(r.lq); } }
    const mo = this.bones.mouth0; if (mo) mo.scale.setScalar(e === 'happy' ? 1.25 : e === 'hurt' || e === 'ko' ? .8 : 1);
  }
  springs(c, K) {
    if (!c.dt && this.cs.length && this.cs[0].pts) { /* hitstop: hold */ }
    this.root.updateMatrixWorld(true); const face = c.face, tw = new V3(), q = new Q4(), q2 = new Q4(), m = new V3();
    const wpos = (b, o) => { b.getWorldPosition(o); o.x *= face; return o; }; const rq = (b, o) => { // world rotation without the mirror
      const ch = []; let p = b; o.identity(); while (p && p !== this.body) { ch.push(p); p = p.parent; } while (ch.length) o.multiply(ch.pop().quaternion); return o; };
    const col = []; for (const k of ['hips', 'spine', 'chest', 'shinL', 'shinR', 'thighL', 'thighR']) { const b = this.bones[k]; if (b) { const o = wpos(b, new V3()); col.push([o, (k === 'hips' || k === 'spine' || k === 'chest' ? .15 : .1) * K]); } } for (const s of ['L', 'R']) { const a = wpos(this.bones['thigh' + s], new V3()), b = wpos(this.bones['shin' + s], new V3()); col.push([a.lerp(b, .5), .105 * K]); }
    const wind = Math.sin(this.t * .031) * .5 + .5 + Math.sin(this.t * .083) * .25, sub = Math.min(3, c.dt); const mv = this.pv ? c.x * face - this.pv.x : 0; this.pv = { x: c.x * face }; if (Math.abs(mv) > .8) for (const q3 of this.cs) q3.pts = null;
    for (const ch of this.cs) {
      const pb = this.bones[ch.parent], P = (/^(tail|fin|ear|antenna|ring)/.test(ch.n)) ? { st: .22, g: .0006, d: .8 } : /^(cape|skirt|tab)/.test(ch.n) ? { st: .045, g: .0042, d: .88 } : { st: .03, g: .0045, d: .9 }; rq(pb, q); const pr = this.R[ch.parent].q.clone().invert(), root = this.bones[ch.ks[0]]; const o = wpos(root, new V3());
      const delta = q.clone().multiply(pr); // how far the parent has turned from rest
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
