// Skin and eyes: how light sinks into flesh, how a fighter starts to sweat, flush and bruise, and eyes that look at somebody.
// Everything here is looks only: it reads the fight and never writes to it.
import * as THREE from 'three';
const V3 = THREE.Vector3, D = Math.PI / 180, rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647, px8 = v => Math.max(0, Math.min(255, v * 255 + .5 | 0)), clamp = (x, a, b) => x < a ? a : x > b ? b : x, COL = h => ({ value: new THREE.Color(h) });
// pores and sweat beads, drawn once at load. RG normal, B height, A the number of the dimple or bead
function tile(n, list, depth) {
  const h = new Float32Array(n * n), id = new Float32Array(n * n), d = new Uint8Array(n * n * 4);
  for (const [x, y, r, a, k] of list) for (let j = -Math.ceil(r); j <= r; j++) for (let i = -Math.ceil(r); i <= r; i++) { const q = (i * i + j * j) / (r * r); if (q >= 1) continue; const p = ((y + j + n) % n | 0) * n + ((x + i + n) % n | 0), v = a * Math.sqrt(1 - q); if (Math.abs(v) > Math.abs(h[p])) { h[p] = v; id[p] = k; } }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const p = y * n + x, g = (a, b) => h[((y + b + n) % n) * n + (x + a + n) % n], gx = (g(-1, 0) - g(1, 0)) * depth, gy = (g(0, -1) - g(0, 1)) * depth, l = Math.hypot(gx, gy, 1); d[p * 4] = px8(gx / l * .5 + .5); d[p * 4 + 1] = px8(gy / l * .5 + .5); d[p * 4 + 2] = px8(Math.abs(h[p])); d[p * 4 + 3] = px8(id[p]); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
let PORE, BEAD;
function micro() {
  if (PORE) return; let r = rnd(7), L = []; for (let i = 0; i < 1500; i++) L.push([r() * 256, r() * 256, 1.2 + r() * 1.3, -(.4 + .6 * r()), 1]); PORE = tile(256, L, 1.1);
  r = rnd(11); L = []; for (let i = 0; i < 260; i++) { const q = r(); L.push([r() * 256, r() * 256, 2 + 3.6 * q * q * q, 1, r()]); } BEAD = tile(256, L, 2.2);
}
// where he sweats, where he goes red, where light shines through: [bone (the left one is mirrored), x outward, y, z from it at rest, radius, sweat, flush, thin]
const ZONES = {
  gpt: [['lid', -.03, .065, .02, .06, 1, .2, 0], ['lid', .012, -.035, 0, .032, .3, 1, .1], ['lid', -.033, -.035, .03, .022, .5, 1, .5], ['lid', .05, -.015, -.10, .035, .2, 1, 1], ['neck', 0, .03, .04, .08, .9, .5, 0], ['hand', 0, 0, 0, .12, .1, .8, .5]],
  gemini: [['chest', 0, .05, .14, .13, 1, .6, 0], ['spine', 0, 0, .12, .13, .9, .3, 0], ['spine', 0, .1, -.12, .15, .9, .3, 0], ['uarm', .02, -.04, 0, .20, .9, .6, 0], ['farm', .05, -.09, 0, .17, .7, .8, .1], ['hand', 0, 0, 0, .11, .3, 1, .4], ['neck', 0, 0, 0, .14, 1, .8, 0]],
  deepseek: [['head', 0, .2, 0, .2, 1, .2, 0], ['chest', 0, 0, .2, .25, .7, .4, 0], ['uarm', 0, 0, 0, .15, .8, .4, 0]],
};
// a, b iris near the pupil and at the rim, w the white, I iris radius / ball radius, lid opening up and down in radians, lidK how far the lid edge follows its bone, yaw and pitch where the eye points at rest
const EYES = { gpt: { a: '#7FAE86', b: '#2F6E58', w: '#CFC5BE', I: .44, lid: [.30, -.44], lidK: .68, oval: [1, 1], yaw: 0, pitch: -2 }, deepseek: { a: '#7FB0BF', b: '#2F6C86', w: '#ADA598', I: .58, lid: [.62, -.62], lidK: 1, oval: [.74, 1.1], yaw: 30, pitch: -3 } };
// models name these surfaces after how they are baked: here is what they really are
const ALIAS = { deepseek: { main_skin: 'main_hide', eye_glass: 'eye_eye' }, gpt: { face_glass: 'face_eye' } };
export function trueName(id, name, all, o, rest) { const a = ALIAS[id] && ALIAS[id][name]; return a && !(/_eye$/.test(a) && (all.some(n => /_eye$/.test(n)) || !ball(o, rest).ok)) ? a : name; }
export const SKIN = /^(skin|flesh|hide)$/;

function joints(sk, rest) { const J = {}, m = new THREE.Matrix4(); sk.bones.forEach((b, i) => { m.copy(sk.boneInverses[i]).invert().premultiply(rest); J[b.name.replace(/[.\s]/g, '')] = new V3().setFromMatrixPosition(m); }); return J; }
const at = (J, n) => J[n + 'L0'] || J[n + 'L'] || J[n] || new V3(0, -9, 0);
// centre and radius of the left eyeball, from its bone and its points. ok: most of the mesh really is two balls round the eye bones (and not, say, the glasses)
function ball(o, rest) {
  const J = joints(o.skeleton, rest), C = J.eyeL0 || J.lidL0, p = o.geometry.attributes.position, v = new V3(), L = []; if (!C) return { C: new V3(), R: .016, ok: false }; C.x = Math.abs(C.x);
  for (let i = 0; i < p.count; i += 3) { v.fromBufferAttribute(p, i).applyMatrix4(rest); v.x = Math.abs(v.x); L.push(v.distanceTo(C)); } L.sort((a, b) => a - b); const R = L[L.length >> 1]; return { C, R, ok: R > .004 && R < .09 && L[L.length * .15 | 0] > R * .8 && L[L.length * .8 | 0] < R * 1.2 };
}
// per vertex: thin, sweat, flush, and how many metres one atlas unit covers in this piece of the atlas (pieces are baked at different sizes, pores must not be). Once per model
function skinAttr(g, rest, zones, J) {
  if (g.userData.mpu) return g.userData.mpu; const p = g.attributes.position, uv = g.attributes.uv, ix = g.index, n = p.count, P = new Float32Array(n * 3), v = new V3(), a = new Uint8Array(n * 4), Z = zones.map(z => { const q = at(J, z[0]); return [Math.abs(q.x) + z[1], q.y + z[2], q.z + z[3], ...z.slice(4)]; });
  for (let i = 0; i < n; i++) {
    v.fromBufferAttribute(p, i).applyMatrix4(rest); P[i * 3] = v.x; P[i * 3 + 1] = v.y; P[i * 3 + 2] = v.z; let s = .15, f = .25, t = .03;
    for (const z of Z) { const d = Math.hypot(Math.abs(v.x) - z[0], v.y - z[1], v.z - z[2]) / z[3]; if (d > 1.6) continue; const k = Math.exp(-d * d * 1.4); s = Math.max(s, z[4] * k); f = Math.max(f, z[5] * k); t = Math.max(t, z[6] * k); } a[i * 4] = px8(t); a[i * 4 + 1] = px8(s); a[i * 4 + 2] = px8(f);
  }
  const up = new Int32Array(n).map((_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }; for (let i = 0; i < ix.count; i += 3) { const r = root(ix.getX(i)); up[root(ix.getX(i + 1))] = r; up[root(ix.getX(i + 2))] = r; }
  const A = new Float64Array(n), B = new Float64Array(n), e = new V3(), f = new V3(); let SA = 0, SB = 0;
  for (let i = 0; i < ix.count; i += 3) { const q = ix.getX(i), r = ix.getX(i + 1), s = ix.getX(i + 2), c = root(q); e.set(P[r * 3] - P[q * 3], P[r * 3 + 1] - P[q * 3 + 1], P[r * 3 + 2] - P[q * 3 + 2]); f.set(P[s * 3] - P[q * 3], P[s * 3 + 1] - P[q * 3 + 1], P[s * 3 + 2] - P[q * 3 + 2]); const l = e.cross(f).length(), m = Math.abs((uv.getX(r) - uv.getX(q)) * (uv.getY(s) - uv.getY(q)) - (uv.getX(s) - uv.getX(q)) * (uv.getY(r) - uv.getY(q))); A[c] += l; B[c] += m; SA += l; SB += m; }
  const mpu = Math.sqrt(SA / Math.max(SB, 1e-9)); for (let i = 0; i < n; i++) { const c = root(i); a[i * 4 + 3] = px8(B[c] > 1e-9 ? clamp(Math.sqrt(A[c] / B[c]) / mpu, .2, 4) / 4 : .25); }
  g.setAttribute('aSk', new THREE.BufferAttribute(a, 4, true)); g.userData.rest = P; return g.userData.mpu = mpu;
}
// What one fighter's body has been through, shared by all his skin. uSt: wet, flush, strain, his own base wetness. uHit: place and size of a bruise, uHitA: how dark, how hot
export const wearU = () => ({ uSt: { value: new THREE.Vector4(0, 0, 0, 0) }, uHit: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -9, 0, .01)) }, uHitA: { value: Array.from({ length: 6 }, () => new THREE.Vector2()) } });
export function skinUniforms(o, rest, sf, opts) {
  micro(); const J = joints(o.skeleton, rest), m = skinAttr(o.geometry, rest, ZONES[opts.id] || [], J), W = opts.wear || wearU(); W.uSt.value.w = Math.max(W.uSt.value.w, sf.base || 0); W.uSt.value.x = Math.max(W.uSt.value.x, W.uSt.value.w);
  return { ...W, uPore: { value: PORE }, uBead: { value: BEAD }, uScat: { value: new V3(...sf.scat) }, uTile: { value: new THREE.Vector2(m * 4 / .038, m * 4 / .11) }, uBr: { value: new THREE.Color(...sf.bruise) }, uEmb: { value: new THREE.Vector4(...(opts.id === 'gemini' ? [1.2, .25, .03, 0] : [0, 0, 0, sf.base ? 1 : 0])) }, uT: opts.time || { value: 0 } };
}
const FP = `varying vec4 vSk; varying vec2 vHurt; uniform sampler2D uPore, uBead; uniform vec3 uScat, uBr; uniform vec2 uTile; uniform vec4 uSt, uEmb; uniform float uT; vec3 gNs, gS, gB, gX; float gWet, gDrop, gNear; vec4 gO, gPore, gBead;
float h3(vec3 p){ p = fract(p * .3183099 + .1) * 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
vec4 h4(vec2 x, vec2 y, float z){ vec4 a = fract(x.xyxy * .3183099 + .1) * 17., b = fract(y.xxyy * .3183099 + .1) * 17.; float c = fract(z * .3183099 + .1) * 17.; return fract(a * b * c * (a + b + c)); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 x = vec2(i.x, i.x + 1.), y = vec2(i.y, i.y + 1.); vec4 q = mix(h4(x, y, i.z), h4(x, y, i.z + 1.), f.z); q.xy = mix(q.xz, q.yw, f.x); return mix(q.x, q.y, f.y); }
void kernel(vec3 s){ vec3 e = exp(-1. / s), e2 = e * e; gS = 1. + 2. * e2 - s; gB = (e - e2) * s - e2; gX = sqrt(max(1. - gS, vec3(1e-4))); } // light blurred by a spherical gaussian of width s, one width per colour: red wanders furthest under the skin
vec3 wrap(vec3 mu){ vec3 a = .36 * mu, b = .6944 * gX, n = a + b; return max(gS * mix(clamp(mu, 0., 1.), n * n / gX, step(abs(a), b)) + gB, 0.); }\n`;
const FL = `void RE_Direct_Skin(const in IncidentLight L, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 Nc, const in PhysicalMaterial m, inout ReflectedLight o) {
  float nl = dot(N, L.direction), sl = dot(gNs, L.direction); // red follows the soft normal, blue the sharp one
  o.directDiffuse += wrap(mix(vec3(nl), vec3(sl), vec3(.65, .35, .2))) * L.color * m.diffuseContribution * RECIPROCAL_PI * .97;
  o.directDiffuse += L.color * m.diffuseContribution * vec3(.55, .09, .04) * (pow(saturate(dot(V, -normalize(L.direction + gNs * .35))), 3.) * vSk.r);
  if (nl > 0.) { vec3 H = normalize(L.direction + V); float nh = saturate(dot(N, H)), nv = saturate(dot(N, V)), vh = saturate(dot(V, H)), F = m.specularColor.r + (1. - m.specularColor.r) * pow(1. - vh, 5.), d = D_GGX(pow2(max(m.roughness * .72, .09)), nh);
    #ifndef SKLITE
      d = mix(D_GGX(pow2(min(m.roughness * 1.35, 1.)), nh), d, mix(.45, .85, gWet));
    #endif
    o.directSpecular += nl * L.color * (F * d * V_GGX_SmithCorrelated(pow2(m.roughness), nl, nv)); } }
#undef RE_Direct
#define RE_Direct RE_Direct_Skin\n`;
const rep = (f, a, b) => { if (!f.includes(a)) console.error('[skin] missing', a); return f.replace(a, () => b); };
export function patchSkin(s) {
  const C = THREE.ShaderChunk;
  s.vertexShader = 'attribute vec4 aSk; varying vec4 vSk; varying vec2 vHurt; uniform vec4 uHit[6]; uniform vec2 uHitA[6];\n' + rep(s.vertexShader, 'vec3 transformed = vec3(position);', 'vec3 transformed = vec3(position); vSk = aSk; vHurt = vec2(0.); for (int i = 0; i < 6; i++) vHurt = max(vHurt, uHitA[i] * smoothstep(1., .1, distance(vRest, uHit[i].xyz) / uHit[i].w));');
  let f = FP + rep(s.fragmentShader, '#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + FL);
  f = rep(f, '/*HOOK*/', `gO = texture2D(aoMap, vAoMapUv); float mm = length(fwidth(vRest)), blot = n3(vRest * 42.), wet = uSt.x, zone = clamp(vSk.g + (1. - gO.r) * .5, 0., 1.); gNear = gDrop = gWet = 0.; gPore = gBead = vec4(.5, .5, 0., 0.);
    #ifndef SKLITE
      vec2 mu = vMapUv * vSk.a; blot = blot * .65 + n3(vRest * 110.) * .35; gNear = 1. - smoothstep(.0006, .0022, mm); gPore = texture2D(uPore, mu * uTile.x);
      gBead = texture2D(uBead, mu * uTile.y); gDrop = step(1. - wet * (.15 + .85 * zone), gBead.a) * smoothstep(.15, .45, gBead.b) * (1. - smoothstep(.0012, .0030, mm));
    #endif
    if (wet > .01) { gWet = smoothstep(1. - wet * 1.15, 1.38 - wet * 1.15, zone + (blot - .5) * .7); // a film first, then runs that follow the body down
      float s0 = abs(vRestN.z) > .55 ? vRest.x : vRest.z, c = floor(s0 / .019), q = h3(vec3(c, 3., 1.)), x = (fract(s0 / .019) - .5 + .25 * sin(vRest.y * 60. + q * 9.)) * 19., y = fract(vRest.y * 1.3 + uT * (.0003 + .0006 * q) + q * 7.); gDrop = max(gDrop, step(q, wet * .75 - .1) * smoothstep(1.7, .9, abs(x)) * smoothstep(0., .03, y) * smoothstep(.5, .06, y) * smoothstep(.35, .7, zone)); }
    float mk = smoothstep(.15, .9, gO.b); gWet = max(gWet, mk * uEmb.w);
    float heat = clamp(uSt.y * vSk.b * 1.1 + vHurt.y, 0., 1.), br = smoothstep(.14, .80, vHurt.x * (.45 + 1.1 * blot));
    diffuseColor.rgb *= mix(vec3(1.), vec3(1.05, .76, .74), heat * (.5 + .8 * blot)) * mix(vec3(1.), uBr, br * .85) * (1. - .16 * gWet) * (1. - gPore.b * .16 * gNear);`);
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix(mix(clamp(roughness * gO.g * .9 + .09, .36, .78) + gPore.b * .10 * gNear, .22, gWet * .85), .12, gDrop);'); f = rep(f, '#include <metalnessmap_fragment>', 'float metalnessFactor = 0.;');
  f = rep(f, '#include <normal_fragment_maps>', 'vec3 mapN = texture2D(normalMap, vNormalMapUv).xyz * 2. - 1.; mapN.xy *= normalScale * (1. + .5 * uSt.z + .3 * gWet); gNs = normalize(tbn * vec3(mapN.xy * .5, mapN.z)); mapN.xy += (gPore.rg * 2. - 1.) * .24 * gNear * (1. - gWet * .6) + (gBead.rg * 2. - 1.) * gDrop * .5; normal = normalize(tbn * mapN);');
  f = rep(f, '#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularColor = material.specularColorBlended = vec3(mix(.028, .05, gWet)); kernel(uScat * (1. + 1.6 * vSk.r));');
  f = rep(f, 'outgoingLight += outgoingRim;', 'outgoingRim *= smoothstep(.30, .72, 1. - saturate(dot(nonPerturbedNormal, normalize(vViewPosition)))); outgoingLight += outgoingRim;'); // the coloured edge belongs to the outline, not to every groove
  f = rep(f, '#include <opaque_fragment>', 'outgoingLight += uEmb.rgb * (mk * (.05 + .35 * uSt.z + 1.1 * uGlow));\n #include <opaque_fragment>');
  // the edge of a shadow lying on skin is warm, because light leaks in sideways
  s.fragmentShader = rep(f, '#include <lights_fragment_begin>', C.lights_fragment_begin.replace(/directLight\.color \*= (\( directLight\.visible && receiveShadow \) \? getShadow\( directionalShadowMap[^;]+);/, '{ float sh = $1; directLight.color *= sh + (1. - sh) * sh * vec3(.55, .08, 0.); }'));
}
// The eye is computed, not painted: the iris lies on a flat disc behind a clear cornea, so it stays round and has depth, and the lids throw their shade on the ball
export function eyeUniforms(o, rest, id) {
  const E = EYES[id] || EYES.gpt, { C, R } = ball(o, rest), y = E.yaw * D, p = E.pitch * D;
  return { uEyeC: { value: C }, uEyeI: { value: new THREE.Vector2(E.I, R * 1.08) }, uLookL: { value: new V3(Math.sin(y), Math.tan(p), Math.cos(y)).normalize() }, uLookR: { value: new V3(-Math.sin(y), Math.tan(p), Math.cos(y)).normalize() }, uPupil: { value: new THREE.Vector4(.30, E.oval[0], E.oval[1], .9) }, uIrisA: COL(E.a), uIrisB: COL(E.b), uScl: COL(E.w), uLid: { value: new THREE.Vector2(...E.lid) } };
}
const EL = `void RE_Direct_Eye(const in IncidentLight L, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 Nc, const in PhysicalMaterial m, inout ReflectedLight o) { o.directDiffuse += saturate(dot(gNd, L.direction) * .8 + .2) * gLidAO * L.color * m.diffuseContribution * RECIPROCAL_PI; o.directSpecular += saturate(dot(N, L.direction)) * mix(.35, 1., gLidAO) * L.color * BRDF_GGX(L.direction, V, N, m); }
#undef RE_Direct
#define RE_Direct RE_Direct_Eye\n`;
export function patchEye(s) {
  s.vertexShader = 'varying mat3 vE2V;\n' + rep(s.vertexShader, '#include <skinning_vertex>', '#include <skinning_vertex>\n{ mat3 a = mat3(modelViewMatrix) * mat3(boneMatX) * inverse(mat3(uRest)); vE2V = mat3(normalize(a[0]), normalize(a[1]), normalize(a[2])); }');
  let f = 'uniform vec3 uEyeC, uLookL, uLookR, uIrisA, uIrisB, uScl; uniform vec2 uLid, uEyeI; uniform vec4 uPupil; varying mat3 vE2V; vec3 gNd; float gIris, gLidAO, gTear;\n' + rep(s.fragmentShader, '#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + EL);
  f = rep(f, '/*HOOK*/', `vec3 C = uEyeC, look = vRest.x < 0. ? uLookR : uLookL; if (vRest.x < 0.) C.x = -C.x; vec3 o = normalize(vRest - C), rt = normalize(cross(vec3(0., 1., 0.), look)), up = cross(look, rt), q = vec3(dot(o, rt), dot(o, up), dot(o, look)), vr = normalize(vViewPosition) * vE2V, v = vec3(dot(vr, rt), dot(vr, up), dot(vr, look));
    float I = uEyeI.x, rr = length(q.xy), aa = fwidth(rr); gIris = (1. - smoothstep(I - .02 - aa, I + .03 + aa, rr)) * step(0., q.z); vec3 r = refract(-v, normalize(vec3(q.xy * 1.5, q.z)), .75);
    vec2 ip = (q.xy + r.xy * max(q.z - (sqrt(1. - I * I) - .066), 0.) / max(-r.z, .35)) / I; float rho = length(ip), th = atan(ip.y, ip.x), pu = uPupil.x, rp = length(ip * uPupil.yz), fib = .5 + .25 * sin(th * 23. + 2.5 * sin(th * 5.)) + .25 * sin(th * 41. + 3. * sin(th * 3. + rho * 4.));
    vec3 iris = mix(uIrisA, uIrisB, smoothstep(pu, pu + .38, rho)) * (.55 + .9 * fib * smoothstep(pu, .6, rho)); iris *= (1. - .82 * smoothstep(.74, 1., rho)) * (smoothstep(pu - .05, pu + .05, rp) * .97 + .03);
    float ex = abs(q.x), vein = smoothstep(.035, 0., abs(sin(o.y * 21. + 3. * sin(o.x * 17.)) * .5)) * smoothstep(.55, .9, ex); vec3 scl = uScl * mix(vec3(1.), vec3(.88, .58, .54), smoothstep(.5, .98, ex) * .8 + vein * .35) * (1. - .35 * smoothstep(I + .09, I, rr));
    gIris *= step(length(vRest - C), uEyeI.y); diffuseColor.rgb = mix(mix(scl, vec3(.50, .24, .19), smoothstep(uEyeI.y, uEyeI.y * 1.01, length(vRest - C))), iris, gIris); // what stands off the ball is the pink corner of the eye
    float el = asin(clamp(o.y, -1., 1.)); gLidAO = mix(.28, 1., smoothstep(0., .42, uLid.x - el)) * mix(.65, 1., smoothstep(0., .22, el - uLid.y)); gTear = smoothstep(.13, .03, el - uLid.y); float bw = mix(1., -.5, gIris);
    gNd = vE2V * normalize(rt * q.x * bw + up * q.y * bw + look * q.z); vec3 ns = vec3(q.xy * mix(1., 1.5, gIris), q.z); ns.y += gTear * .7; vec3 eyeN = vE2V * normalize(rt * ns.x + up * ns.y + look * ns.z);`);
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.24, .07, max(gIris, gTear));'); f = rep(f, '#include <metalnessmap_fragment>', 'float metalnessFactor = 0.;'); f = rep(f, '#include <normal_fragment_maps>', 'normal = normalize(eyeN);');
  f = rep(f, '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= gLidAO; reflectedLight.indirectSpecular *= mix(.25, 1., gLidAO);');
  s.fragmentShader = rep(f, '#include <opaque_fragment>', '{ outgoingLight -= outgoingRim * .7; vec3 R = reflect(-normalize(vViewPosition), normal); float g = smoothstep(.975, .990, dot(R, normalize(vec3(-.42, .55, .72)))) + .35 * smoothstep(.985, .995, dot(R, normalize(vec3(.55, -.25, .8)))); outgoingLight += uPupil.w * g * gIris * gLidAO; }\n#include <opaque_fragment>');
}

// ---------- through a fight ----------
// A blow marks the place it lands on: [bone, x, y, z from it at rest, radius]. Places without bare skin nearby leave no mark (snap)
const PLACE = { head: [['head', -.045, .045, .11, .05], ['head', -.040, .085, .11, .045], ['head', .045, .05, .11, .05]], trunk: [['spine', -.07, .08, .14, .08], ['chest', -.08, .02, .14, .085], ['spine', -.12, .02, .08, .08]], leg: [['thighR', 0, -.18, .07, .07], ['shinR', 0, -.1, .05, .06], ['footR', 0, .06, .05, .06]], arms: [['farmL', 0, -.10, .03, .06], ['farmR', 0, -.10, .03, .06]] };
const BODY = { gemini: { k: 1.2, head: [['chest', -.11, .10, .10, .075], ['neck', -.04, 0, .07, .06]], far: .14 }, deepseek: { k: 1.7, head: [['head', -.17, .02, .24, .07], ['head', -.20, .08, .12, .07], ['head', .15, .02, .24, .07]], far: .2 } };
function snap(a, p, far) { let b = far * far, P = null, i = 0; for (const o of a.meshes) { const r = o.geometry.userData.rest; if (r) for (let j = 0; j < r.length; j += 3) { const d = (r[j] - p.x) ** 2 + (r[j + 1] - p.y) ** 2 + (r[j + 2] - p.z) ** 2; if (d < b) { b = d; P = r; i = j; } } } if (P) p.set(P[i], P[i + 1], P[i + 2]); return !!P; }
function mark(a, place, bruise, heat) {
  const q = BODY[a.id] || {}, L = q[place] || PLACE[place], s = L[Math.random() < .7 ? 0 : Math.random() * L.length | 0], R = a.R[s[0]]; if (!R) return; const p = new V3(R.p.x + s[1], R.p.y + s[2], R.p.z + s[3]); if (!snap(a, p, q.far || .07)) return;
  const H = a.wearU.uHit.value, A = a.wearU.uHitA.value; let k = 0, w = 9; for (let i = 0; i < 6; i++) { const v = A[i].x + A[i].y * .5; if (v > .01 && Math.hypot(H[i].x - p.x, H[i].y - p.y, H[i].z - p.z) < .05 * (q.k || 1)) { k = i; break; } if (v < w) { w = v; k = i; } }
  if (Math.hypot(H[k].x - p.x, H[k].y - p.y, H[k].z - p.z) >= .05 * (q.k || 1)) { H[k].set(p.x, p.y, p.z, s[4] * (q.k || 1)); A[k].set(0, 0); } A[k].x = Math.min(1, A[k].x + bruise); A[k].y = Math.max(A[k].y, heat);
}
// drops fly off a soaked fighter when a heavy blow lands
function spray(a, f, wet) { const g = window.G3, v = g && g.tier > 0 && g.debug && g.debug().vfx; if (!v) return; const b = a.bones[f.hitPose === 'hitHigh' || f.hitPose === 'hitHard' ? 'head' : 'chest'], p = new V3().setFromMatrixPosition(b.matrixWorld), dir = f.opp && f.opp.x > f.x ? -1 : 1; for (let i = (6 + 10 * wet) * (g.tier > 1 ? 1 : .5); i > 0; i--) v.add('spark', p.x, p.y + Math.random() * .1, p.z + .12, { vx: dir * (.02 + Math.random() * .07), vy: .01 + Math.random() * .05, vz: (Math.random() - .3) * .03, g: .0042, d: .97, s: .008 + Math.random() * .006, st: .5, tr: 1, life: 22 + Math.random() * 12, c: [.55, .6, .66], a: .7 }); }
export function wear(a, f, c) {
  const U = a.wearU, S = U.uSt.value, base = S.w; if (!f) { S.x = Math.max(base, a.id === 'gemini' ? .35 : 0); S.z += (Math.min(1, a.glow || 0) - S.z) * .1; return; }
  const w = a.wr || (a.wr = { t: c.t, hp: f.hp, rd: a.rd, wet: 0 }), df = clamp(c.t - w.t, 0, 4), hp = clamp(f.hp / f.maxHp, 0, 1), d = w.hp - f.hp, A = U.uHitA.value, hs = f.hitstop > 0; w.t = c.t; w.hp = f.hp;
  const full = a.rd === w.rd && hp === 1 && d < 0; // training gives life back: the marks go with it
  if (a.rd !== w.rd) { w.rd = a.rd; w.wet *= .7; for (const q of A) { q.x *= .8; q.y = 0; } }
  w.wet = Math.min(.9, w.wet + df * (c.strike ? .0012 : Math.abs(f.vx || 0) > .5 ? .0005 : .0001)); w.wet = Math.max(w.wet, .5 * (1 - hp)); S.x = Math.max(base, w.wet); S.y += (Math.min(1, .35 * w.wet + .6 * (1 - hp) + (f.oc ? .4 : 0)) - S.y) * (1 - Math.pow(.994, df)); S.z += ((c.strike ? 1 : 0) - S.z) * (1 - Math.pow(c.strike ? .65 : .92, df));
  for (const q of A) { if (q.x || q.y) { q.x = Math.max(0, q.x * (full ? .6 : 1) - .00004 * df); q.y = Math.max(.35 * q.x, q.y * Math.pow(.99539, df)); } }
  if (d > 0) { const H = f.hitPose, b = clamp(2.4 * d / f.maxHp, .05, .45); if (f.state === 'block') { mark(a, 'arms', .04, .6); } else mark(a, H === 'hitLeg' ? 'leg' : H === 'hitLow' || H === 'hitGut' ? 'trunk' : 'head', b, 1); a.hurtT = 30; if (d / f.maxHp > .07 && w.wet > .35) spray(a, f, w.wet); }
  else if (f.state === 'block' && hs && !w.hs) { mark(a, 'arms', .04, .6); mark(a, 'arms', .04, .6); } w.hs = hs;
}
// Blinks come when they like, and always when he is hit
export function blinkOf(a, c, asked) { const dt = c.cdt == null ? c.dt : c.cdt; if (!dt) return a.bl > 0; if (a.nb == null) a.nb = 90 + Math.random() * 120; if ((a.nb -= dt) <= 0) { a.nb = 150 + Math.random() * 110; a.bl = 5; } if (a.hurtT === 30) { a.bl = 6; } if (a.hurtT > 0) a.hurtT = Math.max(0, a.hurtT - dt); a.bl = Math.max(0, (a.bl || 0) - dt); return a.bl > 0; }
// Where he looks: the other one's head, or the camera in the menus. Eyes lead, jump a little now and then, and never roll further than eyes go
const inv = new THREE.Matrix4(), T = new V3(), W = new V3();
export function gaze(a, f, c) {
  const E = EYES[a.id] || EYES.gpt, U = a.eyeU, h = a.bones.head, R = a.R.head, G = a.gz || (a.gz = { y: [0, 0], p: 0, jx: 0, jy: 0, t: 30, pu: .3 }), dt = Math.min(4, c.cdt == null ? c.dt : c.cdt); if (!U || !h) return;
  if (f && f.opp && f.state !== 'win' && f.state !== 'lose') { const o = f.opp, low = /^(crouch|down|ko|getup)$/.test(o.state); W.set(c.x + (o.x - f.x) / 100, c.y + (f.y - o.y) / 100 + (low ? .7 : 1.62) * o.def.scale * 1.08, 0); } else W.set(c.x * .3, 1.45, 5.5);
  T.copy(W).applyMatrix4(inv.copy(h.matrixWorld).invert()).applyQuaternion(R.q).add(R.p); G.t -= dt; if (G.t <= 0) { G.t = 40 + Math.random() * 50; G.jx = (Math.random() - .5) * 3; G.jy = (Math.random() - .5) * 2; } const sad = c.expr === 'hurt' || c.expr === 'ko', k = 1 - Math.pow(.75, dt);
  for (let i = 0; i < 2; i++) { const s = i ? -1 : 1, e = U.uEyeC.value, x = T.x - e.x * s, y = T.y - e.y, z = T.z - e.z; let yaw = Math.atan2(x, z) / D - s * E.yaw, pit = Math.atan2(y, Math.hypot(x, z)) / D; yaw = ((yaw + 540) % 360) - 180; if (Math.abs(yaw) > 100) yaw = pit = 0; // out of sight: straight ahead
    yaw = clamp(yaw, -22, 22); pit = sad ? -8 : clamp(pit, -12, 12); G.y[i] += (yaw - G.y[i]) * k; if (!i) G.p += (pit - G.p) * k; const Y = (s * E.yaw + G.y[i] + G.jx) * D, P = (G.p + G.jy) * D; U[i ? 'uLookR' : 'uLookL'].value.set(Math.sin(Y) * Math.cos(P), Math.sin(P), Math.cos(Y) * Math.cos(P)); }
  G.pu += ((a.hurtT > 0 ? .42 : a.glow > .5 ? .22 : .30) - G.pu) * (1 - Math.pow(.87, dt)); U.uPupil.value.x = G.pu; U.uLid.value.x = E.lid[0] - (1 - a.ex[0]) * (a.b.lid || 62) * E.lidK * D;
}
