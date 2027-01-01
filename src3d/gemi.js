// Gemi's living light: two ribbons of star dust, small four-pointed stars and lightning round his hands, and the hologram twin that stands back to back
// with him when he is shown off. All of it is drawn by three small shaders; nothing here touches the rules.
import * as THREE from 'three';
import { RIG } from './materials.js';
const V3 = THREE.Vector3, calm = typeof REDUCED_MOTION !== 'undefined' && REDUCED_MOTION, clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const H = `float h1(float n){ return fract(sin(n * 127.1 + 3.7) * 43758.5453); } float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }\n`;
const END = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}', ADD = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, toneMapped: false };
const SKINV = '#include <common>\n#include <skinning_pars_vertex>\n', SKINB = '#include <beginnormal_vertex>\n#include <skinbase_vertex>\n#include <skinnormal_vertex>\n#include <begin_vertex>\n';
// vertex colour of a ribbon is data: along = (r - .25) / .4, across = (b - .8) / .2
function ribbon(u) {
  return new THREE.ShaderMaterial({ ...ADD, uniforms: u, side: THREE.DoubleSide, vertexColors: true, vertexShader: SKINV + 'varying vec2 q; varying vec3 vN, vV; uniform float uT; void main(){ q = vec2((color.r - .25) / .4, (color.b - .8) / .2);\n' + SKINB + `
      #include <skinning_vertex>
      vec4 w = modelMatrix * vec4(transformed, 1.); vec3 n = normalize(mat3(modelMatrix) * objectNormal); float a = smoothstep(.05, .6, q.x); w.xyz += n * (sin(q.x * 9. - uT * .075) * .035 + sin(q.x * 17. - uT * .11 + q.y * 2.) * .010) * a; w.y += sin(q.x * 6. - uT * .05) * .018 * a;
      vec4 m = viewMatrix * w; vV = -m.xyz; vN = mat3(viewMatrix) * n; gl_Position = projectionMatrix * m; }`,
    fragmentShader: 'varying vec2 q; varying vec3 vN, vV; uniform float uT, uK; uniform vec3 uA, uB, uP;\n' + H + `void main(){ float e = abs(q.y * 2. - 1.), nv = abs(dot(normalize(vN), normalize(vV)));
      float cloud = vn(vec2(q.x * 7. - uT * .012, q.y * 2.5 + 4.)) * .6 + vn(vec2(q.x * 17. - uT * .02, q.y * 6.)) * .4, silk = pow(.5 + .5 * sin(q.y * 15. + cloud * 7. + q.x * 4.), 5.);
      vec3 c = mix(uA, uB, smoothstep(.35, 1.1, q.x * .75 + cloud * .5)); c = mix(c, uP, smoothstep(.55, .85, cloud) * .35); float rim = smoothstep(.80, .97, e), fold = pow(1. - nv, 3.);
      vec2 g = vec2(q.x * 64. - uT * .03, q.y * 11.); vec2 id = floor(g); float s = h2(id), tw = .5 + .5 * sin(uT * .12 + s * 60.); vec2 d = fract(g) - .5 - (vec2(h2(id + 7.), h2(id + 13.)) - .5) * .6; d.x *= 1.15; float dust = step(.72, s) * smoothstep(.16, .0, length(d)) * tw;
      float a = (.24 + .26 * cloud + .30 * silk + .30 * fold) * smoothstep(0., .07, q.x) * (1. - .45 * smoothstep(.75, 1., q.x)); a = min(.85, a + rim * .55); vec3 col = c * (a * 1.05 + rim * .55 + silk * .16) + vec3(.9, .97, 1.) * dust * 1.8;
      gl_FragColor = vec4(col * uK, a * .62 * uK);` + END });
}
// the twin is his own body once more, mirrored behind him, made of light. First only its depth, so that no inner layer shines through
function ghost(u, depth) {
  return new THREE.ShaderMaterial({ ...ADD, uniforms: u, side: THREE.BackSide, depthWrite: !!depth, colorWrite: !depth, depthFunc: THREE.LessEqualDepth, blending: depth ? THREE.NoBlending : THREE.CustomBlending,
    vertexShader: SKINV + 'uniform mat4 uTwin; varying vec3 vN, vV, vW; void main(){\n' + SKINB + `#include <skinning_vertex>
      vec4 w = uTwin * modelMatrix * vec4(transformed, 1.); vW = w.xyz; vN = mat3(viewMatrix) * mat3(uTwin) * mat3(modelMatrix) * objectNormal; vec4 m = viewMatrix * w; vV = -m.xyz; gl_Position = projectionMatrix * m; ${depth ? 'gl_Position.z += .0004 * gl_Position.w;' : ''} }`,
    fragmentShader: depth ? 'uniform float uK; void main(){ if (uK < .02) discard; gl_FragColor = vec4(0.); }' : 'varying vec3 vN, vV, vW; uniform float uT, uK; uniform vec3 uA, uB;\n' + H + `void main(){ float nv = abs(dot(normalize(vN), normalize(vV))), f = min(1. - nv, 1.22 - abs(dot(normalize(cross(dFdx(vV), dFdy(vV))), normalize(vV)))), edge = smoothstep(.45, .95, f);
      float line = .86 + .14 * sin(vW.y * 260. - uT * .12), sweep = exp(-pow((fract(vW.y * .42 - uT * .0035) - .5) * 9., 2.)); vec2 g = vW.xy * 30.; vec2 id = floor(g); float s = h2(id), star = step(.955, s) * smoothstep(.22, .0, length(fract(g) - .5)) * (.5 + .5 * sin(uT * .1 + s * 90.));
      vec3 c = mix(uA, uB, smoothstep(.1, 1.1, vn(vW.xy * 2.6 + uT * .004)) * .75); float a = (.055 + .22 * f * f + .80 * edge) * line + sweep * .07; c = c * a * 1.25 + vec3(.85, .97, 1.) * (star * .8 + edge * edge * .35); gl_FragColor = vec4(c * uK, a * .30 * uK);` + END });
}
let STARS, BOLTS;
function starGeo() { if (STARS) return STARS; const n = 12, p = [], a = [], ix = []; for (let i = 0; i < n; i++) { for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { p.push(x, y, 0); a.push(i, i % 3 === 2 ? 1 : 0); } const k = i * 4; ix.push(k, k + 1, k + 2, k, k + 2, k + 3); } return STARS = geo(p, a, ix); }
function boltGeo() { if (BOLTS) return BOLTS; const n = 7, m = 11, p = [], a = [], ix = []; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { for (const s of [-1, 1]) { p.push(j / (m - 1), s, 0); a.push(i, i % 7 === 6 || i % 7 === 3 ? 1 : 0); } if (j < m - 1) { const k = (i * m + j) * 2; ix.push(k, k + 1, k + 3, k, k + 3, k + 2); } } return BOLTS = geo(p, a, ix); }
function geo(p, a, ix) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('aI', new THREE.Float32BufferAttribute(a, 2)); g.setIndex(ix); return g; }
function stars(u) { // they drift round the hands, are born and go out again, each at its own time
  return new THREE.ShaderMaterial({ ...ADD, uniforms: u, side: THREE.DoubleSide, vertexShader: 'attribute vec2 aI; varying vec2 p; varying float vA, vC; uniform vec3 uL, uR; uniform float uT, uE, uF, uSc;\n' + H + `void main(){ p = position.xy; float i = aI.x, t = uT * .006 * (.8 + .5 * h1(i)) + h1(i + 9.) * 7., n = floor(t), f = fract(t); vec3 c = mix(uL, uR, aI.y); vC = h1(i + n * 3.1);
      float an = h1(i * 3. + n) * 6.283, r = .15 + .20 * h1(i + n * 7.); c += vec3(cos(an) * r, sin(an) * r + .05 + f * .07, .07 + .09 * h1(i + n)) * uSc; vA = sin(f * 3.1416) * (.55 + .45 * sin(uT * .15 + i * 5.)) * uE; float s = (.022 + .050 * pow(h1(i * 5. + n), 2.)) * uSc * (.5 + .5 * vA); vec4 m = viewMatrix * vec4(c, 1.); m.xy += p * vec2(1., 1.2) * s; gl_Position = projectionMatrix * m; }`,
    fragmentShader: 'varying vec2 p; varying float vA, vC; uniform vec3 uA, uB;\n' + `void main(){ vec2 a = abs(p); float s = pow(max(0., 1. - pow(a.x, .52) - pow(a.y, .52)), .9) * 3.2, h = pow(max(0., 1. - length(p)), 3.); vec3 c = mix(uA, uB, vC); vec3 o = (vec3(1., .98, 1.) * min(1., s) * 1.3 + c * (s * .8 + h * .55)) * vA; gl_FragColor = vec4(o, min(1., s) * vA * .5);` + END });
}
function bolts(u) { // each bolt jumps to a new path every few frames; round the left, mechanical hand more than round the right
  return new THREE.ShaderMaterial({ ...ADD, uniforms: u, side: THREE.DoubleSide, vertexShader: 'attribute vec2 aI; varying float vS, vA, vJ; uniform vec3 uL, uR; uniform float uT, uE, uSc;\n' + H + `vec3 at(float i, float j, float n){ vec3 o = mix(uL, uR, aI.y); float a = h1(i * 7. + n) * 6.283, e = a + (h1(i + n * 2.) - .5) * 3.6, r0 = .05 + .04 * h1(i + n), r1 = .15 + .16 * h1(i * 2. + n); vec2 p = mix(vec2(cos(a), sin(a)) * r0, vec2(cos(e), sin(e)) * r1, j); vec2 k = vec2(h1(j * 91. + i * 13. + n), h1(j * 57. + i * 29. + n)) - .5; p += k * .075 * sin(j * 3.1416) + k.yx * .02; return o + vec3(p, .06 + .05 * (h1(i + n * 5.) - .2)) * uSc; }
      void main(){ float i = aI.x, j = position.x, n = floor(uT / (4. + 3. * h1(i)) + i * 3.); vS = position.y; vJ = j; vA = step(1. - .62 * uE, h1(n * 1.7 + i)) * (1. - .7 * j); vec3 a = at(i, j, n), b = at(i, j + (j > .95 ? -.1 : .1), n); if (j > .95) b = a * 2. - b; vec4 m = viewMatrix * vec4(a, 1.), q = viewMatrix * vec4(b, 1.); vec2 d = normalize(q.xy - m.xy + 1e-5); m.xy += vec2(-d.y, d.x) * position.y * .0095 * uSc * (1. - .5 * j); gl_Position = projectionMatrix * m; }`,
    fragmentShader: 'varying float vS, vA, vJ; uniform vec3 uA, uB;\n' + `void main(){ float s = abs(vS), c = smoothstep(.34, .10, s), g = pow(1. - s, 2.); vec3 o = (vec3(.92, .97, 1.) * c * 1.6 + mix(uA, uB, vJ) * g * .9) * vA; gl_FragColor = vec4(o, c * vA * .6);` + END });
}
const col = (a, x) => { const S = window.SKIN && window.SKIN[a.def.skin], c = new THREE.Color(x); if (!S || !S.fn) return c; const h = {}; c.getHSL(h, THREE.SRGBColorSpace); const r = S.fn(h.h * 360, h.s, h.l, a.id); return c.setHSL(((r[0] % 360) + 360) % 360 / 360, clamp(r[1], 0, 1), clamp(r[2], .25, .85), THREE.SRGBColorSpace); };
export const auraMaterial = a => { const u = a.auraU = { uT: a.time, uK: { value: 1 }, uA: { value: col(a, '#35C6F5') }, uB: { value: col(a, '#9A6BF0') }, uP: { value: col(a, '#F08BE0') } }, m = ribbon(u); m.name = 'ribbon_aura'; return m; };
export function gemi(a) {
  const G = { k: 0, e: 0, x: 0 }, c = { uA: { value: col(a, '#58D6FF') }, uB: { value: col(a, '#A67BFF') } }, add = (g, m, o) => { const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.renderOrder = o; q.matrixAutoUpdate = false; a.root.add(q); a.mats.push(m); return q; };
  G.u = { ...c, uT: a.time, uE: { value: 0 }, uSc: { value: 1 }, uF: { value: 0 }, uL: { value: new V3() }, uR: { value: new V3() } }; G.stars = add(starGeo(), stars(G.u), 6); G.bolts = add(boltGeo(), bolts(G.u), 6);
  G.v = { uT: a.time, uK: { value: 0 }, uTwin: { value: new THREE.Matrix4() }, uA: c.uA, uB: c.uB }; const m0 = ghost(G.v, 1), m1 = ghost(G.v), src = a.meshes.filter(o => !/aura|glow|glass/.test(o.material.name)); a.mats.push(m0, m1); G.twin = [];
  for (const [m, r] of [[m0, 1], [m1, 2]]) for (const o of src) { const q = new THREE.SkinnedMesh(o.geometry, m); q.bind(o.skeleton, o.bindMatrix); q.position.copy(o.position); q.quaternion.copy(o.quaternion); q.scale.copy(o.scale); q.frustumCulled = false; q.castShadow = q.receiveShadow = false; q.visible = false; q.renderOrder = r; o.parent.add(q); G.twin.push(q); }
  // the stage's edge light is added on top of every colour; a gold one turns black hair and blue lacquer yellow. His own copy is cooler, and weaker on the hair
  G.rim = []; for (const o of a.meshes) { const n = o.material.name, u = o.material.userData.u; if (!u || !u.uRimLc) continue; const h = /hair|flesh/.test(n), r = { h, l: u.uRimLc = { value: new THREE.Color() }, r: u.uRimRc = { value: new THREE.Color() } }; if (u.uRimM) u.uRimM = { value: h ? (/hair/.test(n) ? .34 : .36) : .8 * u.uRimM.value }; G.rim.push(r); }
  a.gemi = G;
}
const p0 = new V3(), M1 = new THREE.Matrix4();
// f: the fighter in a fight (only read), or nothing in the menus and on the winner's screen, where the twin always stands by him
export function gemiStep(a, f, c, K) {
  const G = a.gemi, S = f && f.state, m = f && f.move, sp = S === 'attack' && m && /super|qcf|qcb|dp/.test(m.id || m.kind || ''), show = !f ? 1 : S === 'intro' ? 1 : S === 'win' || S === 'superlock' ? 1 : f.heat >= 3 ? .42 : sp ? .5 : 0, dt = Math.min(4, c.cdt == null ? c.dt || 1 : c.cdt), q = c.reset && !f ? 0 : 1 - Math.pow(show > G.k ? .90 : .86, dt);
  if (!c.still) G.k += (show - G.k) * q; const hot = clamp((a.glow || 0) * .8 + (f ? (f.heat || 0) * .15 + (S === 'attack' ? .25 : 0) : .35) + .45, 0, 1); G.e += (hot - G.e) * (1 - Math.pow(.85, dt));
  const on = G.k > .03, fc = c.face || 1, v = G.v; for (const o of G.twin) o.visible = on; if (on) { const r = a.root.getWorldPosition(p0), side = S === 'superlock' || sp ? -.62 : -.50, x = r.x + side * fc * K, z = r.z - .42 * K; v.uTwin.value.makeTranslation(x, 0, z).multiply(M1.makeScale(-1, 1, 1)).multiply(M1.clone().makeTranslation(-r.x, 0, -r.z)); v.uK.value = G.k * (calm ? .9 : .88 + .12 * Math.sin(a.time.value * .21) * Math.sin(a.time.value * .047)); }
  for (const r of G.rim) for (const [o, s] of [[r.l, RIG.uRimLc], [r.r, RIG.uRimRc]]) { const q = s.value, l = .25 * q.r + .6 * q.g + .15 * q.b, k = r.h ? .85 : .6; o.value.setRGB(q.r + (l * .78 - q.r) * k, q.g + (l * .90 - q.g) * k, q.b + (l * 1.45 - q.b) * k); }
  const u = G.u, hand = (o, n) => { const b = a.bones['hand' + n], t = a.bones['f10' + n] || b; o.setFromMatrixPosition(b.matrixWorld).lerp(p0.setFromMatrixPosition(t.matrixWorld), .8); }; hand(u.uL.value, 'L'); hand(u.uR.value, 'R'); u.uE.value = f && f.koed ? 0 : G.e * (calm ? .6 : 1); u.uSc.value = K; if (a.auraU) a.auraU.uK.value = f && f.koed ? .35 : 1 + .35 * (a.glow || 0);
  for (const o of [G.stars, G.bolts]) o.visible = u.uE.value > .05;
}
