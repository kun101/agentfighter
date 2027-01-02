// Musie's fur. The body is drawn once as solid undercoat and then n more times, each time a little further out, and every layer keeps only the hairs that reach it.
// Hairs stand in locks that close into points, lie the way the cloth was combed (groom), hang down when he tumbles and let light through at the tips.
import * as THREE from 'three';

const C = THREE.ShaderChunk, clamp = (x, a, b) => x < a ? a : x > b ? b : x, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const UNDER = .34; // below this share of the pile it is solid
const FACE = { z: 1.236, w: .326, h: .246 }; // the face window, as sculpted in tools/forge/muse.py
const win = (x, y) => { const w = (y - FACE.z) / FACE.h, u = x / (FACE.w * (1 - .10 * Math.max(0, w) + .01 * Math.max(0, -w))), e = w > 0 ? 2.35 : 2.95; return Math.pow(Math.pow(Math.abs(u), e) + Math.pow(Math.abs(w), e), 1 / e); };

// --- the coat as one tiling picture, drawn at load (.28 m wide). r: how long the hair here is, g: height of the lock, b and a: the way to the middle of its lock
let TEX = null;
export function furTex() {
  if (TEX) return TEX; const N = 512, A = new Uint8Array(N * N * 4); let s = 90210; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const n = 128, c = N / n, H = new Float32Array(N * N); // hairs: 2.2 mm apart, each a small cone
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = (i + .5 + (rnd() - .5) * .8) * c, y = (j + .5 + (rnd() - .5) * .8) * c, h = .55 + .45 * rnd(), r = c * .72, x0 = Math.floor(x - r), y0 = Math.floor(y - r);
    for (let b = y0; b <= y + r; b++) for (let a = x0; a <= x + r; a++) { const k = ((b + N) % N) * N + (a + N) % N, v = h * (1 - Math.hypot(a + .5 - x, b + .5 - y) / r); if (v > H[k]) H[k] = v; }
  }
  const m = 13, P = []; for (let i = 0; i < m * m; i++) P.push([(i % m) + .5 + (rnd() - .5) * .9, (i / m | 0) + .5 + (rnd() - .5) * .9, .80 + .40 * rnd(), .7 + .3 * rnd()]); // locks: 22 mm, no two the same size
  const M = 256, V = new Float32Array(M * M * 3), w = (x, y, q) => Math.sin(x * 6.2832 * 5 + q) * Math.sin(y * 6.2832 * 4 + q * 1.7) * .22 + Math.sin(x * 6.2832 * 11 + q * 2.3) * Math.sin(y * 6.2832 * 13 + q) * .10;
  for (let b = 0; b < M; b++) for (let a = 0; a < M; a++) {
    const u = a / M, v = b / M, x = u * m + w(u, v, 1), y = v * m + w(u, v, 4), i = Math.floor(x), j = Math.floor(y); let d1 = 9, d2 = 9, vx = 0, vy = 0, ht = 1;
    for (let q = -1; q < 2; q++) for (let p = -1; p < 2; p++) { const o = P[((j + q + m) % m) * m + (i + p + m) % m], dx = ((i + p + m) % m - (i + p)), dy = ((j + q + m) % m - (j + q)), X = o[0] - dx - x, Y = o[1] - dy - y, d = Math.hypot(X, Y) / o[2]; if (d < d1) { d2 = d1; d1 = d; vx = X; vy = Y; ht = o[3]; } else if (d < d2) d2 = d; }
    const k = (b * M + a) * 3; V[k] = ht * sm(.02, .62, d2 - d1); V[k + 1] = vx; V[k + 2] = vy;
  }
  for (let b = 0, k = 0; b < N; b++) for (let a = 0; a < N; a++, k += 4) { const q = ((b >> 1) * M + (a >> 1)) * 3; A[k] = H[b * N + a] * 255; A[k + 1] = V[q] * 255; A[k + 2] = clamp(V[q + 1] * .5 + .5, 0, 1) * 255; A[k + 3] = clamp(V[q + 2] * .5 + .5, 0, 1) * 255; }
  TEX = new THREE.DataTexture(A, N, N); TEX.wrapS = TEX.wrapT = THREE.RepeatWrapping; TEX.minFilter = THREE.LinearMipmapLinearFilter; TEX.magFilter = THREE.LinearFilter; TEX.generateMipmaps = true; TEX.anisotropy = 4; TEX.needsUpdate = true; return TEX;
}

// --- how the coat was combed: aPile = lay direction (rest pose) and length of the pile, aLimb = which arm a spot belongs to, how worn it is, and the slow unevenness of a handmade toy. Once per model, shared by every outfit
export function groom(geo, rest, skel) {
  if (geo.attributes.aPile) return; const P = geo.attributes.position, N = geo.attributes.normal, n = P.count, v = new THREE.Vector3(), q = new THREE.Vector3(), D = new Float32Array(n * 3), L = new Float32Array(n * 4), W = new Float32Array(n * 3), B = {};
  const J = { uarm: [.325, .865, 0], farm: [.525, .695, 0], hand: [.685, .55, .02], tip: [.745, .49, .028] }, dir = (a, b) => new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), AD = { uarm: dir(J.uarm, J.farm), farm: dir(J.farm, J.hand), hand: dir(J.hand, J.tip) };
  skel.bones.forEach((b, i) => { const m = /^(uarm|farm|hand)[._\s]?([LR])$/.exec(b.name); if (m) B[i] = m; });
  const si = geo.attributes.skinIndex, sw = geo.attributes.skinWeight, pos = new Float32Array(n * 3);
  const flat = i => { const nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i), l = Math.hypot(nx, ny, nz) || 1, k = (D[i * 3] * nx + D[i * 3 + 1] * ny + D[i * 3 + 2] * nz) / (l * l); D[i * 3] -= nx * k; D[i * 3 + 1] -= ny * k; D[i * 3 + 2] -= nz * k; };
  const wav = (x, y, z, q) => Math.sin(x * 11.3 + 2.1 * Math.sin(y * 7.1 + q) + q) * Math.sin(y * 9.7 + 1.7 * Math.sin(z * 8.3 - q) + q * 2.3) * .6 + Math.sin(x * 23.9 + z * 17.3 + 1.9 * Math.sin(y * 15.1 + q * 3.1)) * .4; // soft patches of 10 to 30 cm
  for (let i = 0; i < n; i++) {
    v.fromBufferAttribute(P, i).applyMatrix4(rest); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; const ny = N.getY(i);
    const hood = sm(.95, 1.06, v.y), back = sm(.06, -.16, v.z); q.set(clamp(v.x / .12, -1, 1) * .30 * (1 - hood), -1 + .9 * hood * (1 - back), 0);
    if (hood > 0) { const dx = v.x, dy = v.y - FACE.z, dz = v.z - .36, l = Math.hypot(dx, dy, dz) || 1; q.x += dx / l * hood; q.y += dy / l * hood * (1 - .8 * back); q.z += dz / l * hood; }
    let a = 0, ax = 0, ay = 0, az = 0; for (let k = 0; k < 4; k++) { const m = B[si.getComponent(i, k)], w = sw.getComponent(i, k); if (m && w) { const s = m[2] === 'L' ? 1 : -1, d = AD[m[1]]; ax += d.x * s * w; ay += d.y * w; az += d.z * w; a += w; W[i * 3] += s * w; if (m[1] === 'hand') W[i * 3 + 1] += w; } }
    const spl = sm(.07, .0, v.y); if (spl > 0) { const fx = v.x - Math.sign(v.x) * .214, l = Math.hypot(fx, v.z) || 1; q.x += (fx / l * 1.4 - q.x) * spl; q.z += (v.z / l * 1.4 - q.z) * spl; q.y *= 1 - spl; }
    { const t = wav(v.x, v.y, v.z, 1.3) * .42, u = wav(v.z, v.x, v.y, 4.1) * .30, X = q.x, Y = q.y; q.x += -Y * t; q.y += X * t; q.z += u * (1 - a) * (1 - spl); } // hands have stroked it: the nap never runs quite straight // the pile splays where it stands on the floor
    q.multiplyScalar(1 - a); D[i * 3] = q.x + ax; D[i * 3 + 1] = q.y + ay; D[i * 3 + 2] = q.z + az; flat(i);
    const r = v.z > .02 ? win(v.x, v.y) : 9; let len = sm(.70, .84, r) * (.77 + .29 * (1 - sm(1.02, 1.22, r))); const edge = .35 + .65 * sm(1.0, 1.3, r); D[i * 3] *= edge; D[i * 3 + 1] *= edge; D[i * 3 + 2] *= edge; // round the face the pile stands up like a soft collar, so the window keeps its size; none grows behind it
    const seat = sm(-.13, -.30, v.z) * sm(.62, .44, v.y) * sm(.12, .22, v.y), paw = sm(.35, .9, W[i * 3 + 1]); W[i * 3 + 1] = Math.min(1, paw + seat * .9); W[i * 3 + 2] = wav(v.x, v.y, v.z, 2.7) * .5 + .5;
    len *= 1 - .6 * sm(-.6, -.95, ny) * sm(.03, .005, v.y); len *= 1 - (.07 + .17 * (1 - Math.min(1, a))) * sm(-.05, -.6, ny) * sm(.10, .2, v.y); len *= (1 + .09 * paw - .06 * seat) * (.96 + .06 * W[i * 3 + 2]) * (1 - .08 * sm(.94, 1.02, v.y) * sm(1.46, 1.34, v.y) * sm(-.1, .1, v.z)); len *= .96; L[i * 4 + 3] = len;
  }
  // comb it smooth: neighbours share their direction, in rounds
  const ix = geo.index.array, T = new Float32Array(n * 3); for (let r = 0; r < 10; r++) { T.fill(0); for (let i = 0; i < ix.length; i += 3) for (let e = 0; e < 3; e++) { const a = ix[i + e] * 3, b = ix[i + (e + 1) % 3] * 3; for (let k = 0; k < 3; k++) { T[a + k] += D[b + k]; T[b + k] += D[a + k]; } } for (let i = 0; i < n; i++) { const a = i * 3, l = Math.hypot(T[a], T[a + 1], T[a + 2]) || 1, k = Math.hypot(D[a], D[a + 1], D[a + 2]); D[a] = D[a] * .4 + T[a] / l * .6 * Math.max(k, .25); D[a + 1] = D[a + 1] * .4 + T[a + 1] / l * .6 * Math.max(k, .25); D[a + 2] = D[a + 2] * .4 + T[a + 2] / l * .6 * Math.max(k, .2); flat(i); } }
  for (let i = 0; i < n; i++) { const l = Math.hypot(D[i * 3], D[i * 3 + 1], D[i * 3 + 2]), k = Math.min(1, l * 1.7) / (l || 1); for (let e = 0; e < 3; e++) L[i * 4 + e] = D[i * 3 + e] * k; }
  geo.setAttribute('aPile', new THREE.BufferAttribute(L, 4)); geo.setAttribute('aLimb', new THREE.BufferAttribute(W, 3));
}

// loose tufts that break the outline: small cards standing in the pile, seen only edge-on to the body. They stand thicker and longer where the cloth turns under (hands, lower edge of the belly, feet), and a ring of them leans over the edge of the face
function tufts(geo, rest, count, ring) {
  const at = ['position', 'normal', 'color', 'skinIndex', 'skinWeight', 'aPile', 'aLimb'].filter(k => geo.attributes[k]), P = geo.attributes.position, Q = geo.attributes.normal, L = geo.attributes.aPile, W = geo.attributes.aLimb, ix = geo.index.array, n = P.count, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(); let s = 4711; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const R = new Float32Array(n * 3), wild = new Float32Array(n), rim = new Float32Array(n), sole = new Float32Array(n); for (let i = 0; i < n; i++) {
    a.fromBufferAttribute(P, i).applyMatrix4(rest); R.set([a.x, a.y, a.z], i * 3); const ny = Q.getY(i), arm = Math.abs(W.getX(i)), hand = sm(.3, .9, arm) * sm(.60, .70, Math.abs(a.x)), belly = sm(.40, .28, a.y) * sm(.10, .16, a.y) * sm(.15, -.35, ny) * (1 - arm), foot = sm(.09, .03, a.y);
    wild[i] = Math.max(hand * .8, belly, foot); const r = a.z > .02 ? win(a.x, a.y) : 9; rim[i] = sm(.90, .94, r) * sm(1.05, 1.0, r); sole[i] = sm(.075, .05, a.y) * sm(-.9, -.6, ny);
  }
  const pick = [], draw = (count, w) => { const sum = []; let t = 0; for (let i = 0; i < ix.length; i += 3) { const k = (w(ix[i]) + w(ix[i + 1]) + w(ix[i + 2])) / 3; if (k > .01) { a.fromBufferAttribute(P, ix[i]); b.fromBufferAttribute(P, ix[i + 1]).sub(a); c.fromBufferAttribute(P, ix[i + 2]).sub(a); t += b.cross(c).length() * k; } sum.push(t); }
    for (let i = 0; i < count; i++) { const r = rnd() * t; let lo = 0, hi = sum.length - 1; while (lo < hi) { const m = lo + hi >> 1; if (sum[m] < r) lo = m + 1; else hi = m; } let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; } pick.push([ix[lo * 3], ix[lo * 3 + 1], ix[lo * 3 + 2], u, v]); } };
  draw(count, i => L.getW(i) > .5 ? 1 + 3 * wild[i] : 0); draw(ring, i => rim[i]); draw(ring, i => sole[i]); const N = pick.length;
  const g = new THREE.BufferGeometry(), card = new Float32Array(N * 16), id = new Uint16Array(N * 6), get = (S, v, e) => S.isInterleavedBufferAttribute ? S.data.array[v * S.data.stride + S.offset + e] : S.array[v * S.itemSize + e];
  for (const k of at) { const S = geo.attributes[k], z = S.itemSize, o = new S.array.constructor(N * 4 * z), mix = k === 'position' || k === 'aPile'; pick.forEach((p, i) => { for (let e = 0; e < z; e++) { let x = get(S, p[0], e); if (mix) x += (get(S, p[1], e) - x) * p[3] + (get(S, p[2], e) - get(S, p[0], e)) * p[4]; for (let j = 0; j < 4; j++) o[(i * 4 + j) * z + e] = x; } }); g.setAttribute(k, new THREE.BufferAttribute(o, z, S.normalized)); }
  const A = g.attributes.aPile; for (let i = 0; i < N; i++) { const v = pick[i][0], w = .7 + .6 * rnd(), q = rnd(), edge = i >= count, foot = i >= count + ring; let x = A.getX(i * 4), y = A.getY(i * 4), z = A.getZ(i * 4), l = A.getW(i * 4);
    if (foot) { const dx = R[v * 3] - Math.sign(R[v * 3]) * .214, dz = R[v * 3 + 2], d = Math.hypot(dx, dz) || 1, t = (rnd() - .5) * .9; x = (dx - dz * t) / d * .45; z = (dz + dx * t) / d * .45; y = -.7; l = .65 + .45 * rnd(); } else if (edge) { const dx = R[v * 3], dy = R[v * 3 + 1] - FACE.z, d = Math.hypot(dx, dy) || 1, t = (rnd() - .5) * .9; x = (-dx - dy * t) / d * .9; y = (-dy + dx * t) / d * .95 - .1; z = .8; l = .64 + .40 * rnd(); } else { const k = wild[v], t = (rnd() - .5) * .5 * k; l *= 1 + (Math.abs(R[v * 3 + 1]) > .42 ? .18 : .38) * k * (.4 + .6 * rnd()); x += t; z += (rnd() - .5) * .5 * k; }
    for (let j = 0; j < 4; j++) A.setXYZW(i * 4 + j, x, y, z, l); [[-1, 0], [1, 0], [-1, 1], [1, 1]].forEach((e, j) => card.set([e[0], e[1], edge ? -w * .7 : w, q], i * 16 + j * 4)); id.set([0, 1, 2, 2, 1, 3].map(e => e + i * 4), i * 6); }
  g.setAttribute('aCard', new THREE.BufferAttribute(card, 4)); g.setIndex(new THREE.BufferAttribute(id, 1)); return g;
}

// --- the shader
function put(src, a, b, name) { const o = src.replace(a, b); if (o === src) console.error('[3D] fur patch does not fit this three.js: ' + name); return o; }
const VERT = `varying vec3 vRest, vRestN, vLay; varying mat3 vRv; varying vec4 vMix; varying float vHs; attribute vec4 aPile;
#ifdef CARD
attribute vec4 aCard; varying vec3 vCard;
#endif
 attribute vec3 aLimb; uniform mat4 uRest; uniform float uShell, uFurLen; uniform vec3 uSway, uJelly; uniform vec4 uCap[6];
float win(vec2 p){ float w = (p.y - 1.236) / .246, u = p.x / (.326 * (1. - .10 * max(0., w) + .01 * max(0., -w))), e = w > 0. ? 2.35 : 2.95; return pow(pow(abs(u), e) + pow(abs(w), e), 1. / e); }
float capD(vec3 p, vec4 a, vec3 b){ vec3 e = b - a.xyz, d = p - a.xyz; return length(d - e * clamp(dot(d, e) / max(dot(e, e), 1e-6), 0., 1.)) - a.w; }\n`;
const FRAG = `varying vec3 vRest, vRestN, vLay; varying mat3 vRv; varying vec4 vMix; varying float vHs;
#define vArm vMix.x
#ifdef CARD
varying vec3 vCard;
#endif
uniform sampler2D uFur; uniform float uShell, uStep, uGlow, uRigK, uCut; uniform vec3 uTint, uRimC, uRimLc, uRimRc, uOwnL, uOwnR; uniform vec4 uFlash;
float win(vec2 p){ float w = (p.y - 1.236) / .246, u = p.x / (.326 * (1. - .10 * max(0., w) + .01 * max(0., -w))), e = w > 0. ? 2.35 : 2.95; return pow(pow(abs(u), e) + pow(abs(w), e), 1. / e); } // the edge of the face, as win() in the script
float gS, gLock; vec3 gLay;
vec3 furSh(float x){ return mix(vec3(.30, .215, .19), vec3(1.), smoothstep(0., 1., x)); } // light creeps through the pile, so a shadow on fur is warm and never black\n`;
const DIRECT = `void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  vec3 L = directLight.direction, V = geometryViewDir; float w = pow(saturate((dot(geometryNormal, L) + .38) / 1.38), 1.25);
  vec3 E = directLight.color * w * mix(vec3(1.14, .95, .86), vec3(1.), smoothstep(0., .55, w)); reflectedLight.directDiffuse += E * material.diffuseContribution * RECIPROCAL_PI;
  vec3 thru = directLight.color * material.diffuseContribution * vec3(1., .72, .62) * pow(saturate(dot(-L, V)), 3.) * gS * .16; reflectedLight.directDiffuse += thru * min(1., .40 / max(.001, dot(thru, vec3(.2126, .7152, .0722))));
  vec3 T = normalize(gLay + geometryNormal * .35), Hv = normalize(L + V); float th = dot(T, Hv), k = sqrt(max(0., 1. - th * th)); reflectedLight.directSpecular += directLight.color * saturate(w * 1.6) * (pow(k, 18.) * .030 + pow(k, 70.) * .022) * smoothstep(.35, 1., gS) * vec3(1., .96, .93);
}`;
// s: which layer (UNDER = the solid base). sh: uniforms all layers of one fighter share
export function furMaterial(src, rest, { s = UNDER, card, len = .04, sway, sh, RIG, rig, lite }) {
  const m = new THREE.MeshStandardMaterial({ color: src.color, roughness: 1, metalness: 0, vertexColors: true }); m.name = src.name; m.userData.fur = 1; m.alphaToCoverage = s > UNDER; if (lite) m.defines = { ...m.defines, LITE: '' };
  if (s > UNDER) Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor }); // the alpha only chooses the samples: straight on the page (light graphics) the picture itself has to stay opaque
  const u = m.userData.u = { ...RIG, ...rig, ...sh, uRest: { value: rest }, uShell: { value: s }, uFurLen: { value: len }, uSway: sway, uFur: { value: furTex() }, uTint: { value: new THREE.Vector3(1.055, 1.12, 1.20) }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uGlow: { value: 0 }, uRimC: { value: new THREE.Color(1, 1, 1) } };
  if (s > UNDER) m.defines = Object.assign(m.defines || {}, card ? { CARD: 1 } : { SHELL: 1 }); if (card) m.side = THREE.DoubleSide;
  m.onBeforeCompile = x => {
    Object.assign(x.uniforms, u); let v = VERT + x.vertexShader, f = x.fragmentShader;
    v = put(v, '#include <begin_vertex>', `vRest = (uRest * vec4(position, 1.)).xyz; vRestN = normalize(normal); vLay = aPile.xyz; float sc = 1. / length(uRest[0].xyz), fl = uFurLen * aPile.w; vRv = normalMatrix * mat3(skinMatrix);
      float hs = uShell, cz = 1.;
      #ifndef CARD
        { vec3 vp = (modelViewMatrix * (skinMatrix * vec4(position, 1.))).xyz; float fc = smoothstep(.40, .70, -dot(normalize(transformedNormal), normalize(vp))) * (vRest.z > .02 ? smoothstep(1.02, 1.16, win(vRest.xy)) : 1.); // seen from above the pile is one closed surface: there the base swells up to it and the layers sink under it, unseen and unpaid. Only towards the outline they come out and stand as hairs
        #ifdef SHELL
          hs *= 1. - .62 * fc;
        #else
          hs = mix(hs, .92, fc);
        #endif
        }
      #endif
      { float j = abs(aLimb.x); fl *= 1. - .20 * smoothstep(.02, .25, j) * smoothstep(.95, .6, j); } // thinner in the fold between arm and body
      #ifdef CARD
        cz = clamp(-modelViewMatrix[3].z / projectionMatrix[1][1] * 1.1 - .5, 1., 1.5); // from afar the loose hairs are drawn larger, or they would melt away
        hs = mix(.5, .92 + .0100 * cz / max(fl, .01) * aCard.w, aCard.y); if (aCard.z < 0.) hs = mix(.30, 1.0, aCard.y); vCard = vec3(aCard.xy, aCard.w);
      #endif
      vec3 transformed = position + (normalize(normal) * hs + aPile.xyz * (1.0 * pow(hs, 1.5))) * (fl * sc) + uSway * (hs * hs * fl * sc * .8); vHs = hs;`, 'begin');
    v = put(v, '#include <defaultnormal_vertex>', 'if (!(dot(objectNormal, objectNormal) > .0025)) objectNormal = normal; // bones turned against each other can cancel a normal out\n#include <defaultnormal_vertex>', 'lost normal');
    v = put(v, '#include <skinning_vertex>', `#include <skinning_vertex>
      { mat3 inv = transpose(mat3(modelMatrix)) / dot(modelMatrix[0], modelMatrix[0]); vec3 dn = normalize(inv * vec3(0., -1., 0.)); transformed += dn * (hs * hs * fl * sc * .05); // tips hang towards the real ground, however he is turned
        transformed += inv * (uJelly * smoothstep(.98, .62, vRest.y) * smoothstep(.10, .34, vRest.y) * (1. - .7 * saturate(abs(aLimb.x)))); // the stuffing goes on swinging when the body has stopped
        vec3 wp = (modelMatrix * vec4(transformed, 1.)).xyz; if (wp.y < .002) { transformed += inv * vec3(0., .002 - wp.y, 0.); }
        vMix = vec4(1., aLimb.yz, abs(aLimb.x)); for (int i = 0; i < 6; i += 3) { float own = saturate(i == 0 ? aLimb.x * 3. : -aLimb.x * 3.); if (own > .99) continue; float d = min(capD(wp, uCap[i], uCap[i + 1].xyz), capD(wp, uCap[i + 1], uCap[i + 2].xyz)); vMix.x *= 1. - .40 * (1. - own) * (1. - own) * smoothstep(.15, -.01, d); } }`, 'skin'); // an arm in front of the belly darkens the fur under it
    if (card) v = put(v, '#include <project_vertex>', `#include <project_vertex>
      { vec3 hd = vRv * (normalize(normal) + aPile.xyz * .9), vd = normalize(mvPosition.xyz); float nv = abs(dot(normalize(transformedNormal), vd)), fade = (1. - smoothstep(.28, .45, nv)) ; if (aCard.z < 0.) fade = smoothstep(-.55, -.25, -dot(normalize(transformedNormal), vd)); mvPosition.xyz += normalize(cross(hd, vd)) * (aCard.x * abs(aCard.z) * .0080 * cz * length(mat3(modelMatrix)[1]) / length(uRest[0].xyz) * fade); gl_Position = fade > .02 ? projectionMatrix * mvPosition : vec4(2., 2., 2., 1.); }`, 'card');
    v = put(v, '#include <shadowmap_vertex>', `#ifdef USE_SHADOWMAP
      worldPosition.xyz += mat3(modelMatrix) * normalize(objectNormal) * ((1.1 - hs) * fl * sc);
    #endif
    #include <shadowmap_vertex>`, 'one shadow');
    f = put(f, '#include <lights_physical_pars_fragment>', C.lights_physical_pars_fragment.replace(/void RE_Direct_Physical\([\s\S]*?\n}/, () => DIRECT), 'light model');
    f = put(f, '#include <lights_fragment_begin>', put(C.lights_fragment_begin, /directLight\.color \*= (\( directLight\.visible && receiveShadow \) \? getShadow\( directionalShadowMap[^;]*?: 1\.0);/g, 'directLight.color *= furSh( $1 );', 'shadow'), 'lights');
    f = put(f, '#include <lights_fragment_maps>', put(put(C.lights_fragment_maps, 'irradiance += getIBLIrradiance( geometryNormal );', 'vec3 room0 = getIBLIrradiance( geometryNormal ); irradiance += room0;', 'room'), 'vec3 iblRadiance = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );', 'vec3 iblRadiance = room0 * RECIPROCAL_PI;', 'room 2'), 'room light'); // fully rough: what it mirrors is what falls on it
    if (card) f = put(f, '#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);', 'card normal');
    f = put(FRAG + f, '#include <color_fragment>', `#include <color_fragment>
      vec3 dw = abs(vRestN); { vec3 w = vRest * 21.; dw += .07 * vec3(sin(w.y + sin(w.z * 1.7)), sin(w.z * 1.3 + 2. + sin(w.x * 1.9)), sin(w.x * 1.1 + 4. + sin(w.y * 1.6))); }
      vec3 gx = dFdx(vRest) / .28, gy = dFdy(vRest) / .28, rp = vRest / .28; int ax = dw.x > dw.y && dw.x > dw.z ? 0 : dw.y > dw.z ? 1 : 2; vec2 uv = ax == 0 ? rp.zy : ax == 1 ? rp.xz : rp.xy, du = ax == 0 ? gx.zy : ax == 1 ? gx.xz : gx.xy, dv = ax == 0 ? gy.zy : ax == 1 ? gy.xz : gy.xy; uv += float(ax) * .37;
      // locks (22 mm) made of smaller locks (8 mm) made of hairs (2 mm); what is smaller than a pixel melts into its average
      vec4 lk = textureGrad(uFur, uv, du, dv); vec2 tc = lk.ba * 2. - 1.; float big = vMix.z, worn = vMix.y, px = max(length(du), length(dv)) * 128., far = smoothstep(.45, 1.1, px), calm = 1. - .4 * smoothstep(1.3, 2.6, px);
      float k = .42 * uShell; vec2 o = tc * (k / (1. - k) / 13.); vec4 l2 = vec4(.33, .45, .5, .5);
      #if !defined(LITE) && !defined(SHELL) && !defined(CARD)
        l2 = mix(textureGrad(uFur, (uv - o) * 2.7 + .13, du * 2.7, dv * 2.7), l2, smoothstep(1.2, 2., px));
      #endif
      vec2 t2 = l2.ba * 2. - 1.; float j = .36 * uShell; vec2 o2 = t2 * (j / (1. - j) / 35.1); // the hairs of a lock lean together towards its point
      vec2 ly = ax == 0 ? vLay.zy : ax == 1 ? vLay.xz : vLay.xy, su = uv * .7 + .41, sx = du * .7, sy = dv * .7; ly = ly / max(length(ly), .02) + tc * .45; ly *= .0078; float S = 0.;
      vec2 s2 = uv * .31 + .17, l3 = ly * .9, ax2 = du * .31, ay2 = dv * .31; float S2 = 0.; // and a second, broader grain: where a few hairs run together
      #if defined(SHELL) || defined(CARD)
      #elif defined(LITE)
        S = ((textureGrad(uFur, su - ly * 1.2, sx, sy).r + textureGrad(uFur, su, sx, sy).r + textureGrad(uFur, su + ly * 1.2, sx, sy).r) / 3. - .33) * .85; S2 = ((textureGrad(uFur, s2 - l3, ax2, ay2).r + textureGrad(uFur, s2 + l3, ax2, ay2).r) * .5 - .33) * .75;
      #else
        for (int i = -3; i < 3; i++) S += textureGrad(uFur, su + ly * (float(i) + .5) * 1.1, sx, sy).r; S = S / 6. - .33; for (int i = -2; i < 2; i++) S2 += textureGrad(uFur, s2 + l3 * (float(i) + .5) * 1.1, ax2, ay2).r; S2 = S2 / 4. - .33;
      #endif
      /* .33: the mean of the hair height */ // fine strands: the grain drawn out along the lay of the pile
      
      #if defined(CARD)
        float r0 = .33;
      #elif defined(LITE) && !defined(SHELL)
        float r0 = .33; S *= 1.9;
      #else
        float r0 = textureGrad(uFur, uv - o - o2, du, dv).r;
        #ifndef SHELL
          r0 = .33 + (r0 - .33) * .30; S *= 1.9; // looking down on the pile one sees hairs lying side by side, not their points
        #endif
      #endif
      float R = mix(r0 - .14 + S * .7 + S2 * .35, .27 + S * (1.7 / 1.9) * (1. - .9 * smoothstep(1.2, 3.2, px)) + S2 * .8 * (1. - .6 * smoothstep(2.5, 7., px)), far), eg = 1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), La = pow(lk.g, .6) * (1. - .5 * smoothstep(.45, 1., length(tc) / (1. - k))), Lb = pow(l2.g, .6) * (1. - .5 * smoothstep(.45, 1., length(t2) / (1. - j))), Lk = mix(.5, .42 * La + .58 * Lb, calm);
      float fine = max(smoothstep(.55, .9, eg) * .8, .8 * smoothstep(1.14, 1.0, win(vRest.xy)) * step(.02, vRest.z)); 
      #ifdef SHELL
        R = mix(R, textureGrad(uFur, uv - o * .5, du * .3, dv * .3).r - .04, fine);
      #endif
      // seen from the side: single hairs, not strands
      float H = mix(.85, 1., Lk) * mix(.95, 1.02, big) * (.56 + .68 * R) * (1. - .10 * worn * (.4 + La));
      if (vRest.z > .02) H *= mix(smoothstep(.83, .97, win(vRest.xy)), 1., smoothstep(.05, .02, vRest.z)); // the collar round the face is cut hair by hair, not facet by facet
      #ifdef CARD
        float y = vCard.y, al = 0.; for (int i = 0; i < 5; i++) { float q = float(i), r1 = fract(vCard.z * (7.3 + q * 3.1)), r2 = fract(vCard.z * (13.7 + q * 5.3)), hh = .6 + .4 * r1, xi = ((q - 2.) * .40 + (r2 - .5) * .2) * (1. - .75 * y) + (r1 - .5) * .5 * y * y, wi = .12 * max(0., 1. - y / hh), aa = fwidth(vCard.x) * .7; al = max(al, smoothstep(-aa, aa, wi - abs(vCard.x - xi)) * min(1., wi / aa * 2.)); }
        al *= smoothstep(0., .25, y) * (1. - .45 * y * y); if (al < .1 + uCut) discard; diffuseColor.a = al; Lk = .40 + .3 * y; tc = t2 = vec2(0.); R = .4;
      #endif
      #ifdef SHELL
        float ign = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), sj = uShell + (ign - .5) * uStep, wd = uStep * .45 + fwidth(H) * .5, al = smoothstep(-wd, wd, H - sj); al = mix(al, smoothstep(1.06, .50, sj + (.46 - R) * .85), smoothstep(.62, .95, eg) * .85); if (al < .08 + uCut) discard; diffuseColor.a = al;
      #endif
      gS = mix(vHs, min(1., H * .93), mix(smoothstep(.34, .92, vHs) * .4 + .5, .92, far)); gLock = Lk; float hr = R;
      diffuseColor.rgb *= mix(vec3(.66, .60, .575), vec3(1.10, 1.075, 1.055), smoothstep(.25, .9, gS)) * mix(.97, 1.025, Lk) * (.80 + .33 * hr) * mix(.98 + .04 * big, .91 + .18 * big, smoothstep(1.2, 2.4, px)) * mix(.62, 1., vArm) * (1. + .55 * smoothstep(-.15, -.7, vRestN.y) * smoothstep(.06, .01, vRest.y)) * mix(vec3(1.), vec3(.935, .915, .90), worn * (.35 + .65 * (1. - Lk))) * mix(vec3(1.), vec3(1.04, 1.04, .985), smoothstep(1.3, 2.4, px)) * uTint;`, 'colour');
    f = put(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec2 tt = tc + t2 * .6; vec3 t3 = ax == 0 ? vec3(0., tt.y, tt.x) : ax == 1 ? vec3(tt.x, 0., tt.y) : vec3(tt.x, tt.y, 0.); gLay = normalize(vRv * (vLay + vRestN * .001)); normal = normalize(normal - normalize(vRv * (t3 + vRestN * .001)) * (length(tt) * .055 * calm * smoothstep(.2, .8, gS)) + gLay * .08); }`, 'locks');
    f = put(f, '#include <aomap_fragment>', `#include <aomap_fragment>
      reflectedLight.indirectSpecular *= .5; reflectedLight.indirectDiffuse *= mix(.55, 1., vArm);
      float nv = 1. - saturate(dot(normalize(vNormal), normalize(vViewPosition))); vec3 rimN = normalize(vNormal), rim = ((uRimLc + uOwnL) * saturate(dot(rimN, vec3(-.859, .420, -.280)) * 1.6 - .15) + (uRimRc + uOwnR) * saturate(dot(rimN, vec3(.859, .420, -.280)) * 1.6 - .15)) * smoothstep(.45, .95, nv) * (.20 + .20 * min(1., dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)) * 4.)) * .35 * uRigK * mix(.25, 1.05, smoothstep(.35, 1., gS)) * mix(.6, 1.05, gLock) * smoothstep(.6, 1., vArm) * (1. - .75 * smoothstep(.02, .2, vMix.w) * smoothstep(.98, .8, vMix.w));
      #ifdef CARD
        rim *= .8;
      #endif`, 'rim');
    f = put(f, '#include <opaque_fragment>', `outgoingLight += rim + reflectedLight.indirectDiffuse * (pow(nv, 2.2) * .55 * smoothstep(.42, 1., gS) * vArm); float gl = 1. - .55 * smoothstep(.02, .2, vMix.w) * smoothstep(.98, .8, vMix.w);
      #ifdef CARD
        if (vRest.z > .02) gl *= mix(.12, 1., smoothstep(1.02, 1.25, win(vRest.xy))); // the hairs round the face do not light up one by one
      #endif
      outgoingLight += uRimC * pow(nv, 3.5) * uGlow * gl; outgoingLight = mix(outgoingLight, uFlash.rgb * 1.15 * mix(.6, 1.05, gS), uFlash.w * (.15 + .85 * nv * nv));
      if (isnan(dot(outgoingLight, vec3(1.)))) outgoingLight = diffuseColor.rgb * .5; // a hair without a direction in a sharp fold must not leave a black dot
      #if NUM_DIR_LIGHTS > 0
        { vec3 warm = directionalLights[0].color * diffuseColor.rgb * vec3(1., .74, .64) * .026; float w0 = dot(warm, vec3(.333)); outgoingLight += warm * (1. - smoothstep(0., 2.2, dot(outgoingLight, vec3(.333)) / max(w0, 1e-4))); } // light that has wandered through the pile: no fold is ever black
      #endif
      #include <opaque_fragment>`, 'out');
    x.vertexShader = v; x.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'fur' + (card ? 'c' : s > UNDER ? 's' : '') + (lite ? 'l' : ''); return m;
}
// --- the face is cut from short velour, the eyes are glossy beads sewn on tight, the smile is one line of satin stitch. Shape, place and colour stay as modelled; this only tells what they are made of
const FACE_F = `uniform sampler2D uFur; uniform float uLid; uniform vec3 uPlain;
float eyeD(vec2 p){ return length(vec2(abs(p.x) - .155, (p.y - 1.236) * .93)); }
float smileD(vec2 p){ float t = clamp(p.x / .047, -1., 1.), y = p.y - 1.157 - .023 * t * t; return length(vec2(p.x - t * .047, y / sqrt(1. + .96 * t * t))); }\n`;
function patch(m, key, fn, u) { const f0 = m.onBeforeCompile; Object.assign(m.userData.u, u); m.onBeforeCompile = (x, R) => { f0.call(m, x, R); Object.assign(x.uniforms, m.userData.u); fn(x); }; const k0 = m.customProgramCacheKey(); m.customProgramCacheKey = () => k0 + key; m.needsUpdate = true; }
function dress(a, o, rest, sh) {
  const mats = {}; for (const q of a.meshes) if (!q.material.userData.fur) mats[q.material.name] = q; const face = mats.face_rubber, eye = mats.ink_glass, mouth = mats.mouth_void, tex = { uFur: { value: furTex() }, uLid: sh.uLid };
  if (face) { const m = face.material, u = m.userData.u, P = face.geometry.attributes.position, K = face.geometry.attributes.color, q = new THREE.Vector3(); let d0 = 9, c0 = 0; for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i).applyMatrix4(u.uRest.value); const d = Math.hypot(q.x, q.y - 1.30); if (d < d0) { d0 = d; c0 = i; } } // the plain colour of the cloth, in whatever outfit m.roughness = .94; u.uDetK.value.set(13, .00004, 0, 0); u.uFuzz.value.setScalar(.7);
    tex.uPlain = { value: m.color.clone().multiply(new THREE.Color(K.getX(c0), K.getY(c0), K.getZ(c0))) };
    patch(m, 'face', x => {
      let f = put(x.fragmentShader, 'vec3 dw = triW(); gDet = tri(vRest * uDetK.x, dw) - .5; diffuseColor.rgb *= 1. + gDet * uDetK.z * 1.6;', `float fe = eyeD(vRest.xy), sd = smileD(vRest.xy), cloth = step(.031, fe); vec4 f1 = texture2D(uFur, vRest.xy * 8.9), f2 = texture2D(uFur, vRest.xy * 2.3 + .31); // inside .031 only the painted glint can be seen
        diffuseColor.rgb = mix(diffuseColor.rgb, uPlain, (1. - uLid) * smoothstep(.058, .036, fe) * cloth); diffuseColor.rgb *= mix(1., (.96 + .05 * f1.r) * (.985 + .03 * f1.g) * (.985 + .03 * f2.g), cloth);
        float press = .30 * exp(-pow(max(0., fe - .035) / .0085, 2.)) + .08 * exp(-max(0., eyeD(vRest.xy + vec2(0., .010)) - .034) / .013); press = 1. - press * uLid * cloth - .34 * exp(-pow(max(0., sd - .0045) / .0042, 2.)); // both are pulled into the cloth
        diffuseColor.rgb *= pow(vec3(press), vec3(.88, 1.08, 1.13)); gDet = cloth * ((f1.r - .5) * .8 + (f1.g - .5) * .3 + (f2.g - .5) * .2 - (.0046 * exp(-pow(abs(fe) / .047, 2.)) * uLid + .0016 * exp(-pow(abs(sd) / .008, 2.))) / (uDetK.y * 2.));`, 'face cloth');
      f = put(f, '#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.directSpecular *= mix(1., .25, cloth);', 'face shine'); x.fragmentShader = FACE_F + put(f, '#include <lights_physical_pars_fragment>', put(C.lights_physical_pars_fragment, /float dotNL = saturate\( dot\( geometryNormal, directLight\.direction \) \);(\s*vec3 irradiance)/, 'float dotNL = saturate( ( dot( geometryNormal, directLight.direction ) + .22 ) / 1.22 );$1', 'face wrap'), 'face light'); }, tex); }
  if (eye) patch(eye.material, 'bead', x => { x.fragmentShader = put(x.fragmentShader, '{ outgoingLight += outgoingRim;', `{ vec3 bv = normalize(vViewPosition); float bn = saturate(dot(normal, bv)), be = pow(1. - bn, 3.);
        #ifdef USE_ENVMAP
          outgoingLight += getIBLRadiance(bv, normal, .03) * (.06 + .45 * be); // the room he stands in
        #endif
        outgoingLight += vec3(.66, .50, .44) * dot(reflectedLight.indirectDiffuse / max(diffuseColor.rgb, vec3(.002)), vec3(.333)) * smoothstep(.45, .95, 1. - bn) * .16; } // and the cloth round him
        { outgoingLight += outgoingRim;`, 'bead'); });
  if (mouth) {
    const A = o.skeleton, B = mouth.skeleton, i = A.bones.indexOf(B.bones[0]), R = new THREE.Matrix4(); if (i >= 0) R.copy(rest).multiply(new THREE.Matrix4().copy(A.boneInverses[i]).invert()).multiply(B.boneInverses[0]);
    const m = new THREE.MeshStandardMaterial({ color: 0x0b0908, roughness: .6, metalness: 0 }), old = mouth.material; m.name = 'mouth_thread'; const u = m.userData.u = { uRest: { value: R }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uGlow: { value: 0 }, uRimC: { value: new THREE.Color(1, 1, 1) } };
    m.onBeforeCompile = x => { Object.assign(x.uniforms, u); x.vertexShader = put('varying vec3 vRest; uniform mat4 uRest;\n' + x.vertexShader, '#include <begin_vertex>', '#include <begin_vertex>\nvRest = (uRest * vec4(position, 1.)).xyz;', 'mouth');
      let f = put('varying vec3 vRest; uniform vec4 uFlash;\n' + x.fragmentShader, '#include <normal_fragment_maps>', `float st = vRest.x / .047, ph = (vRest.x * (1. + .28 * st * st) + (vRest.y - 1.157 - .023 * st * st) * .42) * 1850., near = smoothstep(3.0, 1.5, fwidth(ph)), rg = .5 + .5 * cos(ph); // threads 3.4 mm apart, laid at a slant
        { float h = rg * .0007 * near; vec2 dh = vec2(dFdx(h), dFdy(h)); vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), R1 = cross(sy, normal), R2 = cross(normal, sx); float det = dot(sx, R1); normal = normalize(abs(det) * normal - sign(det) * (dh.x * R1 + dh.y * R2)); }`, 'stitch');
      x.fragmentShader = put(f, '#include <opaque_fragment>', `outgoingLight = outgoingLight * mix(1., .35 + 1.5 * rg * rg, near) + vec3(.020, .018, .017) * rg * rg * near; outgoingLight = mix(outgoingLight, uFlash.rgb * .8, uFlash.w * .3);\n#include <opaque_fragment>`, 'stitch light'); };
    m.customProgramCacheKey = () => 'stitch'; mouth.material = m; mouth.receiveShadow = false; const j = a.mats.indexOf(old); if (j >= 0) a.mats[j] = m; else a.mats.push(m); old.dispose();
  }
}
// dresses one fur mesh of a fighter: the solid base, its layers, and what moves with him. step() runs once a frame
export function coat(a, o, src, rest, { lite, shells, len, sway, RIG, rig }) {
  const N = shells || (lite ? 7 : 14), near = N, far = shells || (lite ? 4 : 8), sh = { uStep: { value: .04 }, uCut: { value: 0 }, uJelly: { value: new THREE.Vector3() }, uLid: { value: 1 }, uCap: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -9, 0, 0)) } }, mk = (s, card) => furMaterial(src, rest, { s, card, len, sway, sh, RIG, rig, lite }), L = []; let n = 0, on = 0, t0 = null; const p0 = new THREE.Vector3(), v0 = new THREE.Vector3(), jv = new THREE.Vector3(), jp = sh.uJelly.value;
  o.material = mk(UNDER); o.renderOrder = -4; // the base is drawn first and hides the layers that sank under it; then from the tips down
  const B = ['uarm', 'farm', 'hand'], v = new THREE.Vector3();
  const cut = R => { const t = R.getRenderTarget(), aa = t ? t.samples > 0 : R.getContextAttributes().antialias; sh.uCut.value = aa ? 0 : .38; }; // without several samples a pixel, a hair is there or it is not
  for (let i = 0; i < N; i++) {
    const q = new THREE.SkinnedMesh(o.geometry, mk(.99)); q.bind(o.skeleton, o.bindMatrix); q.frustumCulled = false; q.castShadow = false; q.receiveShadow = !lite; q.renderOrder = -2 - i * .01; L.push(q);
    q.onBeforeRender = (R, sc, cam, g) => { cut(R); if (cam.matrixWorldInverse.determinant() < 0) g.setDrawRange(0, -1); }; q.onAfterRender = (R, sc, cam, g) => { if (g.drawRange.count < 0) g.setDrawRange(0, Infinity); }; // the floor mirror is far too soft to show single layers
  }
  const T = new THREE.SkinnedMesh(tufts(o.geometry, rest, lite ? 1500 : 4600, lite ? 500 : 2000), mk(.9, 1)); (a.ownGeo = a.ownGeo || []).push(T.geometry); T.bind(o.skeleton, o.bindMatrix); T.frustumCulled = false; T.receiveShadow = !lite; T.renderOrder = -3;
  T.onBeforeRender = (R, sc, cam, g) => { cut(R); g.setDrawRange(0, cam.matrixWorldInverse.determinant() < 0 ? -1 : Infinity); };
  const lod = k => { if (k === n) return; n = k; sh.uStep.value = (1 - UNDER) / k; L.forEach((q, i) => { q.visible = i < k; q.material.userData.u.uShell.value = UNDER + (1 - UNDER) * (i + 1) / k; }); }; lod(far);
  // the stuffing: belly and seat hang on a soft spring, so a landing, a shove or a blow sends them swinging. Pictures only, the rules never see it
  const jelly = K => {
    const b = a.bones.hips, dt = t0 == null ? 0 : a.t - t0; t0 = a.t; if (!b || dt <= 0 || dt > 30) return; v.setFromMatrixPosition(b.matrixWorld); const k = 1 / dt, far = v.distanceTo(p0) > .8; if (far) { p0.copy(v); v0.set(0, 0, 0); jv.set(0, 0, 0); jp.set(0, 0, 0); return; }
    const vx = (v.x - p0.x) * k, vy = (v.y - p0.y) * k, vz = (v.z - p0.z) * k; jv.x -= clamp(vx - v0.x, -.05, .05) * .55; jv.y -= clamp(vy - v0.y, -.05, .05) * .55; jv.z -= clamp(vz - v0.z, -.05, .05) * .4; v0.set(vx, vy, vz); p0.copy(v);
    for (let i = Math.max(1, Math.round(dt)), q = dt / i; i > 0; i--) { jv.addScaledVector(jp, -.075 * q).multiplyScalar(Math.pow(.86, q)); jp.addScaledVector(jv, q); } const l = jp.length(), mx = .045 * K; if (l > mx) jp.multiplyScalar(mx / l);
  };
  return { layers: [...L, T], step(close, K) {
    if (!on) { on = 1; dress(a, o, rest, sh); } sh.uLid.value = clamp(((a.ex ? a.ex[0] : 1) - .2) / .6, 0, 1); jelly(K); lod(close ? near : far); ['L', 'R'].forEach((s, i) => B.forEach((b, j) => { const e = a.bones[b + s]; if (e) { v.setFromMatrixPosition(e.matrixWorld); sh.uCap.value[i * 3 + j].set(v.x, v.y, v.z, [.15, .135, .12][j] * K); } }));
  } };
}
