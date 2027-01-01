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

// --- how the coat was combed: aPile = lay direction (rest pose) and length of the pile, aLimb = which arm a spot belongs to. Once per model, shared by every outfit
export function groom(geo, rest, skel) {
  if (geo.attributes.aPile) return; const P = geo.attributes.position, N = geo.attributes.normal, n = P.count, v = new THREE.Vector3(), q = new THREE.Vector3(), D = new Float32Array(n * 3), L = new Float32Array(n * 4), W = new Float32Array(n), B = {};
  const J = { uarm: [.325, .865, 0], farm: [.525, .695, 0], hand: [.685, .55, .02], tip: [.745, .49, .028] }, dir = (a, b) => new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), AD = { uarm: dir(J.uarm, J.farm), farm: dir(J.farm, J.hand), hand: dir(J.hand, J.tip) };
  skel.bones.forEach((b, i) => { const m = /^(uarm|farm|hand)[._\s]?([LR])$/.exec(b.name); if (m) B[i] = m; });
  const si = geo.attributes.skinIndex, sw = geo.attributes.skinWeight, pos = new Float32Array(n * 3);
  const flat = i => { const nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i), l = Math.hypot(nx, ny, nz) || 1, k = (D[i * 3] * nx + D[i * 3 + 1] * ny + D[i * 3 + 2] * nz) / (l * l); D[i * 3] -= nx * k; D[i * 3 + 1] -= ny * k; D[i * 3 + 2] -= nz * k; };
  for (let i = 0; i < n; i++) {
    v.fromBufferAttribute(P, i).applyMatrix4(rest); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; const ny = N.getY(i);
    const hood = sm(.95, 1.06, v.y), back = sm(.06, -.16, v.z); q.set(clamp(v.x / .12, -1, 1) * .30 * (1 - hood), -1 + .9 * hood * (1 - back), 0);
    if (hood > 0) { const dx = v.x, dy = v.y - FACE.z, dz = v.z - .36, l = Math.hypot(dx, dy, dz) || 1; q.x += dx / l * hood; q.y += dy / l * hood * (1 - .8 * back); q.z += dz / l * hood; }
    let a = 0, ax = 0, ay = 0, az = 0; for (let k = 0; k < 4; k++) { const m = B[si.getComponent(i, k)], w = sw.getComponent(i, k); if (m && w) { const s = m[2] === 'L' ? 1 : -1, d = AD[m[1]]; ax += d.x * s * w; ay += d.y * w; az += d.z * w; a += w; W[i] += s * w; } }
    const spl = sm(.07, .0, v.y); if (spl > 0) { const fx = v.x - Math.sign(v.x) * .214, l = Math.hypot(fx, v.z) || 1; q.x += (fx / l * 1.4 - q.x) * spl; q.z += (v.z / l * 1.4 - q.z) * spl; q.y *= 1 - spl; } // the pile splays where it stands on the floor
    q.multiplyScalar(1 - a); D[i * 3] = q.x + ax; D[i * 3 + 1] = q.y + ay; D[i * 3 + 2] = q.z + az; flat(i);
    const r = v.z > .02 ? win(v.x, v.y) : 9; let len = sm(.84, .96, r) * (.84 + .22 * (1 - sm(1.02, 1.22, r))); const edge = .35 + .65 * sm(1.0, 1.3, r); D[i * 3] *= edge; D[i * 3 + 1] *= edge; D[i * 3 + 2] *= edge; // round the face the pile stands up like a soft collar, so the window keeps its size; none grows behind it
    len *= 1 - .92 * sm(-.35, -.8, ny) * sm(.07, .03, v.y); len *= .55 + .45 * sm(.0, .07, v.y); L[i * 4 + 3] = len;
  }
  // comb it smooth: neighbours share their direction, in rounds
  const ix = geo.index.array, T = new Float32Array(n * 3); for (let r = 0; r < 10; r++) { T.fill(0); for (let i = 0; i < ix.length; i += 3) for (let e = 0; e < 3; e++) { const a = ix[i + e] * 3, b = ix[i + (e + 1) % 3] * 3; for (let k = 0; k < 3; k++) { T[a + k] += D[b + k]; T[b + k] += D[a + k]; } } for (let i = 0; i < n; i++) { const a = i * 3, l = Math.hypot(T[a], T[a + 1], T[a + 2]) || 1, k = Math.hypot(D[a], D[a + 1], D[a + 2]); D[a] = D[a] * .4 + T[a] / l * .6 * Math.max(k, .25); D[a + 1] = D[a + 1] * .4 + T[a + 1] / l * .6 * Math.max(k, .25); D[a + 2] = D[a + 2] * .4 + T[a + 2] / l * .6 * Math.max(k, .2); flat(i); } }
  for (let i = 0; i < n; i++) { const l = Math.hypot(D[i * 3], D[i * 3 + 1], D[i * 3 + 2]), k = Math.min(1, l * 1.7) / (l || 1); for (let e = 0; e < 3; e++) L[i * 4 + e] = D[i * 3 + e] * k; }
  geo.setAttribute('aPile', new THREE.BufferAttribute(L, 4)); geo.setAttribute('aLimb', new THREE.BufferAttribute(W, 1));
}

// loose tufts that break the outline: small cards standing in the pile, seen only edge-on to the body, never more than 6 mm past the coat
function tufts(geo, count) {
  const at = ['position', 'normal', 'color', 'skinIndex', 'skinWeight', 'aPile', 'aLimb'].filter(k => geo.attributes[k]), P = geo.attributes.position, L = geo.attributes.aPile, ix = geo.index.array, sum = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(); let s = 4711, t = 0; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < ix.length; i += 3) { if (Math.min(L.getW(ix[i]), L.getW(ix[i + 1]), L.getW(ix[i + 2])) > .8) { a.fromBufferAttribute(P, ix[i]); b.fromBufferAttribute(P, ix[i + 1]).sub(a); c.fromBufferAttribute(P, ix[i + 2]).sub(a); t += b.cross(c).length(); } sum.push(t); }
  const pick = []; for (let i = 0; i < count; i++) { const r = rnd() * t; let lo = 0, hi = sum.length - 1; while (lo < hi) { const m = lo + hi >> 1; if (sum[m] < r) lo = m + 1; else hi = m; } pick.push(ix[lo * 3 + (rnd() * 3 | 0)]); }
  const g = new THREE.BufferGeometry(), card = new Float32Array(count * 16), id = new Uint16Array(count * 6);
  for (const k of at) { const S = geo.attributes[k], z = S.itemSize, o = new S.array.constructor(count * 4 * z); pick.forEach((v, i) => { for (let j = 0; j < 4; j++) for (let e = 0; e < z; e++) o[(i * 4 + j) * z + e] = S.isInterleavedBufferAttribute ? S.data.array[v * S.data.stride + S.offset + e] : S.array[v * z + e]; }); g.setAttribute(k, new THREE.BufferAttribute(o, z, S.normalized)); }
  for (let i = 0; i < count; i++) { const w = .7 + .6 * rnd(), q = rnd(); [[-1, 0], [1, 0], [-1, 1], [1, 1]].forEach((e, j) => card.set([e[0], e[1], w, q], i * 16 + j * 4)); id.set([0, 1, 2, 2, 1, 3].map(e => e + i * 4), i * 6); }
  g.setAttribute('aCard', new THREE.BufferAttribute(card, 4)); g.setIndex(new THREE.BufferAttribute(id, 1)); return g;
}

// --- the shader
function put(src, a, b, name) { const o = src.replace(a, b); if (o === src) console.error('[3D] fur patch does not fit this three.js: ' + name); return o; }
const VERT = `varying vec3 vRest, vRestN, vLay; varying mat3 vRv; varying float vArm; attribute vec4 aPile;
#ifdef CARD
attribute vec4 aCard; varying vec3 vCard;
#endif
 attribute float aLimb; uniform mat4 uRest; uniform float uShell, uFurLen; uniform vec3 uSway; uniform vec4 uCap[6];
float capD(vec3 p, vec4 a, vec3 b){ vec3 e = b - a.xyz, d = p - a.xyz; return length(d - e * clamp(dot(d, e) / max(dot(e, e), 1e-6), 0., 1.)) - a.w; }\n`;
const FRAG = `varying vec3 vRest, vRestN, vLay; varying mat3 vRv; varying float vArm;
#ifdef CARD
varying vec3 vCard;
#endif
uniform sampler2D uFur; uniform float uShell, uStep, uGlow, uRigK; uniform vec3 uTint, uRimC, uRimLc, uRimRc, uOwnL, uOwnR; uniform vec4 uFlash;
float gS, gLock; vec3 gLay;
vec3 furSh(float x){ return mix(vec3(.30, .215, .19), vec3(1.), smoothstep(0., 1., x)); } // light creeps through the pile, so a shadow on fur is warm and never black\n`;
const DIRECT = `void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  vec3 L = directLight.direction, V = geometryViewDir; float w = pow(saturate((dot(geometryNormal, L) + .38) / 1.38), 1.25);
  vec3 E = directLight.color * w * mix(vec3(1.14, .95, .86), vec3(1.), smoothstep(0., .55, w)); reflectedLight.directDiffuse += E * material.diffuseContribution * RECIPROCAL_PI;
  vec3 thru = directLight.color * material.diffuseContribution * vec3(1., .72, .62) * pow(saturate(dot(-L, V)), 3.) * gS * .10; reflectedLight.directDiffuse += thru * min(1., .35 / max(.001, dot(thru, vec3(.2126, .7152, .0722))));
  vec3 T = normalize(gLay + geometryNormal * .35), Hv = normalize(L + V); float th = dot(T, Hv), k = sqrt(max(0., 1. - th * th)); reflectedLight.directSpecular += directLight.color * saturate(w * 1.6) * (pow(k, 18.) * .030 + pow(k, 70.) * .022) * smoothstep(.35, 1., gS) * vec3(1., .96, .93);
}`;
// s: which layer (UNDER = the solid base). sh: uniforms all layers of one fighter share
export function furMaterial(src, rest, { s = UNDER, card, len = .04, sway, sh, RIG, rig }) {
  const m = new THREE.MeshStandardMaterial({ color: src.color, roughness: 1, metalness: 0, vertexColors: true }); m.name = src.name; m.alphaToCoverage = s > UNDER;
  const u = m.userData.u = { ...RIG, ...rig, ...sh, uRest: { value: rest }, uShell: { value: s }, uFurLen: { value: len }, uSway: sway, uFur: { value: furTex() }, uTint: { value: new THREE.Vector3(1.15, 1.21, 1.24) }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uGlow: { value: 0 }, uRimC: { value: new THREE.Color(1, 1, 1) } };
  if (s > UNDER) m.defines = Object.assign(m.defines || {}, card ? { CARD: 1 } : { SHELL: 1 }); if (card) m.side = THREE.DoubleSide;
  m.onBeforeCompile = x => {
    Object.assign(x.uniforms, u); let v = VERT + x.vertexShader, f = x.fragmentShader;
    v = put(v, '#include <begin_vertex>', `vRest = (uRest * vec4(position, 1.)).xyz; vRestN = normalize(normal); vLay = aPile.xyz; float sc = 1. / length(uRest[0].xyz), fl = uFurLen * aPile.w; vRv = normalMatrix * mat3(skinMatrix);
      float hs = uShell;
      #ifdef CARD
        hs = mix(.5, .90 + .0055 / max(fl, .01) * aCard.w, aCard.y); vCard = vec3(aCard.xy, aCard.w);
      #endif
      vec3 transformed = position + (normalize(normal) * hs + aPile.xyz * (.80 * pow(hs, 1.6))) * (fl * sc) + uSway * (hs * hs * fl * sc * .8);`, 'begin');
    v = put(v, '#include <skinning_vertex>', `#include <skinning_vertex>
      { mat3 inv = inverse(mat3(modelMatrix)); vec3 dn = normalize(inv * vec3(0., -1., 0.)); transformed += dn * (hs * hs * fl * sc * .12); // tips hang towards the real ground, however he is turned
        vec3 wp = (modelMatrix * vec4(transformed, 1.)).xyz; if (wp.y < .002) { transformed += inv * vec3(0., .002 - wp.y, 0.); }
        vArm = 1.; for (int i = 0; i < 6; i += 3) { float own = saturate(i == 0 ? aLimb * 3. : -aLimb * 3.); if (own > .99) continue; float d = min(capD(wp, uCap[i], uCap[i + 1].xyz), capD(wp, uCap[i + 1], uCap[i + 2].xyz)); vArm *= 1. - .5 * (1. - own) * smoothstep(.10, .0, d); } }`, 'skin'); // an arm in front of the belly darkens the fur under it
    if (card) v = put(v, '#include <project_vertex>', `#include <project_vertex>
      { vec3 hd = vRv * (normalize(normal) + aPile.xyz * .9), vd = normalize(mvPosition.xyz); float nv = abs(dot(normalize(transformedNormal), vd)), fade = (1. - smoothstep(.28, .45, nv)) * smoothstep(-.55, -.15, normalize(mat3(modelMatrix) * objectNormal).y); mvPosition.xyz += normalize(cross(hd, vd)) * (aCard.x * aCard.z * .0080 * length(mat3(modelMatrix)[1]) / length(uRest[0].xyz) * fade); gl_Position = fade > .02 ? projectionMatrix * mvPosition : vec4(2., 2., 2., 1.); }`, 'card');
    f = put(f, '#include <lights_physical_pars_fragment>', C.lights_physical_pars_fragment.replace(/void RE_Direct_Physical\([\s\S]*?\n}/, () => DIRECT), 'light model');
    f = put(f, '#include <lights_fragment_begin>', put(C.lights_fragment_begin, /directLight\.color \*= (\( directLight\.visible && receiveShadow \) \? getShadow\( directionalShadowMap[^;]*?: 1\.0);/g, 'directLight.color *= furSh( $1 );', 'shadow'), 'lights');
    f = put(FRAG + f, '#include <color_fragment>', `#include <color_fragment>
      vec3 dw = abs(vRestN); { vec3 w = vRest * 21.; dw += .07 * vec3(sin(w.y + sin(w.z * 1.7)), sin(w.z * 1.3 + 2. + sin(w.x * 1.9)), sin(w.x * 1.1 + 4. + sin(w.y * 1.6))); }
      vec3 gx = dFdx(vRest) / .28, gy = dFdy(vRest) / .28, rp = vRest / .28; int ax = dw.x > dw.y && dw.x > dw.z ? 0 : dw.y > dw.z ? 1 : 2; vec2 uv = ax == 0 ? rp.zy : ax == 1 ? rp.xz : rp.xy, du = ax == 0 ? gx.zy : ax == 1 ? gx.xz : gx.xy, dv = ax == 0 ? gy.zy : ax == 1 ? gy.xz : gy.xy; uv += float(ax) * .37;
      // locks (22 mm) made of smaller locks (8 mm) made of hairs (2 mm); what is smaller than a pixel melts into its average
      vec4 lk = textureGrad(uFur, uv, du, dv); vec2 tc = lk.ba * 2. - 1.; float big = textureGrad(uFur, uv * .21 + .4, du * .21, dv * .21).g, px = max(length(du), length(dv)) * 128., far = smoothstep(.45, 1.1, px), calm = 1. - .4 * smoothstep(1.3, 2.6, px);
      float k = .42 * uShell; vec2 o = tc * (k / (1. - k) / 13.); vec4 l2 = textureGrad(uFur, (uv - o) * 2.7 + .13, du * 2.7, dv * 2.7); vec2 t2 = l2.ba * 2. - 1.; float j = .36 * uShell; vec2 o2 = t2 * (j / (1. - j) / 35.1); // the hairs of a lock lean together towards its point
      float R = mix(textureGrad(uFur, uv - o - o2, du, dv).r, .60, far), La = pow(lk.g, .6) * (1. - .5 * smoothstep(.45, 1., length(tc) / (1. - k))), Lb = pow(l2.g, .6) * (1. - .5 * smoothstep(.45, 1., length(t2) / (1. - j))), Lk = mix(.5, .42 * La + .58 * Lb, calm);
      float H = mix(.50, 1.04, Lk) * mix(.88, 1.06, big) * (.62 + .56 * R);
      #ifdef CARD
        float y = vCard.y, al = 0.; for (int i = 0; i < 5; i++) { float q = float(i), r1 = fract(vCard.z * (7.3 + q * 3.1)), r2 = fract(vCard.z * (13.7 + q * 5.3)), hh = .6 + .4 * r1, xi = ((q - 2.) * .40 + (r2 - .5) * .2) * (1. - .75 * y) + (r1 - .5) * .5 * y * y, wi = .12 * max(0., 1. - y / hh), aa = fwidth(vCard.x) * .7; al = max(al, smoothstep(-aa, aa, wi - abs(vCard.x - xi)) * min(1., wi / aa * 2.)); }
        al *= smoothstep(0., .25, y); if (al < .1) discard; diffuseColor.a = al; Lk = .40 + .3 * y; tc = t2 = vec2(0.); R = .6;
      #endif
      #ifdef SHELL
        float ign = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), sj = uShell + (ign - .5) * uStep, wd = uStep * .45 + fwidth(H) * .5, al = smoothstep(-wd, wd, H - sj); if (al < .08) discard; diffuseColor.a = al;
      #endif
      gS = uShell; gLock = Lk; float hr = R;
      diffuseColor.rgb *= mix(vec3(.66, .60, .575), vec3(1.10, 1.075, 1.055), smoothstep(.25, .9, gS)) * mix(.85, 1.10, Lk) * (.80 + .32 * hr) * (.96 + .09 * big) * mix(.62, 1., vArm) * uTint;`, 'colour');
    f = put(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec2 tt = tc + t2 * .6; vec3 t3 = ax == 0 ? vec3(0., tt.y, tt.x) : ax == 1 ? vec3(tt.x, 0., tt.y) : vec3(tt.x, tt.y, 0.); gLay = normalize(vRv * (vLay + vRestN * .001)); normal = normalize(normal - normalize(vRv * (t3 + vRestN * .001)) * (length(tt) * .36 * calm * smoothstep(.2, .8, gS)) + gLay * .08); }`, 'locks');
    f = put(f, '#include <aomap_fragment>', `#include <aomap_fragment>
      reflectedLight.indirectSpecular *= .5; reflectedLight.indirectDiffuse *= mix(.55, 1., vArm);
      float nv = 1. - saturate(dot(normalize(vNormal), normalize(vViewPosition))); vec3 rimN = normalize(vNormal), rim = ((uRimLc + uOwnL) * saturate(dot(rimN, vec3(-.859, .420, -.280)) * 1.6 - .15) + (uRimRc + uOwnR) * saturate(dot(rimN, vec3(.859, .420, -.280)) * 1.6 - .15)) * smoothstep(.45, .95, nv) * (.20 + .20 * min(1., dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)) * 4.)) * .35 * uRigK * mix(.25, 1.05, smoothstep(.35, 1., gS)) * mix(.6, 1.05, gLock) * smoothstep(.6, 1., vArm);
      #ifdef CARD
        rim *= .45;
      #endif`, 'rim');
    f = put(f, '#include <opaque_fragment>', `outgoingLight += rim + uRimC * pow(nv, 3.5) * uGlow; outgoingLight = mix(outgoingLight, uFlash.rgb * 1.15 * mix(.6, 1.05, gS), uFlash.w * (.15 + .85 * nv * nv));
      #include <opaque_fragment>`, 'out');
    x.vertexShader = v; x.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'fur' + (card ? 'c' : s > UNDER ? 's' : ''); return m;
}
// dresses one fur mesh of a fighter: the solid base, its layers, and what moves with him. step() runs once a frame
export function coat(a, o, src, rest, { lite, shells, len, sway, RIG, rig }) {
  const N = shells || (lite ? 12 : 24), near = N, far = shells || (lite ? 7 : 16), sh = { uStep: { value: .04 }, uCap: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -9, 0, 0)) } }, mk = (s, card) => furMaterial(src, rest, { s, card, len, sway, sh, RIG, rig }), L = []; let n = 0;
  o.material = mk(UNDER); o.renderOrder = -1.5; // the tips are drawn first, so they hide the work below them
  const B = ['uarm', 'farm', 'hand'], v = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const q = new THREE.SkinnedMesh(o.geometry, mk(.99)); q.bind(o.skeleton, o.bindMatrix); q.frustumCulled = false; q.castShadow = false; q.receiveShadow = !lite; q.renderOrder = -2 - i * .01; L.push(q);
    q.onBeforeRender = (R, sc, cam, g) => { if (cam.matrixWorldInverse.determinant() < 0) g.setDrawRange(0, -1); }; q.onAfterRender = (R, sc, cam, g) => { if (g.drawRange.count < 0) g.setDrawRange(0, Infinity); }; // the floor mirror is far too soft to show single layers
  }
  const T = new THREE.SkinnedMesh(tufts(o.geometry, lite ? 900 : 1800), mk(.9, 1)); (a.ownGeo = a.ownGeo || []).push(T.geometry); T.bind(o.skeleton, o.bindMatrix); T.frustumCulled = false; T.receiveShadow = !lite; T.renderOrder = -3;
  T.onBeforeRender = (R, sc, cam, g) => g.setDrawRange(0, cam.matrixWorldInverse.determinant() < 0 ? -1 : Infinity);
  const lod = k => { if (k === n) return; n = k; sh.uStep.value = (1 - UNDER) / k; L.forEach((q, i) => { q.visible = i < k; q.material.userData.u.uShell.value = UNDER + (1 - UNDER) * (i + 1) / k; }); }; lod(far);
  return { layers: [...L, T], step(close, K) {
    lod(close ? near : far); ['L', 'R'].forEach((s, i) => B.forEach((b, j) => { const e = a.bones[b + s]; if (e) { v.setFromMatrixPosition(e.matrixWorld); sh.uCap.value[i * 3 + j].set(v.x, v.y, v.z, [.15, .135, .12][j] * K); } }));
  } };
}
