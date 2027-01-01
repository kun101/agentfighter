// Clawdius' inner fire: amber eyes that breathe and follow his gaze, embers glowing in the joints of the halo, small flames behind it and sparks from halo and fists.
// It also gives his two hands their own shape in the stance: the lead palm stays open, the rear hand stays a fist. Only looks; nothing here touches the rules.
import * as THREE from 'three';
const V3 = THREE.Vector3, calm = typeof REDUCED_MOTION !== 'undefined' && REDUCED_MOTION, p = new V3(), q = new V3(), rnd = (a, b) => a + Math.random() * (b - a);
const HALO = new V3(0, 1.592, -.175), AMBER = new THREE.Color('#FF8A18'), EMBER = new THREE.Color('#FF5A14');     // middle of the halo in the sculpt (metres, y up, z forward)
const tint = (a, c) => { const S = window.SKIN && window.SKIN[a.def.skin]; if (!S || !S.fn) return c.clone(); const h = {}; c.getHSL(h, THREE.SRGBColorSpace); const r = S.fn(h.h * 360, h.s, Math.max(.5, h.l), a.id); return new THREE.Color().setHSL(((r[0] % 360) + 360) % 360 / 360, Math.min(1, Math.max(0, r[1])), Math.min(.72, Math.max(.45, r[2])), THREE.SRGBColorSpace); };
function glow(m, u, code) { // adds light to a finished material without touching how it is built
  Object.assign(m.userData.u, u); const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (s, r) => { old.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('void main()', `uniform vec4 uClw; uniform vec3 uClwC;\n${NOISE}\nvoid main()`).replace('#include <opaque_fragment>', code + '\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => key.call(m) + 'claw' + code.length; m.needsUpdate = true;
}
const NOISE = `float ch(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); } float cn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 e = vec2(0., 1.); return mix(mix(mix(ch(i), ch(i + e.yxx), f.x), mix(ch(i + e.xyx), ch(i + e.yyx), f.x), f.y), mix(mix(ch(i + e.xxy), ch(i + e.yxy), f.x), mix(ch(i + e.xyy), ch(i + e.yyy), f.x), f.y), f.z); }`;
export function claw(a) {
  const C = a.claw = { k: 1, e: 1, t: 0, n: 0, sup: 0 }, u = C.u = { uClw: { value: new THREE.Vector4(1, 1, 0, 0) } }, eye = { ...u, uClwC: { value: tint(a, AMBER) } }, hot = { ...u, uClwC: { value: tint(a, EMBER) } };
  for (const o of a.meshes) { const m = o.material, n = m.name || ''; if (!m.userData.u) continue; if (m.userData.u.uRimM && /_(canvas|linen|rope|leather)$/.test(n)) { m.userData.u.uRimM.value = /^main_/.test(n) ? .22 : .30; m.userData.u.uKeep.value = .42; } // worn cloth: a soft edge light, no sparkling threads
    if (/^copper_/.test(n)) m.userData.u.uRimM.value = .55;
    if (/_eye$/.test(n)) glow(m, eye, '{ vec2 w = vec2(0.); outgoingLight += uClwC * (gIris * (.55 + .75 * smoothstep(.25, .75, length(diffuseColor.rgb)))) * uClw.x; outgoingLight = outgoingLight * .7 + uClwC * .035 * uClw.x; }');
    else if (/^copper_/.test(n)) glow(m, hot, `{ vec3 h = vRest - vec3(0., ${HALO.y}, ${HALO.z}); float r = length(h.xy), back = smoothstep(-.02, -.06, vRest.z + .06), ring = exp(-pow((r - .178) / .030, 2.)); float n = cn(vRest * 34. + vec3(0., -uClw.z * .012, uClw.z * .006)), v = smoothstep(.50, .86, n); outgoingLight += uClwC * back * ring * (v * v * 1.5 + .05) * uClw.y; }`);
  }
  for (const ch of a.cs || []) if (/^(skirt[LM]|capeE)/.test(ch.n) && Array.isArray(ch.P)) { ch.P = ch.P.slice(); ch.P[1] *= 2.6; } // the coat stands away from his lead leg, the long end flies behind him
  const F = a.flesh; if (F) a.flesh = function (c, h, K) { // at rest the rear fist turns its palm up; the forearm follows
    const o = a.bones.handR, t = a.tw && a.tw.R, on = C.rest && a.s.jn < .1 && a.s.pb < .1 ? 1.35 : 0; C.sup = c.reset ? on : C.sup + (on - C.sup) * (1 - Math.pow(.82, c.cdt == null ? c.dt || 0 : c.cdt)); if (o && t && Math.abs(C.sup) > .01) { const u = a.bones.uarmR; q1.identity(); for (let b = u.parent; b && b.isBone; b = b.parent) q1.premultiply(b.quaternion); q1.invert(); u.quaternion.premultiply(q0.setFromAxisAngle(p.set(0, 1, 0).applyQuaternion(q1), -.48 * C.sup)).premultiply(q0.setFromAxisAngle(p.set(0, 0, 1).applyQuaternion(q1), -.24 * C.sup)); u.updateMatrixWorld(true); o.quaternion.premultiply(q0.setFromAxisAngle(t, C.sup)); o.updateMatrixWorld(true); }
    return F.call(this, c, h, K); };
  const H = a.hand; if (H) a.hand = function (side, g, floor, c, s) { // at rest: left palm open, right hand closed
    if (C.rest && floor < .3 && s.jn < .1 && (!c.hand || c.hand === 'rest' || c.hand === 'loose')) { const go = s.go; if (side === 'L') { s.go = Math.max(go, .7); H.call(a, side, 0, floor, { ...c, hand: null }, s); } else { s.go = -1; H.call(a, side, 1, floor, { ...c, hand: null }, s); } s.go = go; return; }
    H.call(a, side, g, floor, c, s); };
}
// two helper bones on each side: the shoulder plates and the top of the sleeve follow the swing of the arm without its turning, and the knee cap takes half the bend of the knee
const q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion();
function helpers(a) {
  const b = a.bones, R = a.R; for (const s of ['L', 'R']) {
    const pad = b[`clavpad${s}0`], cap = b[`shincap${s}0`], u = R['uarm' + s], c = R['clav' + s], t = R['thigh' + s], k = R['shin' + s];
    if (pad) { q0.copy(c.q).multiply(b['uarm' + s].quaternion).multiply(q1.copy(u.q).invert()); p.copy(a.dir['uarm' + s]).normalize(); q.copy(p).applyQuaternion(q0); q0.setFromUnitVectors(p, q); pad.quaternion.copy(c.q).invert().multiply(q0).multiply(R[`clavpad${s}0`].q); }
    if (cap) { q0.copy(t.q).multiply(b['shin' + s].quaternion).multiply(q1.copy(k.q).invert()); if (q0.w < 0) q0.set(-q0.x, -q0.y, -q0.z, -q0.w); q1.identity().slerp(q0, .55); cap.quaternion.copy(t.q).invert().multiply(q1).multiply(R[`shincap${s}0`].q); const o = R[`shincap${s}0`]; q.set(0, 0, 1).applyQuaternion(q1).applyQuaternion(q0.copy(t.q).invert()); cap.position.copy(o.lp).addScaledVector(q, -.042 * Math.min(1, 2.2 * Math.acos(Math.min(1, Math.abs(q1.w))) / .9)); } // a bent knee is flatter: the cap comes closer
  }
}
// f: the fighter in a fight (only read), or nothing in the menus
export function clawStep(a, f, c, K) {
  helpers(a); const C = a.claw, dt = Math.min(4, c.cdt == null ? c.dt || 0 : c.cdt), S = f && f.state, m = f && f.move, ko = c.expr === 'ko' || f && f.koed; C.t += dt; C.rest = !f ? a.def && !c.open : /^(stand|walk|crouch|intro|idle)$/.test(S);
  const sp = S === 'attack' && m && /super|qcf|dp/.test(m.id || m.kind || '') || S === 'superlock' ? 1 : 0, heat = f ? Math.min(1, (f.heat || 0) * .15 + sp + (a.glow || 0) * .5) : .2, br = calm ? 1 : .88 + .12 * Math.sin(C.t * .045), hurt = c.expr === 'hurt' || c.hurt ? .35 + .65 * (Math.sin(C.t * 1.7) * Math.sin(C.t * .9 + 1) > -.1) : 1;
  const k = 1 - Math.pow(.86, dt || 0), e = (ko ? .03 : 1) * hurt * (1 + .5 * heat), h = (ko ? .08 : .55 + .75 * heat) * (.6 + .4 * hurt); C.e += (e - C.e) * (c.reset ? 1 : k); C.k += (h - C.k) * (c.reset ? 1 : k); C.u.uClw.value.set(C.e * br, C.k * br, a.time ? a.time.value : C.t, 0);
  const G = window.G3, v = G && G.tier > 0 && G.debug && G.debug().vfx; if (!v || !dt || ko || a.root.visible === false) return; C.n += dt * (G.tier > 1 ? 1 : .5) * (calm ? .4 : 1) * (.55 + .55 * heat); const fc = c.face || 1;
  while (C.n > 1) { C.n--; const b = Math.random(); if (b < (C.rest ? .40 : .7)) { // from the ring, rising; now and then a low flame behind it
      const n = a.bones.chest, an = rnd(-.5, 3.64), r = rnd(.15, .24); if (!n) return; p.copy(HALO).add(q.set(Math.cos(an) * r, Math.sin(an) * r, rnd(-.03, .02))); if (C.at == null) { C.inv = new THREE.Matrix4().compose(a.R.chest.p, a.R.chest.q, new V3(1, 1, 1)).invert(); C.at = 1; } p.applyMatrix4(C.inv).applyMatrix4(n.matrixWorld);
      if (b < .30) v.add('smoke', p.x, p.y, p.z - .05, { vx: rnd(-.002, .002), vy: rnd(.005, .011), d: .97, s: rnd(.05, .09), grow: .002, life: rnd(16, 26), c: [1.5, .42, .08], c1: [.9, .16, .02], c2: [.25, .03, .005], a: .30, lit: 0, add: 1, hot: 1 }); else v.add('spark', p.x, p.y, p.z, { vx: rnd(-.004, .004), vy: rnd(.006, .018), vz: rnd(-.004, .006), g: -.00012, d: .985, s: rnd(.004, .0085), st: 0, life: rnd(34, 70), c: [2.6, .95, .18], c1: [1.7, .32, .04], c2: [.25, .03, .005], a: .95, tw: 1 }); }
    else { const s = Math.random() < (C.rest ? .18 : .5) ? 'L' : 'R', o = a.bones['hand' + s], t = a.bones['f10' + s] || o; if (o) { p.setFromMatrixPosition(o.matrixWorld).lerp(q.setFromMatrixPosition(t.matrixWorld), .7); const w = rnd(0, 6.3), r = rnd(.05, .10); // sparks that circle the fist before they rise
      if (Math.random() < .3) v.add('smoke', p.x + Math.cos(w) * r * .6, p.y + Math.sin(w) * r * .6, p.z + .04, { vx: rnd(-.002, .002), vy: rnd(.004, .010), d: .96, s: rnd(.03, .055), grow: .0015, life: rnd(12, 20), c: [1.5, .46, .09], c1: [.9, .16, .02], c2: [.25, .03, .005], a: .30, lit: 0, add: 1, hot: 1 });
      v.add('spark', p.x + Math.cos(w) * r, p.y + Math.sin(w) * r, p.z + rnd(-.04, .09), { vx: -Math.sin(w) * .006 + .001 * fc, vy: Math.cos(w) * .006 + rnd(.002, .010), vz: rnd(-.002, .006), g: -.00008, d: .98, s: rnd(.0035, .0075), st: 0, life: rnd(22, 50), c: [2.6, 1., .2], c1: [1.6, .3, .04], c2: [.25, .03, .005], a: .95, tw: 1 }); } } }
}
