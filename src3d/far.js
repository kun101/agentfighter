// The same body with fewer triangles. Two things are made from a model while it loads:
// - a second, shorter triangle list over the same corners, for the soft floor mirror, the hologram and the lightest graphics level
// - one plain hull in a single piece that throws the fighter's whole shadow in one draw instead of one per material
import * as THREE from 'three';
import { MeshoptSimplifier as S } from 'three/examples/jsm/libs/meshopt_simplifier.module.js';
const V3 = THREE.Vector3, nap = () => new Promise(r => setTimeout(r, 0)), bare = n => n.replace(/\.\d+$/, '');
const SOLO = /^(eye|face_eye|face_lash_hair|window_enamel)$|_(eye|void)$/; // too small for the mirror, and inside the outline of the head
const NOCAST = /^(face_lash_hair|tooth_enamel|eye_glow|window_enamel)$|_(eye|aura|flame|void)$/, ALONE = /^guard_/; // ALONE bends in its own shader and keeps its own shadow
const SLACK = .0025, HULL = .005; // metres a surface may move
const join = (ix, more) => { const a = new ix.constructor(ix.length + more.length); a.set(ix); a.set(more, ix.length); return a; };
// whole: also keeps all of him in one piece (g.body), for a hologram of him
export async function thin(g, restOf, whole) {
  await S.ready; if (!S.supported) return; const M = []; g.scene.traverse(o => { if (o.isSkinnedMesh) M.push(o); }); if (!M.length || M.some(o => /_fur$/.test(bare(o.material.name)))) return; // the plush toy is light already
  const v = new V3(), nm = new THREE.Matrix3(), bones = M[0].skeleton.bones, at = bones.map(b => new V3().setFromMatrixPosition(b.matrixWorld)), one = M.every(o => o.skeleton.bones.length === bones.length && o.skeleton.bones.every((b, i) => b === bones[i])), hull = [], all = [];
  for (const o of M) {
    const G = o.geometry, A = G.attributes, n = A.position.count, full = G.index.count, name = bare(o.material.name); const P = new Float32Array(n * 3), T = new Float32Array(n * 8), rest = restOf(o); nm.getNormalMatrix(rest);
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(A.position, i).applyMatrix4(rest).toArray(P, i * 3); v.fromBufferAttribute(A.normal, i).applyMatrix3(nm).normalize().toArray(T, i * 8); if (A.uv) { T[i * 8 + 3] = A.uv.getX(i); T[i * 8 + 4] = A.uv.getY(i); } for (let k = 0; k < 4; k++) { const w = A.skinWeight.getComponent(i, k), q = at[A.skinIndex.getComponent(i, k)]; if (w) { T[i * 8 + 5] += w * q.x; T[i * 8 + 6] += w * q.y; T[i * 8 + 7] += w * q.z; } } }
    const ix = new Uint32Array(G.index.array), e = 1 / S.getScale(P, 3); // what may drift besides the surface: normals, the place on the maps, and how the joints share a corner
    const [low] = S.simplifyWithAttributes(ix, P, 3, T, 8, [.008 * e, .008 * e, .008 * e, e, e, .25 * e, .25 * e, .25 * e], null, 0, /_glow$/.test(name) ? SLACK / 3 : SLACK, ['ErrorAbsolute']); // lines of light are only millimetres wide
    if (low.length < full * .9) { G.setIndex(new THREE.BufferAttribute(join(G.index.array, low), 1)); G.setDrawRange(0, full); G.userData.lod = [full, low.length]; } G.userData.solo = SOLO.test(name); if (NOCAST.test(name)) G.userData.hull = 1; // no shadow of its own
    if (whole && !/aura|glow|glass/.test(name)) all.push({ P, T, ix: low, I: A.skinIndex, W: A.skinWeight, n }); if (!NOCAST.test(name) && !ALONE.test(name)) { hull.push({ P, T, ix: low, I: A.skinIndex, W: A.skinWeight, n }); G.userData.hull = 1; } await nap();
  }
  if (!one || !hull.length) return; if (all.length) { const { P, N, I, W, X } = merge(all), H = new THREE.BufferGeometry(); H.setIndex(new THREE.BufferAttribute(X, 1)); H.setAttribute('position', new THREE.BufferAttribute(P, 3)); H.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); H.setAttribute('skinIndex', new THREE.BufferAttribute(I, 4)); H.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4, true)); g.body = H; }
  const { P, B, I, W, X } = merge(hull);
  const same = S.generatePositionRemap(P, 3); for (let i = 0; i < X.length; i++) X[i] = same[X[i]]; // the cuts of the maps do not matter to a shadow: sew them shut
  const e = .25 / S.getScale(P, 3), [low] = S.simplifyWithAttributes(X, P, 3, B, 3, [e, e, e], null, 0, HULL, ['ErrorAbsolute', 'Prune']), [to, k] = S.compactMesh(low); if (k > 65535) return;
  const H = new THREE.BufferGeometry(), p = new Float32Array(k * 3), i4 = new Uint8Array(k * 4), w4 = new Uint8Array(k * 4); for (let i = 0; i < to.length; i++) { const t = to[i]; if (t >= k) continue; for (let c = 0; c < 4; c++) { if (c < 3) p[t * 3 + c] = P[i * 3 + c]; i4[t * 4 + c] = I[i * 4 + c]; w4[t * 4 + c] = W[i * 4 + c]; } }
  H.setIndex(new THREE.BufferAttribute(new Uint16Array(low), 1)); H.setAttribute('position', new THREE.BufferAttribute(p, 3)); H.setAttribute('skinIndex', new THREE.BufferAttribute(i4, 4)); H.setAttribute('skinWeight', new THREE.BufferAttribute(w4, 4, true)); g.hull = H;
}
// several pieces as one list of corners
function merge(hull) {
  let n = 0, m = 0; for (const h of hull) { n += h.n; m += h.ix.length; } const P = new Float32Array(n * 3), B = new Float32Array(n * 3), N = new Int8Array(n * 4), I = new Uint8Array(n * 4), W = new Uint8Array(n * 4), X = new Uint32Array(m); n = m = 0;
  for (const h of hull) { P.set(h.P, n * 3); for (let i = 0; i < h.n; i++) for (let k = 0; k < 4; k++) { const q = (n + i) * 4 + k; if (k < 3) { B[(n + i) * 3 + k] = h.T[i * 8 + 5 + k]; N[q] = Math.round(h.T[i * 8 + k] * 127); } I[q] = h.I.getComponent(i, k); W[q] = Math.round(h.W.getComponent(i, k) * 255); } for (let i = 0; i < h.ix.length; i++) X[m + i] = h.ix[i] + n; n += h.n; m += h.ix.length; }
  return { P, B, N, I, W, X };
}
// a hologram made of many pieces (two layers of each) becomes two meshes
export function single(twin, body, sk) {
  const first = twin[0], last = twin[twin.length - 1], one = o => { const q = new THREE.SkinnedMesh(body, o.material); q.bind(sk, new THREE.Matrix4()); q.frustumCulled = false; q.visible = false; q.renderOrder = o.renderOrder; o.parent.add(q); return q; }, out = first.material === last.material ? [one(first)] : [one(first), one(last)];
  for (const o of twin) o.removeFromParent(); return out;
}
// the hull is drawn into the shadow picture only
const DARK = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
export function shade(hull, sk, parent) {
  const h = new THREE.SkinnedMesh(hull, DARK); h.name = 'hull'; h.bind(sk, new THREE.Matrix4()); h.frustumCulled = false; h.castShadow = true; h.renderOrder = -9;
  h.onBeforeShadow = (R, o, cam, sc, g) => g.setDrawRange(0, Infinity); h.onBeforeRender = (R, sc, cam, g) => g.setDrawRange(0, -1); parent.add(h); return h;
}
// which triangle list the meshes of a body use from now on
export function coarse(meshes, on) { for (const o of meshes) { const g = o.geometry, l = g.userData.lod; if (l) on ? g.setDrawRange(l[0], l[1]) : g.setDrawRange(0, l[0]); } }
