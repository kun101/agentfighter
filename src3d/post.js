// Film finish: HDR scene -> bloom pyramid -> tone curve, grade, vignette, grain, and a radial smear on the biggest hits.
import * as THREE from 'three';
const quad = new THREE.BufferGeometry(); quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const VS = 'varying vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const mk = (fs, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;' + fs, uniforms: u, depthTest: false, depthWrite: false });
// The film curve: soft toe so navy and black cloth keep their folds, and mostly one curve for the brightest channel so coloured light never bends a skin's hue.
export const FILM = `vec3 filmC(vec3 x){ return x * (1.01 * x + .2963) / (x * (x + .5983) + .3756); }
  float luma(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
  vec3 film(vec3 c){ c = max(c, 0.); float p = max(max(c.r, max(c.g, c.b)), 1e-5), q = filmC(vec3(p)).r; vec3 b = c / p * q; b += (q - b) * smoothstep(.72, .98, q) * .55; c = mix(b, filmC(c), .4); return c * pow(max(luma(c), 1e-5) / .18, .10); }`;
// the lightest graphics level has no finishing pass: its materials use the same curve directly
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', FILM + '\nvec3 CustomToneMapping( vec3 color ) { color = film(color * toneMappingExposure); float l = luma(color); color *= mix(vec3(.95, .98, 1.08), vec3(1.), min(1., l * 4.)); return max(l + (color - l) * 1.1, 0.) + vec3(.0045, .0045, .006) * pow(1. - clamp(color, 0., 1.), vec3(6.)); }');
// One pixel with an impossible number (0 / 0) would grow to a black square in the blurred floor mirror and the glow: no surface may write one, and the glow and the final picture do not read one.
const OK3 = c => `if (!(${c}.r + ${c}.g + ${c}.b < 1e5) || isnan(${c}.r + ${c}.g + ${c}.b)) ${c} = vec3(0.);`;
THREE.ShaderChunk.opaque_fragment = THREE.ShaderChunk.opaque_fragment.replace('gl_FragColor =', '{ float fin = abs(outgoingLight.r) + abs(outgoingLight.g) + abs(outgoingLight.b); if (!(fin < 1e5) || isnan(fin)) outgoingLight = vec3(.05); }\ngl_FragColor =');
export class Post {
  constructor(r) {
    this.r = r; this.cam = new THREE.Camera(); this.mesh = new THREE.Mesh(quad, null); this.mesh.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.mesh); this.w = 0;
    this.down = mk(`uniform sampler2D t; uniform vec2 px; uniform float cut; void main(){ vec3 s = vec3(0.); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -1. : 1., (i == 0 || i == 2) ? -1. : 1.) * px; vec3 c = texture2D(t, v + o).rgb; ${OK3('c')} c = min(c, vec3(8.)); float l = max(c.r, max(c.g, c.b)); s += c * (cut > 0. ? smoothstep(cut, cut * 2.13, l) : 1.); } gl_FragColor = vec4(s * .25, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, cut: { value: 0 } });
    this.up = mk(`uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec3 s = texture2D(t, v).rgb * 4.; s += (texture2D(t, v + px * vec2(1., 0.)).rgb + texture2D(t, v - px * vec2(1., 0.)).rgb + texture2D(t, v + px * vec2(0., 1.)).rgb + texture2D(t, v - px * vec2(0., 1.)).rgb) * 2.; s += texture2D(t, v + px).rgb + texture2D(t, v - px).rgb + texture2D(t, v + px * vec2(1., -1.)).rgb + texture2D(t, v + px * vec2(-1., 1.)).rgb; gl_FragColor = vec4(s / 16. * k, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } });
    this.up.blending = THREE.AdditiveBlending; this.up.transparent = true;
    this.fin = mk(`uniform sampler2D t, b; uniform vec3 uSh, uHi, uLift; uniform vec4 smear; uniform vec2 px; uniform float sharp, vig, time, bloom, expo, sat; uniform vec4 fade;
      ${FILM}
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){ vec2 d = (v - smear.xy); d *= smoothstep(.18, .60, length(d * vec2(px.x / px.y, 1.))); /* the fighters stay sharp, the edges of the picture rush */ vec3 c; if (smear.z > .001) { c = vec3(0.); float j = h(gl_FragCoord.xy + time); for (int i = 0; i < 8; i++) { float f = (float(i) + j) / 8. * smear.z; vec3 q = texture2D(t, v - d * f).rgb; ${OK3('q')} c += min(q, vec3(12.)); } c /= 8.; if (smear.z > .1) c.r = mix(c.r, texture2D(t, v - d * smear.z * .53).r, .5); }
        else { c = texture2D(t, v).rgb; if (sharp > 0.) { vec2 o = 1. / px; vec3 a = texture2D(t, v + vec2(o.x, 0.)).rgb, e = texture2D(t, v - vec2(o.x, 0.)).rgb, f = texture2D(t, v + vec2(0., o.y)).rgb, g = texture2D(t, v - vec2(0., o.y)).rgb; c = clamp(c + sharp * (c * 4. - a - e - f - g) * .25, min(min(a, e), min(min(f, g), c)), max(max(a, e), max(max(f, g), c))); } }
        ${OK3('c')} c += texture2D(b, v).rgb * bloom; c *= expo; vec2 e = (v - .5) * vec2(1.05, 1.); c *= 1. - vig * smoothstep(.16, .62, dot(e, e) * 1.25); c = film(c); float l = luma(c); /* cool shadows, warm lights */ c *= 1. + (uSh - 1.) * pow(1. - min(l / .25, 1.), 2.) + (uHi - 1.) * clamp((l - .25) / .6, 0., 1.); l = luma(c); c = max(l + (c - l) * sat, 0.); c += uLift * pow(1. - clamp(c, 0., 1.), vec3(6.));
        c = mix(c * 12.92, 1.055 * pow(max(c, vec3(.0001)), vec3(1. / 2.4)) - .055, step(.0031308, c)); c += (h(gl_FragCoord.xy + fract(time) * 91.) - .5) * .010; c = mix(c, fade.rgb, fade.a); gl_FragColor = vec4(c, 1.); }`,
    { t: { value: null }, b: { value: null }, uSh: { value: new THREE.Vector3(.95, .98, 1.08) }, uHi: { value: new THREE.Vector3(1, 1, 1) }, uLift: { value: new THREE.Vector3(.0045, .0045, .007) }, smear: { value: new THREE.Vector4(.5, .5, 0, 0) }, vig: { value: .38 }, px: { value: new THREE.Vector2(1, 1) }, sharp: { value: .3 }, time: { value: 0 }, bloom: { value: .2 }, expo: { value: 1 }, sat: { value: 1.1 }, fade: { value: new THREE.Vector4(0, 0, 0, 0) } });
  }
  size(w, h, aa = 4) { if (this.w === w && this.h === h && this.aa === aa) return; this.free(); this.w = w; this.h = h; this.aa = aa; const o = { type: THREE.HalfFloatType, depthBuffer: true, samples: aa }; this.hdr = new THREE.WebGLRenderTarget(w, h, o); this.mips = []; let a = w, b = h; for (let i = 0; i < 5; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false })); } }
  free() { if (this.hdr) { this.hdr.dispose(); for (const m of this.mips) m.dispose(); this.hdr = null; this.w = 0; } }
  pass(m, to) { this.mesh.material = m; this.r.setRenderTarget(to); this.r.render(this.sc, this.cam); }
  render(scene, cam, out = null) {
    const r = this.r, M = this.mips, D = this.down.uniforms, U = this.up.uniforms; r.setRenderTarget(this.hdr); r.render(scene, cam); const ac = r.autoClear; r.autoClear = false;
    let src = this.hdr; M.forEach((m, i) => { D.t.value = src.texture; D.px.value.set(.5 / src.width, .5 / src.height); D.cut.value = i ? 0 : 1.5; /* real light sources only */ this.pass(this.down, m); src = m; });
    for (let i = M.length - 1; i > 0; i--) { U.t.value = M[i].texture; U.px.value.set(1 / M[i].width, 1 / M[i].height); U.k.value = i === M.length - 1 ? .85 : .65; this.pass(this.up, M[i - 1]); }
    this.fin.uniforms.t.value = this.hdr.texture; this.fin.uniforms.px.value.set(this.hdr.width, this.hdr.height); this.fin.uniforms.b.value = M[0].texture; this.pass(this.fin, out); r.autoClear = ac;
  }
}
