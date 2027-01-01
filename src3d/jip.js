// Jipity's living light: every line in her armour breathes, runs brighter when she strikes or has power, stutters when she is hit and dies with her; her palms carry a soft halo;
// light shines through the torn silk, and her hair is seen from both sides. Only looks; nothing here touches the rules.
import * as THREE from 'three';
const V3 = THREE.Vector3, calm = typeof REDUCED_MOTION !== 'undefined' && REDUCED_MOTION, n = new V3(), p = new V3(), e = new V3(); let dot = null;
function halo() { if (dot) return dot; const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(.18, 'rgba(160,255,214,.45)'); g.addColorStop(.5, 'rgba(40,220,150,.12)'); g.addColorStop(1, 'rgba(0,120,80,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); dot = new THREE.CanvasTexture(c); dot.colorSpace = THREE.SRGBColorSpace; return dot; }
const THROUGH = `#if NUM_DIR_LIGHTS > 0
  { outgoingLight -= outgoingRim * (gl_FrontFacing ? .35 : .8); vec3 t = vec3(0.); for (int i = 0; i < NUM_DIR_LIGHTS; i++) t += directionalLights[i].color * saturate(dot(-normal, directionalLights[i].direction)); outgoingLight += diffuseColor.rgb * (vec3(.75, 1.15, 1.) * t * .16 + (gl_FrontFacing ? vec3(0.) : vec3(.5, 1.0, .85) * .32)); }
#endif
#include <opaque_fragment>`;
// the locks are flat strips: shaded by the round of the head instead of each strip for itself, they read as one body of hair
function round(g) { const P = g.attributes.position, N = g.attributes.normal; if (g.userData.round || !P || !N) return; g.userData.round = 1; for (let i = 0; i < P.count; i++) { if (P.getX(i) > .045) continue; p.fromBufferAttribute(P, i); n.fromBufferAttribute(N, i); e.set(p.x, p.y < 1.555 ? (p.y - 1.555) * .25 : p.y - 1.555, p.z - .045).normalize(); if (e.dot(n) < 0) n.negate(); n.lerp(e, .72).normalize(); N.setXYZ(i, n.x, n.y, n.z); } N.needsUpdate = true; }
export function jip(a) {
  const J = a.jip = { k: 1, t: 0, glow: [], halo: [] };
  for (const o of a.meshes) { const m = o.material, s = m.name || '';
    if (/^face_(hair|lash_hair)$|^skirt_satin/.test(s)) { m.side = THREE.DoubleSide; m.needsUpdate = true; }
    else if (/^(main|dark|trim|gear)_/.test(s)) { m.side = THREE.DoubleSide; m.shadowSide = THREE.BackSide; m.needsUpdate = true; } // armour plates are open below: seen from under, they show their inside
    if (/^face_hair$/.test(s)) round(o.geometry);
    if (/^face_flesh/.test(s) && m.onBeforeCompile) { const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (q, r) => { old.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('outgoingLight += outgoingRim;', 'outgoingRim *= 1. - .85 * smoothstep(.112, .130, vRest.z) * smoothstep(.046, .030, abs(vRest.x)); outgoingLight += outgoingRim;'); }; m.customProgramCacheKey = () => key.call(m) + 'jip'; m.needsUpdate = true; } // no coloured edge light inside nostrils and lips
    if (/^line_glow/.test(s) && m.color) J.glow.push([m, m.color.clone()]);
    if (/^skirt_satin/.test(s) && m.userData.u) { const old = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (q, r) => { old.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('#include <opaque_fragment>', THROUGH); }; m.customProgramCacheKey = () => key.call(m) + 'jip'; m.needsUpdate = true; }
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
