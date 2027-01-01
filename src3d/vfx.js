// Impact effects in one batch: torn threads, rods, glints, lit smoke, drops and weather, all from one picture sheet that is painted on the graphics chip at start.
// Rules of the house: nothing brighter than 3 (2 for anything wider than 12 cm), no hoops, energy goes behind the fighters, and everything flies away from the attacker.
import * as THREE from 'three';
import { RIG } from './materials.js';
const N = 1100, rnd = (a, b) => a + Math.random() * (b - a), PI = Math.PI, CAP = [260, 600, 1100], FILL = [.35, .8, 1.4];
const NOISE = `float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }`;
// ---------- the sheet: 4 x 4 cells. 0-3 smoke, 4-7 threads along x, 8-9 contact stars, 10-11 lightning, 12-13 drops, 14 fluff, 15 torn paper ----------
const SVS = 'varying vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const SHEET = `varying vec2 v; ${NOISE} float fb(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 6; i++) { s += a * ns(p); p = mat2(1.62, 1.18, -1.18, 1.62) * p + 3.7; a *= .5; } return s * 1.016; }
float zig(float x, float s){ float y = 0., a = 1., f = 3.; for (int i = 0; i < 4; i++) { float q = x * f + s, k = floor(q); y += a * (mix(h(vec2(k, s)), h(vec2(k + 1., s)), q - k) - .5); a *= .52; f *= 2.1; } return y; }
float bolt(vec2 p, float s, float k){ float e = .004, y = zig(p.x, s) * k, g = (zig(p.x + e, s) * k - y) / e; return abs(p.y - y) / sqrt(1. + g * g); }
void main(){ vec2 g = v * 4., c = floor(g), p = ((fract(g) - .03125) / .9375) * 2. - 1.; float id = c.x + c.y * 4., s = id * 17.3 + 2.1, d = 0., n = .5, H = 0.;
 float rim = smoothstep(1., .84, max(abs(p.x), abs(p.y)));
 if (id < 3.5) { vec2 q = p * 1.25 + s, w = vec2(fb(q * 1.1 + 3.1), fb(q * 1.1 + 9.7)) - .5; float m = fb(q * 1.2 + w * 2.6), b = 1. - abs(2. * fb(q * 2.1 + w * 2.2 + 5.) - 1.); b = b * b; n = clamp((m - .5) * 2.2 + .5, 0., 1.); float r = length(p * vec2(1.12, 1.24) + w * .5); d = smoothstep(.98, .10, r + (.5 - m) * 1.0 - (b - .6) * .22) * (.62 + .38 * b); H = d * (.45 + .8 * b); }
 else if (id < 7.5) { float x = p.x * .5 + .5; for (int i = 0; i < 13; i++) { float f = float(i), a = h(vec2(f, s)), b = h(vec2(f + 31., s)), k = h(vec2(f + 57., s)); if (f > 7. + mod(s, 5.)) break; float y = ((f + .5 + (a - .5)) / (8. + mod(s, 5.)) * 2. - 1.) * mix(.25, .78, pow(x, .8)) + (ns(vec2(p.x * 1.1 + f * 7.1, s)) - .5) * .34 + (ns(vec2(p.x * 3.4, f + s)) - .5) * .07;
   float w = mix(.012, .050, b * b) * (.45 + .9 * ns(vec2(p.x * 2.3, f * 5. + s))), x0 = a * .34, x1 = 1. - k * .5, e = smoothstep(x0, x0 + .25, x) * smoothstep(x1, x1 - .45, x); float q = (p.y - y) / w; d = max(d, exp(-q * q) * e * (.4 + .6 * ns(vec2(p.x * 5., f * 3. + s))) * mix(1., 1.9, k)); }
   float sh = fb(vec2(p.x * 1.1 + s, p.y * 8. + ns(vec2(p.x * 1.6, s)) * 3.)); d = max(d, smoothstep(.46, .8, sh) * .6 * smoothstep(0., .35, x) * smoothstep(1., .4, x) * smoothstep(.85, .3, abs(p.y))); n = clamp(.5 + (fb(p * vec2(2.2, 5.) + s) - .5) * 1.6, 0., 1.); H = d * .6; }
 else if (id < 9.5) { float m = 0.; for (int i = 0; i < 13; i++) { float f = float(i); if (f > 11.5 + (id - 8.)) break; float a = (f + h(vec2(f, s)) * .9) / 12.5 * 6.2832, L = mix(.28, .95, pow(h(vec2(f + 9., s)), 1.5)); vec2 q = vec2(cos(a), sin(a)); float l = dot(p, q), o = abs(p.x * q.y - p.y * q.x), w = mix(.03, .065, h(vec2(f + 3., s))) * (1. - l / L) * smoothstep(-.02, .10, l); float k = l > 0. && l < L ? smoothstep(w, w * .15, o) * (1. - .55 * l / L) : 0.; if (f < 2.) k *= smoothstep(.03, .06, abs(l / L - .55)); m = max(m, k); } d = max(m, smoothstep(.17, .03, length(p) + (ns(p * 9. + s) - .5) * .07)); H = d * .3; }
 else if (id < 11.5) { float e = smoothstep(1., .8, abs(p.x)), b0 = bolt(p, s, .62), x1 = smoothstep(-.35, -.25, p.x) * smoothstep(.75, .35, p.x), x2 = smoothstep(.0, .1, p.x) * smoothstep(.95, .5, p.x); float b1 = bolt(p - vec2(0., (p.x + .3) * .62), s + 5., .5), b2 = bolt(p + vec2(0., p.x * .7), s + 11., .5); float w = .7 + .6 * ns(p * 6.);
   d = max(smoothstep(.030 * w, .004, b0) * e, max(smoothstep(.019 * w, .002, b1) * x1, smoothstep(.016 * w, .002, b2) * x2)); H = d * .3; }
 else if (id < 13.5) { for (int i = 0; i < 22; i++) { float f = float(i), a = h(vec2(f, s)) * 6.2832, r = sqrt(h(vec2(f + 9., s))) * .85; vec2 q = (p - vec2(cos(a), sin(a)) * r); float R = mix(.015, .085, pow(h(vec2(f + 4., s)), 3.)); float l = length(q * vec2(1., 1. + .5 * h(vec2(f, 3.)))); d = max(d, smoothstep(R, R * .7, l)); H = max(H, sqrt(max(0., 1. - l * l / (R * R))) * R * 4.); } }
 else if (id < 14.5) { float a = atan(p.y, p.x), r = length(p), f = ns(vec2(a * 9. + sin(r * 5.) * 1.2, r * 2. + s)) * .6 + ns(vec2(a * 24. + r * 4., s)) * .4; d = smoothstep(.95, .1, r + (.5 - f) * .8) * (.55 + .6 * f); n = f; H = d * (.5 + f * .5); }
 else { vec2 q = p + (vec2(ns(p * 4. + s), ns(p * 4. + s + 7.)) - .5) * .28; d = smoothstep(.72, .68, max(abs(q.x), abs(q.y * 1.35 + q.x * .2))); H = d * .2 + fb(p * 1.6) * .5; n = .6; }
 gl_FragColor = vec4(H, n, d * rim, 1.); }`;
const RELIEF = `varying vec2 v; uniform sampler2D t; void main(){ vec3 c = texture2D(t, v).rgb; float e = 1.5 / 1024.; vec2 d = vec2(texture2D(t, v + vec2(e, 0.)).r - texture2D(t, v - vec2(e, 0.)).r, texture2D(t, v + vec2(0., e)).r - texture2D(t, v - vec2(0., e)).r); gl_FragColor = vec4(normalize(vec3(-d * 9., 1.)).xy * .5 + .5, c.g, c.b); }`;
// ---------- drawing ----------
// iB how far the sprite is pulled towards the eye in depth only, so a blow on a round belly is not buried in it
// iP place, iV flight direction (or turn in x), iC colour and strength, iS size / half length / kind, iE how far torn apart, height to width (sign mirrors; above 1 = a thread sheet bent by the rest), lit, adds light (1 = only adds, .6 = also covers 40 % so colour holds on a bright sky)
const VS = `attribute vec3 iP; attribute vec3 iV; attribute vec4 iC; attribute vec3 iS; attribute vec4 iE; attribute float iB; uniform float uPx, uMir; uniform vec3 uHitP[2]; uniform vec3 uHitC[2]; varying vec2 vU; varying vec4 vC; varying vec4 vE; varying float vK; varying float vY; varying vec2 vA; varying vec3 vH;
void main(){ vU = position.xy * 2.; vC = iC; vK = iS.z; vE = iE; vec4 c = viewMatrix * vec4(iP, 1.); float m = uPx * max(-c.z, 0.), w = iS.x; vec2 a, q = position.xy;
 if (iS.y > 0.) { vec3 d = (viewMatrix * vec4(iV, 0.)).xyz; float l = length(d.xy); a = l > 1e-5 ? d.xy / l : vec2(1., 0.); if (w < m * 1.5) { vC.a *= max(.45, w / (m * 1.5)); w = m * 1.5; } q = a * position.x * (w * .5 + iS.y * (.3 + .7 * l / max(length(d), 1e-5))) * 2. + vec2(-a.y, a.x) * position.y * w; }
 else { a = vec2(cos(iV.x), sin(iV.x)); if (iE.w > .5) w = max(w, m * 2.6); q.y *= abs(iE.y); q = (a * q.x + vec2(-a.y, a.x) * q.y) * w; }
 vA = a; vY = iP.y + dot(viewMatrix[1].xyz, vec3(q, 0.)); vH = vec3(0.); for (int i = 0; i < 2; i++) { vec3 o = uHitP[i] - iP; vH += uHitC[i] / (.35 + dot(o, o) * 1.6); }
 c.xy += q; gl_Position = projectionMatrix * c; vec4 b = projectionMatrix * vec4(c.xy, c.z + iB, 1.); gl_Position.z = b.z / b.w * gl_Position.w; if (uMir > .5 && iE.z > .5) gl_Position = vec4(2., 2., 2., 1.); }`;
const FS = `uniform sampler2D uAtlas; uniform vec3 uAmb, uKey, uKeyD, uRim, uRim2; varying vec2 vU; varying vec4 vC; varying vec4 vE; varying float vK; varying float vY; varying vec2 vA; varying vec3 vH;
vec4 cell(float id, vec2 p){ float l = clamp(log2(max(length(dFdx(vU)), length(dFdy(vU))) * 120.), 0., 4.); return textureLod(uAtlas, (vec2(mod(id, 4.), floor(id / 4.)) + (p * .5 + .5) * .9375 + .03125) * .25, l); }
void main(){ float r = length(vU), a = 0., al = 1. - vE.w, ad = step(.01, vE.w); vec3 c = vC.rgb, cream = vec3(1., .87, .69) * max(c.r, max(c.g, c.b));
 if (vK > 15.5) { float id = vK - 16.; vec2 p = vU; if (id > 15.5) { id -= 16.; p = vec2(atan(vU.y, vU.x) / 1.3, (r - .74) / .25); } p.y *= sign(vE.y); float bd = abs(vE.y) - 1.; if (bd > 0.) p.y = p.y * (1. + bd) + bd * (p.x + 1.) * (p.x + 1.) * .5 - bd * .4; if (max(abs(p.x), abs(p.y)) > 1.) discard; vec4 t = cell(id, p); a = smoothstep(vE.x, vE.x + (id < 3.5 ? .75 : vE.z > .5 ? .5 : .22), t.a * (.55 + .9 * t.b)) * vC.a;
  if (vE.z > .5) { vec2 n = t.rg * 2. - 1.; n.y *= sign(vE.y); vec3 N = normalize(vec3(vA * n.x + vec2(-vA.y, vA.x) * n.y + vU * .35, .6)); vec3 L = uAmb + uKey * pow(dot(N, uKeyD) * .5 + .5, 2.) + (uRim * pow(max(dot(N, vec3(-.859, .42, -.28)), 0.), 2.) + uRim2 * pow(max(dot(N, vec3(.859, .42, -.28)), 0.), 2.)) * (1. - .6 * t.a) + vH; c = min(c * L * .318, vec3(.8)); a *= smoothstep(0., .22, vY + .02); }
  else if (vE.w > .5) c = mix(c, mix(c, cream, .6), smoothstep(.55, 1., t.a)); }
 else if (vK < .5) { a = pow(max(0., 1. - r), 2.2) * vC.a; c = mix(c, cream, pow(max(0., 1. - r), 5.)); }
 else if (vK < 1.5) a = smoothstep(.14, 0., abs(r - .84)) * vC.a;
 else if (vK < 3.5) a = (smoothstep(1., .7, r) * (smoothstep(.55, .95, r) * .8 + .12) + smoothstep(.25, 0., length(vU - vec2(-.35, .4)))) * vC.a;
 else if (vK < 4.5) a = smoothstep(1., .85, max(abs(vU.x), abs(vU.y) * 1.7 + vU.x * .3)) * vC.a;
 else if (vK > 6.5) { vec2 q = abs(vU) + .02; a = smoothstep(1.0, .55, pow(q.x, .5) + pow(q.y, .5)) * vC.a; a = min(vC.a, a + .55 * pow(max(0., 1. - r), 3.) * vC.a); c = mix(c, cream.bgr, smoothstep(.35, .0, r)); }
 else if (vK < 5.5) { a = smoothstep(1., .25, abs(vU.y)) * smoothstep(-1., .5, vU.x) * smoothstep(1., .82, vU.x) * vC.a; c = mix(c, cream, .5 * smoothstep(.2, .8, vU.x) * step(1., max(c.r, max(c.g, c.b)))); }
 else { float e = smoothstep(1., .8, r), rim = smoothstep(.45, .9, r) * e; vec2 k = vA * vU.x + vec2(-vA.y, vA.x) * vU.y; float hl = smoothstep(.34, .05, length(k - normalize(uKeyD.xy + 1e-4) * .42)); a = (.14 * e + .5 * rim) * vC.a; c = (c * (.25 * rim + .10 * e) * (uAmb + uKey * .5) * .318 + vec3(1.5) * hl * vC.a * e) / max(a, .01); }
 if (a < .004) discard;
 gl_FragColor = vec4(mix(c, c * a, ad), a * al);
 #ifdef TONE_MAPPING
  gl_FragColor.rgb *= mix(1., .6, ad);
 #endif
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb *= mix(a, min(1., a * 14.), ad); }`;
const KIND = { spark: 0, glow: 0, ring: 1, smoke: 2, bubble: 3, leaf: 4, rod: 5, drop: 6, quad: 7, strand: 20, star: 24, bolt: 26, drops: 28, fluff: 30, scrap: 31, arc: 36 };
const MANY = { smoke: 4, strand: 4, star: 2, bolt: 2, drops: 2, arc: 4 }, LIT = { smoke: 1, fluff: 1, scrap: 1 };
// what a struck body gives off, and the colour of the dust on each floor
const SPRAY = { gpt: 'sweat', gemini: 'volt', claude: 'lint', grok: 'grit', deepseek: 'water', muse: 'fluff' };
const GROUND = { library: '#8A6A50', city: '#7F86A0', observatory: '#9A9CAE', launchpad: '#B5714A', plaza: '#A98AA0', runway: '#B9B9B4', trench: '#6F8F8C', paris: '#8F8478', core: '#6a5570' };
const EDGE = { hit: '#FFB45A', counter: '#FF3A55', punish: '#FFD02E', wall: '#FFC27A' };
export class VFX {
  constructor(scene, r) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]).map(v => v * .5), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = {}; for (const [k, n] of [['iP', 3], ['iV', 3], ['iC', 4], ['iS', 3], ['iE', 4], ['iB', 1]]) { const b = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, this.a[k] = b); }
    const V = () => ({ value: new THREE.Vector3() }), C = () => ({ value: new THREE.Color(0, 0, 0) });
    this.u = { uAtlas: { value: null }, uPx: { value: .001 }, uMir: { value: 0 }, uAmb: C(), uKey: C(), uKeyD: V(), uRim: C(), uRim2: C(), uHitP: { value: [new THREE.Vector3(), new THREE.Vector3()] }, uHitC: { value: [new THREE.Color(), new THREE.Color()] } };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 20; this.g = g; scene.add(this.mesh); this.l = []; this.c = new THREE.Color(); this.air = []; this.lights = []; this.tier = 2; this.turn = 0; this.gnd = [.3, .27, .24]; this.ord = [];
    // the floor's mirror picture leaves smoke out below full graphics
    this.mesh.onBeforeRender = (R, s, cam) => { const k = this.tier < 2 && cam.matrixWorldInverse.determinant() < 0 ? 1 : 0; if (this.u.uMir.value !== k) { this.u.uMir.value = k; m.uniformsNeedUpdate = true; } };
    for (let i = 0; i < 2; i++) { const p = new THREE.PointLight(0xffffff, 0, 7, 1.6); p.position.set(0, 1, 1); scene.add(p); this.lights.push({ p, v: 0 }); }
    if (r) this.bake(r);
  }
  // paints the sheet; again after the graphics context was lost
  bake(r) {
    const o = { depthBuffer: false, type: THREE.HalfFloatType }, a = new THREE.WebGLRenderTarget(1024, 1024, o), b = this.sheet = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const old = r.getRenderTarget(), sc = new THREE.Scene(), cam = new THREE.Camera(), me = new THREE.Mesh(q); me.frustumCulled = false; sc.add(me);
    for (const [fs, to, t] of [[SHEET, a, null], [RELIEF, b, a.texture]]) { const m = me.material = new THREE.ShaderMaterial({ vertexShader: SVS, fragmentShader: fs, uniforms: { t: { value: t } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending }); r.setRenderTarget(to); r.render(sc, cam); m.dispose(); }
    r.setRenderTarget(old); a.dispose(); q.dispose(); this.u.uAtlas.value = b.texture;
  }
  stage(k) { this.c.set(GROUND[k] || '#8A6A50'); this.gnd = [this.c.r, this.c.g, this.c.b]; }
  add(k, x, y, z, o) {
    if (this.l.length >= CAP[this.tier] - 120) return null;
    const p = { k: KIND[k], x, y, z, vx: 0, vy: 0, vz: 0, g: 0, d: 1, t: 0, life: 20, s: .1, st: 0, grow: 0, a: 1, c: null, c1: null, c2: null, rot: Math.random() * 6.3, rv: 0, e0: .05, e1: .05, as: 1, lit: LIT[k] || 0, add: 1, ex: 0, dec: 1, tr: 0, tw: 0, jit: 0, hot: 0, zb: 0 }; Object.assign(p, o); if (!p.c) p.c = [1, 1, 1]; if (p.c1 && !p.c2) p.c2 = p.c1;
    if (k === 'smoke') { p.k = 16; p.sm = 1; p.s0 = p.s; p.gs = p.grow * p.life; p.grow = 0; p.e1 = o.e1 || .9; if (!o.rv) p.rv = rnd(-.01, .01); }
    if (k === 'spark' && p.st) p.k = 5; if (MANY[k]) { p.k += Math.random() * MANY[k] | 0; } if (p.lit || k === 'leaf' || k === 'drop') p.add = 0; if (p.k > 15 && Math.random() < .5) p.as = -p.as;
    if (p.add && !p.hot) { const top = p.s > .12 ? 2 : 3, q = Math.max(p.c[0], p.c[1], p.c[2]); if (q > top) p.c = [p.c[0] * top / q, p.c[1] * top / q, p.c[2] * top / q]; }
    this.l.push(p); return p;
  }
  col(h, k = 1) { this.c.set(h); return [this.c.r * k + .02 * k, this.c.g * k + .02 * k, this.c.b * k + .02 * k]; }
  // colour h with its strongest channel at k, mixed by m towards hot cream
  hue(h, k = 1, m = 0) { const c = this.c.set(h), q = k / Math.max(c.r, c.g, c.b, .01), f = (v, w) => (v * q) * (1 - m) + w * k * m; return [f(c.r, 1), f(c.g, .87), f(c.b, .69)]; }
  light(x, y, z, h, v) { const l = this.lights[0].v < this.lights[1].v ? this.lights[0] : this.lights[1]; l.p.position.set(x, y, z); l.p.color.set(h); l.v = Math.min(v, 6); }
  // ---- layers ----
  // threads that shoot out from the contact and tear apart; base = middle direction, w = half the cone
  fan(x, y, z, base, w, n, len, life, c, o) { n = Math.max(2, Math.round(n * [.5, .75, 1][this.tier])); for (let i = 0; i < n; i++) { const a = base + ((i + rnd(.1, .9)) / n * 2 - 1) * w, q = len * rnd(.6, 1.15); this.add('strand', x, y, z + rnd(-.06, .06), Object.assign({ vx: Math.cos(a), vy: Math.sin(a), vz: rnd(-.25, .25), s: q * rnd(.3, .5), st: q * .5, ex: 1, as: 1 + rnd(.05, .3), life: life * rnd(.8, 1.2), c, e0: .02, e1: .75, add: .6 }, o, o && o.wide ? { s: q * rnd(.55, .9), as: 1 + rnd(.35, .8), rv: 0 } : null)); } }
  // short glowing splinters that cool from cream to dark red and bounce once
  rods(x, y, z, dir, n, v0, v1, h, o) { n = Math.ceil(n * [.5, .75, 1][this.tier]); const c = this.hue(h, 2.6, .55), c1 = this.hue(h, 1.7), c2 = this.hue(h, .3); for (let i = 0; i < n; i++) { const a = o && o.any ? rnd(0, 6.3) : rnd(-1.05, 1.05) * (Math.random() < .15 ? 1.5 : .9) + .12, v = rnd(v0, v1); this.add('rod', x, y, z + rnd(-.2, .25), Object.assign({ vx: Math.cos(a) * v * dir, vy: Math.sin(a) * v, vz: rnd(-.02, .045), g: .004, d: .92, zb: rnd(-.1, .7), add: .6, s: rnd(.010, .018), st: rnd(.03, .075), life: rnd(14, 34), c, c1, c2 }, o && o.p)); } }
  glints(x, y, z, n, h, v = .05, o) { n = Math.ceil(n * [.5, .75, 1][this.tier]); const c = this.hue(h, 2.6, .4); for (let i = 0; i < n; i++) { const a = rnd(0, 6.3), q = rnd(.2, 1) * v; this.add('glow', x + rnd(-.05, .05), y + rnd(-.05, .05), z + rnd(0, .25), Object.assign({ vx: Math.cos(a) * q, vy: Math.sin(a) * q + .003, vz: rnd(-.01, .02), d: .9, g: .0002, s: rnd(.022, .040), life: rnd(20, 45), c, tw: 1, zb: .5, add: .7 }, o)); } }
  puffs(x, y, z, n, s, dir, o) { if (!this.tier) n = Math.ceil(n * .4); for (let i = 0; i < n; i++) this.add('smoke', x + rnd(-.08, .08), y + rnd(-.1, .1), z + rnd(-.08, .08), Object.assign({ vx: dir * rnd(.012, .05), vy: rnd(-.004, .016), d: .9, s: s * rnd(.8, 1.2), grow: s * .045, life: rnd(26, 40), c: [.56, .54, .52], a: .42 }, o)); }
  star(x, y, z, s, life, h, k = 2.6) { this.add('star', x, y, z, { s: s * 1.15, life, c: this.hue(h, k), dec: .62, hot: 1, e0: .02, e1: .25, zb: 1, add: .6, rv: .05 }); this.add('glow', x, y, z, { s: s * .36, life, c: this.hue(h, k, .5), dec: .5, hot: 1, zb: 1 }); this.add('glow', x, y, z, { s: s * 1.5, life: life + 3, c: this.hue(h, .32), zb: .6 }); }
  spray(x, y, z, dir, n, id) {
    const t = SPRAY[id]; if (!t) return; n = Math.ceil(n * [.4, .7, 1][this.tier]); const fly = (k, v0, v1, o) => { const a = rnd(-.6, .6) + .15, v = rnd(v0, v1); this.add(k, x, y, z + rnd(-.05, .2), Object.assign({ vx: Math.cos(a) * v * dir, vy: Math.sin(a) * v + .012, vz: rnd(-.015, .03) }, o)); };
    if (t === 'volt') { this.quad(x, y, z, 1, dir); return; }
    if (t === 'sweat' || t === 'water') { if (t === 'water') n *= 1.6; for (let i = 0; i < n; i++) fly('drop', .04, .12, { g: .006, d: .985, s: rnd(.010, .020), st: .004, tr: .25, life: rnd(24, 40), c: t === 'water' ? [.55, .8, .95] : [.85, .85, .85] }); }
    else if (t === 'fluff') for (let i = 0; i < n * .5; i++) fly('fluff', .02, .07, { g: .0012, d: .93, s: rnd(.035, .065), life: rnd(45, 65), rv: rnd(-.08, .08), c: [.9, .48, .36], a: .95, e1: .3 });
    else if (t === 'lint') for (let i = 0; i < n * .6; i++) fly('fluff', .015, .05, { g: .0006, d: .92, s: rnd(.012, .03), as: rnd(.25, .8), life: 40, rv: rnd(-.1, .1), c: [.85, .78, .62], a: .85, e1: .3 });
    else { for (let i = 0; i < n; i++) fly('scrap', .03, .1, { g: .006, d: .97, s: rnd(.008, .018), rv: rnd(-.3, .3), life: rnd(20, 34), c: [.10, .09, .14], a: 1 }); if (y > 1.35) this.glints(x, y, z + .1, 4, '#c9b8ff', .05); }
  }
  quad(x, y, z, pw = 1, dir = 0) { for (let i = 0; i < 2 + pw * 2; i++) { const a = rnd(0, 6.3), v = rnd(.01, .05); this.add('quad', x + rnd(-.08, .08), y + rnd(-.08, .08), z + .1, { vx: Math.cos(a) * v + dir * .02, vy: Math.sin(a) * v + .006, d: .93, s: rnd(.07, .13) * (1 + pw * .25), rot: rnd(-.25, .25), life: rnd(14, 30), c: this.hue(i % 2 ? '#8A6FFF' : '#7FE6FF', 2.2, .1), tw: 1, zb: .8, add: .7 }); } for (let i = 1; i < pw; i++) this.add('bolt', x + dir * .1, y, z, { s: .6 + i * .2, as: .5, life: 9, jit: 2, c: this.hue(i % 2 ? '#7A6CFF' : '#5FB8FF', 2.2), hot: 1, e0: .03, e1: .3, zb: .7, add: .7 }); }
  // ---- recipes ----
  // kind: hit, special, counter, punish, wall, rapid (many blows in a row), final. who = struck fighter's id, h = the move's own colour
  hit(x, y, z, dir, pw, kind = 'hit', who = '', h, by = '') {
    if (by === 'gemini' && (kind === 'hit' || kind === 'special')) h = pw > 1 ? '#8A6FFF' : '#6FD8FF'; const e = EDGE[kind] && !(kind === 'hit' && h) ? EDGE[kind] : h && !/^#fff/i.test(h) ? h : EDGE.hit, c = kind === 'hit' && !h && pw > 1 ? '#FF8A2E' : e, i = pw - 1, rapid = kind === 'rapid', low = y < .5, body = !low && y < 1.2, base = dir > 0 ? 0 : PI, strong = pw > 2 || kind === 'counter' && pw > 1;
    if (!rapid) this.light(x - dir * .35, y + .1, 1.35, c, [2.4, 3.6, 4.8][i]);
    if (kind !== 'wall') this.star(x, y, z, [.42, .62, .84][i] * (body && pw < 3 ? .8 : 1), [4, 5, 6][i], c);
    const tn = rapid ? [.7, -.44, .17][this.turn++ % 3] * dir : 0, w = low ? .35 : .96;
    this.fan(x + dir * .05, y, z - .25, base + tn, w, [8, 12, 13][i], [.9, 1.35, 1.7][i], [10, 14, 17][i], this.hue(c, [1.9, 1.9, 1.6][i], .12), { zb: .1 });
    if (pw > 1 && !rapid) this.fan(x, y, z - .35, base + .3 * dir, w * 1.4, [0, 6, 9][i], [0, 1.25, 1.7][i], [0, 26, 34][i], [.7, .69, .68], { add: 0, lit: 1, a: .7, e0: .0, e1: .55, zb: .5, wide: 1 });
    if (strong) this.fan(x, y, z - .45, base, 1.5, kind === 'counter' ? 6 : 4, 1.7, 11, [.012, .01, .014], { add: 0, a: .8, s: .42, e1: .7 });
    this.rods(x, y, z, dir, [12, 24, 38][i] * (rapid ? .5 : 1), .05, [.12, .16, .19][i], c);
    this.glints(x, y, z, [10, 26, 44][i] * (rapid ? .5 : 1), c); if (kind === 'punish') this.glints(x, y, z + .1, 16, c, .12, { s: .036, vy: .07, g: .003, d: .95 });
    if (pw > 1) this.puffs(x + dir * .1, y, z - .3, [0, 4, 7][i] + (kind === 'wall' ? 2 : 0), [0, .34, .46][i], dir); if (body && !rapid) this.puffs(x, y, z - .05, 3, .2, dir, { a: .3, life: 22 }); if (low) this.dust(x, 3, .8);
    if (pw > 2 && this.tier) for (let j = 0; j < 3; j++) this.add('glow', x + dir * rnd(.1, .6), y + rnd(-.3, .4), rnd(2, 4), { vx: dir * rnd(.02, .05), vy: rnd(0, .02), vz: .02, s: .09, life: 16, c: this.hue(c, 1), a: .25 });
    if (by === 'gemini') this.quad(x, y, z, pw, dir); // his blows leave four-pointed stars and blue-violet lightning
    if (!rapid) this.spray(x, y, z, dir, [4, 9, 16][i], who);
  }
  // a torn crescent thrown back at the attacker, splinters across the line of attack. No star: nobody was hurt
  block(x, y, z, dir, pw = 1, h) {
    const c = h || '#8FC8FF', r = dir > 0 ? PI : 0; this.light(x - dir * .3, y, 1.4, c, 1 + pw * .7);
    for (let i = 0; i < 2; i++) this.add('arc', x + dir * (.27 + i * .05), y, z, { s: .95 + i * .2, rot: r + rnd(-.12, .12), life: 9 + i * 3, grow: .010, c: this.hue(c, 1.9 - i * .7), e0: .02, e1: .55, hot: 1, zb: 1, add: .6 }); this.add('glow', x, y, z, { s: .5, life: 5, c: this.hue(c, .8), zb: .8 });
    this.rods(x - dir * .03, y, z, dir, pw > 1 ? 16 : 10, .06, .14, c, { p: { zb: .8 } }); for (let n = this.l.length - 1, j = 0; n >= 0 && j < 16 && this.l[n].k === 5; n--, j++) { const p = this.l[n], v = Math.hypot(p.vx, p.vy), a = rnd(-.9, 2.2); p.vy = Math.sin(a + .5) * v; p.vz = Math.cos(a) * v * .6; p.vx = -dir * rnd(0, .02); }
    this.puffs(x, y, z - .1, 2, .14, -dir * .4, { a: .22, life: 20 }); for (let i = 0; i < 3; i++) this.add('smoke', x + dir * rnd(.35, .6), .12, rnd(-.1, .25), { vx: dir * rnd(.01, .03), vy: .003, d: .9, s: .28, as: .6, grow: .01, life: 26, c: this.gnd, a: .45 });
  }
  // perfect guard and low parry: a cold star, lightning that jumps every other frame, a cloud of glints
  parry(x, y, z, dir) {
    const c = '#4DE3FF'; this.light(x - dir * .1, y, 1.4, c, 4); this.star(x, y, z, .7, 6, c, 2.6); for (let i = 0; i < 3; i++) this.add('bolt', x, y, z, { s: .95 + i * .15, as: .55, life: 11, jit: 2, c: this.hue(c, 2.4), hot: 1, e0: .03, e1: .3, zb: 1 - i * .5, add: .7 });
    this.fan(x, y, z - .3, dir > 0 ? PI : 0, 2.6, 11, .9, 13, this.hue(c, 1.4)); this.glints(x, y, z, 24, c, .08); this.rods(x, y, z, -dir, 8, .06, .13, c);
  }
  dust(x, n = 5, k = 1, c = this.gnd) { for (let i = 0; i < n; i++) { const q = rnd(-1, 1); this.add('smoke', x + q * .2, .12 + rnd(0, .03), rnd(-.3, .4), { vx: q * .045 * k, vy: rnd(.001, .006) * k, vz: rnd(-.005, .015), d: .93, s: rnd(.28, .42) * k, as: .62, grow: .013 * k, life: rnd(26, 44), c, a: .5 }); } }
  // energy let go in all directions: threads behind, splinters and glints in front
  burst(x, y, h, n = 40, v = .12, k = 1) { const c = this.hue(h, .9, .05); this.fan(x, y, -.35, 0, PI, 6 + 10 * k, .5 + .9 * k, 10 + 6 * k, c); this.rods(x, y, .1, 1, Math.min(n * .5, 26), v * .35, v, h, { any: 1 }); this.glints(x, y, .1, Math.min(n * .6, 30), h, v * .6); this.add('glow', x, y, -.3, { s: .5 + k * .9, life: 9, c: this.hue(h, .55) }); if (k < .7) this.star(x, y, .1, .3, 3, h, 2.2); this.light(x, y, 1, h, 2 + 4 * k * k); }
  // quiet power: a few threads rising off a body (what used to be a hoop)
  pulse(x, y, h, k = 1) { this.fan(x, y, -.35, PI / 2, 2.2, 6 + 5 * k, .5 + .4 * k, 14, this.hue(h, .8)); this.glints(x, y, .1, 10 + 8 * k, h, .07); this.light(x, y, 1, h, 1.5 + k); }
  charge(x, y, h, r = 1.1) { const c = this.col(h, 2.2); for (let i = 0; i < 3; i++) { const a = rnd(0, 6.3), q = rnd(.6, 1) * r; this.add('spark', x + Math.cos(a) * q, y + Math.sin(a) * q, rnd(-.2, .5), { vx: -Math.cos(a) * q / 15, vy: -Math.sin(a) * q / 15, s: .01, st: .6, tr: 1, life: 14, c }); } }
  weather(kind, h, cx, lite) {
    const A = this.air; if (this.ak !== kind) { A.length = 0; this.ak = kind; const n = { dust: 46, rain: 110, petals: 34, bubbles: 40, embers: 60 }[kind] * (lite ? .4 : 1) | 0; for (let i = 0; i < n; i++) A.push({ x: rnd(-9, 9), y: rnd(0, 6), z: rnd(-7, 3.4), p: rnd(0, 6.3), q: rnd(.5, 1.5) }); }
    if (this.ah !== h) { this.ah = h; this.ac = this.col(h, 1); } this.cx = cx;
  }
  step(dt) {
    const L = this.l; for (let n = 0; n < dt; n++) for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; if (++p.t > p.life) { L[i] = L[L.length - 1]; L.pop(); continue; } if (p.ex) continue; p.vy -= p.g; p.vx *= p.d; p.vy *= p.d; p.vz *= p.d; p.x += p.vx; p.y += p.vy; p.z += p.vz; p.s += p.grow; p.rot += p.rv; if (p.jit && p.t % p.jit === 0) { p.rot = Math.random() * 6.3; p.k = 26 + (Math.random() * 2 | 0); p.as = -p.as; } if (p.g && p.y < .02) { p.y = .02; p.vy *= -.35; p.vx *= .7; if (p.k === 6) p.t = p.life; } }
    for (const l of this.lights) { l.v *= Math.pow(.72, dt); l.p.intensity = l.v < .05 ? 0 : l.v; }
  }
  put(x, y, z, vx, vy, vz, r, g, b, a, s, st, k, er, as, lit, ad, zb = 0) {
    const n = this.n; if (n >= N) return; const A = this.a, P = A.iP.array, V = A.iV.array, C = A.iC.array, S = A.iS.array, E = A.iE.array; let i = n * 3, j = n * 4;
    P[i] = x; P[i + 1] = y; P[i + 2] = z; V[i] = vx; V[i + 1] = vy; V[i + 2] = vz; S[i] = s; S[i + 1] = st; S[i + 2] = k; C[j] = r; C[j + 1] = g; C[j + 2] = b; C[j + 3] = a; E[j] = er; E[j + 1] = as; E[j + 2] = lit; E[j + 3] = ad; A.iB.array[n] = zb; this.n = n + 1;
  }
  draw(p) {
    const k = Math.max(0, p.t - 1) / p.life, c = p.c; let r = c[0], g = c[1], b = c[2], a = p.a, s = p.s, st = p.st, x = p.x, y = p.y, z = p.z;
    if (p.c1) { const q = k < .4 ? k / .4 : (k - .4) / .6, A = k < .4 ? c : p.c1, B = k < .4 ? p.c1 : p.c2; r = A[0] + (B[0] - A[0]) * q; g = A[1] + (B[1] - A[1]) * q; b = A[2] + (B[2] - A[2]) * q; }
    if (p.dec < 1) { const q = Math.pow(p.dec, Math.max(0, p.t - 1)); r *= q; g *= q; b *= q; } else if (p.sm) a *= Math.min(1, k * 7 + .35); else if (p.k < 16 || p.k > 29) a *= 1 - k * k; else a *= 1 - k * k * k;
    if (p.sm) s = p.s0 + p.gs * (1 - Math.exp(-3 * k)); if (p.tw) a *= .55 + .45 * Math.sin(p.t * 1.4 + p.rot * 9); const er = p.e0 + (p.e1 - p.e0) * k;
    if (p.ex) { const q = 1 - Math.exp(-7 * (p.t / p.life)), o = st * (q + .5 * k * k); st *= q; x += p.vx * o; y += p.vy * o; z += p.vz * o; }
    if (st) { if (p.tr) st = Math.hypot(p.vx, p.vy) * p.st * (p.k === 6 ? 0 : 1) + (p.k === 6 ? Math.hypot(p.vx, p.vy) * p.tr : 0); this.put(x, y, z, p.vx, p.vy, p.vz, r, g, b, a, p.k === 5 ? s * (1 - k * .4) : s, Math.max(st, 1e-4), p.k, er, p.as, p.lit, p.add, p.zb); }
    else this.put(x, y, z, p.rot, 0, 0, r, g, b, a, s, 0, p.k, er, p.as, p.lit, p.add, p.zb);
  }
  flush(t, cam, key, px = 720) {
    this.n = 0; const U = this.u, c = this.ac, wrap = x => { const r = (x - this.cx + 9) % 18; return this.cx - 9 + (r < 0 ? r + 18 : r); };
    let zx = 0, zy = 0, zz = 1, zw = 0, pl = 1; if (cam) { const e = cam.matrixWorldInverse.elements, P = cam.projectionMatrix.elements; zx = e[2]; zy = e[6]; zz = e[10]; zw = e[14]; pl = Math.abs(P[0] * P[5]) / 4; U.uPx.value = 2 / (P[5] * px); }
    if (key) { U.uKey.value.copy(key.color).multiplyScalar(key.intensity); U.uKeyD.value.copy(key.position).sub(key.target.position).normalize(); if (cam) U.uKeyD.value.transformDirection(cam.matrixWorldInverse); U.uRim.value.copy(RIG.uRimLc.value).multiplyScalar(.6); U.uRim2.value.copy(RIG.uRimRc.value).multiplyScalar(.6); U.uAmb.value.copy(RIG.uFillC.value).multiplyScalar(.6); this.c.copy(RIG.uRimLc.value).add(RIG.uRimRc.value).multiplyScalar(.03); U.uAmb.value.add(this.c); }
    for (let i = 0; i < 2; i++) { const l = this.lights[i]; U.uHitP.value[i].copy(l.p.position); U.uHitC.value[i].copy(l.p.color).multiplyScalar(l.v * .55); }
    if (c) for (const p of this.air) { const q = p.q, w = Math.sin(t * .02 * q + p.p);
      if (this.ak === 'dust') this.put(wrap(p.x + t * .003 * q), (p.y + t * .0012 * q + w * .1) % 6, p.z, 0, 0, 0, c[0], c[1], c[2], .35 + .3 * Math.sin(t * .03 + p.p * 3), .028 * q, 0, 0, 0, 1, 0, 1);
      else if (this.ak === 'rain') { const y = 7 - ((p.y * 1.3 + t * .17 * q) % 7.2); this.put(wrap(p.x - t * .008), y, p.z, -.02, -.3, 0, c[0], c[1], c[2], .16, .010, .22, 0, 0, 1, 0, 1); }
      else if (this.ak === 'petals') { const y = 6 - ((p.y + t * .012 * q) % 6.2); this.put(wrap(p.x + t * .009 * q + w * .3), y, p.z, t * .03 * q + p.p, 0, 0, c[0] * .9, c[1] * .9, c[2] * .9, .85, .075, 0, 4, 0, 1, 0, 0); }
      else if (this.ak === 'bubbles') this.put(wrap(p.x + w * .15), (p.y + t * .012 * q) % 6.2, p.z, 0, 0, 0, c[0], c[1], c[2], .5, .05 * q, 0, 3, 0, 1, 0, 1);
      else this.put(wrap(p.x + w * .4), (p.y + t * .018 * q) % 6.2, p.z, .1, 1, 0, c[0] * 2.4, c[1] * 2.4, c[2] * 2.4, .8, .022 * q, .03, 0, 0, 1, 0, 1); }
    // surfaces first, far to near, then everything that only adds light. Smoke stops when it would cover too much of the picture
    const O = this.ord; O.length = 0; for (const p of this.l) { p.vd = -(zx * p.x + zy * p.y + zz * p.z + zw); if (p.vd > .6 && !p.add) O.push(p); } O.sort((a, b) => b.vd - a.vd);
    let f = 0; for (const p of O) { if (p.sm) { const s = p.s0 + p.gs, q = s * s * Math.abs(p.as) * pl / (p.vd * p.vd); if (f + q > FILL[this.tier]) continue; f += q; } this.draw(p); }
    for (const p of this.l) if (p.add && p.vd > .6) this.draw(p);
    const n = this.n; this.g.instanceCount = n; for (const k in this.a) { this.a[k].clearUpdateRanges(); this.a[k].addUpdateRange(0, n * this.a[k].itemSize); this.a[k].needsUpdate = true; }
  }
  clear() { this.l.length = 0; }
}
