// Surface library. A model's material name is "<slot>_<surface>": the slot says what a skin may recolour, the surface picks the look below.
// Detail is projected from the rest pose along three axes, so models need no texture coordinates and the weave never swims when a limb bends.
import * as THREE from 'three';
import { data, texture } from './assets.js';

export const SURF = {
  wool: { tex: 'wool', k: 5.5, bump: 1.5, tint: .5, fuzz: .5 }, knit: { tex: 'knit', k: 7, bump: 2.0, tint: .6, fuzz: .45 }, canvas: { tex: 'canvas', k: 6.5, bump: 1., tint: .5, fuzz: .22 }, jersey: { tex: 'canvas', k: 11, bump: .5, tint: .25, fuzz: .28 },
  linen: { tex: 'linen', k: 7, bump: 1.4, tint: .5, fuzz: .3 }, gi: { tex: 'rice', k: 9, bump: 1.5, tint: .32, fuzz: .3 }, satin: { tex: 'canvas', k: 14, bump: .3, tint: .12, fuzz: .5 },
  leather: { tex: 'leather', k: 5, bump: 1.3, tint: .35, rk: .35 }, rubber: { tex: 'leather', k: 9, bump: .35, tint: .1, rk: .15 }, metal: { tex: 'scuff', k: 3, bump: .25, tint: .18, rk: .5 }, enamel: { tex: 'scuff', k: 3, bump: .12, tint: .12, rk: .35, coat: 1 },
  flesh: { tex: 'leather', k: 12, bump: .25, tint: .08, rk: .2, fuzz: .25 }, hair: { tex: 'canvas', k: 14, bump: .8, tint: .5, fuzz: .35, rk: .3 },
  glass: { tex: null, coat: 1 }, skin: { tex: 'leather', k: 7, bump: 1.1, tint: .3, rk: .5, coat: .25 }, rope: { tex: 'linen', k: 10, bump: 1.6, tint: .5, fuzz: .2 }, plush: { tex: 'wool', k: 9, bump: 1.2, tint: .4, fuzz: .8 },
  fur: { tex: 'wool', k: 8, bump: .6, tint: .3, fuzz: .6, fur: 1 }, paper: { tex: 'linen', k: 4, bump: .3, tint: .1, fuzz: .1 }, glow: { glow: 1 }, void: { flat: 1 }, flame: { flame: 1 }, crystal: { tex: null, coat: 1, holo: 1 },
};
const TEX = {}; let white;
export async function loadDetail() {
  const d = await data('detail'); white = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); white.needsUpdate = true;
  await Promise.all(Object.keys(d).map(async k => { TEX[k] = await texture(d[k], 'image/jpeg', { repeat: true, aniso: 2 }); }));
}
// a skin as a 32 x 32 x 32 colour table: every colour in the maps goes through the same rewrite as painted parts do
const LUTS = new Map();
export function skinLut(key, fn) {
  if (LUTS.has(key)) return LUTS.get(key); const n = 32, a = new Uint8Array(n * n * n * 4), k = new THREE.Color(), h = {};
  for (let b = 0, i = 0; b < n; b++) for (let g = 0; g < n; g++) for (let r = 0; r < n; r++, i += 4) { k.setRGB(r / 31, g / 31, b / 31); k.getHSL(h, THREE.LinearSRGBColorSpace); const q = fn(h.h * 360, h.s, h.l); k.setHSL(((q[0] % 360) + 360) % 360 / 360, clamp01(q[1]), Math.min(.96, clamp01(q[2])), THREE.LinearSRGBColorSpace); a[i] = k.r * 255; a[i + 1] = k.g * 255; a[i + 2] = k.b * 255; a[i + 3] = 255; }
  const t = new THREE.Data3DTexture(a, n, n, n); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true; LUTS.set(key, t); return t;
}
const clamp01 = x => Math.max(0, Math.min(1, x));
export function surfOf(name) { return name.split('_').pop().replace(/\.\d+$/, ''); }
export function slotOf(name) { return name.split('_')[0]; }

// The fighters' own light rig. Every fighter gets a soft light on his front whichever side he stands, and a thin coloured edge left and right in
// screen space, so he stands out from any background in any camera. Shared by all: colours x power. Per fighter: the direction of his front.
export const RIG = { uRimLc: { value: new THREE.Color(0, 0, 0) }, uRimRc: { value: new THREE.Color(0, 0, 0) }, uFillC: { value: new THREE.Color(0, 0, 0) }, uRigK: { value: 1 } };
const RIGS = new WeakMap(); // one per actor, found by an object every material of that actor shares
export function rigOf(o) { let r = o && RIGS.get(o); if (!r) { r = { uFront: { value: new THREE.Vector3(0, .24, .97) }, uLampP: { value: new THREE.Vector3() }, uLampC: { value: new THREE.Color(0, 0, 0) }, uOwnL: { value: new THREE.Color(0, 0, 0) }, uOwnR: { value: new THREE.Color(0, 0, 0) } }; if (o) RIGS.set(o, r); } return r; }
const RIG_F = `
  float rigNv = 1. - saturate(dot(normal, normalize(vViewPosition))), rigAo = 1.;
  #ifdef USE_AOMAP
    rigAo = clamp(ambientOcclusion, 0., 1.);
  #endif
  #ifndef SHELL
  { vec3 A = max(diffuseColor.rgb, vec3(.02)), Ad = material.diffuseContribution * RECIPROCAL_PI;
    reflectedLight.directDiffuse *= mix(1., rigAo, .45); reflectedLight.directSpecular *= mix(1., rigAo, .6);
    reflectedLight.directDiffuse += Ad * uFillC * pow(saturate(dot(normal, uFront) * .7 + .3), 1.5) * rigAo;
    vec3 E = reflectedLight.directDiffuse / A, I = reflectedLight.indirectDiffuse / A; const vec3 LW = vec3(.2126, .7152, .0722);
    reflectedLight.directDiffuse = A * mix(vec3(dot(E, LW)), E, uKeep); reflectedLight.indirectDiffuse = A * mix(vec3(dot(I, LW)), I, uKeep); // how much stage colour lands on the body
    vec3 ld = uLampP + vViewPosition; float l2 = dot(ld, ld); reflectedLight.directDiffuse += Ad * PI * uLampC * (saturate(dot(normal, ld / sqrt(l2 + 1e-5)) * .8 + .2) / (1. + 9. * l2)) * rigAo; } // his own flames or halo
  #endif
  outgoingRim = ((uRimLc + uOwnL) * saturate(dot(normal, vec3(-.859, .420, -.280)) * 1.6 - .15) + (uRimRc + uOwnR) * saturate(dot(normal, vec3(.859, .420, -.280)) * 1.6 - .15)) * smoothstep(.45, .85, rigNv) * rigAo * (.20 + .20 * min(1., dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)) * 4.)) * uRimM * uRigK;
`;
const HEAD_V = `varying vec3 vRest; varying vec3 vRestN; uniform mat4 uRest;\n#ifdef SHELL\nuniform float uShell; uniform float uFurLen; uniform vec3 uSway; uniform vec3 uFace; varying float vFl;\n#endif\n`;
const HEAD_F = `varying vec3 vRest; varying vec3 vRestN; uniform sampler2D uDet; uniform vec4 uDetK; uniform vec3 uFuzz; uniform vec4 uFlash; uniform float uGlow; uniform vec3 uRimC;
uniform vec3 uRimLc, uRimRc, uFillC, uFront, uLampP, uLampC, uOwnL, uOwnR; uniform float uRigK, uKeep, uRimM; vec3 outgoingRim = vec3(0.);
float tri(vec3 p, vec3 w){ return texture2D(uDet, p.zy, 1.2).b * w.x + texture2D(uDet, p.xz, 1.2).b * w.y + texture2D(uDet, p.xy, 1.2).b * w.z; }
vec3 triW(){ vec3 w = pow(abs(vRestN), vec3(5.)); return w / (w.x + w.y + w.z); }
float gDet;
#ifdef RELUT
uniform mediump sampler3D uLut;
#endif
#ifdef SHELL
uniform float uShell;
#endif
`;
// Living fire. Vertex colour is data: r = how far towards a tip, g = place on the rainbow, b = how freely it moves.
export const FIRE = ['#FF2D46', '#FF7A14', '#FFD21E', '#2FDC74', '#1FB4FF', '#5A4DFF', '#B43CFF', '#FF2F9E'];
const NOISE = `float fh(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float fn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(fh(i), fh(i + vec3(1,0,0)), f.x), mix(fh(i + vec3(0,1,0)), fh(i + vec3(1,1,0)), f.x), f.y), mix(mix(fh(i + vec3(0,0,1)), fh(i + vec3(1,0,1)), f.x), mix(fh(i + vec3(0,1,1)), fh(i + vec3(1,1,1)), f.x), f.y), f.z); }\n`;
const PAL = `vec3 pal(float t){ t = fract(t) * 8.; int i = int(t); vec3 a = uPal[i], b = uPal[i == 7 ? 0 : i + 1]; return mix(a, b, smoothstep(.1, .9, fract(t))); }\n`;
// A sheet of fire that always faces the camera, standing in the plane of the head: licks, gaps and a soft edge the solid flames cannot give.
export function flameCard(time, pal) {
  const u = { uT: time, uPal: { value: pal.map(c => new THREE.Color(c)) }, uC: { value: new THREE.Vector3() }, uK: { value: 1 }, uLean: { value: new THREE.Vector2() }, uGlow: { value: 0 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `varying vec2 v; uniform vec3 uC; uniform float uK, uGlow; uniform vec2 uLean; void main(){ v = position.xy; vec2 o = v * uK * (1. + uGlow * .12); float h = max(0., v.y); vec4 c = viewMatrix * vec4(uC, 1.); c.xy += o + uLean * h * h; gl_Position = projectionMatrix * c; }`,
    fragmentShader: 'varying vec2 v; uniform float uT, uGlow; uniform vec3 uPal[8];\n' + NOISE + PAL + `
      void main(){ float y = (v.y + .20) / .92, t = uT * .034; vec2 p = v; float up = max(0., y);
        p.x += (fn(vec3(v.x * 4., v.y * 4.5 - t * 3.2, t * .7)) - .5) * .26 * up + (fn(vec3(v.x * 11., v.y * 9. - t * 5.5, 4.)) - .5) * .11 * up;
        float w = .31 * pow(max(0., 1. - y * .96), .62) * smoothstep(-.06, .22, y) + .002; float x = abs(p.x) / w;
        float n = fn(vec3(p.x * 13., v.y * 5. - t * 5., t)) * .62 + fn(vec3(p.x * 27., v.y * 11. - t * 8., 7. + t)) * .38;
        float f = 1.12 - x * .92 - up * .30 + (n - .5) * (1.0 + up * 1.3); float a = smoothstep(.10, .42, f); if (a < .01) discard; float hot = smoothstep(.45, 1.15, f);
        vec3 c = pal(.20 - .74 * max(0., v.y + .1) + (n - .5) * .34 + p.x * .5); vec3 col = mix(c * c * .9, c * 1.5 + vec3(.25, .18, .10) * (1. - up), hot) * (1. + uGlow * .4); a *= smoothstep(-.02, .12, y);
        gl_FragColor = vec4(col * a, a * .82);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  m.toneMapped = false; const g = new THREE.PlaneGeometry(1.1, 1.15); g.translate(0, .34, 0); const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.renderOrder = 3; q.userData.u = u; return q;
}
function flame(src, rest, opts) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true }); m.name = src.name; m.toneMapped = false; m.side = THREE.DoubleSide;
  const u = m.userData.u = { uRest: { value: rest }, uT: opts.time || { value: 0 }, uSway: opts.sway || { value: new THREE.Vector3() }, uPal: { value: (opts.fire || FIRE).map(c => new THREE.Color(c)) }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uGlow: { value: 0 }, uRimC: { value: new THREE.Color(1, 1, 1) } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = 'varying vec3 vR; varying vec3 vD; varying vec3 vNv; varying vec3 vVw; uniform mat4 uRest; uniform float uT, uGlow; uniform vec3 uSway;\n' + NOISE + s.vertexShader.replace('#include <begin_vertex>', `vR = (uRest * vec4(position, 1.)).xyz; vD = color.rgb; vNv = normalize(normalMatrix * mat3(bindMatrix) * normal);
      float sc = 1. / length(uRest[0].xyz), h = vD.r, fr = vD.b; vec3 q = vec3(vR.x * 9., vR.y * 7. - uT * .11, vR.z * 9.);
      vec3 w = vec3(fn(q) - .5, fn(q + 31.7) - .5, fn(q + 63.1) - .5); float lick = fn(vec3(vD.g * 40., uT * .09, 3.)) - .35;
      vec3 transformed = position + (normal * (w.y * .030 * fr + uGlow * .012 * fr) + vec3(w.x * .17, lick * .11 + uGlow * .05, w.z * .12) * h * h + vec3(uSway.x, uSway.y * .6, uSway.z) * .22 * h * h) * sc;`)
      .replace('#include <project_vertex>', '#include <project_vertex>\n vVw = -mvPosition.xyz;');
    s.fragmentShader = 'varying vec3 vR; varying vec3 vD; varying vec3 vNv; varying vec3 vVw; uniform float uT, uGlow; uniform vec3 uPal[8]; uniform vec4 uFlash;\n' + NOISE + PAL + s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <opaque_fragment>', `
        vec3 q = vec3(vR.x * 13., vR.y * 8. - uT * .13, vR.z * 13.); float n = fn(q) * .65 + fn(q * 2.3 + 9.) * .35, h = vD.r;
        float nv = abs(dot(normalize(vNv), normalize(vVw))); if (nv < (1.05 - n) * .85 * vD.b * smoothstep(.04, .4, h) || (h > .7 && n < (h - .7) * 1.6)) discard;
        float g = vD.g * 2. - 1. + (n - .5) * .22; vec3 c = pal(g), d = pal(g - .10);
        float body = smoothstep(.1, .9, nv); vec3 col = mix(d * d * .8, c, body); float vein = smoothstep(.50, .78, n) * (1. - h * .7);
        col = mix(col, c * 1.35 + vec3(.50, .32, .16), vein * .7); col *= 1.1 + .35 * h + uGlow * .5; outgoingLight = mix(col, uFlash.rgb * 1.6, uFlash.w);
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'flame'; return m;
}
export function makeMaterial(src, rest, opts = {}) {
  const name = src.name, sf = SURF[surfOf(name)] || SURF.canvas; if (sf.flame) return flame(src, rest, opts);
  if (sf.glow) { const m = new THREE.MeshBasicMaterial({ vertexColors: true, color: src.color.clone().multiplyScalar(opts.glow || 2.2) }); m.name = name; m.toneMapped = false; m.userData.glow = true; return m; }
  if (sf.flat) { const m = new THREE.MeshBasicMaterial({ color: 0x010102 }); m.name = name; return m; }
  const tx = opts.maps, phys = sf.coat && !opts.lite, M = phys ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial;
  const m = new M({ color: src.color, roughness: src.roughness, metalness: src.metalness, vertexColors: !tx, envMapIntensity: 1 });
  if (tx) { m.map = tx.c; m.normalMap = tx.n; m.aoMap = m.roughnessMap = m.metalnessMap = tx.o; m.aoMapIntensity = 1.15; m.roughness = m.metalness = 1; m.normalScale.set(opts.bump || 1.2, -(opts.bump || 1.2)); }
  if (phys) { m.clearcoat = sf.coat; m.clearcoatRoughness = surfOf(name) === 'skin' ? .28 : .06; }
  const lit = sf.holo || /^(petal|halo|star)/.test(name); // parts that carry their own colour into dark arenas
  if (lit) { m.emissive.set(0xffffff); m.emissiveIntensity = /^star/.test(name) ? .85 : sf.holo ? .22 : .5; }
  m.name = name; const sn = surfOf(name), skinny = sn === 'flesh' || sn === 'skin';
  const u = m.userData.u = { ...RIG, ...rigOf(opts.sway), uKeep: { value: skinny || slotOf(name) === 'face' ? .45 : .8 }, uRimM: { value: opts.shell != null || sf.fur ? .35 : skinny ? .55 : sn === 'metal' ? 1.2 : sn === 'glass' ? .6 : 1 }, uRest: { value: rest }, uDet: { value: TEX[sf.tex] || white }, uDetK: { value: new THREE.Vector4(sf.k || 1, (sf.bump || 0) * .0011, sf.tint || 0, sf.rk || .12) }, uFuzz: { value: new THREE.Vector3(sf.fuzz || 0, sf.fuzz || 0, sf.fuzz || 0) }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uGlow: { value: 0 }, uRimC: { value: new THREE.Color(1, 1, 1) } };
  if (tx) { u.uDetK.value.y *= .45; u.uDetK.value.z *= .35; u.uDetK.value.w *= .5; if (opts.lut) { u.uLut = { value: opts.lut }; m.defines = Object.assign(m.defines || {}, { RELUT: 1 }); } } // the maps hold the detail; the tiling layer only adds grain up close
  if (opts.shell != null) { u.uShell = { value: opts.shell }; u.uFurLen = { value: opts.furLen }; u.uSway = opts.sway; u.uFace = { value: new THREE.Vector3(...(opts.face || [0, 0, .01])) }; m.defines = Object.assign(m.defines || {}, { SHELL: 1 }); m.alphaToCoverage = true; }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = HEAD_V + s.vertexShader.replace('#include <begin_vertex>', `vRest = (uRest * vec4(position, 1.)).xyz; vRestN = normal;
      vec3 transformed = vec3(position);
      #ifdef SHELL
        vFl = mix(.3, 1., smoothstep(uFace.z * .75, uFace.z * 1.15, length(vRest.xy - uFace.xy) + step(vRest.z, 0.) * 9.)); float sc = vFl / length(uRest[0].xyz); transformed += normal * (uShell * uFurLen * sc) + vec3(uSway.x, uSway.y - .25, uSway.z) * (uShell * uShell * uFurLen * sc * .8);
      #endif`);
    s.fragmentShader = HEAD_F + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        #ifdef RELUT
          { vec3 q = pow(clamp(diffuseColor.rgb, 0., 1.), vec3(1. / 2.2)); q = texture(uLut, q * (31. / 32.) + .5 / 32.).rgb; diffuseColor.rgb = pow(q, vec3(2.2)); }
        #endif
        vec3 dw = triW(); gDet = tri(vRest * uDetK.x, dw) - .5; diffuseColor.rgb *= 1. + gDet * uDetK.z * 1.6;
        #ifdef SHELL
          vec3 fp = vRest * 62.; float strand = tri(fp * .11, dw) * .0; 
          vec3 q = abs(dw.x) > .6 ? vec3(vRest.zy, 1.) : (dw.y > .6 ? vec3(vRest.xz, 2.) : vec3(vRest.xy, 3.)); vec2 g = q.xy * 330.; vec2 id = floor(g); vec2 f = fract(g) - .5;
          float rnd = fract(sin(dot(id + q.z * 17., vec2(12.9898, 78.233))) * 43758.5453); f += (vec2(fract(rnd * 17.3), fract(rnd * 91.7)) - .5) * .4; float clump = tri(vRest * 3.1, dw);
          float len = .45 + .55 * rnd - (.5 - clump) * .5; float fw = clamp(length(fwidth(g)), .15, 1.2), hair = uShell > len ? 0. : smoothstep(.0, fw, .60 * (1. - .7 * uShell / max(len, .01)) - length(f) + fw * .5); hair = mix(hair, max(0., 1. - uShell / .85), smoothstep(.55, 1.1, fw)); if (hair < .06) discard; diffuseColor.a = hair;
          diffuseColor.rgb *= mix(.76, 1.24, clamp(uShell / max(len, .1), 0., 1.)) * (.86 + .28 * rnd) * (1. + (tri(vRest * vec3(7., 1.5, 7.), dw) - .5) * .34);
        #endif
        #ifdef USE_HOLO
        #endif`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness;
        #ifdef USE_ROUGHNESSMAP
          roughnessFactor *= texture2D(roughnessMap, vRoughnessMapUv).g;
        #endif
        roughnessFactor = clamp(roughnessFactor - gDet * uDetK.w * 1.4, .04, 1.);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        #ifndef SHELL
        { float h = gDet * uDetK.y * 2.; vec2 dh = vec2(dFdx(h), dFdy(h)); vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); vec3 R1 = cross(sy, normal), R2 = cross(normal, sx); float det = dot(sx, R1); float fade = clamp(1.4 - length(fwidth(vRest)) * uDetK.x * 46., 0., 1.);
          vec3 gr = sign(det) * (dh.x * R1 + dh.y * R2) * fade; normal = normalize(abs(det) * normal - gr); }
        #endif`)
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + RIG_F)
      .replace('#include <opaque_fragment>', `{ outgoingLight += outgoingRim; float nv = 1. - saturate(dot(normal, normalize(vViewPosition))); outgoingLight += diffuseColor.rgb * uFuzz * pow(nv, 2.5) * (reflectedLight.indirectDiffuse / max(diffuseColor.rgb, vec3(.02)) * .9 + .05);
          outgoingLight += uRimC * pow(nv, 3.5) * uGlow; outgoingLight = mix(outgoingLight, uFlash.rgb * 1.15, uFlash.w * (.15 + .85 * nv * nv)); }
        #include <opaque_fragment>`);
    if (lit) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb;');
  };
  m.customProgramCacheKey = () => 'f' + (opts.shell != null ? 's' : '') + (lit ? 'h' : '') + (phys ? 'p' : '') + (tx ? 'm' : '') + (tx && opts.lut ? 'l' : '');
  return m;
}
