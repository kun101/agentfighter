// Grokium's wind: what blows in his coat, the thin streams that turn round him and his hands, the lights that breathe in the helmet, ears, arms and palms, and the whirl he throws.
// All of it is only for the eye: nothing here is ever read by the rules.
import * as THREE from 'three';
const V3 = THREE.Vector3, clamp = (x, a, b) => x < a ? a : x > b ? b : x, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const NOISE = `float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }`;
// where the wind carries each string of cloth, one direction per bone, in his own frame: x his left, y up, z the way he faces
const BLOW = {
  cfR: [[-.62, -.78, .10], [-.96, -.25, .12], [-.93, -.35, .10], [-.62, -.78, .10]], csR: [[-.70, -.65, -.25], [-.97, -.14, -.25], [-.95, -.26, -.20], [-.85, -.50, -.15]], cbR: [[-.15, -.92, -.35], [-.30, -.86, -.40], [-.25, -.95, -.20], [-.10, -1, -.10]],
  cfL: [[.55, -.80, .22], [.90, -.38, .22], [.92, -.34, .20], [.66, -.74, .14]], csL: [[.70, -.68, -.15], [.96, -.16, -.20], [.95, -.28, -.15], [.85, -.50, -.10]], cbL: [[.15, -.92, -.35], [.28, -.87, -.40], [.22, -.95, -.20], [.12, -1, -.10]],
  sashR: [[-.55, -.68, .50], [-.90, -.35, .25], [-.99, -.10, 0], [-.98, .05, -.10]], sashL: [[.35, -.75, .55], [.25, -.96, .15], [-.25, -.97, -.05], [-.42, -.90, -.10]],
  hipA: [[.85, -.42, -.30], [.97, -.10, -.20], [.93, .25, -.10], [.90, -.40, -.10]], hipB: [[.80, -.35, -.50], [.95, -.15, -.30], [.96, .10, -.20], [.95, -.25, -.10]], armA: [[.35, .62, -.60], [.55, .56, -.50], [.97, .10, -.20]], armB: [[.70, .25, -.60], [.85, .30, -.40], [.99, .05, -.10]],
};
const ROLL = [0, 0, 0, 0], M0 = new THREE.Matrix4(), Q2 = new THREE.Quaternion(), U2 = new V3();
const FLUT = { c: .10, s: .16, h: .22, a: .24 }, Q = new THREE.Quaternion(), E = new THREE.Euler(), U = new V3(), F = new V3(), T = new V3(), R0 = new V3();
// ribbons of wind: each is a strip that always shows its width to the camera. aR: which of the three centres, radius, height, thickness | aS: start, span, speed, tilt
const VS = `attribute vec2 aT; attribute vec4 aR, aS; uniform float uT, uP; uniform vec3 uC[3]; varying vec2 vT; varying float vA; varying float vS;
vec3 at(float t){ int k = int(aR.x + .5); vec3 c = k == 0 ? uC[0] : k == 1 ? uC[1] : uC[2]; float a = aS.x + uT * aS.z * (1. + uP * 1.2) + t * aS.y, g = k == 0 ? 1. + .35 * uP : 1. + .9 * uP, r = aR.y * g * (.78 + .30 * t + .05 * sin(a * 2.3 + aS.x)); vec3 p = vec3(cos(a) * r, 0., sin(a) * r);
 float l = aS.w; if (k == 0) { p.y = aR.z * (1. + .25 * uP) + (t - .5) * .34 + sin(a + aS.x) * l; } else { p = vec3(cos(a) * r, sin(a) * r * .92, sin(a * .7 + l) * r * .35 + aR.z); } return c + p; }
void main(){ vT = aT; vS = aS.x; vec3 p = at(aT.x), q = at(aT.x + .012); vec4 m = viewMatrix * vec4(p, 1.), n = viewMatrix * vec4(q, 1.); float fl = smoothstep(.25, .8, length(n.xy - m.xy) / max(distance(n.xyz, m.xyz), 1e-6)); vec2 d = normalize(n.xy - m.xy + vec2(1e-5, 0.)); m.xy += vec2(-d.y, d.x) * aT.y * aR.w * (.35 + 1.1 * sin(3.1416 * aT.x)) * (1. + .6 * uP); vA = sin(3.1416 * aT.x) * fl; gl_Position = projectionMatrix * m; }`;
const FS = `uniform float uT, uP, uA; varying vec2 vT; varying float vA; varying float vS; ${NOISE}
void main(){ float y = vT.y, s = ns(vec2(vT.x * 5. - uT * .02, y * 2.2 + vS * 3.)), f = ns(vec2(vT.x * 3. - uT * .03, y * 9. + vS * 7.)), core = exp(-pow((y - .25 * sin(vT.x * 5. + vS)) * 3.4, 2.)); float a = vA * vA * smoothstep(1., .35, abs(y)) * (.16 + .50 * smoothstep(.35, .8, f) * s + .55 * core * smoothstep(.3, .8, s)) * uA; if (a < .004) discard; gl_FragColor = vec4(mix(vec3(.46, .60, .66), vec3(.86, .97, 1.), core) * a * (1. + .8 * uP), 1.); }`;
let GEO = null; function ribbons() {
  if (GEO) return GEO; const L = [[0, .62, .02, .050, 0, 3.6, .020, .10], [0, .78, -.30, .060, 2.2, 3.0, .016, .14], [0, .50, .22, .034, 4.1, 2.8, .024, .08], [1, .21, 0, .022, 0, 4.2, .05, 0], [1, .30, .02, .026, 2.1, 3.4, .04, 1], [1, .14, .01, .014, 4.2, 4.4, .07, 2], [2, .24, 0, .024, 1, 4.2, -.05, 0], [2, .34, .02, .028, 3.1, 3.4, -.04, 1], [2, .15, .01, .014, 5.2, 4.4, -.07, 2]], N = 40, t = [], r = [], s = [], ix = [];
  L.forEach((q, k) => { for (let i = 0; i <= N; i++) for (const e of [-1, 1]) { t.push(i / N, e); r.push(q[0], q[1], q[2], q[3]); s.push(q[4], q[5], q[6], q[7]); } for (let i = 0; i < N; i++) { const a = k * (N + 1) * 2 + i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
  GEO = new THREE.BufferGeometry(); GEO.setAttribute('aT', new THREE.Float32BufferAttribute(t, 2)); GEO.setAttribute('aR', new THREE.Float32BufferAttribute(r, 4)); GEO.setAttribute('aS', new THREE.Float32BufferAttribute(s, 4)); GEO.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(t.length / 2 * 3), 3)); GEO.setIndex(ix); return GEO;
}
export class Wind {
  constructor(a) {
    this.a = a; for (const ch of a.cs) if (BLOW[ch.n]) ch.P = ch.n[0] === 'c' ? [0, .060, .0024, .87] : [0, .042, .0016, .90]; this.p = 0; this.al = 0; this.lit = 1; this.glow = a.mats.filter(m => /_glow$/.test(m.name) || m.userData.glow).map(m => ({ m, c: m.color.clone(), halo: /^halo/.test(m.name) }));
    for (const g of this.glow) if (g.halo) { g.m.blending = THREE.AdditiveBlending; g.m.transparent = true; g.m.depthWrite = false; g.m.polygonOffset = true; g.m.polygonOffsetFactor = -2; } else { g.m.polygonOffset = true; g.m.polygonOffsetFactor = -4; }
    if (!a.opts.lite) { const u = this.u = { uT: { value: 0 }, uP: { value: 0 }, uA: { value: 0 }, uC: { value: [new V3(), new V3(), new V3()] } }; const m = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }); this.mesh = new THREE.Mesh(ribbons(), m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 3; a.root.add(this.mesh); this.mesh.matrixAutoUpdate = false; this.mat = m; }
  }
  // arms held out sideways roll in their sockets: the bracer's wing rides on top of the far arm, the shoulder armour of the near one turns to the front. The hands keep pointing where the pose points them
  roll() {
    const a = this.a, B = a.bones, R = a.R; if (!R) return; const W = window.GRK || ROLL; M0.extractRotation(B.chest.matrixWorld); const q = Q.setFromRotationMatrix(M0).multiply(Q2.copy(R.chest.q).invert()), f = F.set(0, 0, 1).applyQuaternion(q), up = U.set(0, 1, 0).applyQuaternion(q);
    for (const [s, back] of [['R', 1], ['L', 0]]) {
      const u = B['uarm' + s], l = B['farm' + s]; if (!u || !l) continue; const d = T.setFromMatrixPosition(l.matrixWorld).sub(R0.setFromMatrixPosition(u.matrixWorld)).normalize(), sd = U2.set(back ? -1 : 1, 0, 0).applyQuaternion(q).dot(d), k = sm(.35, .8, back ? Math.hypot(Math.max(0, sd), Math.max(0, -d.dot(f))) : sd) * sm(-.75, -.35, d.dot(up)) * sm(.1, .5, U2.set(0, 1, 0).dot(up)), t = W[back ? 0 : 2] * k, w = W[back ? 1 : 3] * k; if (k < .01) continue;
      const au = R0.copy(a.dir['uarm' + s]).normalize().applyQuaternion(Q2.copy(R['uarm' + s].q).invert()); u.quaternion.multiply(Q2.setFromAxisAngle(au, t)); l.quaternion.premultiply(Q2.invert());
      const af = R0.copy(a.dir['farm' + s]).normalize().applyQuaternion(Q2.copy(R['farm' + s].q).invert()); l.quaternion.multiply(Q2.setFromAxisAngle(af, w)); u.updateMatrixWorld(true);
    }
  }
  // once per picture, after the bones are set and before the cloth moves
  step(c) {
    const a = this.a, dt = c.cdt == null ? c.dt : c.cdt, e = c.expr, ko = e === 'ko', hurt = e === 'hurt', sp = (c.glow || 0) > .04 || c.strike && a.hs > .6 ? 1 : 0, k = 1 - Math.pow(.90, dt || (c.reset ? 99 : 0)); this.p += (((c.glow || 0) > .04 ? 1 : c.strike ? .35 : 0) - this.p) * k;
    const t = a.t, br = .86 + .14 * Math.sin(t * .045), fl = hurt ? .35 + .65 * (Math.sin(t * 2.1) * Math.sin(t * 1.3) > -.1 ? 1 : 0) : 1, to = ko ? .05 : br * fl * (1 + .7 * this.p); this.lit += (to - this.lit) * (hurt ? 1 : Math.min(1, k * 1.6)); for (const g of this.glow) g.m.color.copy(g.c).multiplyScalar(g.halo ? this.lit * this.lit * .55 : this.lit);
    if (!this.mesh) return; const G = window.G3, on = !ko && a.ready && (!G || G.tier == null || G.tier >= 2); this.al += ((on ? .34 + .66 * this.p : 0) - this.al) * k; this.mesh.visible = this.al > .02; if (!this.mesh.visible) return; const u = this.u; u.uT.value = t; u.uP.value = this.p; u.uA.value = this.al; const B = a.bones; u.uC.value[0].setFromMatrixPosition(B.hips.matrixWorld); for (const [i, h] of [[1, 'handR'], [2, 'handL']]) u.uC.value[i].setFromMatrixPosition(B[h].matrixWorld).lerp(T.setFromMatrixPosition((B['f20' + h[4]] || B[h]).matrixWorld), .8);
  }
  // the shape the cloth wants: as sewn when he is thrown about or upside down, out on the wind when he stands. rx: three numbers per bone, delta: how the parent is turned
  cloth(ch, rx, delta, K) {
    const B = BLOW[ch.n]; if (!B) return; const up = U.set(0, 1, 0).applyQuaternion(delta).y, f = F.set(0, 0, 1).applyQuaternion(delta), yaw = Math.atan2(f.x, f.z), t = this.a.t, arm = ch.n[0] === 'a', w = (arm ? 1 : sm(.35, .8, up)) * (.80 + .14 * Math.sin(t * .021) + .06 * Math.sin(t * .057)), fl = FLUT[ch.n[0]] || .1; Q.setFromEuler(E.set(0, yaw, 0));
    for (let i = 0; i < ch.ks.length; i++) { const b = B[Math.min(i, B.length - 1)], L = ch.len[i] * K, ph = t * .09 - i * 1.15 + ch.n.length * 2 + ch.n.charCodeAt(ch.n.length - 1); R0.set(rx[i * 3], rx[i * 3 + 1], rx[i * 3 + 2]).multiplyScalar((1 - w) / L); T.set(b[0], b[1] + fl * (i + 1) * .5 * Math.sin(ph), b[2] + fl * (i + 1) * .4 * Math.cos(ph * .8)).applyQuaternion(Q).multiplyScalar(w).add(R0); if (up < .2 && !arm) T.y -= .5; T.setLength(L); rx[i * 3] = T.x; rx[i * 3 + 1] = T.y; rx[i * 3 + 2] = T.z; }
  }
  dispose() { if (this.mat) this.mat.dispose(); if (this.mesh) this.mesh.removeFromParent(); }
}
// ---------- what he throws: a lying whirl of wind with a bright eye, dust and two small stones in it ----------
let VG = null, VM = null, EM = null, ST = null, SM = null; const TM = { value: 0 };
export function vortex() {
  if (!VG) {
    const N = 44, L = 11, p = [], t = [], s = [], ix = []; for (let k = 0; k < L; k++) { const r0 = .07 + .026 * k, a0 = k * 2.4, w = .020 + .004 * (k % 4), sp = 2.2 + .5 * (k % 3); for (let i = 0; i <= N; i++) { const u = i / N, a = a0 + u * sp, r = r0 * (1.25 - .45 * u), x = (k % 5 - 2) * .030 - u * .10; for (const e of [-1, 1]) { p.push(x + e * w * .8, Math.cos(a) * (r + e * w), Math.sin(a) * (r + e * w)); t.push(u, e); s.push(k, .6 + .4 * (k % 2)); } } for (let i = 0; i < N; i++) { const a = k * (N + 1) * 2 + i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    VG = new THREE.BufferGeometry(); VG.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); VG.setAttribute('aT', new THREE.Float32BufferAttribute(t, 2)); VG.setAttribute('aK', new THREE.Float32BufferAttribute(s, 2)); VG.setIndex(ix);
    VM = new THREE.ShaderMaterial({ uniforms: { uT: TM }, vertexShader: `attribute vec2 aT, aK; uniform float uT; varying vec2 vT; varying vec2 vK; void main(){ vT = aT; vK = aK; float a = uT * (.34 - aK.x * .016); vec3 p = position; p.yz = mat2(cos(a), sin(a), -sin(a), cos(a)) * p.yz; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }`, fragmentShader: `uniform float uT; varying vec2 vT; varying vec2 vK; ${NOISE} void main(){ float n = ns(vec2(vT.x * 6. + vK.x * 9., vT.y * 2.5 + uT * .05)), a = sin(3.1416 * vT.x) * smoothstep(1., .1, abs(vT.y)) * (.35 + .9 * n) * vK.y; gl_FragColor = vec4(mix(vec3(.42, .58, .66), vec3(.92, 1., 1.), n * n + .2) * a * 1.5, 1.); }`, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending });
    EM = new THREE.ShaderMaterial({ uniforms: { uT: TM }, vertexShader: 'varying vec2 v; void main(){ v = position.xy * 2.; vec4 m = modelViewMatrix * vec4(0., 0., 0., 1.); m.xy += position.xy * .62; gl_Position = projectionMatrix * m; }', fragmentShader: 'varying vec2 v; void main(){ float r = length(v); float a = pow(max(0., 1. - r), 2.6); gl_FragColor = vec4((vec3(.28, .62, .74) * a + vec3(1.6) * smoothstep(.22, .05, r)) * 1.1, 1.); }', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    ST = new THREE.DodecahedronGeometry(.022, 0); SM = new THREE.MeshStandardMaterial({ color: '#5a6066', roughness: .9 });
  }
  const o = new THREE.Group(), a = new THREE.Mesh(VG, VM), b = new THREE.Mesh(VG, VM), e = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), EM), st = [0, 1, 2].map(() => new THREE.Mesh(ST, SM)); b.scale.set(1.3, .72, .72); b.rotation.x = 2; a.scale.setScalar(1.1); o.add(a, b, e, ...st); const tilt = new THREE.Group();
  o.tick = t => { TM.value = t; a.rotation.set(0, .75, .06 * Math.sin(t * .2)); b.rotation.set(t * .12, .75, 0); st.forEach((q, i) => { const g = t * (.30 - i * .05) + i * 2.1, r = .27 + .05 * i; q.position.set(Math.sin(g * .7) * .08 - .05 + Math.sin(g) * r * .68, Math.cos(g) * r, Math.sin(g) * r * .73); q.rotation.set(g * 2, g * 1.3, 0); }); }; return o;
}
