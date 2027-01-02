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
 else if (id < 7.5) { float x = p.x * .5 + .5; for (int i = 0; i < 19; i++) { float f = float(i), a = h(vec2(f, s)), b = h(vec2(f + 31., s)), k = h(vec2(f + 57., s)); if (f > 12. + mod(s, 5.)) break; float y = ((f + .5 + (a - .5)) / (13. + mod(s, 5.)) * 2. - 1.) * mix(.25, .78, pow(max(x, 0.), .8)) + (ns(vec2(p.x * 1.1 + f * 7.1, s)) - .5) * .34 + (ns(vec2(p.x * 3.4, f + s)) - .5) * .07;
   float x0 = a * .34, x1 = .97 - k * .5, e = smoothstep(x0, x0 + .25, x) * smoothstep(x1, x1 - .45, x), w = mix(.009, .038, b * b) * (.45 + .9 * ns(vec2(p.x * 2.3, f * 5. + s))) * (.10 + .90 * e); float q = (p.y - y) / w; d = max(d, exp(-q * q) * e * (.4 + .6 * ns(vec2(p.x * 5., f * 3. + s))) * mix(1., 1.9, k)); }
   float sh = fb(vec2(p.x * 1.1 + s, p.y * 8. + ns(vec2(p.x * 1.6, s)) * 3.)); d = max(d, smoothstep(.46, .8, sh) * .42 * smoothstep(0., .35, x) * smoothstep(1., .4, x) * smoothstep(.85, .3, abs(p.y))); n = clamp(.5 + (fb(p * vec2(2.2, 5.) + s) - .5) * 1.6, 0., 1.); H = d * .6; }
 else if (id < 9.5) { float m = 0.; for (int i = 0; i < 13; i++) { float f = float(i); if (f > 11.5 + (id - 8.)) break; float a = (f + h(vec2(f, s)) * .9) / 12.5 * 6.2832, L = mix(.28, .95, pow(h(vec2(f + 9., s)), 1.5)); vec2 q = vec2(cos(a), sin(a)); float l = dot(p, q), o = abs(p.x * q.y - p.y * q.x), w = mix(.03, .065, h(vec2(f + 3., s))) * (1. - l / L) * smoothstep(-.02, .10, l); float k = l > 0. && l < L ? smoothstep(w, w * .15, o) * (1. - .55 * l / L) : 0.; if (f < 2.) k *= smoothstep(.03, .06, abs(l / L - .55)); m = max(m, k); } d = max(m, smoothstep(.17, .03, length(p) + (ns(p * 9. + s) - .5) * .07)); H = d * .3; }
 else if (id < 11.5) { float e = smoothstep(1., .8, abs(p.x)), b0 = bolt(p, s, .62), x1 = smoothstep(-.35, -.25, p.x) * smoothstep(.75, .35, p.x), x2 = smoothstep(.0, .1, p.x) * smoothstep(.95, .5, p.x); float b1 = bolt(p - vec2(0., (p.x + .3) * .62), s + 5., .5), b2 = bolt(p + vec2(0., p.x * .7), s + 11., .5); float w = .7 + .6 * ns(p * 6.);
   d = max(smoothstep(.030 * w, .004, b0) * e, max(smoothstep(.019 * w, .002, b1) * x1, smoothstep(.016 * w, .002, b2) * x2)); H = d * .3; }
 else if (id < 13.5) { for (int i = 0; i < 22; i++) { float f = float(i), a = h(vec2(f, s)) * 6.2832, r = sqrt(h(vec2(f + 9., s))) * .85; vec2 q = (p - vec2(cos(a), sin(a)) * r); float R = mix(.015, .085, pow(h(vec2(f + 4., s)), 3.)); float l = length(q * vec2(1., 1. + .5 * h(vec2(f, 3.)))); d = max(d, smoothstep(R, R * .7, l)); H = max(H, sqrt(max(0., 1. - l * l / (R * R))) * R * 4.); } }
 else if (id < 14.5) { vec2 q = p * 1.5 + s, w = vec2(fb(q + 3.), fb(q + 9.)) - .5; float m = fb(q * 1.3 + w * 3.), f = 1. - abs(2. * fb(q * 3.4 + w * 5.) - 1.), g1 = 1. - abs(2. * ns(q * 9. + w * 14.) - 1.); f = f * f * .65 + g1 * .35; d = smoothstep(1., .30, length(p * vec2(1., 1.12) + w * .5) + (.5 - m) * .6) * (.34 + .95 * f); n = f; H = d * (.6 + f * .5); } // a tuft: curled threads round a soft middle
 else { vec2 q = p + (vec2(ns(p * 4. + s), ns(p * 4. + s + 7.)) - .5) * .28; float m = -1.; for (int i = 0; i < 6; i++) { float f = float(i), a = (f + h(vec2(f, s)) * .8) * 1.047; m = max(m, dot(mix(p, q, .5), vec2(cos(a), sin(a))) - mix(.26, .78, h(vec2(f + 9., s)))); } d = smoothstep(.02, -.02, m); H = d * .2 + fb(p * 1.6) * .5; n = .6; } // a splinter with six uneven sides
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
 c.xy += q; gl_Position = projectionMatrix * c; vec4 b = projectionMatrix * vec4(c.xy, min(c.z + iB, -.2), 1.); gl_Position.z = b.z / b.w * gl_Position.w; if (uMir > .5 && iE.z > .5) gl_Position = vec4(2., 2., 2., 1.); }`;
const FS = `uniform sampler2D uAtlas; uniform vec3 uAmb, uKey, uKeyD, uRim, uRim2; varying vec2 vU; varying vec4 vC; varying vec4 vE; varying float vK; varying float vY; varying vec2 vA; varying vec3 vH;
vec4 cell(float id, vec2 p){ float l = clamp(log2(max(length(dFdx(vU)), length(dFdy(vU))) * 120.), 0., 4.); return textureLod(uAtlas, (vec2(mod(id, 4.), floor(id / 4.)) + (p * .5 + .5) * .9375 + .03125) * .25, l); }
void main(){ float r = length(vU), a = 0., al = 1. - vE.w, ad = step(.01, vE.w); vec3 c = vC.rgb, cream = vec3(1., .87, .69) * max(c.r, max(c.g, c.b));
 if (vK > 15.5) { float id = vK - 16.; vec2 p = vU; if (id > 15.5) { id -= 16.; p = vec2(atan(vU.y, vU.x + 1e-5) / 1.3, (r - .74) / .25); } p.y *= sign(vE.y); float bd = abs(vE.y) - 1.; if (bd > 0.) p.y = p.y * (1. + bd) + bd * (p.x + 1.) * (p.x + 1.) * .5 - bd * .4; if (max(abs(p.x), abs(p.y)) > 1.) discard; vec4 t = cell(id, p); float er = vE.x, sf = id < 3.5 ? .75 : vE.z > .5 ? .5 : .22; if (id > 3.5 && id < 7.5) { float q = clamp(log2(max(length(dFdx(vU)), length(dFdy(vU))) * 120. + 1e-4) * .4, 0., 1.); sf = mix(.5, .15, q); er *= mix(1., .5, q); } a = smoothstep(er, er + sf, t.a * (.55 + .9 * t.b)) * vC.a; // small threads are paler in the sheet's small pictures: they tear later
  if (vE.z > .5) { vec2 n = t.rg * 2. - 1.; n.y *= sign(vE.y); vec3 N = normalize(vec3(vA * n.x + vec2(-vA.y, vA.x) * n.y + vU * .35, .6)); vec3 L = uAmb + uKey * pow(max(dot(N, uKeyD) * .5 + .5, 0.), 2.) + (uRim * pow(max(dot(N, vec3(-.859, .42, -.28)), 0.), 2.) + uRim2 * pow(max(dot(N, vec3(.859, .42, -.28)), 0.), 2.)) * (1. - .6 * t.a) + vH * (id > 14.5 ? .25 : 1.); c = min(c * L * .318, vec3(.8)); a *= smoothstep(0., .22, vY + .02); }
  else if (vE.w > .5) { c = mix(c, mix(c, cream, .6), smoothstep(.55, 1., t.a)); if (id > 3.5 && id < 7.5) { float u = p.x * .5 + .5; c *= 1.3 - .75 * u; a *= 1. - .35 * u; } } }
 else if (vK < .5) { a = pow(max(0., 1. - r), 2.2) * vC.a; c = mix(c, cream, pow(max(0., 1. - r), 5.)); }
 else if (vK < 1.5) a = smoothstep(.14, 0., abs(r - .84)) * vC.a;
 else if (vK < 3.5) a = (smoothstep(1., .7, r) * (smoothstep(.55, .95, r) * .8 + .12) + smoothstep(.25, 0., length(vU - vec2(-.35, .4)))) * vC.a;
 else if (vK < 4.5) a = smoothstep(1., .85, max(abs(vU.x), abs(vU.y) * 1.7 + vU.x * .3)) * vC.a;
 else if (vK > 7.5) { vec2 q = vec2(vU.x * 1.25, vU.y * 1.25 + .18); float k = q.x * q.x + q.y * q.y - .9, e = k * k * k - q.x * q.x * q.y * q.y * q.y; a = smoothstep(.04, -.04, e) * vC.a; c = c * (.62 + .5 * smoothstep(-.9, .9, vU.y - vU.x * .5)) + vec3(.5, .42, .42) * smoothstep(.26, .06, length(vU - vec2(-.34, .34))); }
 else if (vK > 6.5) { vec2 q = abs(vU) + .02; a = smoothstep(1.0, .55, pow(q.x, .5) + pow(q.y, .5)) * vC.a; a = min(vC.a, a + .55 * pow(max(0., 1. - r), 3.) * vC.a); c = mix(c, cream.bgr, smoothstep(.35, .0, r)); }
 else if (vK < 5.5) { a = smoothstep(1., .25, abs(vU.y)) * smoothstep(-1., .5, vU.x) * smoothstep(1., .82, vU.x) * vC.a; c = mix(c, cream, .5 * smoothstep(.2, .8, vU.x) * step(1., max(c.r, max(c.g, c.b)))); }
 else { float e = smoothstep(1., .8, r), rim = smoothstep(.45, .9, r) * e; vec2 k = vA * vU.x + vec2(-vA.y, vA.x) * vU.y; float hl = smoothstep(.34, .05, length(k - normalize(uKeyD.xy + 1e-4) * .42)); a = (.14 * e + .5 * rim) * vC.a; c = (c * (.25 * rim + .10 * e) * (uAmb + uKey * .5) * .318 + vec3(1.5) * hl * vC.a * e) / max(a, .01); }
 if (!(a > .004)) discard; // also throws away a broken number
 gl_FragColor = vec4(mix(c, c * a, ad), a * al);
 #ifdef TONE_MAPPING
  gl_FragColor.rgb *= mix(1., .42, ad);
 #endif
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb *= mix(a, min(1., a * 14.), ad); }`;
const KIND = { spark: 0, glow: 0, ring: 1, smoke: 2, bubble: 3, leaf: 4, rod: 5, drop: 6, quad: 7, heart: 8, strand: 20, star: 24, bolt: 26, drops: 28, fluff: 30, scrap: 31, arc: 36 };
const MANY = { smoke: 4, strand: 4, star: 2, bolt: 2, drops: 2, arc: 4 }, LIT = { smoke: 1, fluff: 1, scrap: 1 };
// what a struck body gives off, and the colour of the dust on each floor
const SPRAY = { gpt: 'chips', gemini: 'volt', claude: 'lint', grok: 'grit', deepseek: 'water', muse: 'fluff' };
const GROUND = { library: '#8A6A50', city: '#7F86A0', observatory: '#9A9CAE', launchpad: '#B5714A', plaza: '#A98AA0', runway: '#B9B9B4', trench: '#6F8F8C', paris: '#8F8478', core: '#6a5570' };
const ELEM = { gemini: ['#6FD8FF', '#8A6FFF'], claude: ['#FFAE5A', '#FF8426'], gpt: ['#6FF2B8', '#2BDC90'], deepseek: ['#8FE6FF', '#3CC4F0'], grok: ['#E2F1F6', '#C4E2EC'], muse: ['#FFC7B0', '#FF9E8A'] }; // light and heavy blow of each attacker
const BN = ['chest', 'head', 'hips', 'uarmL', 'uarmR', 'farmL', 'farmR', 'thighL', 'thighR', 'shinL', 'shinR']; // where overcharge comes out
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
    if (this.l.length >= CAP[this.tier] - 120 || k === 'spark' && this.mine && this.mine(x, y)) return null; // mine: shots.js has its own sparks there
    const p = { k: KIND[k], x, y, z, vx: 0, vy: 0, vz: 0, g: 0, d: 1, t: 0, life: 20, s: .1, st: 0, grow: 0, a: 1, c: null, c1: null, c2: null, rot: Math.random() * 6.3, rv: 0, e0: .05, e1: .05, as: 1, lit: LIT[k] || 0, add: 1, ex: 0, dec: 1, tr: 0, tw: 0, jit: 0, hot: 0, zb: 0 }; Object.assign(p, o); if (!p.c) p.c = [1, 1, 1]; if (p.c1 && !p.c2) p.c2 = p.c1;
    if (k === 'smoke') { p.k = 16; p.sm = 1; p.s0 = p.s; p.gs = p.grow * p.life; p.grow = 0; p.e1 = o.e1 || .9; if (!o.rv) p.rv = rnd(-.01, .01); }
    if (k === 'spark' && p.st) p.k = 5; if (MANY[k]) { p.k += Math.random() * MANY[k] | 0; } if (p.lit || k === 'leaf' || k === 'drop') p.add = 0; if (p.k > 15 && Math.random() < .5) p.as = -p.as;
    if (p.add && !p.hot) { const top = p.s > .12 ? 2 : 3, q = Math.max(p.c[0], p.c[1], p.c[2]); if (q > top) p.c = [p.c[0] * top / q, p.c[1] * top / q, p.c[2] * top / q]; }
    this.l.push(p); return p;
  }
  col(h, k = 1) { this.c.set(h); return [this.c.r * k + .02 * k, this.c.g * k + .02 * k, this.c.b * k + .02 * k]; }
  // colour h with its strongest channel at k, mixed by m towards hot cream
  hue(h, k = 1, m = 0) { const c = this.c.set(h), q = k / Math.max(c.r, c.g, c.b, .01), f = (v, w) => (v * q) * (1 - m) + w * k * m; return [f(c.r, 1), f(c.g, .87), f(c.b, .69)]; }
  light(x, y, z, h, v) { const l = this.lights[0].v < this.lights[1].v ? this.lights[0] : this.lights[1]; l.p.position.set(x, y, z); l.p.color.set(h).lerp(this.c.setRGB(1, .95, .9), .3); l.v = Math.min(v, 6); } // a third of it white: the clothes keep their own colour in it
  // white and green look far brighter than blue and red of the same strength: 1 for violet, .87 orange, .7 green, .62 white
  calm(h) { const c = this.c.set(h); return 1.1 - .5 * (c.r * .21 + c.g * .72 + c.b * .07) / Math.max(c.r, c.g, c.b, .01); }
  // ---- layers ----
  // threads that shoot out from the contact and tear apart; base = middle direction, w = half the cone
  fan(x, y, z, base, w, n, len, life, c, o) { n = Math.max(2, Math.round(n * [.5, .75, 1][this.tier])); for (let i = 0; i < n; i++) { const a = base + ((i + rnd(.1, .9)) / n * 2 - 1) * w, q = len * rnd(.6, 1.15); this.add('strand', x, y, z + rnd(-.06, .06), Object.assign({ vx: Math.cos(a), vy: Math.sin(a), vz: rnd(-.25, .25), s: q * rnd(.3, .5), st: q * .5, ex: 1, as: 1 + rnd(.05, .3), life: life * rnd(.8, 1.2), c, e0: .02, e1: .75, add: .6 }, o, o && o.wide ? { s: q * rnd(.55, .9), as: 1 + rnd(.35, .8), rv: 0 } : null)); } }
  // short glowing splinters that cool from cream to dark red and bounce once
  rods(x, y, z, dir, n, v0, v1, h, o) { n = Math.ceil(n * [.5, .75, 1][this.tier]); const c = this.hue(h, 2.6, .55), c1 = this.hue(h, 1.7), c2 = this.hue(h, .3); for (let i = 0; i < n; i++) { const a = o && o.any ? rnd(0, 6.3) : rnd(-1.05, 1.05) * (Math.random() < .15 ? 1.5 : .9) + .12, v = rnd(v0, v1); this.add('rod', x, y, z + rnd(-.2, .25), Object.assign({ vx: Math.cos(a) * v * dir, vy: Math.sin(a) * v, vz: rnd(-.02, .045), g: .004, d: .92, zb: rnd(-.1, .7), add: .6, s: rnd(.010, .018), st: rnd(.03, .075), life: rnd(14, 34), c, c1, c2 }, o && o.p)); } }
  glints(x, y, z, n, h, v = .05, o) { n = Math.ceil(n * [.5, .75, 1][this.tier]); const c = this.hue(h, 2.6, .4); for (let i = 0; i < n; i++) { const a = rnd(0, 6.3), q = rnd(.2, 1) * v; this.add('glow', x + rnd(-.05, .05), y + rnd(-.05, .05), z + rnd(0, .25), Object.assign({ vx: Math.cos(a) * q, vy: Math.sin(a) * q + .003, vz: rnd(-.01, .02), d: .9, g: .0002, s: rnd(.022, .040), life: rnd(20, 45), c, tw: 1, zb: .5, add: .7 }, o)); } }
  puffs(x, y, z, n, s, dir, o) { if (!this.tier) n = Math.ceil(n * .4); for (let i = 0; i < n; i++) this.add('smoke', x + rnd(-.08, .08), y + rnd(-.1, .1), z + rnd(-.08, .08), Object.assign({ vx: dir * rnd(.012, .05), vy: rnd(-.004, .016), d: .9, s: s * rnd(.8, 1.2), grow: s * .045, life: rnd(26, 40), c: [.56, .54, .52], a: .42 }, o)); }
  star(x, y, z, s, life, h, k = 2.6, zb = 1) { k *= this.calm(h); this.add('star', x, y, z, { s: s * 1.15, life, c: this.hue(h, k), dec: .62, hot: 1, e0: .02, e1: .25, zb, add: .6, rv: .05 }); this.add('glow', x, y, z, { s: s * .36, life, c: this.hue(h, k, .5), dec: .5, hot: 1, zb }); this.add('glow', x, y, z, { s: s * 1.5, life: life + 3, c: this.hue(h, .32), zb: .6 }); }
  spray(x, y, z, dir, n, id) {
    const t = SPRAY[id]; if (!t) return; n = Math.ceil(n * [.4, .7, 1][this.tier]); const fly = (k, v0, v1, o) => { const a = rnd(-.6, .6) + .15, v = rnd(v0, v1); this.add(k, x, y, z + rnd(-.05, .2), Object.assign({ vx: Math.cos(a) * v * dir, vy: Math.sin(a) * v + .012, vz: rnd(-.015, .03) }, o)); };
    if (t === 'volt') { this.quad(x, y, z, 1, dir); return; }
    if (t === 'sweat' || t === 'water') { if (t === 'water') n *= 1.6; for (let i = 0; i < n; i++) fly('drop', .04, .12, { g: .006, d: .985, s: rnd(.010, .020), st: .004, tr: .25, life: rnd(24, 40), c: t === 'water' ? [.55, .8, .95] : [.85, .85, .85] }); }
    else if (t === 'fluff') for (let i = 0; i < n * .5; i++) fly('fluff', .02, .07, { g: .0012, d: .93, s: rnd(.035, .065), life: rnd(45, 65), rv: rnd(-.08, .08), c: [.9, .48, .36], a: .95, e1: .3 });
    else if (t === 'lint') for (let i = 0; i < n * .6; i++) fly('fluff', .015, .05, { g: .0006, d: .92, s: rnd(.012, .03), as: rnd(.25, .8), life: 40, rv: rnd(-.1, .1), c: [.62, .34, .20], a: .85, e1: .3 });
    else if (t === 'chips') for (let i = 0; i < n; i++) i % 2 ? fly('rod', .04, .11, { g: .004, d: .93, s: .009, st: rnd(.02, .04), life: rnd(12, 22), c: this.hue('#FFD9A0', 2.2, .3), c1: this.hue('#3FF0A0', 1.4), c2: this.hue('#0A6A40', .3), add: .6 }) : fly('scrap', .03, .09, { g: .006, d: .97, s: rnd(.007, .015), rv: rnd(-.3, .3), life: rnd(20, 34), c: i % 4 ? [.42, .30, .14] : [.07, .16, .11], a: 1 });
    else { for (let i = 0; i < n; i++) fly('scrap', .03, .1, { g: .006, d: .97, s: rnd(.008, .018), rv: rnd(-.3, .3), life: rnd(20, 34), c: [.10, .09, .14], a: 1 }); if (y > 1.35) this.glints(x, y, z + .1, 4, '#D6F0F8', .05); }
  }
  quad(x, y, z, pw = 1, dir = 0) { for (let i = 0; i < 2 + pw * 2; i++) { const a = rnd(0, 6.3), v = rnd(.01, .05); this.add('quad', x + rnd(-.08, .08), y + rnd(-.08, .08), z + .1, { vx: Math.cos(a) * v + dir * .02, vy: Math.sin(a) * v + .006, d: .93, s: rnd(.07, .13) * (1 + pw * .25), rot: rnd(-.25, .25), life: rnd(14, 30), c: this.hue(i % 2 ? '#8A6FFF' : '#7FE6FF', 2.2, .1), tw: 1, zb: .8, add: .7 }); } for (let i = 1; i < pw; i++) this.add('bolt', x + dir * .1, y, z, { s: .6 + i * .2, as: .5, life: 9, jit: 2, c: this.hue(i % 2 ? '#7A6CFF' : '#5FB8FF', 2.2), hot: 1, e0: .03, e1: .3, zb: .7, add: .7 }); }
  // what the attacker's blow is made of: embers, water and steam, wind and grit, circuit chips, fluff, or four-pointed stars with lightning
  element(by, x, y, z, dir, pw) {
    const q = [.4, .7, 1][this.tier], i = pw - 1, each = (n, k, v0, v1, w, f) => { n = Math.ceil(n * q); for (let j = 0; j < n; j++) { const a = rnd(-w, w) + .2, v = rnd(v0, v1); this.add(k, x + rnd(-.05, .05), y + rnd(-.06, .06), z + rnd(-.1, .2), Object.assign({ vx: Math.cos(a) * v * dir, vy: Math.sin(a) * v, vz: rnd(-.015, .03) }, f(j))); } };
    if (by === 'gemini') this.quad(x, y, z, pw, dir);
    else if (by === 'claude') { const c = this.hue('#FFA04A', 2.5, .2), c1 = this.hue('#FF6A1E', 1.6), c2 = this.hue('#B02A08', .4); each([7, 14, 22][i], 'glow', .02, .10, 1.2, () => ({ d: .92, g: -.0007, s: rnd(.018, .036), life: rnd(28, 56), c, c1, c2, tw: 1, zb: .4, add: .7 })); }
    else if (by === 'deepseek') { each([8, 16, 26][i], 'drop', .04, .14, 1.2, () => ({ g: .006, d: .985, s: rnd(.010, .026), st: .004, tr: .25, life: rnd(24, 42), c: [.45, .85, 1], zb: .4 })); this.puffs(x, y + .05, z - .15, [1, 3, 5][i], [.2, .3, .4][i], dir * .5, { c: [.78, .88, .92], a: .30, vy: .012 }); }
    else if (by === 'grok') { each([2, 4, 6][i], 'strand', .9, 1, .5, () => ({ ex: 1, st: [.35, .55, .7][i] * rnd(.7, 1.1), s: rnd(.14, .26), as: 1.15, life: rnd(12, 20), c: [.82, .9, .94], add: 0, lit: 1, a: .6, e0: .03, e1: .7, zb: .3 })); each([5, 10, 16][i], 'scrap', .03, .12, 1, j => ({ g: .006, d: .97, s: rnd(.007, j % 4 ? .014 : .024), as: rnd(.5, 1), rv: rnd(-.3, .3), life: rnd(20, 38), c: [.13, .135, .155] })); }
    else if (by === 'gpt') each([4, 8, 13][i], 'scrap', .04, .13, 1.1, j => ({ g: .005, d: .97, s: rnd(.010, .020), as: .5, rv: rnd(-.4, .4), life: rnd(20, 36), lit: 0, add: .6, tw: 1, zb: .4, c: this.hue(j % 3 ? '#2BE08A' : '#E8B85A', 1.5) }));
    else if (by === 'muse') { each([5, 10, 16][i], 'fluff', .025, .10, 1.4, () => ({ g: .001, d: .93, s: rnd(.05, .12), life: rnd(36, 60), rv: rnd(-.08, .08), c: [.96, .60, .52], a: .95, e1: .3, zb: .3 })); this.puffs(x, y, z + .02, [1, 3, 5][i], [.16, .24, .34][i], dir, { c: [.92, .66, .60], a: .5, zb: .3, life: 26 }); } // a soft blow: a burst of down
  }
  // ---- recipes ----
  // kind: hit, special, counter, punish, wall, rapid (many blows in a row), final. who = struck fighter's id, h = the move's own colour
  hit(x, y, z, dir, pw, kind = 'hit', who = '', h, by = '') {
    if (ELEM[by] && (kind === 'hit' || kind === 'special')) h = ELEM[by][pw > 1 || kind === 'special' ? 1 : 0]; const e = EDGE[kind] && !(kind === 'hit' && h) ? EDGE[kind] : h && !/^#fff/i.test(h) ? h : EDGE.hit, c = kind === 'hit' && !h && pw > 1 ? '#FF8A2E' : e, i = pw - 1, rapid = kind === 'rapid', soft = by === 'muse' ? .12 : 1, low = y < .5, body = !low && y < 1.2, base = dir > 0 ? 0 : PI, strong = pw > 2 || kind === 'counter' && pw > 1;
    if (!rapid) this.light(x - dir * .1, y + .1, 1.2, c, [1.6, 2.3, 3.2][i]);
    if (kind !== 'wall') this.star(x, y, z, [.42, .62, .84][i] * (body && pw < 3 ? .8 : 1), [4, 5, 6][i], c, 2.6, by === 'muse' ? .35 : 1);
    const tn = rapid ? [.7, -.44, .17][this.turn++ % 3] * dir : 0, w = low ? .35 : .96;
    const big = who === 'muse' || who === 'deepseek' ? 1 : 0, bk = Math.min(z - .25, -.30); if (!rapid && soft > .5) this.fan(x, y, z + .02, base + tn, w * (big ? 1.5 : .8), 2 + i + big * 3, [.34, .45, .6][i] * (1 + big * .3), 8 + i, this.hue(c, 1.7 * this.calm(c), .2), { zb: .5 }); // the threads fly behind the one who was struck, so that face and body stay clear; only a few short ones in front
    this.fan(x + dir * .05, y, bk, base + tn, w * (big ? 1.4 : 1), [8, 12, 13][i] * (low ? .5 : 1) * soft, [.9, 1.35, 1.7][i] * (soft < 1 ? .6 : big ? 1.35 : 1), [10, 14, 17][i], this.hue(c, [1.9, 1.9, 1.6][i] * this.calm(c) * (low ? .7 : 1.1), .12));
    if (pw > 1 && !rapid) this.fan(x, y, bk - .1, base + .3 * dir, w * 1.4, [0, 4, 7][i], [0, 1.15, 1.6][i], [0, 18, 25][i], [.56, .55, .54], { add: 0, lit: 1, a: .5, e0: .04, e1: .85, wide: 1 });
    if (strong) this.fan(x, y, bk - .2, base, 1.5, kind === 'counter' ? 6 : 4, 1.7, 11, [.012, .01, .014], { add: 0, a: .8, s: .42, e1: .7 });
    this.rods(x, y, z, dir, [12, 24, 38][i] * (rapid ? .5 : 1) * soft, .05, [.12, .16, .19][i], c);
    this.glints(x, y, z, [10, 26, 44][i] * (rapid ? .5 : 1), c); if (kind === 'punish') this.glints(x, y, z + .1, 16, c, .12, { s: .036, vy: .07, g: .003, d: .95 });
    if (pw > 1) this.puffs(x + dir * .1, y, z - .3, [0, 4, 7][i] + (kind === 'wall' ? 2 : 0), [0, .34, .46][i], dir); if (body && !rapid) this.puffs(x, y, z - .05, 3, .2, dir, { a: .3, life: 22 }); if (low) this.dust(x, 3, .8);
    if (pw > 2 && this.tier) for (let j = 0; j < 3; j++) this.add('glow', x + dir * rnd(.1, .6), y + rnd(-.3, .4), rnd(2, 4), { vx: dir * rnd(.02, .05), vy: rnd(0, .02), vz: .02, s: .09, life: 16, c: this.hue(c, 1), a: .25 });
    if (by) this.element(by, x, y, z, dir, rapid ? 1 : pw);
    if (!rapid) this.spray(x, y, z, dir, [4, 9, 16][i], who);
  }
  // a torn crescent thrown back at the attacker, splinters across the line of attack. No star: nobody was hurt
  block(x, y, z, dir, pw = 1, h) {
    const c = h || '#8FC8FF', r = dir > 0 ? PI : 0; this.light(x - dir * .3, y, 1.4, c, 1 + pw * .7);
    for (let i = 0; i < 2; i++) this.add('arc', x + dir * (.27 + i * .05), y, z, { s: .95 + i * .2, rot: r + rnd(-.12, .12), life: 9 + i * 3, grow: .010, c: this.hue(c, 1.9 - i * .7), e0: .02, e1: .55, hot: 1, zb: 1, add: .6 }); this.add('glow', x, y, z, { s: .5, life: 5, c: this.hue(c, .8), zb: .8 });
    this.rods(x - dir * .03, y, z, dir, pw > 1 ? 16 : 10, .06, .14, c, { p: { zb: .8 } }); for (let n = this.l.length - 1, j = 0; n >= 0 && j < 16 && this.l[n].k === 5; n--, j++) { const p = this.l[n], v = Math.hypot(p.vx, p.vy), a = rnd(-.9, 2.2); p.vy = Math.sin(a + .5) * v; p.vz = Math.cos(a) * v * .6; p.vx = -dir * rnd(0, .02); }
    this.puffs(x, y, z - .1, 2, .14, -dir * .4, { a: .22, life: 20 }); for (let i = 0; i < 3; i++) this.add('smoke', x + dir * rnd(.35, .6), .12, rnd(-.1, .25), { vx: dir * rnd(.01, .03), vy: .003, d: .9, s: .28, as: .6, grow: .01, life: 26, c: this.gnd, a: .45 });
  }
  // a blow that hits but does not move him: a dull clang, splinters straight back, nothing flies through
  armour(x, y, z, dir, h) { this.light(x - dir * .3, y, 1.3, h, 2); this.star(x, y, z, .46, 4, h, 2); this.rods(x, y, z, -dir, 16, .05, .13, h, { p: { zb: .8 } }); this.fan(x, y, z - .2, PI / 2, .7, 4, .8, 10, this.hue(h, 1.2)); this.fan(x, y, z - .2, -PI / 2, .7, 4, .8, 10, this.hue(h, 1.2)); this.puffs(x - dir * .1, y, z, 3, .2, -dir, { a: .3, life: 22 }); }
  // perfect guard and low parry: a cold star, lightning that jumps every other frame, a cloud of glints
  parry(x, y, z, dir) {
    const c = '#4DE3FF'; this.light(x - dir * .1, y, 1.4, c, 4); this.star(x, y, z, .7, 6, c, 2.6); for (let i = 0; i < 3; i++) this.add('bolt', x, y, z, { s: .95 + i * .15, as: .55, life: 11, jit: 2, c: this.hue(c, 2.4), hot: 1, e0: .03, e1: .3, zb: 1 - i * .5, add: .7 });
    this.fan(x, y, z - .3, dir > 0 ? PI : 0, 2.6, 11, .9, 13, this.hue(c, 1.4)); this.glints(x, y, z, 24, c, .08); this.rods(x, y, z, -dir, 8, .06, .13, c);
  }
  dust(x, n = 5, k = 1, c = this.gnd) { for (let i = 0; i < n; i++) { const q = rnd(-1, 1); this.add('smoke', x + q * .2, .12 + rnd(0, .03), rnd(-.3, .4), { vx: q * .045 * k, vy: rnd(.001, .006) * k, vz: rnd(-.005, .015), d: .93, s: rnd(.28, .42) * k, as: .62, grow: .013 * k, life: rnd(26, 44), c, a: .5 }); } }
  // energy let go in all directions: threads behind, splinters and glints in front
  burst(x, y, h, n = 40, v = .12, k = 1) { if (k < .5 && this.mine && this.mine(x, y)) return; const c = this.hue(h, .9, .05); this.fan(x, y, -.35, 0, PI, 6 + 10 * k, .5 + .9 * k, 10 + 6 * k, c); this.rods(x, y, .1, 1, Math.min(n * .5, 26), v * .35, v, h, { any: 1 }); this.glints(x, y, .1, Math.min(n * .6, 30), h, v * .6); this.add('glow', x, y, -.3, { s: .5 + k * .9, life: 9, c: this.hue(h, .55) }); if (k < .7) this.star(x, y, .1, .3, 3, h, 2.2); this.light(x, y, 1, h, 2 + 4 * k * k); }
  // the floor under a rising blow: dust pressed outwards, threads torn upwards, and the fighter's own matter
  rise(x, h, id, dir) { this.dust(x, 7, 1.3); this.fan(x, .05, -.3, PI / 2, .3, 5, 1.7, 16, this.hue(h, 1.1 * this.calm(h), .1)); this.fan(x, .05, .1, PI / 2, .8, 3, .6, 11, this.hue(h, .8 * this.calm(h), .1)); this.element(id, x, .3, .1, dir, 2); this.glints(x, .25, .1, 10, h, .07, { vy: .05 }); this.light(x, .5, 1.5, h, 2); }
  // quiet power: a few threads rising off a body (what used to be a hoop)
  pulse(x, y, h, k = 1) { this.fan(x, y, -.35, PI / 2, 2.2, 6 + 5 * k, .5 + .4 * k, 14, this.hue(h, .8)); this.glints(x, y, .1, 10 + 8 * k, h, .07); this.light(x, y, 1, h, 1.5 + k); }
  charge(x, y, h, r = 1.1) { const c = this.col(h, 2.2); for (let i = 0; i < 3; i++) { const a = rnd(0, 6.3), q = rnd(.6, 1) * r; this.add('spark', x + Math.cos(a) * q, y + Math.sin(a) * q, rnd(-.2, .5), { vx: -Math.cos(a) * q / 15, vy: -Math.sin(a) * q / 15, s: .01, st: .6, tr: 1, life: 14, c }); } }
  // ---- supers, overcharge, knockout ----
  // lightning that runs along a limb, from bone a to bone b
  arc(B, a, b, h, k = 2.2, life = 3) { const p = B[a], q = B[b]; if (!p || !q) return; const e = p.matrixWorld.elements, f = q.matrixWorld.elements, x = f[12] - e[12], y = f[13] - e[13], l = Math.hypot(x, y); this.add('bolt', (e[12] + f[12]) / 2 + rnd(-.03, .03), (e[13] + f[13]) / 2 + rnd(-.03, .03), (e[14] + f[14]) / 2 + .08, { rot: Math.atan2(y, x) + rnd(-.25, .25), s: l * 1.15 + .16, as: rnd(.42, .7), life, c: this.hue(h, k), hot: 1, e0: .02, e1: .2, zb: .18, add: .7 }); }
  // dust pressed outwards along the floor, all round
  skirt(x, n = 16, v = .045, c = this.gnd, k = 1) { n = Math.ceil(n * [.5, .75, 1][this.tier]); for (let i = 0; i < n; i++) { const a = (i + rnd(0, .8)) / n * 2 * PI, q = v * rnd(.7, 1.2); this.add('smoke', x + Math.cos(a) * .22, .11, Math.sin(a) * .22, { vx: Math.cos(a) * q, vz: Math.sin(a) * q * .8, vy: rnd(.001, .004), d: .93, s: rnd(.26, .40) * k, as: .6, grow: .014 * k, life: rnd(28, 46), c, a: .5 }); } }
  // the first picture of a super: a dark and a coloured tear in the air behind him, nothing in front of his face
  ignite(x, y, h) { const c = this.hue(h, 1.5 * this.calm(h), .08); this.fan(x, y, -.55, 0, PI, 10, 1.9, 15, [.014, .012, .018], { add: 0, a: .7, e1: .7 }); this.fan(x, y, -.5, 0, PI, 12, 1.5, 13, c); this.rods(x, y, -.2, 1, 22, .06, .2, h, { any: 1 }); this.glints(x, y, -.1, 22, h, .09); this.light(x, y, 1.3, h, 4); }
  // a super gathers, k pictures after it was called (0 to 46). The fighter's own matter turns in towards the chest, light runs along the arms, then the floor lets go. B: his bones
  gather(k, B, h, id) {
    const m = (B.chest || B.hips).matrixWorld.elements, X = m[12], Y = m[13] + .05, Z = m[14], q = [.5, .8, 1][this.tier], HF = B.hips.matrixWorld.elements[12], R = ['L', 'R'];
    if (k < 32) { const n = Math.random() < q ? id === 'grok' ? 3 : 2 : 1; for (let i = 0; i < n; i++) { const a = rnd(0, 6.3), r = rnd(.9, 1.45), v = r / 17, c = Math.cos(a), s = Math.sin(a), z = Z + rnd(-.7, .12), o = { vx: (-c - s * .55) * v, vy: (-s * .9 + c * .55) * v, vz: (Z - .1 - z) / 18, life: 15 }, x = X + c * r, y = Math.max(.12, Y + s * r * .95);
      if (id === 'grok') this.add('strand', x, y, z, Object.assign(o, { st: rnd(.26, .5), s: rnd(.12, .22), c: [.74, .84, .90], add: 0, lit: 1, a: .55, e0: .05, e1: .6 }));
      else if (id === 'muse') this.add(i ? 'heart' : 'fluff', x, y, z, Object.assign(o, { s: i ? rnd(.05, .09) : rnd(.06, .12), rot: i ? rnd(-.35, .35) : rnd(0, 6), rv: i ? 0 : .05, c: i ? [.95, .16, .26] : [.96, .62, .54], a: .95, add: 0, e1: .3 }));
      else if (id === 'deepseek') this.add('strand', x, y, z, Object.assign(o, { st: rnd(.2, .42), s: rnd(.10, .2), c: i ? this.hue('#39D8FF', 1, .05) : [.42, .78, .92], add: i ? .6 : 0, lit: i ? 0 : 1, a: .6, e0: .05, e1: .6 }));
      else this.add('strand', x, y, z, Object.assign(o, { st: rnd(.2, .4), s: rnd(.08, .17), c: this.hue(h, i ? 1.3 : .7, .06), add: .6, a: .7, e0: .05, e1: .6 })); }
      const a = rnd(0, 6.3), r = rnd(.7, 1.3), o = { vx: -Math.cos(a) * r / 20, vy: -Math.sin(a) * r / 20, life: 20, zb: .1 }, x = X + Math.cos(a) * r, y = Math.max(.1, Y + Math.sin(a) * r), z = Z + rnd(-.4, .3);
      if (id === 'claude') this.add('glow', x, y, z, Object.assign(o, { s: rnd(.018, .034), c: this.hue('#FFA04A', 2.5, .2), c1: this.hue('#FF6A1E', 1.6), c2: this.hue('#B02A08', .4), tw: 1, add: .7 })); else if (id === 'gemini') this.add('quad', x, y, z, Object.assign(o, { s: rnd(.05, .11), rot: rnd(-.25, .25), c: this.hue(k & 1 ? '#8A6FFF' : '#7FE6FF', 2.2, .1), tw: 1, add: .7 })); else if (id === 'deepseek') this.add('drop', x, y, z, Object.assign(o, { s: rnd(.014, .034), st: .004, tr: .25, c: [.45, .85, 1] })); else if (id === 'grok') this.add('scrap', x, y, z, Object.assign(o, { s: rnd(.008, .02), rv: rnd(-.3, .3), c: [.36, .38, .42] })); else if (id === 'gpt') this.add('rod', x, y, z, Object.assign(o, { s: .009, st: rnd(.02, .05), c: this.hue('#3FF0A0', 2.4, .25), c1: this.hue('#1FC77E', 1.4), c2: this.hue('#0A6A40', .4), add: .7 })); }
    if ((id === 'gpt' || id === 'gemini') && k > 6 && k < 44 && k % 3 === 0) for (let i = 0; i < 2; i++) { const s = R[Math.random() * 2 | 0], j = Math.random(); this.arc(B, j < .5 ? 'uarm' + s : 'farm' + s, j < .5 ? 'farm' + s : 'hand' + s, id === 'gpt' ? '#2BE08A' : i ? '#7A6CFF' : '#5FB8FF'); }
    if (k === 1 || k === 30) this.light(X, Y + .1, 1.4, h, 2.2); if (k === 28) { this.skirt(HF, 18, .05); this.glints(HF, .3, .1, 20, h, .05, { vy: .035, d: .96, life: 34 }); this.fan(HF, .05, -.45, PI / 2, .75, 7, 1.7, 17, this.hue(h, .9 * this.calm(h), .05)); }
  }
  // overcharge: heat that licks off the body, mostly behind it, now and then an ember or a spark along a limb. t counts pictures
  aura(t, B, h, id) {
    const pick = BN[Math.random() * BN.length | 0], e = (B[pick] || B.hips).matrixWorld.elements, wd = id === 'muse' ? .46 : id === 'deepseek' ? .40 : .20, x = e[12] + rnd(-wd, wd), y = e[13] + rnd(-.1, .16), z = e[14];
    if (t % 2 === 0 && this.tier) this.add('strand', x, y, z + (Math.random() < .8 ? -.28 : .2), { vx: rnd(-.003, .003), vy: rnd(.020, .034), d: .97, st: rnd(.18, .36), s: rnd(.15, .30), life: 22, c: this.hue(t % 4 ? '#FF5A2E' : h, 1.7, .05), c1: this.hue('#FF4A1E', 1.1), c2: this.hue('#A01E08', .35), e0: .01, e1: .5, add: .6 });
    if (t % 5 === 0) this.add('glow', x, y, z + .1, { vx: rnd(-.006, .006), vy: rnd(.012, .026), g: -.0002, d: .98, s: rnd(.014, .028), life: rnd(26, 50), c: this.hue('#FFA04A', 2.4, .2), c1: this.hue('#FF5A1E', 1.5), c2: this.hue('#A01E08', .4), tw: 1, add: .7 });
    if (t % 20 === 0 && this.tier) { const s = Math.random() < .5 ? 'L' : 'R'; Math.random() < .5 ? this.arc(B, 'farm' + s, 'hand' + s, '#FF6A3A', 2, 4) : this.arc(B, 'thigh' + s, 'shin' + s, '#FF6A3A', 2, 4); }
  }
  // overcharge breaks out
  blaze(x, y, h) { this.ignite(x, y, '#FF5A2E'); this.skirt(x, 16, .05); this.fan(x, .1, -.4, PI / 2, .6, 8, 1.8, 18, this.hue('#FF6A2E', 1.1, .08)); this.glints(x, y, .1, 18, h, .08); }
  // the rush supers, blow n of 7 and the last one. Each is built from the fighter's own matter and grows from blow to blow
  rush(id, n, x, y, z, dir, h) {
    const side = n % 2 ? 1 : -1, up = this.tier;
    if (id === 'claude') { // crossing cuts of fire, torn like cloth
      this.add('arc', x + dir * .04, y, z - .05, { s: 1.05 + n * .05, as: side, rot: (dir > 0 ? 0 : PI) + side * .75, grow: .018, life: 11, c: this.hue('#FF8A22', 1.6), c1: this.hue('#FF5A12', 1), c2: this.hue('#7A1A06', .2), e0: .02, e1: .8, hot: 1, zb: .3, add: .35 }); if (up) this.puffs(x, y, z - .35, 1, .34, dir, { c: [.20, .15, .13], a: .34 }); }
    else if (id === 'grok') { for (let i = 0; i < 3; i++) { const a = rnd(0, 6.3); this.add('arc', x - dir * .2 + rnd(-.1, .1), y + rnd(-.3, .35), z - .3 + i * .22, { s: 1.2 + rnd(0, .5), as: i % 2 ? .5 : -.5, rot: a, rv: side * .11, grow: .03, life: 15, c: [.78, .88, .93], lit: 1, add: 0, a: .55, e0: .05, e1: .8 }); } this.dust(x, 2, 1.1); }
    else if (id === 'muse') { for (let i = 0; i < 2; i++) this.add('heart', x + rnd(-.2, .2), y + rnd(0, .3), z + .15, { vx: dir * rnd(-.006, .02), vy: rnd(.014, .028), d: .97, s: rnd(.07, .13), rot: rnd(-.35, .35), rv: rnd(-.01, .01), life: rnd(28, 42), c: [.95, .16, .26], a: .96, add: 0, zb: .5 }); this.puffs(x, y, z - .2, 2, .26, dir, { c: [.86, .60, .55], a: .36 }); }
  }
  finale(id, x, y, z, dir, h) {
    if (id === 'claude') { // a pillar of torn fire, and embers that hang in the air long after it
      for (let i = 0; i < [5, 10, 16][this.tier]; i++) { const q = rnd(-.42, .42), k = rnd(0, 1); this.add('smoke', x + q, .15 + k * 1.1, rnd(-.45, -.28), { vx: -q * .012 + dir * .004, vy: rnd(.022, .050), d: .96, s: rnd(.28, .46) * (1.15 - .5 * k), as: 1.25, grow: .012, life: rnd(18, 34), c: this.hue('#FF9A2E', 1.7), c1: this.hue('#F04A08', 1), c2: this.hue('#5A1204', .12), lit: 0, add: .75, a: .9, e0: .05, e1: .75 }); } // torn flames
      for (const q of [-.34, 0, .34]) this.fan(x + q, .08, -.35, PI / 2 - q * .7, .34, 2, 2.2 - Math.abs(q) * 1.6, 26, this.hue('#FF8A1E', 1.25), { c1: this.hue('#F04A08', .8), c2: this.hue('#5A1204', .15), wide: 1, add: .4, a: .9, e0: .24, e1: .92 }); this.fan(x, y, -.25, dir > 0 ? .5 : PI - .5, .5, 7, 1.7, 17, this.hue('#FF8A2A', 1.2, .1), { add: .25 }); for (const s of [1, -1]) this.add('arc', x, y, z + .05, { s: 1.7, as: s, rot: (dir > 0 ? 0 : PI) + s * .75, grow: .03, life: 15, c: this.hue('#FF8A22', 1.6), c1: this.hue('#FF5A12', 1), c2: this.hue('#7A1A06', .2), e0: .02, e1: .85, hot: 1, zb: .3, add: .35 });
      this.glints(x, y, 0, 40, '#FF8A2E', .13, { life: 62, g: -.0003, d: .955 }); this.puffs(x, .5, -.4, 6, .5, dir, { c: [.15, .11, .10], a: .5, vy: .02, life: 46 }); this.skirt(x, 16, .06); this.light(x, 1, 1.2, '#FF8A3A', 5); }
    else if (id === 'grok') { // a whirlwind: bands of wind round him at five heights, grit and stones in it
      const q = [6, 12, 20][this.tier]; for (let i = 0; i < q; i++) { const a = i * 2.4, k = i / q, r = .25 + .55 * k, c = Math.cos(a), s = Math.sin(a); this.add('strand', x + c * r, .12 + k * 2.2, s * r * .8 - .05, { vx: -s * .055 + c * .01, vz: c * .05, vy: .012 + .012 * k, d: .97, s: .26 + .16 * k, st: .30 + .30 * k, life: rnd(20, 32), c: [.80, .89, .94], lit: 1, add: 0, a: .62, e0: .04, e1: .8 }); }
      for (let i = 0; i < q * 1.4; i++) { const a = rnd(0, 6.3), v = rnd(.03, .1); this.add('scrap', x + Math.cos(a) * .3, rnd(.1, 1.2), Math.sin(a) * .3, { vx: -Math.sin(a) * v + dir * .02, vz: Math.cos(a) * v * .6, vy: rnd(.02, .08), g: .004, d: .98, s: rnd(.007, .022), as: rnd(.5, 1), rv: rnd(-.3, .3), life: rnd(34, 60), c: [.10, .105, .12] }); } this.skirt(x, 20, .075, this.gnd, 1.2); this.fan(x, y, -.4, dir > 0 ? .3 : PI - .3, .5, 5, 2.1, 20, [.66, .76, .82], { add: 0, lit: 1, a: .5, wide: 1, e1: .8 }); this.light(x, 1, 1.2, '#CFEAF2', 2.6); }
    else if (id === 'muse') { for (let i = 0; i < [8, 16, 26][this.tier]; i++) { const a = rnd(-.3, PI + .3), v = rnd(.02, .11); this.add(i % 3 ? 'fluff' : 'heart', x + rnd(-.2, .2), y + rnd(-.2, .3), z + rnd(-.3, .25), { vx: Math.cos(a) * v, vy: Math.sin(a) * v * .8, vz: rnd(-.02, .02), d: .945, g: i % 3 ? .0009 : -.0002, s: i % 3 ? rnd(.06, .13) : rnd(.09, .2), rot: i % 3 ? rnd(0, 6) : rnd(-.35, .35), rv: i % 3 ? rnd(-.07, .07) : rnd(-.01, .01), life: rnd(50, 80), c: i % 3 ? [.96, .62, .54] : [.95, .16, .26], a: .96, add: 0, e1: .3, zb: .2 }); } this.puffs(x, y, -.3, 6, .5, dir, { c: [.90, .66, .60], a: .46 }); this.skirt(x, 18, .065, this.gnd, 1.15); this.light(x, 1, 1.3, '#FF9AA8', 3); }
  }
  // the blow that ends a round: everything a finisher has, black strokes round it and a second wave behind
  ko(x, y, z, dir, h, by) { this.fan(x, y, z - .5, 0, PI, 9, 2.1, 20, [.010, .008, .012], { add: 0, a: .85, s: .5, e1: .75 }); this.fan(x, y, z - .45, dir > 0 ? 0 : PI, .8, 9, 2.3, 22, this.hue(h, 1.4 * this.calm(h), .1)); this.rods(x, y, z, dir, 16, .08, .24, h); this.glints(x, y, z, 26, h, .13, { life: 60, d: .95 }); this.puffs(x, y, z - .3, 4, .5, dir, { life: 48 }); this.skirt(x, 14, .055); this.element(by, x, y, z, dir, 3); }
  // one of Gemi's stars comes down: a crystal burst, a ring of dust, shards that skip over the floor
  starfall(x, y, ground) { const a = '#7FE6FF', b = '#8A6FFF'; this.star(x, ground ? .16 : y, .12, .62, 5, b, 2.6); if (!ground) { this.quad(x, y, .1, 1, 0); return; } this.fan(x, .05, .05, PI / 2, 1.25, 6, .75, 12, this.hue(b, 1.3, .05)); this.add('glow', x, .03, .1, { s: 1.1, as: .28, rot: 0, life: 12, c: this.hue(b, .9), add: 1 }); this.rods(x, .08, .1, 1, 7, .04, .11, a, { any: 1 }); for (let i = 0; i < 4; i++) { const w = rnd(0, 6.3), v = rnd(.02, .06); this.add('quad', x, .1, .1, { vx: Math.cos(w) * v, vy: rnd(.02, .06), g: .003, d: .97, s: rnd(.06, .13), rot: rnd(-.25, .25), life: rnd(18, 34), c: this.hue(i & 1 ? a : b, 2.2, .1), tw: 1, add: .7 }); } this.skirt(x, 6, .035, this.gnd, .8); }
  // he calls them down: star dust climbs from his raised hand into the sky. t counts from the moment they start to fall
  summon(B, t) {
    const a = B.handL.matrixWorld.elements, b = B.handR.matrixWorld.elements, e = a[13] > b[13] ? a : b, s = e === a ? 'L' : 'R', x = e[12], y = e[13] + .08, z = e[14]; if (y < 1.2) return;
    for (let i = 0; i < (this.tier ? 2 : 1); i++) this.add('quad', x + rnd(-.14, .14), y + rnd(0, .2), z + rnd(-.1, .15), { vx: rnd(-.006, .006), vy: rnd(.02, .085), d: .985, s: rnd(.05, .12), rot: rnd(-.25, .25), life: rnd(24, 40), c: this.hue(i ? '#8A6FFF' : '#7FE6FF', 2.2, .1), tw: 1, add: .7 }); this.add('strand', x + rnd(-.06, .06), y + .3, z - .12, { vx: rnd(-.004, .004), vy: .075, st: rnd(.3, .6), s: rnd(.14, .26), life: 16, c: this.hue(t & 1 ? '#8A6FFF' : '#6FD8FF', 1.3, .08), e0: .04, e1: .8, add: .6 });
    if ((t & 3) === 0) { this.arc(B, 'farm' + s, 'hand' + s, '#7A6CFF', 2.3, 4); this.star(x, y, z + .05, .42, 4, '#8A7BFF', 2.2); } if (t === 0) { this.star(x, y, z + .05, 1, 7, '#8A7BFF', 2.6); this.fan(x, y, z - .2, PI / 2, .5, 9, 1.9, 18, this.hue('#8A6FFF', 1.4, .1)); this.light(x, y, .8, '#8A7BFF', 3.5); }
  }
  // spray thrown off a breaking wave at (x, y, z): heavy drops, torn sheets of water, and mist left hanging
  surf(x, y, z, dir, k = 1) { const q = [.35, .65, 1][this.tier] * k, n = v => { v *= q; return (v | 0) + (Math.random() < v % 1 ? 1 : 0); }; for (let i = n(4); i--;) this.add('drop', x + rnd(-.15, .15), y + rnd(-.1, .12), z + rnd(-.2, .2), { vx: dir * rnd(.01, .085), vy: rnd(-.01, .06), vz: rnd(-.015, .03), g: .0055, d: .985, s: rnd(.016, .046), st: .004, tr: .25, life: rnd(26, 44), c: [.62, .90, 1], zb: .3 }); for (let i = n(2.4); i--;) this.add('drops', x + rnd(-.2, .2), y + rnd(-.1, .15), z + rnd(-.25, .25), { vx: dir * rnd(.015, .06), vy: rnd(-.005, .035), g: .003, d: .985, s: rnd(.18, .42), grow: .006, as: rnd(.7, 1), life: rnd(14, 24), c: [.86, .97, 1], lit: 1, add: 0, a: .95, e0: .02, e1: .7, zb: .3 }); for (let i = n(1); i--;) this.add('smoke', x - dir * .1, y, z - .05, { vx: -dir * rnd(.002, .012), vy: rnd(.002, .012), d: .97, s: rnd(.26, .46), grow: .016, life: rnd(26, 44), c: [.80, .90, .95], a: .26, zb: .1 }); }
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
// ---------- trails: torn threads that hang in the air behind a striking fist or foot, each fighter in his own matter ----------
// c colour of the matter under the stage light, g what glows in it, k how strongly, v how much it covers, w width, l life, n cell of the sheet
const MATTER = {
  grok: { c: [.80, .88, .92], g: '#BFE6EF', k: .10, v: .74, w: 1.1, l: 1.15, n: 5 }, // wind
  deepseek: { c: [.30, .74, .92], g: '#39D8FF', k: .34, v: .66, w: 1.25, l: 1, n: 7 }, // water
  claude: { c: [.30, .22, .18], g: '#FF7A22', k: 1.25, v: .42, w: .95, l: 1, n: 4 }, // embers in thin smoke
  gemini: { c: [.34, .36, .70], g: '#8A7BFF', k: 1.2, v: .5, w: 1, l: 1.1, n: 6 }, // star dust
  gpt: { c: [.16, .42, .30], g: '#2BE08A', k: 1.15, v: .45, w: .9, l: 1, n: 5 }, // green light
  muse: { c: [.96, .62, .54], g: '#FFB3A4', k: .06, v: .70, w: 1.3, l: 1, n: 7 }, // fluff
};
const TR = 8, TS = 22, TL = 3, TP = 26, TV = TR * TL * (TS + 1) * 2, LAY = [[-.11, 1, 0], [-.02, .72, 1], [.06, .46, 2]]; // layer: depth, width, next cell
const TVS = `attribute vec3 tT; attribute vec4 tU; attribute vec4 tC; attribute vec4 tG; attribute float tI; uniform vec3 uHitP[2]; uniform vec3 uHitC[2]; varying vec4 vU; varying vec4 vC; varying vec4 vG; varying vec2 vA; varying vec3 vH;
void main(){ vU = vec4(tU.xyz, tI); vC = tC; vG = tG; vec4 c = viewMatrix * vec4(position, 1.); vec3 s = cross((viewMatrix * vec4(tT, 0.)).xyz, -c.xyz); float l = length(s); s = l > 1e-5 ? s / l : vec3(0., 1., 0.); vA = s.xy;
 vH = vec3(0.); for (int i = 0; i < 2; i++) { vec3 o = uHitP[i] - position; vH += uHitC[i] / (.35 + dot(o, o) * 1.6); } c.xyz += s * tU.y * tU.w; gl_Position = projectionMatrix * c; }`;
const TFS = `uniform sampler2D uAtlas; uniform vec3 uAmb, uKey, uKeyD, uRim, uRim2; varying vec4 vU; varying vec4 vC; varying vec4 vG; varying vec2 vA; varying vec3 vH;
void main(){ float cell = floor(vU.w + .01), age = clamp(vU.z, 0., 1.); vec2 p = vec2(min(vU.x * 1.3 - .3, 1.), clamp(vU.y, -1., 1.));
 float l = clamp(log2(max(length(dFdx(p)), length(dFdy(p))) * 120.), 0., 3.); vec4 t = textureLod(uAtlas, (vec2(mod(cell, 4.), floor(cell / 4.)) + (p * .5 + .5) * .9375 + .03125) * .25, l);
 float e = mix(-.02, .85, pow(age, 1.3)), d = t.a * (.55 + .9 * t.b), a = smoothstep(e, e + .42, d) * vC.a * smoothstep(0., .05, vU.x) * smoothstep(1., .85, abs(vU.y)); if (!(a > .004)) discard;
 vec2 n = t.rg * 2. - 1.; vec3 N = normalize(vec3(vec2(vA.y, -vA.x) * n.x + vA * (n.y + vU.y * .5), .6));
 vec3 L = uAmb + uKey * pow(max(dot(N, uKeyD) * .5 + .5, 0.), 2.) + uRim * pow(max(dot(N, vec3(-.859, .42, -.28)), 0.), 2.) + uRim2 * pow(max(dot(N, vec3(.859, .42, -.28)), 0.), 2.) + vH;
 vec3 c = min(vC.rgb * L * .318, vec3(.8)) * vG.a; float hot = smoothstep(e + .12, e + .6, d) * (1. - age);
 vec3 g = mix(vG.rgb, max(vG.r, max(vG.g, vG.b)) * vec3(1., .93, .84), .4 * hot * hot) * (.35 + 1.3 * hot) * (1. - age * .7);
 gl_FragColor = vec4(c + g, a * vG.a);
 #ifdef TONE_MAPPING
  gl_FragColor.rgb = c + g * .45;
 #endif
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb *= a; }`;
export class Trails {
  constructor(scene, vfx) {
    const g = this.g = new THREE.BufferGeometry(), I = []; this.a = {}; for (const [k, n] of [['position', 3], ['tT', 3], ['tU', 4], ['tC', 4], ['tG', 4], ['tI', 1]]) { const b = new THREE.BufferAttribute(new Float32Array(TV * n), n); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, this.a[k] = b); }
    for (let r = 0, v = 0; r < TR * TL; r++, v += 2) for (let i = 0; i < TS; i++, v += 2) I.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); g.setIndex(I); g.setDrawRange(0, 0);
    const m = new THREE.ShaderMaterial({ uniforms: vfx.u, vertexShader: TVS, fragmentShader: TFS, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 19; scene.add(this.mesh); this.vfx = vfx; this.c = new THREE.Color();
    this.s = [0, 1].map(() => ({ t: 0, n: 0, h: [0, 1, 2, 3].map(() => new Float32Array(TP * 4)), r: null, j: -1, mv: null })); // per fighter: own clock, last places of hands L R and feet L R, the ribbon being drawn out, its limb, its move
    this.l = Array.from({ length: TR }, () => ({ on: 0, i: 0, p: new Float32Array(TP * 4), n: 0, life: 10, w: .1, a: 1, m: null, f: 0, g: [0, 0, 0] })); this.q = new Float32Array(6);
  }
  clear() { for (const r of this.l) r.on = 0; for (const s of this.s) { s.n = 0; s.r = null; s.mv = null; } }
  // one picture of fighter i. T = TIP[i].t; w = { on, mv: which strike this is, pw 0 light 1 heavy 2 special, lock: the limb is settled, h: the move's own colour }; df frames gone by, stop: he hangs in the hit
  sample(i, T, w, id, face, df, stop, jump) {
    const s = this.s[i], M = MATTER[id] || MATTER.grok; s.t += df * (stop ? .25 : 1); if (jump) { s.n = 0; s.r = null; s.mv = null; }
    let got = 0; if (df) { // remember where everything is. Small steps move the last place on, and in the stop of a hit only a limb that still travels counts
      let way = 1; if (s.n) { way = 0; for (let j = 0; j < 4; j++) { const h = s.h[j], k = s.n * 4 - 4, t = T[j]; way = Math.max(way, Math.abs(t[0] - h[k]) + Math.abs(t[1] - h[k + 1]) + Math.abs(t[2] - h[k + 2])); } }
      const o = s.n && s.t - s.h[0][s.n * 4 - 1] < .5 && way < .04; got = !stop || way > .01 ? 1 : 0; if (got) { if (!o && s.n === TP) { s.n--; for (const h of s.h) h.copyWithin(0, 4); } if (!o) s.n++; for (let j = 0; j < 4; j++) { const h = s.h[j], k = s.n * 4 - 4, t = T[j]; h[k] = t[0]; h[k + 1] = t[1]; h[k + 2] = t[2]; if (!o) h[k + 3] = s.t; } }
    }
    if (!w.on || !s.n) { s.r = null; if (!w.on) s.mv = null; return; }
    if (s.mv !== w.mv) { s.mv = w.mv; s.r = null; s.t0 = s.t - 3.5; s.j = -1; s.done = 0; }
    if (s.done || !got) return;
    if (s.j < 0 || !w.lock) { let b = -1, m = .12; for (let j = 0; j < 4; j++) { const q = T[j][3] + .35 * Math.max(0, (T[j][0] - w.x) * face); if (T[j][3] > .1 && q > m) { m = q; b = j; } } if (b < 0) return; s.j = b; }
    const h = s.h[s.j], n = s.n, e = (n - 1) * 4; let dx = 0, dy = 0, dz = 0, v = 0; if (n > 2) { dx = h[e] - h[e - 4]; dy = h[e + 1] - h[e - 3]; dz = h[e + 2] - h[e - 2]; v = Math.hypot(dx, dy, dz); const ax = h[e - 4] - h[e - 8], ay = h[e - 3] - h[e - 7], az = h[e - 2] - h[e - 6]; if (s.r && w.lock && v > .02 && dx * ax + dy * ay + dz * az < 0) { s.r = null; if (w.again) { s.t0 = s.t - 1; s.j = -1; } else s.done = 1; return; } } // the limb comes back: the trail stays where it is
    if (!s.r) { let r = this.l.find(r => !r.on); if (!r) r = this.l.reduce((a, b) => a.f < b.f ? a : b); s.r = r; r.on = 1; r.i = i; r.m = M; r.f = s.t; r.life = [10, 16, 19][w.pw] * M.l; r.w = [.13, .24, .27][w.pw] * M.w; r.a = [.75, .95, 1][w.pw]; const c = this.c.set(w.pw > 1 && w.h ? w.h : M.g), k = M.k * (w.pw > 1 ? 1.25 : 1) / Math.max(c.r, c.g, c.b, .01); r.g[0] = c.r * k; r.g[1] = c.g * k; r.g[2] = c.b * k; r.sd = Math.random() * 4 | 0; }
    const r = s.r; let k = 0; while (k < n - 2 && h[k * 4 + 3] < s.t0) k++; r.n = n - k; r.p.set(h.subarray(k * 4, n * 4)); if (v > .045) this.shed(id, h[e], h[e + 1], h[e + 2], dx, dy, dz, w.pw);
  }
  // what comes loose on the way
  shed(id, x, y, z, dx, dy, dz, pw) {
    const V = this.vfx; if (V.tier < 1 && Math.random() < .6) return; const R = (a, b) => a + Math.random() * (b - a), n = pw ? 2 : 1, q = V.tier < 2 ? .5 : 1;
    for (let i = 0; i < n; i++) { const u = Math.random(), o = { vx: dx * R(.05, .3) + R(-.008, .008), vy: dy * R(.05, .3) + R(-.006, .01), vz: dz * .1 + R(-.01, .01), d: .93 }, X = x - dx * u, Y = y - dy * u, Z = z - dz * u; if (Math.random() > q) continue;
      if (id === 'claude') V.add('glow', X, Y, Z, Object.assign(o, { g: -.0006, s: R(.018, .034), life: R(20, 38), c: V.hue('#FFA04A', 2.4, .2), c1: V.hue('#FF6A1E', 1.6), c2: V.hue('#B02A08', .5), tw: 1, add: .7 }));
      else if (id === 'deepseek') V.add('drop', X, Y, Z, Object.assign(o, { g: .006, d: .985, s: R(.010, .024), st: .004, tr: .25, life: R(18, 34), c: [.45, .85, 1] }));
      else if (id === 'gemini') V.add('quad', X, Y, Z, Object.assign(o, { s: R(.03, .07), rot: R(-.25, .25), life: R(12, 26), c: V.hue(u < .5 ? '#8A6FFF' : '#7FE6FF', 2, .1), tw: 1, add: .7 }));
      else if (id === 'gpt') V.add('rod', X, Y, Z, Object.assign(o, { s: R(.007, .011), st: R(.02, .05), life: R(8, 16), c: V.hue('#3FF0A0', 2.2, .25), c1: V.hue('#1FC77E', 1.2), c2: V.hue('#0A6A40', .3), add: .7 }));
      else if (id === 'muse') { if (i) continue; V.add('fluff', X, Y, Z, Object.assign(o, { g: .0008, s: R(.028, .05), life: R(30, 50), rv: R(-.08, .08), c: [.96, .60, .52], a: .9, e1: .3 })); }
      else if (i) V.add('scrap', X, Y, Z, Object.assign(o, { g: .004, d: .97, s: R(.006, .014), rv: R(-.3, .3), life: R(16, 30), c: [.42, .44, .48] })); else V.add('strand', X, Y, Z - .08, Object.assign(o, { s: .10, st: R(.12, .22), as: 1.2, life: 10, c: [.8, .86, .9], add: 0, lit: 1, a: .35, e0: .05, e1: .7 })); }
  }
  // curves through the remembered places, three thin layers deep. hide: fighter a shot leaves out
  flush(hide = -1) {
    const A = this.a, P = A.position.array, T = A.tT.array, U = A.tU.array, C = A.tC.array, G = A.tG.array, N = A.tI.array, q = this.q; let v = 0, lay = 0; const many = this.vfx.tier < 1 ? 2 : TL; if (hide > 1) { this.g.setDrawRange(0, 0); return; } // menus show none
    for (const r of this.l) { if (!r.on) continue; const s = this.s[r.i], p = r.p, n = r.n; if (n < 2) continue; if (s.t - p[(n - 1) * 4 + 3] > r.life && s.r !== r) { r.on = 0; continue; } if (r.i === hide) continue;
      let len = 0; for (let i = 1; i < n; i++) len += Math.hypot(p[i * 4] - p[i * 4 - 4], p[i * 4 + 1] - p[i * 4 - 3], p[i * 4 + 2] - p[i * 4 - 2]); if (len < .3) continue; const M = r.m, W = r.w * Math.min(1, .35 + len * .8), al = r.a * Math.min(1, (len - .25) * 4);
      for (let L = 0; L < many; L++, lay++) { const [dz, lw, nc] = LAY[L], cell = 4 + (M.n - 4 + nc + r.sd) % 4, flip = (nc + r.sd) % 2 ? -1 : 1;
        let at = n - 2, done = 0, sg = 0; const gap = i => Math.hypot(p[i * 4 + 4] - p[i * 4], p[i * 4 + 5] - p[i * 4 + 1], p[i * 4 + 6] - p[i * 4 + 2]); sg = gap(at);
        for (let k = 0; k <= TS; k++) { const u = k / TS, go = u * len; while (at > 0 && go > done + sg) { done += sg; sg = gap(--at); } const i = at, x = 1 - Math.min(1, (go - done) / Math.max(sg, 1e-4)), a = Math.max(0, i - 1) * 4, b = i * 4, c = b + 4, d = Math.min(n - 1, i + 2) * 4, x2 = x * x, x3 = x2 * x; // a soft curve near the places, u 0 at the fist
          for (let m = 0; m < 3; m++) { const B = p[b + m], D = p[c + m], A0 = i ? p[a + m] : 2 * B - D, E = i < n - 2 ? p[d + m] : 2 * D - B; q[m] = (A0 + 4 * B + D + 3 * (D - A0) * x + 3 * (A0 - 2 * B + D) * x2 + (3 * B - A0 - 3 * D + E) * x3) / 6; q[m + 3] = .5 * (D - A0) + (A0 - 2 * B + D) * x + .5 * (3 * B - A0 - 3 * D + E) * x2; }
          const age = (s.t - (p[b + 3] + (p[c + 3] - p[b + 3]) * x)) / r.life, w = W * lw * (.35 + .65 * Math.min(1, u * 4)) * (1 - .55 * u * u) * (1 + .35 * Math.max(0, age));
          for (const y of [-1, 1]) { const i3 = v * 3, i4 = v * 4; P[i3] = q[0]; P[i3 + 1] = q[1]; P[i3 + 2] = q[2] + dz; T[i3] = q[3]; T[i3 + 1] = q[4]; T[i3 + 2] = q[5]; U[i4] = u; U[i4 + 1] = y * flip; U[i4 + 2] = age; U[i4 + 3] = w * flip; C[i4] = M.c[0]; C[i4 + 1] = M.c[1]; C[i4 + 2] = M.c[2]; C[i4 + 3] = al; G[i4] = r.g[0]; G[i4 + 1] = r.g[1]; G[i4 + 2] = r.g[2]; G[i4 + 3] = M.v; N[v++] = cell; } } } }
    this.g.setDrawRange(0, lay * TS * 6); if (v) for (const k in A) { A[k].clearUpdateRanges(); A[k].addUpdateRange(0, v * A[k].itemSize); A[k].needsUpdate = true; }
  }
}
