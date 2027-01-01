// A stage is a path-traced set split into depth layers. Each layer's picture is projected from the camera it was rendered with onto
// a card at its real distance, so the background keeps film lighting yet shifts with true parallax when the fight camera moves.
import * as THREE from 'three';
import { data, texture } from './assets.js';

const C = h => new THREE.Color(h), ENV = 1;
// Shadow tint, light tint and shadow lift of the picture: warm daylight, night, dry air, sea
const W = [[.94, .98, 1.10], [1.03, 1, .96], [.0045, .0045, .006]], N = [[.95, .98, 1.08], [1.01, 1, .99], [.0045, .0045, .007]], D = [[.97, 1, 1.05], [1.02, 1, .97], [.0035, .004, .005]], S = [[.94, 1, 1.06], [1.03, 1, .95], [.0035, .005, .0065]];
// sky: [top, horizon, ground]; key: [colour, power, x, y, z], always near white so skin keeps its colour; rimL/rimR: edge light on the left and right of every body;
// haze: air in front of far cards; gain/sat: cards, gk/gsat: floor picture; parts = what floats in the air
export const LOOK = {
  library: { sky: ['#1c1a2a', '#a0735a', '#2e211c'], key: ['#fff1e0', 3.85, -1.6, 4.6, 6.2], rimL: ['#8fa8ff', 7.0], rimR: ['#ffb469', 8.6], floor: '#6a3f28', gloss: .35, parts: 'dust', pc: '#ffd9a0', accent: '#ffb35c', haze: ['#c9a98c', .014], gain: 0.76, sat: 0.76, gsat: 0.8, gk: 0.85, grade: W },
  city: { sky: ['#0a0720', '#6a2a9c', '#1b1030'], key: ['#f4efff', 3.5, 1.6, 4.8, 6.0], rimL: ['#35c8ff', 8.0], rimR: ['#ff4fc4', 8.0], floor: '#1a1526', gloss: .85, parts: 'rain', pc: '#9fd8ff', accent: '#ff5fd6', haze: ['#5a4a8c', .014], gain: 0.85, sat: 0.8, gsat: 0.8, gk: 1.15, grade: N },
  observatory: { sky: ['#0b1030', '#5a62c8', '#20233f'], key: ['#f3f2ff', 3.75, -1.6, 4.8, 6.0], rimL: ['#ffcf8a', 6.8], rimR: ['#8fb0ff', 9.2], floor: '#3a3c58', gloss: .6, parts: 'dust', pc: '#cfd6ff', accent: '#a9b6ff', haze: ['#5a68a8', .010], gain: 0.95, sat: 0.78, gsat: 0.8, gk: 1.5, grade: N },
  launchpad: { sky: ['#6b3a2a', '#f0a26a', '#7a3a22'], key: ['#fff0e0', 3.8, 2.0, 4.6, 5.8], rimL: ['#ffae72', 7.4], rimR: ['#9cc4ff', 6.0], floor: '#8a4a30', gloss: .08, parts: 'dust', pc: '#ffc49a', accent: '#ff9a5a', haze: ['#d9a884', .012], gain: 0.72, sat: 0.84, gsat: 0.8, gk: 0.85, grade: W },
  plaza: { sky: ['#2a1650', '#ff7a6a', '#4a1f5a'], key: ['#fff0e8', 3.75, -1.6, 4.6, 6.2], rimL: ['#7f9cff', 6.8], rimR: ['#ff7fb4', 7.2], floor: '#5a3a6a', gloss: .55, parts: 'petals', pc: '#ffb0cf', accent: '#ff7fb0', haze: ['#c98fb0', .010], gain: 0.42, sat: 0.74, gsat: 0.74, gk: 0.9, grade: N },
  runway: { sky: ['#3f7fd0', '#dff0ff', '#9fc0e0'], key: ['#fff6e8', 4.05, 2.0, 5.4, 5.4], rimL: ['#ffffff', 4.3], rimR: ['#bfe0ff', 3.6], floor: '#aab6c6', gloss: .3, parts: 'dust', pc: '#ffffff', accent: '#9fd6ff', haze: ['#cfe0f2', .007], gain: 0.52, sat: 1.15, gsat: 1.1, gk: 0.95, grade: D },
  trench: { sky: ['#02060f', '#0c4a78', '#04121f'], key: ['#f6f8f2', 3.8, -1.4, 5.2, 5.8], rimL: ['#6f95ff', 6.8], rimR: ['#4fdcff', 8.0], floor: '#123244', gloss: .5, parts: 'bubbles', pc: '#bdf0ff', accent: '#45d8ff', haze: ['#3f7f98', .030], gain: 0.7, sat: 0.76, gsat: 0.8, gk: 0.8, grade: S },
  paris: { sky: ['#3a3560', '#ffb27a', '#5a4a4a'], key: ['#fff0dc', 3.8, 2.0, 4.6, 5.8], rimL: ['#ffb070', 7.6], rimR: ['#9db0ff', 7.0], floor: '#7a6a66', gloss: .45, parts: 'petals', pc: '#ffd0a0', accent: '#ffb878', haze: ['#c9a09a', .009], gain: 0.66, sat: 0.86, gsat: 0.9, gk: 1.0, grade: W },
  core: { sky: ['#06020c', '#5a10a0', '#12041e'], key: ['#fff0f4', 3.35, 1.4, 4.8, 6.0], rimL: ['#3fd8ff', 8.4], rimR: ['#ff3f74', 8.8], floor: '#170a22', gloss: .9, parts: 'embers', pc: '#ff5a8a', accent: '#ff3b6c', haze: ['#5a3a80', .010], gain: 0.62, sat: 0.76, gsat: 0.85, gk: 1.0, grade: N },
};
// the room fighters reflect: the stage's hue at low strength, a soft lamp in front and above, and a narrow strip in each edge colour so metal, glass and leather get clean highlights
export function envScene(k) {
  const L = LOOK[k], s = new THREE.Scene(), g = new THREE.SphereGeometry(20, 32, 24), p = g.attributes.position, col = new Float32Array(p.count * 3), t = new THREE.Color(), lu = c => c.r * .2126 + c.g * .7152 + c.b * .0722;
  const [a, b, c] = L.sky.map((h, i) => { const q = C(h), l = lu(q), m = [.16, .11, .04][i] * ENV / l, f = x => l + (x - l) * .3; return new THREE.Color(f(q.r) * m, f(q.g) * m, f(q.b) * m); });
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 20; if (y > 0) t.copy(b).lerp(a, Math.pow(y, .55)); else t.copy(b).lerp(c, Math.min(1, -y * 3)); col.set([t.r, t.g, t.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const lamp = (h, v, w, hh, x, y, z) => { const c2 = C(h), m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), new THREE.MeshBasicMaterial({ color: c2.multiplyScalar(v), side: THREE.DoubleSide })); m.position.set(x, y, z).setLength(13); m.lookAt(0, 1, 0); s.add(m); };
  lamp('#ffffff', 6, 3.2, 2, L.key[2], L.key[3], L.key[4]); lamp(L.rimL[0], 3, 1, 9, -9, 3, -6); lamp(L.rimR[0], 3, 1, 9, 9, 3, -6); lamp('#ffffff', 1.5, 12, 1.2, 0, 9, 1); return s;
}

const VS = `varying vec4 vP; varying vec3 vW; uniform mat4 uProj; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vP = uProj * w; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `uniform sampler2D uMap; varying vec4 vP; varying vec3 vW; uniform float uCut; uniform float uDim; uniform vec4 uMist; uniform float uSat; uniform float uTime; uniform float uGain; uniform float uBlur;
vec3 dec(vec3 k){ return k * k * (k * .305306011 + .682171111) + k * .012522878; }
void main(){ vec2 uv = vP.xy / vP.w * .5 + .5; uv.x = 1. - abs(1. - abs(uv.x)); float al = 1.; vec3 k; vec4 c;
 if (uBlur > .4) { // out of focus: light is averaged after the lamps are boosted, so they open into discs. uBlur counts pixels of a 1920 wide picture
  vec2 sz = vec2(textureSize(uMap, 0)), r = uBlur / 1920. * vec2(1., sz.x / sz.y); float lod = log2(max(1., uBlur * .6 * sz.x / 1920.)), a = 0., w = 0.; k = vec3(0.);
  for (int i = 0; i < 9; i++) { float f = float(i) * 2.399963, q = sqrt((float(i) + .3) / 8.6); c = textureLod(uMap, uv + vec2(cos(f), sin(f)) * q * r, lod); float m = uCut > 0. ? c.a + .001 : 1.; k += dec(c.rgb) * (1. + smoothstep(.72, 1., max(c.r, max(c.g, c.b))) * 1.1) * m; a += c.a; w += m; }
  k *= uGain / w; if (uCut > 0.) { al = a / 9.; if (al < .02) discard; } }
 else { c = texture2D(uMap, uv); if (uCut > 0.) { al = clamp((c.a - .5) / max(fwidth(c.a), .002) + .5, 0., 1.); if (al < .04) discard; } k = dec(c.rgb) * uGain * (1. + smoothstep(.72, 1., max(c.r, max(c.g, c.b))) * 1.1); }
 k = mix(vec3(dot(k, vec3(.3, .59, .11))), k, uSat); k = mix(k, uMist.rgb * uGain, uMist.a * mix(1., .55, smoothstep(0., 14., vW.y))); gl_FragColor = vec4(k * uDim, al);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
// air between the camera and each card
const mist = (h, y) => { const c = C(h ? h[0] : '#000'); return new THREE.Vector4(c.r, c.g, c.b, h ? 1 - Math.exp(-Math.max(0, y - 4) * h[1]) : 0); };
export class Stage3D {
  constructor(key, lite) { this.lite = lite; this.key = key; this.look = LOOK[key] || LOOK.library; this.g = new THREE.Group(); this.mats = []; this.dim = { value: 1 }; this.time = { value: 0 }; this.ready = false; this.p = this.load().catch(e => { this.failed = true; console.warn('[stage]', key, e.message); }); }
  async load() {
    const lite = this.lite; // phones: a third of the texture memory, hard to tell apart on a small screen
   
    const d = await data('stage_' + this.key); if (this.dead) return; this.d = d;
    const tx = await Promise.all(d.layers.map(l => texture(l.img, l.mime, { aniso: 1, mip: l.name !== 'ground', maxW: lite ? 1440 : 0 })));
    d.layers.forEach((l, i) => {
      if (l.name === 'ground') { this.ground = { map: tx[i], proj: new THREE.Matrix4().fromArray(l.proj), gain: (l.gain || 1) * (this.look.gain || .55) }; this.mats.push(tx[i]); return; }
      const D = l.y + 9.2, o = new THREE.Mesh(new THREE.PlaneGeometry(2 * l.hx * D * 2, /* mirrored past the picture's edge, for the steep cinematic angles */ (l.hi - l.lo) * D)); o.position.set(0, 1.42 + (l.hi + l.lo) / 2 * D, -l.y); o.userData.y = l.y; const pj = new THREE.Matrix4().fromArray(l.proj);
      const m = new THREE.ShaderMaterial({ uniforms: { uMap: { value: tx[i] }, uProj: { value: pj }, uCut: { value: l.cut ? .5 : 0 }, uDim: this.dim, uTime: this.time, uBlur: { value: 0 }, uGain: { value: (l.gain || 1) * (this.look.gain || .55) }, uSat: { value: this.look.sat || 1 }, uMist: { value: mist(this.look.haze, l.y) } }, vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide, fog: false });
      if (l.cut) m.transparent = true; /* blended, far to near, so soft edges stay smooth when out of focus */ o.material = m; o.frustumCulled = false; o.renderOrder = -20 + i; this.mats.push(m, tx[i]); this.g.add(o);
    });
    this.ready = true;
  }
  blur(k, near) { this.g.children.forEach(o => { const u = o.material.uniforms, y = o.userData.y; if (u && u.uBlur) u.uBlur.value = near * Math.min(1, Math.max(0, (y - 6) / 60)) * (1 - k) + k * 9 * Math.min(1, Math.max(.3, (y - 3) / 20)); }); } // k: how dramatic the camera is
  dispose() { this.dead = true; this.g.removeFromParent(); for (const m of this.mats) m.dispose(); this.g.traverse(o => o.geometry && o.geometry.dispose()); }
}
