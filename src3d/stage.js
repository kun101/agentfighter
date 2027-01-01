// A stage is a path-traced set split into depth layers. Each layer's picture is projected from the camera it was rendered with onto
// a card at its real distance, so the background keeps film lighting yet shifts with true parallax when the fight camera moves.
import * as THREE from 'three';
import { data, texture } from './assets.js';

const C = h => new THREE.Color(h);
// sky/env: [top, horizon, ground]; key/rim/fill: [colour, power, x, y, z]; fog of the actors' world; parts = what floats in the air
export const LOOK = {
  library: { sky: ['#1c1a2a', '#a0735a', '#2e211c'], key: ['#ffe6c8', 3.6, -3, 6, 6], rim: ['#ffb066', 5, 4, 5, -6], rim2: ['#7b8cff', 2.4, -6, 4, -5], env: .55, floor: '#6a3f28', gloss: .35, parts: 'dust', pc: '#ffd9a0', grade: [1.04, 1, .95], accent: '#ffb35c', haze: ['#ffb878', 0.01], gain: 0.52, sat: 0.86 },
  city: { sky: ['#0a0720', '#6a2a9c', '#1b1030'], key: ['#d9c8ff', 2.6, 3, 7, 6], rim: ['#ff4fd0', 6, 5, 4, -6], rim2: ['#3fd0ff', 5.5, -6, 4, -5], env: .6, floor: '#1a1526', gloss: .85, parts: 'rain', pc: '#9fd8ff', grade: [1, .98, 1.06], accent: '#ff5fd6', haze: ['#6a3cc0', 0.012], gain: 0.46, sat: 1.0 },
  observatory: { sky: ['#0b1030', '#5a62c8', '#20233f'], key: ['#e6e4ff', 2.8, -4, 7, 5], rim: ['#9fb4ff', 5.5, 4, 5, -6], rim2: ['#ffd28a', 3, -6, 4, -5], env: .6, floor: '#3a3c58', gloss: .6, parts: 'dust', pc: '#cfd6ff', grade: [.98, 1, 1.06], accent: '#a9b6ff', haze: ['#4a5ac0', 0.008], gain: 0.62, sat: 1.0 },
  launchpad: { sky: ['#6b3a2a', '#f0a26a', '#7a3a22'], key: ['#ffe0c0', 3.1, 5, 6, 5], rim: ['#ff9a5a', 5, -5, 4, -6], rim2: ['#ffd9b0', 3, 6, 4, -5], env: .8, floor: '#8a4a30', gloss: .08, parts: 'dust', pc: '#ffc49a', grade: [1.05, 1, .94], accent: '#ff9a5a', haze: ['#ff9a60', 0.01], gain: 0.6, sat: 0.95 },
  plaza: { sky: ['#2a1650', '#ff7a6a', '#4a1f5a'], key: ['#ffe2d0', 2.5, -4, 6, 6], rim: ['#ff6fa8', 5.5, 5, 4, -6], rim2: ['#7a8cff', 3.4, -6, 4, -5], env: .7, floor: '#5a3a6a', gloss: .55, parts: 'petals', pc: '#ffb0cf', grade: [1.03, .99, 1.02], accent: '#ff7fb0', haze: ['#ff80b0', 0.007], gain: 0.35, sat: 0.95 },
  runway: { sky: ['#3f7fd0', '#dff0ff', '#9fc0e0'], key: ['#fff6e6', 2.5, 5, 7, 5], rim: ['#ffffff', 2.6, -5, 5, -6], rim2: ['#bfe0ff', 1.8, 6, 4, -5], env: .42, floor: '#aab6c6', gloss: .3, parts: 'dust', pc: '#ffffff', grade: [1, 1.01, 1.03], accent: '#9fd6ff', haze: ['#cfe6ff', 0.007], gain: 0.58, sat: 0.95 },
  trench: { sky: ['#02060f', '#0c4a78', '#04121f'], key: ['#f2f4ee', 2.5, -2.6, 5.6, 7], rim: ['#3fd8ff', 6, 5, 5, -6], rim2: ['#4f7fff', 4, -6, 4, -5], env: .75, floor: '#123244', gloss: .5, parts: 'bubbles', pc: '#bdf0ff', grade: [.92, 1.02, 1.08], accent: '#45d8ff', haze: ['#1880b0', 0.034], gain: 0.8, sat: 1.0 },
  paris: { sky: ['#3a3560', '#ffb27a', '#5a4a4a'], key: ['#ffe2b8', 3.4, 5, 6, 5], rim: ['#ffa060', 3.2, -5, 4, -6], rim2: ['#9fa8ff', 3, 6, 4, -5], env: .7, floor: '#7a6a66', gloss: .45, parts: 'petals', pc: '#ffd0a0', grade: [1.05, 1, .96], accent: '#ffb878', haze: ['#ffa878', 0.008], gain: 0.56, sat: 0.92 },
  core: { sky: ['#06020c', '#5a10a0', '#12041e'], key: ['#ffd0e8', 2.4, 2, 7, 6], rim: ['#ff2f6a', 7, 5, 4, -6], rim2: ['#3fe0ff', 6, -6, 4, -5], env: .5, floor: '#170a22', gloss: .9, parts: 'embers', pc: '#ff5a8a', grade: [1.03, .97, 1.06], accent: '#ff3b6c', haze: ['#8a20a0', 0.006], gain: 0.4, sat: 1.0 },
};
// lighting environment painted from the stage palette: soft sky, warm floor, and the big soft lamps metal needs to read as metal
export function envScene(k) {
  const L = LOOK[k], s = new THREE.Scene(), g = new THREE.SphereGeometry(20, 32, 24), p = g.attributes.position, col = new Float32Array(p.count * 3), a = C(L.sky[0]), b = C(L.sky[1]), c = C(L.sky[2]), t = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 20; if (y > 0) t.copy(b).lerp(a, Math.pow(y, .55)); else t.copy(b).multiplyScalar(.35).lerp(c, Math.min(1, -y * 3)); col.set([t.r, t.g, t.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const lamp = (q, w, h, k2) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: C(q[0]).multiplyScalar(q[1] * k2), side: THREE.DoubleSide })); m.position.set(q[2], q[3], q[4]).setLength(13); m.lookAt(0, 1, 0); s.add(m); };
  lamp(L.key, 7, 4, 2.2); lamp(L.rim, 2.5, 9, 1.6); lamp(L.rim2, 2.5, 9, 1.6); lamp([L.key[0], 1, 0, 9, 1], 12, 1.2, 3); return s;
}

const VS = `varying vec4 vP; varying vec3 vW; uniform mat4 uProj; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vP = uProj * w; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `uniform sampler2D uMap; varying vec4 vP; varying vec3 vW; uniform float uCut; uniform float uDim; uniform vec4 uMist; uniform float uSat; uniform float uTime; uniform float uGain;
void main(){ vec2 uv = vP.xy / vP.w * .5 + .5; uv.x = 1. - abs(1. - abs(uv.x)); vec4 c = texture2D(uMap, uv); float al = 1.; if (uCut > 0.) { al = clamp((c.a - .5) / max(fwidth(c.a), .002) + .5, 0., 1.); if (al < .04) discard; } vec3 k = c.rgb; k = k * k * (k * .305306011 + .682171111) + k * .012522878; 
 float hot = smoothstep(.72, 1., max(c.r, max(c.g, c.b))); k *= uGain * (1. + hot * 1.1); k = mix(vec3(dot(k, vec3(.3, .59, .11))), k, uSat); k = mix(k, uMist.rgb * uGain, uMist.a * mix(1., .55, smoothstep(0., 14., vW.y))); gl_FragColor = vec4(k * uDim, al);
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
    const tx = await Promise.all(d.layers.map(l => texture(l.img, l.mime, { aniso: 1, mip: false, maxW: lite ? 1440 : 0 })));
    d.layers.forEach((l, i) => {
      if (l.name === 'ground') { this.ground = { map: tx[i], proj: new THREE.Matrix4().fromArray(l.proj), gain: (l.gain || 1) * (this.look.gain || .55) }; this.mats.push(tx[i]); return; }
      const D = l.y + 9.2, o = new THREE.Mesh(new THREE.PlaneGeometry(2 * l.hx * D * 2, /* mirrored past the picture's edge, for the steep cinematic angles */ (l.hi - l.lo) * D)); o.position.set(0, 1.42 + (l.hi + l.lo) / 2 * D, -l.y); o.userData.y = l.y; const pj = new THREE.Matrix4().fromArray(l.proj);
      const m = new THREE.ShaderMaterial({ uniforms: { uMap: { value: tx[i] }, uProj: { value: pj }, uCut: { value: l.cut ? .5 : 0 }, uDim: this.dim, uTime: this.time, uGain: { value: (l.gain || 1) * (this.look.gain || .55) }, uSat: { value: this.look.sat || 1 }, uMist: { value: mist(this.look.haze, l.y) } }, vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide, fog: false });
      if (l.cut) m.alphaToCoverage = true; o.material = m; o.frustumCulled = false; o.renderOrder = -20 + i; this.mats.push(m, tx[i]); this.g.add(o);
    });
    this.ready = true;
  }
  dispose() { this.dead = true; this.g.removeFromParent(); for (const m of this.mats) m.dispose(); this.g.traverse(o => o.geometry && o.geometry.dispose()); }
}
