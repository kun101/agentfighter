// Everything the fighters throw, as real objects in the scene: lit, reflected in the floor and glowing through the bloom.
// Each one mirrors a projectile of the 2D rules, which still own its position, size and hits.
import * as THREE from 'three';
const M = new Map(), once = (k, f) => { if (!M.has(k)) M.set(k, f()); return M.get(k); }, C = h => new THREE.Color(h), PI = Math.PI;
const NOISE = `float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); } float fb(vec2 p){ return ns(p) * .5 + ns(p * 2.1 + 7.) * .3 + ns(p * 4.3 + 3.) * .2; }`;
const VS = `varying vec3 vN; varying vec3 vV; varying vec2 vU; varying vec3 vP; void main(){ vU = uv; vP = position; vec4 m = modelViewMatrix * vec4(position, 1.); vN = normalize(normalMatrix * normal); vV = -m.xyz; gl_Position = projectionMatrix * m; }`;
const time = { value: 0 }, shader = (body, u = {}, o = {}) => new THREE.ShaderMaterial(Object.assign({ uniforms: Object.assign({ uT: time }, u), vertexShader: VS, fragmentShader: `uniform float uT; uniform vec3 uA, uB; varying vec3 vN; varying vec3 vV; varying vec2 vU; varying vec3 vP; float saturate(float x){ return clamp(x, 0., 1.); } ${NOISE} void main(){ vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; float nv = saturate(dot(N, normalize(vV))), fr = pow(1. - nv, 2.2); ${body} }` }, o));
const two = (a, b) => ({ uA: { value: C(a) }, uB: { value: C(b) } }), ADD = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };
// translucent body with a bright edge
const spirit = (a, b) => shader(`gl_FragColor = vec4(uA * (.5 + .9 * nv) + uB * fr * 1.9 + uB * .3 * smoothstep(.55, .8, ns(vP.xy * 7. - vec2(uT * .06, 0.))), .94);`, two(a, b), { transparent: true });
const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); return o; };
const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
const trail = (c, k = 2.2) => shader(`float a = pow(vU.x, 1.6) * smoothstep(0., .3, vU.y) * smoothstep(1., .7, vU.y) * (.55 + .45 * ns(vec2(vU.x * 7. + uT * .25, vU.y * 5.))); gl_FragColor = vec4(mix(uA, uB, vU.x) * a * ${k.toFixed(1)}, 1.);`, two(c, '#ffffff'), Object.assign({ side: THREE.DoubleSide }, ADD));

function starGeo() { // the four-point star of Gemi's head
  const g = new THREE.SphereGeometry(1, 48, 32), p = g.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const q = Math.hypot(x, y) || 1e-4, a = Math.atan2(y, x), r = Math.pow(Math.pow(Math.abs(Math.cos(a)), .62) + Math.pow(Math.abs(Math.sin(a)), .62), -1 / .62); x = Math.cos(a) * r * q; y = Math.sin(a) * r * q; p.setXYZ(i, x, y, z * .22 * (.35 + .65 * (1 - q * .6))); c.setHSL(((a / (2 * PI)) + 1.08) % 1, .95, .58, THREE.SRGBColorSpace); col.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
const starMat = () => new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .12, metalness: .1, clearcoat: 1, emissive: '#ffffff', emissiveIntensity: .0, iridescence: 1, iridescenceIOR: 1.6 });
function whaleGeo() {
  const g = new THREE.SphereGeometry(1, 40, 28), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const back = Math.max(0, -x), t = 1 - back * .82 * (.4 + .6 * back); y *= .58 * t * (y < 0 ? .86 : 1); z *= .55 * t; y += back * back * .34; x = x * (x < 0 ? 1.5 : .95); p.setXYZ(i, x, y, z); } g.computeVertexNormals(); return g;
}
const finGeo = (l, w) => { const s = new THREE.Shape(); s.moveTo(0, -w * .3); s.quadraticCurveTo(l * .5, -w * .6, l, -w * .1); s.quadraticCurveTo(l * .7, w * .5, 0, w * .4); const g = new THREE.ExtrudeGeometry(s, { depth: .03, bevelSize: .02, bevelThickness: .02, bevelSegments: 2, curveSegments: 10 }); g.translate(0, 0, -.015); return g; };
function waveGeo() { // a curling breaker: one profile swept through depth, lower towards both ends
  const cv = new THREE.CatmullRomCurve3([[-1.5, 0], [-1.0, .55], [-.5, 1.5], [-.1, 2.35], [.35, 2.72], [.82, 2.6], [1.08, 2.2], [1.0, 1.9], [.8, 2.12], [.45, 2.12], [.18, 1.6], [.16, .9], [.42, .3], [.95, 0]].map(q => new THREE.Vector3(q[0], q[1], 0))), A = 72, B = 30, P = [], U = [], I = [];
  // the outline closes onto its own midline towards the camera and away from it, which makes a solid, rounded body of water
  const pts = cv.getPoints(A); for (let j = 0; j <= B; j++) { const v = Math.sin((j / B - .5) * PI), k = Math.sqrt(Math.max(0, 1 - v * v)); for (let i = 0; i <= A; i++) { const q = pts[i], e = pts[A - i], mx = (q.x + e.x) / 2, my = (q.y + e.y) / 2, w = Math.sin(v * 4 + i * .24) * .045 + Math.sin(v * 9 - i * .4) * .025; P.push(mx + (q.x - mx) * k + w * k, my + (q.y - my) * k + w * k * .4 * Math.min(1, q.y), v * .8); U.push(i / A, j / B); } }
  for (let j = 0; j < B; j++) for (let i = 0; i < A; i++) { const a = j * (A + 1) + i, b = a + A + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const heart = () => { const s = new THREE.Shape(); s.moveTo(0, -.5); s.bezierCurveTo(-.9, .1, -.5, .75, 0, .32); s.bezierCurveTo(.5, .75, .9, .1, 0, -.5); const g = new THREE.ExtrudeGeometry(s, { depth: .14, bevelSize: .06, bevelThickness: .06, bevelSegments: 4, curveSegments: 16 }); g.translate(0, 0, -.07); return g; };

const MAKE = {
  artifact(c) { // a glowing page, with the drafts it went through fluttering behind
    const o = new THREE.Group(), map = once('page' + c, () => canvas(192, 240, (x, w, h) => { x.fillStyle = '#1a0d06'; x.fillRect(0, 0, w, h); x.strokeStyle = c; x.lineWidth = 12; x.strokeRect(8, 8, w - 16, h - 16); x.translate(44, 50); for (let i = 0; i < 8; i++) { x.rotate(PI / 4); x.beginPath(); x.moveTo(0, 5); x.lineTo(0, 20); x.stroke(); } x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#fff3e0'; x.fillRect(80, 40, 78, 16); [150, 126, 142, 92, 136].forEach((l, i) => x.fillRect(30, 92 + i * 25, l - 12, 10)); }));
    const g = once('pageG', () => new THREE.BoxGeometry(.5, .63, .035)), m = once('pageM' + c, () => new THREE.MeshStandardMaterial({ color: '#2a1408', map, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: 2.4, roughness: .4 })), gh = once('pageH' + c, () => new THREE.MeshBasicMaterial({ map, transparent: true, opacity: .34, blending: THREE.AdditiveBlending, depthWrite: false }));
    const main = mesh(g, m); o.add(main); const l = [1, 2, 3].map(i => { const q = mesh(g, gh, -.24 * i, 0, -.06 * i); q.scale.setScalar(1 - i * .14); o.add(q); return q; });
    o.tick = t => { main.rotation.set(Math.sin(t * .2) * .12, -.5 + Math.sin(t * .13) * .2, -.12); l.forEach((q, i) => { q.rotation.set(Math.sin(t * .22 - i) * .3, -.7 + Math.sin(t * .17 - i) * .35, -.12 + Math.sin(t * .2 + i) * .25); q.position.y = Math.sin(t * .25 - i * .9) * .07; }); }; return o;
  },
  ram() { // three sticks of memory, thrown like knives: green board, black chips, gold teeth
    const o = new THREE.Group(), l = [], bd = once('ramB', () => new THREE.BoxGeometry(.62, .2, .024)), ch = once('ramC', () => new THREE.BoxGeometry(.056, .105, .03)), gd = once('ramG', () => new THREE.BoxGeometry(.56, .034, .03)), lt = once('ramL', () => new THREE.BoxGeometry(.62, .022, .034));
    const mb = once('ramMB', () => new THREE.MeshStandardMaterial({ color: '#0d8f55', roughness: .42, emissive: '#06552f', emissiveIntensity: .7 })), mc = once('ramMC', () => new THREE.MeshStandardMaterial({ color: '#14161b', roughness: .5 })), mg = once('ramMG', () => new THREE.MeshStandardMaterial({ color: '#ffc94a', metalness: .9, roughness: .25, emissive: '#7a4a00', emissiveIntensity: .8 })), ml = once('ramML', () => new THREE.MeshBasicMaterial({ color: '#8dffd6' }));
    for (let i = 0; i < 3; i++) {
      const g = new THREE.Group(); g.add(mesh(bd, mb)); for (const z of [-.018, .018]) for (let k = 0; k < 8; k++) g.add(mesh(ch, mc, -.258 + k * .0737, .012, z)); g.add(mesh(gd, mg, 0, -.088, 0)); g.add(mesh(lt, ml, 0, .104, 0));
      g.scale.setScalar(1 - i * .1); o.add(g); l.push(g);
    }
    o.tick = t => l.forEach((g, i) => { g.position.set(.1 - i * .3, Math.sin(t * .22 + i * 2.1) * .11 + (i - 1) * .1, (i - 1) * .06); g.rotation.set(Math.sin(t * .1 + i) * .35, .35 + Math.sin(t * .13 + i * 2) * .4, -t * .42 - i * 1.1); }); return o;
  },
  twin() {
    const o = new THREE.Group(), s = mesh(once('star', starGeo), once('starM', () => { const m = starMat(); m.emissiveIntensity = .5; m.emissive.set('#8a6cff'); return m; })); s.scale.setScalar(.3); o.add(s); const g = once('ribG', () => { const q = new THREE.PlaneGeometry(1, 1, 12, 2); q.translate(-.5, 0, 0); return q; });
    const l = ['#ff3d5a', '#ffb52e', '#43e07a', '#3aa0ff', '#a05cff'].map((c, i) => { const q = mesh(g, once('rib' + c, () => trail(c)), 0, (i - 2) * .055, -.02 * i); q.scale.set(1, .1, 1); o.add(q); return q; });
    o.tick = t => { s.rotation.set(0, Math.sin(t * .18) * .9, t * .14); l.forEach((q, i) => { q.scale.x = .85 + .2 * Math.sin(t * .3 + i); q.rotation.z = Math.sin(t * .2 + i * .6) * .05; }); }; return o;
  },
  star(c) {
    const o = new THREE.Group(), s = mesh(once('star', starGeo), once('starR', () => { const m = starMat(); m.emissive.set('#cdb8ff'); m.emissiveIntensity = 1.5; return m; })); s.scale.setScalar(.25); o.add(s); const q = mesh(once('ribG', () => { const q = new THREE.PlaneGeometry(1, 1, 12, 2); q.translate(-.5, 0, 0); return q; }), once('starT' + c, () => trail(c, 3))); q.rotation.z = -PI / 2; q.scale.set(1.5, .2, 1); o.add(q);
    o.tick = t => { s.rotation.y = t * .22; s.rotation.z = t * .05; }; return o;
  },
  saturn() {
    const o = new THREE.Group(), b = mesh(once('ball', () => new THREE.SphereGeometry(1, 28, 20)), once('satB', () => new THREE.MeshPhysicalMaterial({ color: '#07070a', roughness: .12, clearcoat: 1, clearcoatRoughness: .04 }))); b.scale.setScalar(.19); const r = new THREE.Group(), a = mesh(once('satR', () => new THREE.TorusGeometry(.36, .016, 10, 64)), once('satM', () => new THREE.MeshBasicMaterial({ color: C('#d8e0ff').multiplyScalar(3.4) }))), d = mesh(once('satD', () => new THREE.RingGeometry(.25, .36, 64)), once('satDM', () => new THREE.MeshBasicMaterial({ color: C('#8f9cff').multiplyScalar(.9), transparent: true, opacity: .5, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }))); r.add(a, d); o.add(b, r);
    o.tick = t => { r.rotation.set(1.25 + Math.sin(t * .1) * .12, .28, t * .2); b.rotation.y = t * .1; }; return o;
  },
  whale(c) {
    const o = new THREE.Group(), w = new THREE.Group(), m = once('whM' + c, () => spirit('#1746d8', '#8fd6ff')), b = mesh(once('whale', whaleGeo), m); w.add(b); const tail = new THREE.Group(); tail.position.set(-1.42, .32, 0); for (const s of [1, -1]) { const f = mesh(once('fluke', () => finGeo(.78, .5)), m); f.rotation.set(PI / 2, 0, s * 2.35); tail.add(f); const p = mesh(once('pec', () => finGeo(.7, .34)), m, .15, -.22, s * .42); p.rotation.set(PI / 2 + s * .5, 0, s * 2.1); w.add(p); } w.add(tail);
    for (const s of [1, -1]) w.add(mesh(once('whE', () => new THREE.SphereGeometry(.06, 12, 8)), once('whEM', () => new THREE.MeshBasicMaterial({ color: C('#ffffff').multiplyScalar(3) })), .58, .06, s * .43)); w.scale.setScalar(.36); o.add(w);
    o.tick = t => { tail.rotation.z = Math.sin(t * .28) * .5; w.rotation.set(0, -.42, Math.sin(t * .14) * .09); }; return o;
  },
  puff() {
    const o = new THREE.Group(), w = new THREE.Group(), m = once('pfM', () => new THREE.MeshStandardMaterial({ color: '#ff8db4', roughness: 1, emissive: '#ff6f9f', emissiveIntensity: .1 })), g = once('ball', () => new THREE.SphereGeometry(1, 28, 20)); for (const [x, y, z, s] of [[0, 0, 0, .2], [.17, .02, .02, .145], [-.18, 0, 0, .15], [.08, .13, -.02, .135], [-.09, .13, .02, .14], [.07, -.1, .05, .13], [-.1, -.09, .04, .125], [0, .03, .1, .15]]) { const b = mesh(g, m, x, y, z); b.scale.setScalar(s); b.castShadow = true; w.add(b); }
    const h = mesh(once('heart', heart), once('htM', () => new THREE.MeshStandardMaterial({ color: '#ff1f52', emissive: '#ff1f52', emissiveIntensity: 1.6, roughness: .25 })), 0, .02, .25); h.scale.setScalar(.2); o.add(w, h); o.tick = t => { const q = Math.sin(t * .25) * .05; w.scale.set(1 + q, 1 - q, 1); h.scale.setScalar(.2 + Math.max(0, Math.sin(t * .35)) * .035); o.rotation.z = Math.sin(t * .1) * .12; }; return o;
  },
  tsunami() {
    const o = new THREE.Group(), w = mesh(once('wave', waveGeo), once('wvM', () => shader(`float s = vU.x, f = fb(vec2(s * 9. - uT * .09, vU.y * 7.)), str = ns(vec2(s * 26. - uT * .22, vU.y * 30.)); float lip = smoothstep(.36, .5, s) * smoothstep(.66, .54, s) * smoothstep(1.7, 2.4, vP.y), foot = smoothstep(.5, .02, vP.y); float foam = smoothstep(.62, .78, f * .75 + lip * .62 + foot * .55 + str * .12); vec3 c = mix(uA, uB, pow(saturate(vP.y / 2.9), 1.5) * .6 + fr * .5); c *= .5 + .75 * nv + .35 * str; c += uB * smoothstep(.72, .86, f + str * .18) * .5; c = mix(c, vec3(1.15, 1.35, 1.45), foam * .88); gl_FragColor = vec4(c * .82, 1.);`, two('#0b2fa8', '#39c8ff'), { side: THREE.DoubleSide }))); o.add(w);
    o.tick = (t, p) => { const k = Math.min(1, t / 14), e = 1 - Math.pow(1 - k, 3); o.scale.y = .2 + .8 * e; w.position.y = -p.h / 200; w.rotation.y = -.2; w.rotation.z = Math.sin(t * .12) * .025; }; o.spray = true; return o;
  },
  beam(c, c2) { // the answer, all at once
    const o = new THREE.Group(), g = once('cyl', () => { const q = new THREE.CylinderGeometry(1, 1, 1, 36, 1, true); q.rotateZ(-PI / 2); q.translate(.5, 0, 0); return q; }), u = two(c2, '#fffdf0'), us = { uL: { value: 1 } }, core = mesh(g, shader(`float n = fb(vec2(vP.x * uL * 1.6 - uT * .5, vU.x * 7.)); gl_FragColor = vec4(mix(uA * .95, uB * 1.15, smoothstep(.45, .95, nv + n * .5 - .2)), 1.);`, Object.assign({}, u, us))), halo = mesh(g, shader(`float n = fb(vec2(vP.x * uL * 1.1 - uT * .35, vU.x * 5.)); gl_FragColor = vec4(uA * pow(nv, 1.8) * (.05 + .55 * n), 1.);`, Object.assign({}, u, us), Object.assign({ side: THREE.FrontSide }, ADD))), ball = mesh(once('ball', () => new THREE.SphereGeometry(1, 28, 20)), shader(`gl_FragColor = vec4(mix(uA, uB * 1.3, smoothstep(.35, .9, nv)), 1.);`, u));
    for (const m of [core, halo]) m.material.fragmentShader = 'uniform float uL;' + m.material.fragmentShader; o.add(core, halo, ball); o.own = [core.material, halo.material, ball.material];
    o.tick = (t, p) => { const L = Math.max(.1, p.box().w / 100), q = .2 + .03 * Math.sin(t * .9) + .1 * Math.max(0, 1 - t / 8), f = t > p.life - 8 ? Math.max(.05, (p.life - t) / 8) : 1; us.uL.value = L; core.scale.set(L, q * f, q * f); halo.scale.set(L, q * 2.1 * f, q * 2.1 * f); ball.scale.setScalar((.27 + .03 * Math.sin(t * 1.3)) * f); }; return o;
  },
  orb(c) { const o = new THREE.Group(), b = mesh(once('ball', () => new THREE.SphereGeometry(1, 28, 20)), once('orb' + c, () => spirit(c, '#ffffff'))); b.scale.setScalar(.22); o.add(b); o.tick = () => {}; return o; },
};
export class Shots {
  constructor(scene) { this.scene = scene; this.live = new Map(); }
  step(g, X, Y, vfx, df) {
    time.value = g.frame;
    for (const p of g.projs) {
      if (!p.active) continue; let o = this.live.get(p); const c = p.col || p.owner.def.color;
      if (!o) { o = (MAKE[p.type] || MAKE.orb)(c, p.owner.def.color); this.live.set(p, o); this.scene.add(o); }
      const d = p.beam ? p.owner.facing : p.dir; o.position.set(p.beam ? X(p.owner.x) + d * .42 : X(p.x), Y(p.y), p.beam ? .12 : .1); o.scale.x = d; o.tick(p.t, p);
      if (o.spray && df) for (let i = 0; i < 3; i++) { vfx.add('spark', X(p.x) + d * (.4 + Math.random() * .5), 1.9 + Math.random() * .7, (Math.random() - .5) * 1.6, { vx: d * (.02 + Math.random() * .05), vy: .02 + Math.random() * .03, g: .004, d: .98, s: .02 + Math.random() * .025, st: .9, tr: 1, life: 26, c: [1.6, 2.1, 2.4] }); vfx.add('smoke', X(p.x) + d * (Math.random() * 1.6 - .8), .12, (Math.random() - .5) * 2.4, { vx: d * .03, vy: .012, s: .35, grow: .018, life: 24, c: [.8, .95, 1.05], a: .3 }); }
      if (p.beam && df) { const L = p.box().w / 100; for (let i = 0; i < 3; i++) vfx.add('spark', o.position.x + d * Math.random() * L, o.position.y + (Math.random() - .5) * .5, .2, { vx: d * (.08 + Math.random() * .12), vy: (Math.random() - .5) * .03, s: .02, st: 1.6, tr: 1, life: 14, c: vfx.col(p.owner.def.color, 4) }); }
    }
    for (const [p, o] of this.live) if (p.dead || !g.projs.includes(p)) { this.drop(o); this.live.delete(p); }
  }
  drop(o) { o.removeFromParent(); for (const m of o.own || []) m.dispose(); }
  clear() { for (const o of this.live.values()) this.drop(o); this.live.clear(); }
}
