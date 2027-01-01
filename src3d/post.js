// Film finish: HDR scene -> bloom pyramid -> tone curve, grade, vignette, grain, and a radial smear on the biggest hits.
import * as THREE from 'three';
const quad = new THREE.BufferGeometry(); quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const VS = 'varying vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const mk = (fs, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;' + fs, uniforms: u, depthTest: false, depthWrite: false });
export class Post {
  constructor(r) {
    this.r = r; this.cam = new THREE.Camera(); this.mesh = new THREE.Mesh(quad, null); this.mesh.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.mesh); this.w = 0;
    this.down = mk(`uniform sampler2D t; uniform vec2 px; uniform float cut; void main(){ vec3 s = vec3(0.); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -1. : 1., (i == 0 || i == 2) ? -1. : 1.) * px; vec3 c = min(texture2D(t, v + o).rgb, vec3(24.)); float l = max(c.r, max(c.g, c.b)); s += c * (cut > 0. ? smoothstep(cut, cut * 2.2, l) : 1.); } gl_FragColor = vec4(s * .25, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, cut: { value: 0 } });
    this.up = mk(`uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec3 s = texture2D(t, v).rgb * 4.; s += (texture2D(t, v + px * vec2(1., 0.)).rgb + texture2D(t, v - px * vec2(1., 0.)).rgb + texture2D(t, v + px * vec2(0., 1.)).rgb + texture2D(t, v - px * vec2(0., 1.)).rgb) * 2.; s += texture2D(t, v + px).rgb + texture2D(t, v - px).rgb + texture2D(t, v + px * vec2(1., -1.)).rgb + texture2D(t, v + px * vec2(-1., 1.)).rgb; gl_FragColor = vec4(s / 16. * k, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } });
    this.up.blending = THREE.AdditiveBlending; this.up.transparent = true;
    this.fin = mk(`uniform sampler2D t, b; uniform vec3 grade; uniform vec4 smear; uniform float vig, time, bloom, expo, sat; uniform vec4 fade;
      vec3 aces(vec3 x){ x *= .72; return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){ vec2 d = v - smear.xy; vec3 c; if (smear.z > .001) { c = vec3(0.); float j = h(gl_FragCoord.xy + time); for (int i = 0; i < 8; i++) { float f = (float(i) + j) / 8. * smear.z; c += min(texture2D(t, v - d * f).rgb, vec3(12.)); } c /= 8.; float q = smear.z * .03; c.r = mix(c.r, texture2D(t, v - d * (q + smear.z * .5)).r, .5); } else c = texture2D(t, v).rgb;
        c += texture2D(b, v).rgb * bloom; c *= expo; vec2 e = (v - .5) * vec2(1.05, 1.); c *= 1. - vig * smoothstep(.16, .62, dot(e, e) * 1.25); c = aces(c); float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, sat); c = pow(c, 1. / grade); c = c * .94 + c * c * (3. - 2. * c) * .06;
        c = mix(c * 12.92, 1.055 * pow(max(c, vec3(.0001)), vec3(1. / 2.4)) - .055, step(.0031308, c)); c += (h(gl_FragCoord.xy + fract(time) * 91.) - .5) * .018; c = mix(c, fade.rgb, fade.a); gl_FragColor = vec4(c, 1.); }`,
    { t: { value: null }, b: { value: null }, grade: { value: new THREE.Vector3(1, 1, 1) }, smear: { value: new THREE.Vector4(.5, .5, 0, 0) }, vig: { value: .75 }, time: { value: 0 }, bloom: { value: .55 }, expo: { value: 1.05 }, sat: { value: 1.08 }, fade: { value: new THREE.Vector4(0, 0, 0, 0) } });
  }
  size(w, h, aa = 4) { if (this.w === w && this.h === h && this.aa === aa) return; this.free(); this.w = w; this.h = h; this.aa = aa; const o = { type: THREE.HalfFloatType, depthBuffer: true, samples: aa }; this.hdr = new THREE.WebGLRenderTarget(w, h, o); this.mips = []; let a = w, b = h; for (let i = 0; i < 5; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false })); } }
  free() { if (this.hdr) { this.hdr.dispose(); for (const m of this.mips) m.dispose(); this.hdr = null; this.w = 0; } }
  pass(m, to) { this.mesh.material = m; this.r.setRenderTarget(to); this.r.render(this.sc, this.cam); }
  render(scene, cam, out = null) {
    const r = this.r, M = this.mips, D = this.down.uniforms, U = this.up.uniforms; r.setRenderTarget(this.hdr); r.render(scene, cam); const ac = r.autoClear; r.autoClear = false;
    let src = this.hdr; M.forEach((m, i) => { D.t.value = src.texture; D.px.value.set(.5 / src.width, .5 / src.height); D.cut.value = i ? 0 : 1.05; this.pass(this.down, m); src = m; });
    for (let i = M.length - 1; i > 0; i--) { U.t.value = M[i].texture; U.px.value.set(1 / M[i].width, 1 / M[i].height); U.k.value = .9; this.pass(this.up, M[i - 1]); }
    this.fin.uniforms.t.value = this.hdr.texture; this.fin.uniforms.b.value = M[0].texture; this.pass(this.fin, out); r.autoClear = ac;
  }
}
