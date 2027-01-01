// Hit sparks, dust, energy and weather, drawn as stretched light sprites in one batch, plus the flash that lights the fighters.
import * as THREE from 'three';
const N = 900, rnd = (a, b) => a + Math.random() * (b - a);
const VS = `attribute vec3 iP; attribute vec3 iV; attribute vec4 iC; attribute vec3 iS; varying vec2 vU; varying vec4 vC; varying float vK;
void main(){ vU = position.xy * 2.; vC = iC; vK = iS.z; vec4 c = viewMatrix * vec4(iP, 1.); vec3 d = (viewMatrix * vec4(iV, 0.)).xyz; vec2 q = position.xy; if (iS.y > 0.) { float l = length(d.xy); vec2 a = l > 1e-4 ? d.xy / l : vec2(1., 0.); q = a * position.x * (iS.x * .5 + iS.y) * 2. + vec2(-a.y, a.x) * position.y * iS.x; } else { float s = iV.x, co = cos(s), si = sin(s); q = mat2(co, si, -si, co) * q * iS.x; } c.xy += q; gl_Position = projectionMatrix * c; }`;
const FS = `varying vec2 vU; varying vec4 vC; varying float vK; float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
void main(){ float r = length(vU), a; vec3 c = vC.rgb; if (vK < .5) { a = pow(max(0., 1. - r), 2.2); c = mix(c, vec3(max(c.r, max(c.g, c.b))) * 1.4, pow(a, 2.5)); } else if (vK < 1.5) { a = smoothstep(.14, 0., abs(r - .84)) ; } else if (vK < 2.5) { float n = ns(vU * 2.2 + vC.a * 7.) * .6 + ns(vU * 5. - vC.a * 3.) * .4; a = smoothstep(1., .1, r + (n - .5) * .9) * .8; } else if (vK < 3.5) { a = smoothstep(1., .7, r) * (smoothstep(.55, .95, r) * .8 + .12) + smoothstep(.25, 0., length(vU - vec2(-.35, .4))) ; } else { a = smoothstep(1., .85, max(abs(vU.x) * 1.0, abs(vU.y) * 1.7 + vU.x * .3)); }
 gl_FragColor = vec4(c * a * vC.a, (vK > 1.5 && vK < 2.5 || vK > 3.5) ? a * vC.a : 0.); }`;
const KIND = { spark: 0, glow: 0, ring: 1, smoke: 2, bubble: 3, leaf: 4 };
export class VFX {
  constructor(scene) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]).map(v => v * .5), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = {}; for (const [k, n] of [['iP', 3], ['iV', 3], ['iC', 4], ['iS', 3]]) { const b = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, this.a[k] = b); }
    const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 20; this.g = g; scene.add(this.mesh); this.l = []; this.c = new THREE.Color(); this.air = []; this.lights = [];
    for (let i = 0; i < 2; i++) { const p = new THREE.PointLight(0xffffff, 0, 7, 1.6); p.position.set(0, 1, 1); scene.add(p); this.lights.push({ p, v: 0 }); }
  }
  add(k, x, y, z, o) { if (this.l.length < N - 140) this.l.push(Object.assign({ k: KIND[k], x, y, z, vx: 0, vy: 0, vz: 0, g: 0, d: 1, t: 0, life: 20, s: .1, st: 0, grow: 0, a: 1, c: [1, 1, 1], rot: Math.random() * 6.3 }, o)); }
  col(h, k = 1) { this.c.set(h); return [this.c.r * k + .02 * k, this.c.g * k + .02 * k, this.c.b * k + .02 * k]; }
  light(x, y, z, h, v) { const l = this.lights[0].v < this.lights[1].v ? this.lights[0] : this.lights[1]; l.p.position.set(x, y, z); l.p.color.set(h); l.v = v; }
  hit(x, y, dir, pw, h) {
    const c = this.col(h, 5), w = [7, 6, 5], z = .35; this.light(x, y, 1.1, h, 6 + pw * 8);
    this.add('glow', x, y, z, { s: .34 + pw * .2, life: 4 + pw * 2, grow: .03, c: w, a: .9 }); this.add('glow', x, y, z, { s: .8 + pw * .45, life: 7 + pw * 3, grow: .02, c: this.col(h, .9) });
    for (let i = 0; i < 2 + pw; i++) { const a = rnd(0, 6.3); this.add('spark', x, y, z, { vx: Math.cos(a) * .0001, vy: Math.sin(a) * .0001, s: .035 + pw * .012, st: .32 + pw * .22, life: 5 + pw, c: w }); }
    for (let i = 0; i < 10 + pw * 14; i++) { const a = rnd(-1.5, 1.5) * (Math.random() < .3 ? 2 : .8), v = rnd(.03, .09 + pw * .045); this.add('spark', x, y, z + rnd(-.1, .2), { vx: Math.cos(a) * v * dir, vy: Math.sin(a) * v + .02, vz: rnd(-.03, .05), g: .0042, d: .95, s: rnd(.012, .03), st: 1.3, life: rnd(12, 26 + pw * 6), c: i % 3 ? c : w, tr: 1 }); }
    if (pw > 1) { this.add('ring', x, y, z, { s: .3, grow: .13 + pw * .05, life: 11, c: this.col(h, 1.4), a: .42 }); for (let i = 0; i < 4; i++) this.add('smoke', x, y, z, { vx: dir * rnd(.005, .03), vy: rnd(0, .02), s: .4, grow: .03, life: 26, c: [.5, .47, .45], a: .22 }); }
  }
  block(x, y, dir, h) { const c = this.col(h || '#8fd0ff', 3); this.light(x, y, 1, h || '#8fd0ff', 12); this.add('ring', x, y, .35, { s: .25, grow: .09, life: 10, c, a: .9 }); this.add('glow', x, y, .35, { s: .9, life: 7, c }); for (let i = 0; i < 10; i++) { const a = rnd(0, 6.3); this.add('spark', x, y, .35, { vx: Math.cos(a) * .07, vy: Math.sin(a) * .07, d: .9, s: .018, st: 1, life: 12, c }); } }
  dust(x, n = 5, k = 1, c = [.55, .5, .46]) { for (let i = 0; i < n; i++) this.add('smoke', x + rnd(-.25, .25), .06, rnd(-.3, .4), { vx: rnd(-.025, .025) * k, vy: rnd(.002, .014) * k, vz: rnd(-.005, .015), d: .95, s: rnd(.2, .4) * k, grow: .014 * k, life: rnd(22, 42), c, a: .24 }); }
  burst(x, y, h, n = 40, v = .12, k = 1) { const c = this.col(h, 4); for (let i = 0; i < n; i++) { const a = rnd(0, 6.3), b = rnd(-1, 1), q = rnd(.3, 1) * v; this.add('spark', x, y, .2, { vx: Math.cos(a) * q, vy: Math.sin(a) * q, vz: b * q * .6, d: .94, g: .001, s: rnd(.015, .04), st: 1.6, life: rnd(16, 40), c, tr: 1 }); } this.add('ring', x, y, .2, { s: .4 * k, grow: .2 * k, life: 16, c, a: .8 }); this.add('glow', x, y, .2, { s: k * 2.6, life: 14, c: this.col(h, 1.4) }); this.light(x, y, 1.3, h, 8 + 26 * k * k); }
  charge(x, y, h, r = 1.1) { const c = this.col(h, 3.4); for (let i = 0; i < 3; i++) { const a = rnd(0, 6.3), q = rnd(.6, 1) * r; this.add('spark', x + Math.cos(a) * q, y + Math.sin(a) * q, rnd(-.2, .5), { vx: -Math.cos(a) * q / 15, vy: -Math.sin(a) * q / 15, s: .018, st: 1.7, life: 14, c }); } }
  weather(kind, h, cx, lite) {
    const A = this.air; if (this.ak !== kind) { A.length = 0; this.ak = kind; const n = { dust: 46, rain: 110, petals: 34, bubbles: 40, embers: 60 }[kind] * (lite ? .4 : 1) | 0; for (let i = 0; i < n; i++) A.push({ x: rnd(-9, 9), y: rnd(0, 6), z: rnd(-7, 3.4), p: rnd(0, 6.3), q: rnd(.5, 1.5) }); }
    this.ac = this.col(h, 1); this.cx = cx;
  }
  step(dt) { const L = this.l; for (let n = 0; n < dt; n++) for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; if (++p.t > p.life) { L[i] = L[L.length - 1]; L.pop(); continue; } p.vy -= p.g; p.vx *= p.d; p.vy *= p.d; p.vz *= p.d; p.x += p.vx; p.y += p.vy; p.z += p.vz; p.s += p.grow; if (p.g && p.y < .02) { p.y = .02; p.vy *= -.4; } } for (const l of this.lights) { l.v *= Math.pow(.8, dt); l.p.intensity = l.v < .05 ? 0 : l.v; } }
  flush(t) {
    const { iP, iV, iC, iS } = this.a; let n = 0; const put = (x, y, z, vx, vy, vz, c, a, s, st, k) => { if (n >= N) return; iP.array.set([x, y, z], n * 3); iV.array.set([vx, vy, vz], n * 3); iC.array.set([c[0], c[1], c[2], a], n * 4); iS.array.set([s, st, k], n * 3); n++; };
    const c = this.ac, wrap = x => { const r = (x - this.cx + 9) % 18; return this.cx - 9 + (r < 0 ? r + 18 : r); };
    if (c) for (const p of this.air) { const q = p.q, w = Math.sin(t * .02 * q + p.p);
      if (this.ak === 'dust') put(wrap(p.x + t * .003 * q), (p.y + t * .0012 * q + w * .1) % 6, p.z, 0, 0, 0, c, .35 + .3 * Math.sin(t * .03 + p.p * 3), .028 * q, 0, 0);
      else if (this.ak === 'rain') { const y = 7 - ((p.y * 1.3 + t * .17 * q) % 7.2); put(wrap(p.x - t * .008), y, p.z, -.02, -.3, 0, c, .16, .010, .22, 0); }
      else if (this.ak === 'petals') { const y = 6 - ((p.y + t * .012 * q) % 6.2); put(wrap(p.x + t * .009 * q + w * .3), y, p.z, t * .03 * q + p.p, 0, 0, [c[0] * .9, c[1] * .9, c[2] * .9], .85, .075, 0, 4); }
      else if (this.ak === 'bubbles') put(wrap(p.x + w * .15), (p.y + t * .012 * q) % 6.2, p.z, 0, 0, 0, c, .5, .05 * q, 0, 3);
      else put(wrap(p.x + w * .4), (p.y + t * .018 * q) % 6.2, p.z, .1, 1, 0, [c[0] * 4, c[1] * 4, c[2] * 4], .8, .022 * q, .03, 0); }
    for (const p of this.l) { const k = p.t / p.life, a = p.a * (p.k === 2 ? Math.min(1, k * 6) * (1 - k) : 1 - k * k); if (p.st) { const sp = p.tr ? Math.hypot(p.vx, p.vy) * p.st : p.st; put(p.x, p.y, p.z, p.vx, p.vy, p.vz, p.c, a, p.s * (1 - k * .6), sp, p.k); } else put(p.x, p.y, p.z, p.rot, 0, 0, p.c, a, p.s, 0, p.k); }
    this.g.instanceCount = n; for (const k in this.a) { this.a[k].clearUpdateRanges(); this.a[k].addUpdateRange(0, n * this.a[k].itemSize); this.a[k].needsUpdate = true; }
  }
  clear() { this.l.length = 0; }
}
