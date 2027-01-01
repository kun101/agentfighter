// Surface library. A model's material name is "<slot>_<surface>": the slot says what a skin may recolour, the surface picks the look below.
// Detail is projected from the rest pose along three axes, so models need no texture coordinates and the weave never swims when a limb bends.
import * as THREE from 'three';
import { data, texture } from './assets.js';

export const SURF = {
  wool: { tex: 'wool', k: 5.5, bump: 1.5, tint: .5, fuzz: .5 }, knit: { tex: 'knit', k: 7, bump: 2.0, tint: .6, fuzz: .45 }, canvas: { tex: 'canvas', k: 6.5, bump: 1., tint: .5, fuzz: .22 }, jersey: { tex: 'canvas', k: 11, bump: .5, tint: .25, fuzz: .28 },
  linen: { tex: 'linen', k: 7, bump: 1.4, tint: .5, fuzz: .3 }, gi: { tex: 'rice', k: 9, bump: 1.5, tint: .32, fuzz: .3 }, satin: { tex: 'canvas', k: 14, bump: .3, tint: .12, fuzz: .5 },
  leather: { tex: 'leather', k: 5, bump: 1.3, tint: .35, rk: .35 }, rubber: { tex: 'leather', k: 9, bump: .35, tint: .1, rk: .15 }, metal: { tex: 'scuff', k: 3, bump: .25, tint: .18, rk: .5 }, enamel: { tex: 'scuff', k: 3, bump: .12, tint: .12, rk: .35, coat: 1 },
  glass: { tex: null, coat: 1 }, skin: { tex: 'leather', k: 7, bump: 1.1, tint: .3, rk: .5, coat: .25 }, rope: { tex: 'linen', k: 10, bump: 1.6, tint: .5, fuzz: .2 }, plush: { tex: 'wool', k: 9, bump: 1.2, tint: .4, fuzz: .8 },
  fur: { tex: 'wool', k: 8, bump: .6, tint: .3, fuzz: .6, fur: 1 }, paper: { tex: 'linen', k: 4, bump: .3, tint: .1, fuzz: .1 }, glow: { glow: 1 }, void: { flat: 1 }, crystal: { tex: null, coat: 1, holo: 1 },
};
const TEX = {}; let white;
export async function loadDetail() {
  const d = await data('detail'); white = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); white.needsUpdate = true;
  await Promise.all(Object.keys(d).map(async k => { TEX[k] = await texture(d[k], 'image/jpeg', { repeat: true, aniso: 2 }); }));
}
export function surfOf(name) { return name.split('_').pop().replace(/\.\d+$/, ''); }
export function slotOf(name) { return name.split('_')[0]; }

const HEAD_V = `varying vec3 vRest; varying vec3 vRestN; uniform mat4 uRest;\n#ifdef SHELL\nuniform float uShell; uniform float uFurLen; uniform vec3 uSway; uniform vec3 uFace; varying float vFl;\n#endif\n`;
const HEAD_F = `varying vec3 vRest; varying vec3 vRestN; uniform sampler2D uDet; uniform vec4 uDetK; uniform vec3 uFuzz; uniform vec4 uFlash; uniform float uGlow; uniform vec3 uRimC;
float tri(vec3 p, vec3 w){ return texture2D(uDet, p.zy).b * w.x + texture2D(uDet, p.xz).b * w.y + texture2D(uDet, p.xy).b * w.z; }
vec3 triW(){ vec3 w = pow(abs(vRestN), vec3(5.)); return w / (w.x + w.y + w.z); }
float gDet;
#ifdef SHELL
uniform float uShell;
#endif
`;
export function makeMaterial(src, rest, opts = {}) {
  const name = src.name, sf = SURF[surfOf(name)] || SURF.canvas;
  if (sf.glow) { const m = new THREE.MeshBasicMaterial({ vertexColors: true, color: src.color.clone().multiplyScalar(opts.glow || 2.2) }); m.name = name; m.toneMapped = false; m.userData.glow = true; return m; }
  if (sf.flat) { const m = new THREE.MeshBasicMaterial({ color: 0x010102 }); m.name = name; return m; }
  const phys = sf.coat && !opts.lite, M = phys ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial;
  const m = new M({ color: src.color, roughness: src.roughness, metalness: src.metalness, vertexColors: true, envMapIntensity: 1 });
  if (phys) { m.clearcoat = sf.coat; m.clearcoatRoughness = surfOf(name) === 'skin' ? .28 : .06; }
  const lit = sf.holo || /^(petal|halo)/.test(name); // parts that carry their own colour into dark arenas
  if (lit) { m.emissive.set(0xffffff); m.emissiveIntensity = sf.holo ? .22 : .5; }
  m.name = name;
  const u = m.userData.u = { uRest: { value: rest }, uDet: { value: TEX[sf.tex] || white }, uDetK: { value: new THREE.Vector4(sf.k || 1, (sf.bump || 0) * .0016, sf.tint || 0, sf.rk || .12) }, uFuzz: { value: new THREE.Vector3(sf.fuzz || 0, sf.fuzz || 0, sf.fuzz || 0) }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uGlow: { value: 0 }, uRimC: { value: new THREE.Color(1, 1, 1) } };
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
        vec3 dw = triW(); gDet = tri(vRest * uDetK.x, dw) - .5; diffuseColor.rgb *= 1. + gDet * uDetK.z * 1.6;
        #ifdef SHELL
          vec3 fp = vRest * 62.; float strand = tri(fp * .11, dw) * .0; 
          vec3 q = abs(dw.x) > .6 ? vec3(vRest.zy, 1.) : (dw.y > .6 ? vec3(vRest.xz, 2.) : vec3(vRest.xy, 3.)); vec2 g = q.xy * 330.; vec2 id = floor(g); vec2 f = fract(g) - .5;
          float rnd = fract(sin(dot(id + q.z * 17., vec2(12.9898, 78.233))) * 43758.5453); f += (vec2(fract(rnd * 17.3), fract(rnd * 91.7)) - .5) * .4; float clump = tri(vRest * 3.1, dw);
          float len = .45 + .55 * rnd - (.5 - clump) * .5; float fw = clamp(length(fwidth(g)), .15, 1.2), hair = uShell > len ? 0. : smoothstep(.0, fw, .60 * (1. - .7 * uShell / max(len, .01)) - length(f) + fw * .5); hair = mix(hair, max(0., 1. - uShell / .85), smoothstep(.55, 1.1, fw)); if (hair < .06) discard; diffuseColor.a = hair;
          diffuseColor.rgb *= mix(.76, 1.24, clamp(uShell / max(len, .1), 0., 1.)) * (.86 + .28 * rnd);
        #endif
        #ifdef USE_HOLO
        #endif`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = clamp(roughness - gDet * uDetK.w * 1.4, .04, 1.);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        #ifndef SHELL
        { float h = gDet * uDetK.y * 2.; vec2 dh = vec2(dFdx(h), dFdy(h)); vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); vec3 R1 = cross(sy, normal), R2 = cross(normal, sx); float det = dot(sx, R1); float fade = clamp(1.4 - length(fwidth(vRest)) * uDetK.x * 46., 0., 1.);
          vec3 gr = sign(det) * (dh.x * R1 + dh.y * R2) * fade; normal = normalize(abs(det) * normal - gr); }
        #endif`)
      .replace('#include <opaque_fragment>', `{ float nv = 1. - saturate(dot(normal, normalize(vViewPosition))); outgoingLight += diffuseColor.rgb * uFuzz * pow(nv, 2.5) * (reflectedLight.indirectDiffuse / max(diffuseColor.rgb, vec3(.02)) * .9 + .05);
          outgoingLight += uRimC * pow(nv, 3.5) * uGlow; outgoingLight = mix(outgoingLight, uFlash.rgb * 1.6, uFlash.w * (.35 + .65 * nv)); }
        #include <opaque_fragment>`);
    if (lit) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb;');
  };
  m.customProgramCacheKey = () => 'f' + (opts.shell != null ? 's' : '') + (lit ? 'h' : '') + (phys ? 'p' : '');
  return m;
}
