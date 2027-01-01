// Jipity's living light: every line in her armour breathes, runs brighter when she strikes or has power, stutters when she is hit and dies with her; her palms carry a soft halo;
// light shines through the torn silk, and her hair is seen from both sides. Only looks; nothing here touches the rules.
import * as THREE from 'three';
const V3 = THREE.Vector3, calm = typeof REDUCED_MOTION !== 'undefined' && REDUCED_MOTION, n = new V3(), p = new V3(), e = new V3(); let dot = null;
function halo() { if (dot) return dot; const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(.18, 'rgba(160,255,214,.45)'); g.addColorStop(.5, 'rgba(40,220,150,.12)'); g.addColorStop(1, 'rgba(0,120,80,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); dot = new THREE.CanvasTexture(c); dot.colorSpace = THREE.SRGBColorSpace; return dot; }
const THROUGH = `#if NUM_DIR_LIGHTS > 0
  { outgoingLight -= outgoingRim; vec3 t = vec3(0.); for (int i = 0; i < NUM_DIR_LIGHTS; i++) t += directionalLights[i].color * saturate(dot(-normal, directionalLights[i].direction)); outgoingLight += diffuseColor.rgb * (vec3(.75, 1.15, 1.) * t * .09 + (gl_FrontFacing ? vec3(0.) : vec3(.5, 1.0, .85) * .20)); }
  { float jl = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)), jc = .015 + 1.3 * max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)); outgoingLight *= min(1., jc / max(jl, 1e-4)); }
#endif
#include <opaque_fragment>`;
const wrap = (m, fn) => { const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (q, r) => { old.call(m, q, r); q.fragmentShader = fn(q.fragmentShader); }; m.customProgramCacheKey = () => key.call(m) + 'jip' + m.name; m.needsUpdate = true; };
// single hairs, finer than any texture: streaks across the fall of the hair, and a sheen that runs round the head as on real strands. jC: where a point lies across the strands
const HAIR0 = `float jW = smoothstep(.056, .036, vRest.x), jC = mix(vRest.x, vRest.z, smoothstep(-.060, -.015, vRest.z)) + .0012 * sin(vRest.y * 31.), jF = fwidth(jC), jS = .5;
  { float a = jC * 620. + .6 * sin(vRest.y * 23.), b = jC * 2100. + .9 * sin(vRest.y * 41.); jS = .58 * mix(.5, jn(a), clamp(1.6 - jF * 620., 0., 1.)) + .42 * mix(.5, jn(b), clamp(1.6 - jF * 2100., 0., 1.)); diffuseColor.rgb *= mix(1., .58 + .84 * jS, jW); diffuseColor.rgb = min(vec3(.95), diffuseColor.rgb * (1. + .5 * jW * smoothstep(.10, .34, diffuseColor.g)) * (1. - .50 * jW * smoothstep(.76, .88, jn(jC * 260. + 1.1 * sin(vRest.y * 19.))))); }`, HAIR1 = `{ vec3 N = normal, V = normalize(vViewPosition), sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), R1 = cross(sy, N), R2 = cross(N, sx), g = (dFdx(jC) * R1 + dFdy(jC) * R2) * sign(dot(sx, R1)), T = cross(N, g); T /= max(length(T), 1e-7); vec3 sp = vec3(0.);
  #if NUM_DIR_LIGHTS > 0
  for (int i = 0; i < NUM_DIR_LIGHTS; i++) { vec3 L = directionalLights[i].direction; float th = dot(T, normalize(L + V)) + (jS - .5) * .30; sp += directionalLights[i].color * pow(max(0., 1. - th * th), 70.) * smoothstep(-.1, .5, dot(N, L)); }
  #endif
  outgoingLight += sp * jW * (.006 + diffuseColor.rgb * .46) - outgoingRim * .55; outgoingLight *= mix(1., mix(.42, 1., smoothstep(.02, .26, diffuseColor.g)), jW); }
#include <opaque_fragment>`, JN = 'float jh(float x) { return fract(sin(x * 127.1) * 43758.5453); } float jn(float x) { float i = floor(x), f = fract(x); return mix(jh(i), jh(i + 1.), f * f * (3. - 2. * f)); }\n';
// the locks are flat strips: shaded by the round of the head instead of each strip for itself, they read as one body of hair
function round(g, M) { const P = g.attributes.position, N = g.attributes.normal; if (g.userData.round || !P || !N) return; g.userData.round = 1; for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i).applyMatrix4(M); if (p.x > .045) continue; n.fromBufferAttribute(N, i); e.set(p.x, p.y < 1.555 ? (p.y - 1.555) * .25 : p.y - 1.555, p.z - .045).normalize(); if (e.dot(n) < 0) e.negate(); n.lerp(e, .55).normalize(); N.setXYZ(i, n.x, n.y, n.z); } N.needsUpdate = true; }
export function jip(a) {
  const J = a.jip = { k: 1, t: 0, glow: [], halo: [] };
  for (const o of a.meshes) { const m = o.material, s = m.name || '';
    if (/^face_(hair|lash_hair)$|^skirt_satin/.test(s)) { m.side = THREE.DoubleSide; if (/^face_hair/.test(s)) m.shadowSide = THREE.BackSide; m.needsUpdate = true; }
    else if (/^(main|dark|trim|gear)_/.test(s)) { m.side = THREE.DoubleSide; m.shadowSide = THREE.BackSide; m.needsUpdate = true; } // armour plates are open below: seen from under, they show their inside
    if (/^face_hair$/.test(s)) { round(o.geometry, m.userData.u.uRest.value); wrap(m, f => JN + f.replace('diffuseColor.rgb *= 1. + gDet * uDetK.z * 1.6;', '$&' + HAIR0).replace('#include <opaque_fragment>', HAIR1)); }
    if (/^face_eye/.test(s)) wrap(m, f => f.replace('{ outgoingLight -= outgoingRim * .7;', '{ outgoingLight = clamp(outgoingLight - outgoingRim, vec3(0.), diffuseColor.rgb * 1.5 + .012); outgoingLight += diffuseColor.rgb * gIris * .34; outgoingLight += .8 * gIris * gLidAO * smoothstep(.962, .974, dot(reflect(-normalize(vViewPosition), normal), normalize(vec3(-.42, .55, .72)))); { float jy = dot(outgoingLight, vec3(.2126, .7152, .0722)); outgoingLight = mix(mix(outgoingLight, vec3(1.04, 1., .97) * jy, .8) * min(1., .22 / max(jy, 1e-4)), outgoingLight, gIris); }')); // her irises carry a little light of their own; the white never glares in the blue light from behind
    if (/^face_glass/.test(s)) wrap(m, f => f.replace('#include <opaque_fragment>', '{ outgoingLight = max(vec3(0.), outgoingLight - outgoingRim); float jy = dot(outgoingLight, vec3(.2126, .7152, .0722)), jd = dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)); outgoingLight = mix(outgoingLight, diffuseColor.rgb / max(jd, 1e-3) * jy, .85) * min(1., (.02 + jd) / max(jy, 1e-4)); }\n#include <opaque_fragment>')); // the moist edge of the lids: no blue glare from the light behind
    if (/^gear_/.test(s)) wrap(m, f => f.replace('#include <opaque_fragment>', 'outgoingLight -= outgoingRim;\n{ float jl = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)), jc = .035 + 2.6 * max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)); outgoingLight *= min(1., jc / max(jl, 1e-4)); }\n#include <opaque_fragment>')); // leather and cloth stay dark at the edge
    if (/^(main|trim)_/.test(s)) wrap(m, f => f.replace('#include <opaque_fragment>', `outgoingLight += reflectedLight.indirectSpecular * ${/^trim/.test(s) ? '.9' : '.5'};
#ifdef USE_CLEARCOAT
outgoingLight += clearcoatSpecularIndirect * .7;
#endif
#include <opaque_fragment>`)); // polished plates: the room runs over every curve
    if (/^face_flesh/.test(s) && m.onBeforeCompile) { const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (q, r) => { old.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('outgoingLight += outgoingRim;', 'outgoingRim *= 1. - .85 * smoothstep(.112, .130, vRest.z) * smoothstep(.046, .030, abs(vRest.x)); outgoingLight = outgoingLight * vec3(1.38, 1.25, 1.13) + outgoingRim;'); }; m.customProgramCacheKey = () => key.call(m) + 'jip' + m.name; m.needsUpdate = true; } // no coloured edge light inside nostrils and lips
    if (/^line_glow/.test(s) && m.color) J.glow.push([m, m.color.clone()]);
    if (/^skirt_satin/.test(s) && m.userData.u) { const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (q, r) => { old.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('#include <opaque_fragment>', THROUGH); }; m.customProgramCacheKey = () => key.call(m) + 'jip' + m.name; m.needsUpdate = true; }
  }
  const S = window.SKIN && window.SKIN[a.def.skin], tint = new THREE.Color('#7CFFCB'); if (S && S.fn) { const h = {}; tint.getHSL(h, THREE.SRGBColorSpace); const r = S.fn(h.h * 360, h.s, h.l, a.id); tint.setHSL(((r[0] % 360) + 360) % 360 / 360, Math.min(1, Math.max(0, r[1])), Math.min(.85, Math.max(.4, r[2])), THREE.SRGBColorSpace); }
  for (const s of ['L', 'R']) { const h = a.bones['hand' + s], f = a.bones['f10' + s], g = a.bones['f40' + s]; if (!h || !f || !g) continue; const m = new THREE.SpriteMaterial({ map: halo(), color: tint, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }), q = new THREE.Sprite(m); q.scale.setScalar(.17); q.visible = false; a.root.add(q); J.halo.push({ q, h, f, g, s: s === 'L' ? 1 : -1 }); a.mats.push(m); }
}
// f: the fighter in a fight (only read), or nothing in the menus
export function jipStep(a, f, c) {
  a.bones.head && a.bones.head.scale.setScalar(1.06); // her head a touch larger, as in the picture
  const J = a.jip, dt = Math.min(4, c.cdt == null ? c.dt || 0 : c.cdt), m = f && f.move, ko = c.expr === 'ko' || f && f.koed; J.t += dt;
  const hit = c.expr === 'hurt' || c.hurt, up = Math.min(1, (a.glow || 0) + (c.strike ? .35 : 0) + (f && (f.state === 'superlock' || f.state === 'attack' && m && m.super) ? .8 : 0)), br = calm ? 1 : .92 + .10 * Math.sin(J.t * .05) + .05 * Math.sin(J.t * .137), want = (ko ? .06 : .95 + .75 * up) * (hit ? .35 + .65 * (Math.sin(J.t * 1.9) * Math.sin(J.t * .7 + 1) > -.1) : 1);
  J.k += (want - J.k) * (c.reset ? 1 : 1 - Math.pow(.84, dt)); for (const [q, base] of J.glow) q.color.copy(base).multiplyScalar(J.k * br);
  for (const o of J.halo) { // only while the palm is open towards the eye
    o.h.getWorldPosition(p); o.f.getWorldPosition(n).sub(p); o.g.getWorldPosition(e).sub(p); const mid = n.clone().add(e).multiplyScalar(.5), w = n.cross(e).normalize().multiplyScalar(o.s * (a.root.matrixWorld.determinant() < 0 ? -1 : 1)); p.addScaledVector(mid, .62).addScaledVector(w, .035); const open = THREE.MathUtils.smoothstep(w.z, .15, .7); o.q.visible = open > .01 && a.root.visible !== false; if (!o.q.visible) continue;
    a.root.worldToLocal(p); o.q.position.copy(p); o.q.material.opacity = Math.min(1, .55 * J.k * br) * open; o.q.scale.setScalar(.15 + .05 * up); }
}
