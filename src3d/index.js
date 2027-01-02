// Tech Fighter 3D: owns the WebGL canvas under the 2D overlay and mirrors whatever the fight or menu is doing into a lit 3D scene.
// 100 game units = 1 metre, and the plane the fighters move in (z = 0) lines up with the 2D overlay to the pixel.
import * as THREE from 'three';
import { Actor3D, model, fit, keep, modelReady, remap, warm } from './actor.js';
import { loadDetail, makeMaterial, RIG, rigOf } from './materials.js';
import { data, gpu, hasData } from './assets.js';
import { Stage3D, LOOK, envScene, FLOOR_U, FLOOR_V, FLOOR_P, FLOOR_F } from './stage.js';
import { Post } from './post.js';
import { VFX, Trails } from './vfx.js';
import { Shots } from './shots.js';
import { meter } from './meter.js';

const clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), DIST = 9.2;
const G3 = { ok: false, tier: 2, px: 1 }; window.G3 = G3;
let R, canvas, post, scene, cam, key, vfx, trails, thrown, stage, stageKey, envs = new Map(), pm, floor, shadow, refl, detail, fightActors = [], fightScene = null, tFrame = 0, menu = null, vrest = 0, gauge = null, touch = false, flat = null;

G3.init = function (cv, lite) {
  canvas = cv;
  try { R = new THREE.WebGLRenderer({ canvas, antialias: false /* every level draws into its own smoothed picture first */, alpha: false, powerPreference: 'high-performance', stencil: false }); } catch (e) { return false; }
  if (!R.capabilities.isWebGL2) return false;
  gpu.R = R; gpu.draw = R.render; if (/[?&]perf=1/.test(location.search)) gauge = G3.gauge = meter(G3, R);
  touch = !!lite; fit(touch);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.setClearColor(0x07060c, 1); R.info.autoReset = !gauge;
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); G3.lost = true; }); canvas.addEventListener('webglcontextrestored', restored);
  pm = new THREE.PMREMGenerator(R); scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(30, 1, .1, 200); // never parented: three strips mirroring from a camera it updates itself
  key = new THREE.DirectionalLight(0xffffff, 3); key.castShadow = true; key.shadow.mapSize.set(lite ? 1024 : 2048, lite ? 1024 : 2048); Object.assign(key.shadow.camera, { left: -4.6, right: 4.6, top: 4.2, bottom: -2.2, near: 1, far: 22 }); key.shadow.bias = -.0004; key.shadow.normalBias = .02; key.shadow.radius = lite ? 3 : 4; scene.add(key, key.target);
  try { R.shadowMap.render([key], scene, cam); const m = key.shadow.map; m.texture.format = THREE.RedFormat; m.dispose(); } catch (e) { console.warn('[3D] shadow', e); } // three.js keeps a colour picture beside the depth one that nobody reads: one byte a pixel is enough for it, not four
  vfx = new VFX(scene, R); trails = new Trails(scene, vfx); thrown = new Shots(scene); post = new Post(R); G3.tier = lite ? 1 : 2;
  floor = new THREE.Mesh(PLANE, floorMat()); floor.receiveShadow = true; floor.renderOrder = -5; scene.add(floor);
  detail = loadDetail().catch(e => console.error('[3D] detail', e)); G3.ok = true; return true;
};
// what was baked on the graphics chip (room light, mirrors, the portrait studio) is gone after a loss: bake it again on next use
function restored() { G3.lost = false; envs.clear(); pm.dispose(); pm = new THREE.PMREMGenerator(R); refl = null; studio = null; vfx.bake(R); remap(true); const k = stageKey; stageKey = null; if (k) setStage(k); } // the pictures themselves are read again from the strings they came in
// room light of the last arenas stays, older ones are given back
function envOf(k) { const t = envs.get(k) || pm.fromScene(envScene(k), .03); envs.delete(k); envs.set(k, t); for (const [o, q] of envs) if (envs.size > (touch ? 2 : 3)) { q.dispose(); envs.delete(o); } return t.texture; }
// what stands on or near the floor darkens it: a few balls per fighter (ankles, toes and hips; then chest and head, which phones leave out)
const CON = Array.from({ length: 14 }, () => new THREE.Vector4()), BALLS = [['footL', .12], ['footR', .12], ['toeL', .11], ['toeR', .11], ['hips', .26], ['chest', .24], ['head', .15]], cv = new THREE.Vector3();
function contact() {
  floor.material.userData.u.uConN.value = G3.tier > 1 ? 14 : 10;
  for (let i = 0; i < 2; i++) { const a = fightActors[i], on = a && a.ready && a.root.visible, k = on ? Math.abs(a.body.scale.y) : 1;
    BALLS.forEach(([b, r], j) => { const q = CON[j < 5 ? i * 5 + j : 5 + i * 2 + j], o = on && a.bones[b]; if (!o) { q.w = 0; return; } cv.setFromMatrixPosition(o.matrixWorld); q.set(cv.x, Math.max(cv.y, .05), cv.z, r * k); }); }
}
function floorMat() {
  const u = { uRef: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uGloss: { value: 0 }, uFade: { value: new THREE.Color() }, uDim: { value: 1 }, uBaked: { value: 0 }, uGmap: { value: null }, uGproj: { value: new THREE.Matrix4() }, uGoff: { value: 0 }, uGgain: { value: 1 }, uGsat: { value: 1 }, uGk: { value: 1 }, uCon: { value: CON }, uConN: { value: 14 }, ...FLOOR_U }, m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, metalness: 0, envMapIntensity: .5 }); m.userData.u = u;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); const kit = !!m.defines.FKIT; // a split floor: sharp stone, paint and water over a baked picture of light (see stage.js)
    s.vertexShader = 'varying vec3 vWp;\n' + (kit ? FLOOR_V[0] : '') + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz;' + (kit ? FLOOR_V[1] : ''));
    s.fragmentShader = 'varying vec3 vWp; uniform sampler2D uRef; uniform vec2 uRes; uniform float uGloss, uDim, uBaked; uniform vec3 uFade; uniform sampler2D uGmap; uniform mat4 uGproj; uniform float uGoff, uGgain, uGsat, uGk; uniform vec4 uCon[14]; uniform int uConN;\n' + (kit ? FLOOR_P : '') + s.fragmentShader.replace('#include <opaque_fragment>', `
      { vec3 base = diffuseColor.rgb; float sh = 1.; if (uBaked > .5) { vec4 q = uGproj * vec4(vWp.x - uGoff, vWp.yz, 1.); vec3 t = texture2D(uGmap, clamp(vec2(1. - abs(1. - abs(q.x / q.w * .5 + .5)), q.y / q.w * .5 + .5), .001, .998)).rgb; t = (t * t * (t * .305306011 + .682171111) + t * .012522878) * uGgain * uGk; base = mix(vec3(dot(t, vec3(.3, .59, .11))), t, uGsat); }
        float W = 0.; vec2 fn = vec2(0.);${kit ? FLOOR_F : ''}
        float oc = 1.; for (int i = 0; i < 14; i++) { if (i >= uConN) break; vec3 d = uCon[i].xyz - vWp; float q = dot(d, d) + 1e-5; oc *= 1. - clamp(uCon[i].w * uCon[i].w * max(d.y, 0.) / (q * sqrt(q)), 0., 1.) * .88; }
        #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
          sh = getShadowMask();
        #endif
        if (uBaked > .5) outgoingLight = base * 1.15 * mix(vec3(.30, .31, .38), vec3(1.), sh);
        outgoingLight *= mix(vec3(.10, .10, .14), vec3(1.), oc);
        #if defined( FKIT ) && NUM_POINT_LIGHTS > 0
        { vec3 hl = vec3(0.);
          #pragma unroll_loop_start
          for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) { { vec3 dv = pointLights[ i ].position + vViewPosition; hl += pointLights[ i ].color / (1. + 4. * dot(dv, dv)); } }
          #pragma unroll_loop_end
          outgoingLight += alb * hl * .3; }   // hits and projectiles light the ground
        #endif
        vec2 uv = gl_FragCoord.xy / uRes; float fr = .25 + .75 * pow(1. - saturate(dot(normalize(vViewPosition), normal)), 3.);
        #ifdef FKIT
        float F = .02 + .98 * pow(1. - saturate(dot(normalize(vViewPosition), normal)), 5.); F *= smoothstep(.1, .75, W); outgoingLight *= 1. - F;
        if (uGloss > .01) { vec3 r = vec3(0.); vec2 tp = vec2(9. / uRes.y) * vec2(.6, mix(2.4, .8, W)) * mix(1.5, .25, W), ru = vec2(1. - uv.x, uv.y) + fn * vec2(.05, .09); float ld = mix(5., .6, W); for (int i = 0; i < 4; i++) r += textureLod(uRef, ru + vec2(i < 2 ? -.5 : .5, i == 1 || i == 2 ? -.5 : .5) * tp, ld).rgb; outgoingLight += min(r * .25, vec3(6.)) * F * mix(.45, 1., oc); }
        else outgoingLight += uFade * F * .8;
        #else
        if (uGloss > .01) { vec3 r = vec3(0.); float ld = mix(4.2, 1.8, uGloss); vec2 tp = vec2(1. / uRes.y * 9.) * vec2(.6, 1.6); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -.5 : .5, i == 1 || i == 2 ? -.5 : .5); r += textureLod(uRef, vec2(1. - uv.x, uv.y) + o * tp, ld).rgb; } outgoingLight += r * .25 * uGloss * fr * .9 * mix(.5, 1., oc); }
        #endif
        float e = uBaked > .5 ? 0. : smoothstep(6., 16., -vWp.z); outgoingLight = mix(outgoingLight, uFade, e) * uDim; }
      #include <opaque_fragment>`).replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>');
  };
  return m;
}
const PLANE = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
// gives the floor a stage's own geometry and pictures, or (without f) the plain sheet back
function floorKit(f) {
  const m = floor.material; floor.geometry = f ? f.geo : PLANE; floor.scale.set(f ? 1 : 60, 1, f ? 1 : 60); floor.position.z = f ? 0 : -24; if (f) f.set(m.userData.u); m.defines = f ? Object.assign({ FKIT: 1, STANDARD: '' }, f.b && { TILEB: 1 }, G3.tier > 0 && { LIVELY: 1 }) : { STANDARD: '' }; m.needsUpdate = true;
}
// phones keep light in 4 bytes a pixel and not in 8: half the memory and half the traffic of the biggest pictures of all. The film grain hides the coarser steps
const TENBIT = { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat }, SMALL = () => R.extensions.has('EXT_color_buffer_float');
G3.size = function (w, h) { G3.w = Math.max(2, w | 0); G3.h = Math.max(2, h | 0); R.setPixelRatio(1); R.setSize(G3.w, G3.h, false); if (flat) { flat.dispose(); flat = null; } if (G3.tier > 0) { post.size(G3.w, G3.h, G3.tier > 1 ? 4 : 2); if (G3.tier < 2 && SMALL()) for (const t of [post.hdr, ...post.mips]) Object.assign(t.texture, TENBIT); } else post.free(); };
// t: 0 light, 1 phone, 2 full. bare: no shadows either, for devices with almost no graphics power
G3.setTier = function (t, bare) { if (!G3.ok) return; key.castShadow = !bare; if (fit(touch)) remap(); if (G3.tier === t) return; G3.tier = t; G3.size(G3.w || 2, G3.h || 2); };
// without a renderer (the rule tests) there is nothing to fetch or wait for
G3.preload = ids => !G3.ok ? Promise.resolve() : detail.then(() => Promise.all(ids.map(i => model(i))));
G3.stage = k => !G3.ok ? Promise.resolve() : detail.then(() => data('stage_' + (k in LOOK ? k : 'library'))).catch(e => { console.warn('[3D]', e.message); });
// models and, when k is given, the arena: fetched, decoded and standing, so a fight never opens on an empty floor
G3.loaded = function (ids, k) {
  if (!G3.ok || G3.lost) return !G3.ok; if (!ids.every(i => modelReady(i))) return false; if (!k) return true;
  k = k in LOOK ? k : 'library'; if (!hasData('stage_' + k)) return false; setStage(k); return stage.ready || !!stage.failed;
};
G3.ready = id => !!modelReady(id); G3.has = id => !G3.only || G3.only.includes(id);

function setStage(k) {
  if (stageKey === k) return; if (stage) stage.dispose(); floor.material.userData.u.uGmap.value = null; floor.material.userData.u.uBaked.value = 0; // else the floor uploads the old picture again
  stageKey = k; stage = new Stage3D(k, G3.tier < 2 || (window.matchMedia && matchMedia('(pointer: coarse)').matches)); scene.add(stage.g); const L = stage.look;
  scene.environment = envOf(k); scene.environmentIntensity = 1; rigTo(L);
  const c = new THREE.Color(L.sky[1]).multiplyScalar(.25); scene.background = c; const fu = floor.material.userData.u; fu.uGloss.value = L.gloss; fu.uFade.value.copy(c); floor.material.map = null; floor.material.color.set(L.floor); floor.material.roughness = 1 - L.gloss * .6; floor.material.needsUpdate = true; fu.uGsat.value = L.gsat; fu.uGk.value = L.gk; cue.d = cue.k = cue.r = 1; cue.l = cue.rr = 0; fu.uBaked.value = 0; floorKit(null); floor.position.x = 8; stage.g.position.x = 0;
  grade(post, L); vfx.clear(); trails.clear(); vfx.stage(k); const s = stage;
  s.p.then(() => { if (stage !== s || !s.ready) return; skyUp(s); if (s.ground) { fu.uGmap.value = s.ground.map; fu.uGproj.value.copy(s.ground.proj); fu.uGgain.value = s.ground.gain; fu.uBaked.value = 1; if (s.floor) floorKit(s.floor); } });
}
// the farthest picture ends 32 degrees up, and a low tilted camera looks past it: carry it on upwards and sideways as its own mirror image
const SKYX = 'uv.x = 1. - abs(1. - abs(uv.x));';
function skyUp(s) {
  const l = s.d.layers.find(q => !q.cut && q.name !== 'ground'), o = l && s.cards.find(c => c.material.uniforms && c.material.uniforms.uCut.value === 0), m = o && o.material; if (!m || !m.fragmentShader.includes(SKYX) || m.fragmentShader.includes('uv.y = 1. - abs(1. - uv.y)')) return;
  const D = l.y + 9.2, h = (l.hi - l.lo) * D; o.geometry.dispose(); o.geometry = new THREE.PlaneGeometry(6 * l.hx * D, 1.95 * h); o.position.y = 1.42 + l.lo * D + .975 * h; m.fragmentShader = m.fragmentShader.replace(SKYX, SKYX + ' uv.y = 1. - abs(1. - uv.y);'); m.needsUpdate = true;
}
// pictures behind the fighters go soft like a long lens: a touch in a fight on full graphics, clearly in the dramatic cameras and menus
let blurK = 0;
function blur() { blurK = menu ? 1 : G3.cine > .01 ? G3.cine : 0; /* cuts with the shot, clears on the way back */ stage.blur(blurK, G3.tier > 1 ? 2.4 : 0); }
const grade = (p, L) => { const U = p.fin.uniforms; U.uSh.value.fromArray(L.grade[0]); U.uHi.value.fromArray(L.grade[1]); U.uLift.value.fromArray(L.grade[2]); };
function rigTo(L, k = 1, r = 1) { key.color.set(L.key[0]); key.intensity = L.key[1] * k; (key.userData.o || (key.userData.o = new THREE.Vector3())).set(L.key[2], L.key[3], L.key[4]); RIG.uRimLc.value.set(L.rimL[0]).multiplyScalar(L.rimL[1] * r); RIG.uRimRc.value.set(L.rimR[0]).multiplyScalar(L.rimR[1] * r); RIG.uFillC.value.copy(key.color).multiplyScalar(key.intensity * .16); }
// the key's shadow picture hugs the fighters (x, half width) and moves in whole texels, so shadow edges are fine and never crawl
const kR = new THREE.Vector3(), kU = new THREE.Vector3(), kD = new THREE.Vector3();
function lights(x, half = 4.6) {
  half = clamp(Math.ceil(half / .4) * .4, 2.4, 4.6); const c = key.shadow.camera, t = key.target.position; if (Math.abs(c.right - half) > .01) { c.right = half; c.left = -half; c.updateProjectionMatrix(); }
  kD.copy(key.userData.o).normalize(); kR.set(0, 1, 0).cross(kD).normalize(); kU.crossVectors(kD, kR); t.set(x, 1, 0); const px = 2 * half / key.shadow.mapSize.x, py = (c.top - c.bottom) / key.shadow.mapSize.y, a = t.dot(kR), b = t.dot(kU);
  t.addScaledVector(kR, Math.round(a / px) * px - a).addScaledVector(kU, Math.round(b / py) * py - b); key.position.copy(key.userData.o).add(t); key.target.updateMatrixWorld();
}
// each fighter's own front gets the soft light, in view space because the shader works there
function fronts() { for (const a of fightActors) if (a && a.ready) { const r = rigOf(a.sway); r.uFront.value.set(a.face * .8, .15, .6).normalize().transformDirection(cam.matrixWorldInverse); } }
// camera whose z = 0 plane shows exactly the world rectangle x0..x1, y0..y1
function planeCam(x0, x1, y0, y1, ex, ey, d) { cam.position.set(ex, ey, d); cam.rotation.set(0, 0, 0); cam.updateMatrixWorld(); const n = .3, k = n / d; cam.near = n; cam.far = 400; cam.projectionMatrix.makePerspective((x0 - ex) * k, (x1 - ex) * k, (y1 - ey) * k, (y0 - ey) * k, n, 400, cam.coordinateSystem); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
function lookCam(p, t, fov, roll = 0) { cam.position.copy(p); cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.lookAt(t); cam.updateMatrixWorld(); cam.near = .2; cam.far = 400; /* the edge of the sky is 310 m to the side */ cam.fov = fov; cam.aspect = G3.w / G3.h; cam.updateProjectionMatrix(); }
const mir = new THREE.PerspectiveCamera(), FLIP = new THREE.Matrix4().makeScale(1, -1, 1);
function reflect() {
  const fu = floor.material.userData.u, wet = stage.floor ? stage.floor.wet : stage.look.gloss; if (G3.tier < 1 || wet < .2) { fu.uGloss.value = 0; return; } fu.uGloss.value = wet;
  const half = G3.tier > 1 ? 1 : 2, w = G3.w >> half, h = G3.h >> half; if (!refl || refl.width !== w || refl.height !== h) { if (refl) refl.dispose(); refl = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); } fu.uRef.value = refl.texture; fu.uRes.value.set(G3.w, G3.h);
  // draw the world upside down through the floor; the winding flips with it. It comes out soft, so bodies go in with fewer triangles
  for (const a of fightActors) if (a) a.detail(1, 1); weave(0); const away = G3.tier < 2 ? [...thrown.live.values()].filter(o => o.visible) : []; for (const o of away) o.visible = false; // phones: flying things are up to 20 draws more, for a smudge on the floor
  const v = floor.visible, sh = key.castShadow, V = cam.matrixWorldInverse.clone(), M = cam.matrixWorld.clone(); floor.visible = false; cam.matrixAutoUpdate = false; R.shadowMap.autoUpdate = false; const P = cam.projectionMatrix.clone(); cam.matrixWorldInverse.copy(V).multiply(FLIP); cam.matrixWorld.copy(cam.matrixWorldInverse).invert();
  cam.projectionMatrix.premultiply(new THREE.Matrix4().makeScale(-1, 1, 1)); cam.matrixWorldAutoUpdate = false; R.setRenderTarget(refl); R.render(scene, cam); R.setRenderTarget(null); fu.uRef.value = refl.texture;
  cam.projectionMatrix.copy(P); cam.matrixWorld.copy(M); cam.matrixWorldInverse.copy(V); cam.matrixAutoUpdate = true; cam.matrixWorldAutoUpdate = true; floor.visible = v; R.shadowMap.autoUpdate = true;
  for (const a of fightActors) if (a) a.detail(0); weave(near()); for (const o of away) o.visible = true;
}
// light cues: what the stage, the key and the edge lights do in the big moments. All eased, and with nothing going on everything rests at 1
const cue = { d: 1, k: 1, r: 1, l: 0, rr: 0, c: new THREE.Color(1, 1, 1) }, cc = new THREE.Color(), BASE = [new THREE.Color(), new THREE.Color()];
// d stage, k key, r edges; l / rr: how far the left / right edge turns to colour c at power p
function cues(t, df, L) {
  for (const q of ['d', 'k', 'r', 'l', 'rr']) { const a = cue[q], b = t[q] == null ? (q === 'l' || q === 'rr' ? 0 : 1) : t[q], rest = Math.abs(b - (q === 'l' || q === 'rr' ? 0 : 1)) < .01; cue[q] += (b - a) * (1 - Math.pow(rest ? .84 : .62, df)); } if (t.c) cue.c.copy(t.c);
  const fl = (L === LOOK.city || L === LOOK.core) && typeof Settings !== 'undefined' && Settings.flashes ? 1 + .06 * Math.sin(tFrame * .043) * Math.sin(tFrame * .019 + 1) : 1; rigTo(L, cue.k, cue.r * fl); BASE[0].copy(RIG.uRimLc.value); BASE[1].copy(RIG.uRimRc.value);
  RIG.uRimLc.value.lerp(cue.c, cue.l); RIG.uRimRc.value.lerp(cue.c, cue.rr);
}
const white = new THREE.Color(1, 1, 1);
function fightCues(g, df) {
  const t = {}; if (g.freeze > 0 && g.freezeBy) { t.d = .22; t.k = .75; t.l = t.rr = 1; t.c = cc.set(g.freezeBy.def.specials.super.fx || g.freezeBy.def.color); t.c.lerp(new THREE.Color(g.freezeBy.def.color), .5).lerp(white, .25).multiplyScalar(8); }
  else if (g.phase === 'intro') { t.d = .85; t.k = .9; t.r = 1.25; }
  else if (g.koInfo && g.koInfo.t < 20 && !g.koInfo.double) { t.d = .55; t[g.koInfo.att.x < g.koInfo.def.x ? 'l' : 'rr'] = 1; t.c = cc.set('#ffffff').multiplyScalar(9); }
  else if (g.phase === 'roundEnd') { t.d = .8; t.k = 1.05; t.r = 1.3; }
  cues(t, Math.max(df, g.freeze > 0 ? 1 : 0), stage.look); stage.dim.value = cue.d;
  g.fighters.forEach((f, i) => { const a = fightActors[i]; if (!a || !a.ready) return; const r = rigOf(a.sway), out = f.drawFacing > 0, on = f.oc && f.hp > 0; for (const [u, b, me] of [[r.uOwnL, BASE[0], out], [r.uOwnR, BASE[1], !out]]) { u.value.setRGB(0, 0, 0); if (on && me) { const k = 8 * (1 + .15 * Math.sin(tFrame * .23)); cc.set('#ff5a2e'); u.value.setRGB(cc.r * k - b.r, cc.g * k - b.g, cc.b * k - b.b); } } }); // overcharge: the outer edge burns
}
// fighters that carry fire or a glowing part light themselves with it
const LAMP = { claude: ['head', '#ff9a3c', .9], grok: ['head', '#8fdcea', .9], gpt: ['head', '#3fe0a0', .35], gemini: ['handL', '#6f9cff', .8] }, FIRES = ['#ffb060', '#ff5fb0', '#5fb4ff'].map(c => new THREE.Color(c));
function lamps() {
  for (const a of fightActors) if (a && a.ready) { const r = rigOf(a.sway), q = LAMP[a.id], c = r.uLampC.value, k = 1 + Math.min(1, a.glow || 0); if (a.fireP) { const t = tFrame / 60 % 3, i = t | 0; cv.copy(a.fireP); c.copy(FIRES[i]).lerp(FIRES[(i + 1) % 3], t - i).multiplyScalar(2.2 * k); } else if (q && a.bones[q[0]]) { cv.setFromMatrixPosition(a.bones[q[0]].matrixWorld); c.set(q[1]).multiplyScalar(q[2] * k); } else { c.setRGB(0, 0, 0); continue; } r.uLampP.value.copy(cv).applyMatrix4(cam.matrixWorldInverse); }
}
// threads and grain finer than a pixel cannot be seen and only cost: the tiling layer comes in between 240 and 320 pixels a metre (materials.js, uDetOn)
const near = () => { if (G3.tier < 1) return 0; const t = clamp((cam.projectionMatrix.elements[5] * G3.h / 2 / Math.max(.5, cam.position.z) - 240) / 80, 0, 1); return t * t * (3 - 2 * t); }, weave = k => { if (RIG.uDetOn) RIG.uDetOn.value = k; };
// the lightest level: the same film curve and colours as the others, without glow, and bodies with fewer triangles
function plain() {
  if (!flat) flat = new THREE.WebGLRenderTarget(G3.w, G3.h, Object.assign({ samples: 2 }, SMALL() ? TENBIT : { type: THREE.HalfFloatType }));
  const U = post.fin.uniforms, was = U.bloom.value; for (const a of fightActors) if (a) a.detail(1); R.setRenderTarget(flat); R.render(scene, cam); for (const a of fightActors) if (a) a.detail(0);
  U.t.value = flat.texture; U.b.value = null; U.px.value.set(G3.w, G3.h); U.bloom.value = 0; post.pass(post.fin, null); U.bloom.value = was;
}
function present() {
  fronts(); lamps(); contact(); blur(); vfx.tier = G3.tier; const gl = vrest > .01 ? vrest : 0, L = vfx.l; if (gl) for (const p of L) if (!p.ex) { p.x += p.vx * gl; p.y += p.vy * gl; p.z += p.vz * gl; } vfx.flush(tFrame, cam, key, G3.h); trails.flush(menu ? 9 : hid ? hid.side : -1); if (gl) for (const p of L) if (!p.ex) { p.x -= p.vx * gl; p.y -= p.vy * gl; p.z -= p.vz * gl; } const U = post.fin.uniforms; U.time.value = tFrame % 997; U.sharp.value = G3.tier > 1 ? .3 : 0; if (stage) { stage.time.value = tFrame; }
  if (gauge) gauge.begin(); R.toneMapping = THREE.NoToneMapping; weave(near()); reflect(); if (G3.tier > 0) post.render(scene, cam); else plain(); if (gauge) gauge.end();
}
function actorFor(slot, def, opts) { let a = fightActors[slot]; if (!a || a.def !== def || a.lite !== (G3.tier < 2)) { if (a) a.dispose(); a = fightActors[slot] = new Actor3D(def, Object.assign({ lite: G3.tier < 2 }, opts)); a.lite = G3.tier < 2; scene.add(a.root); } return a; }
const EMBER = ['#FF3A4A', '#FF9A2A', '#FFE04A', '#3FE08A', '#3FB8FF', '#A05BFF', '#FF4FB0'];
function embers(a, df) { // sparks lifting off a burning head
  if (!df || !a.fireP || !a.root.visible || Math.random() > (G3.tier < 2 ? .12 : .26) * df) return; const p = a.fireP, k = a.fire.userData.u.uK.value;
  vfx.add('spark', p.x + (Math.random() - .5) * .3 * k, p.y + (.05 + Math.random() * .4) * k, p.z + (Math.random() - .5) * .25, { vx: (Math.random() - .5) * .006, vy: .008 + Math.random() * .012, s: .012 + Math.random() * .01, st: 1.3, tr: 1, life: 26 + Math.random() * 20, c: vfx.col(EMBER[Math.random() * 7 | 0], 3) });
}
function dropActors(n = 0) { for (let i = n; i < fightActors.length; i++) if (fightActors[i]) { fightActors[i].dispose(); fightActors[i] = null; } }

// ---------- fight ----------
G3.fight = function (g, view) { // view: { W, H, GROUND, zoom, fx, sx, sy }
  if (G3.lost) return; const { W, H, GROUND: GR } = view, first = fightScene !== g; if (first) { fightScene = g; menu = null; dropActors(); keep(g.fighters.map(who)); thrown.clear(); trails.clear(); g._f3 = null; g._r3 = g.rt; g._fx = new Set(); Object.assign(dir, { id: null, fresh: true, rush: null, bl: 0 }); Object.assign(eye, { e: 0, h: 0, wall: 0, was: [] }); vrest = 0; G3.cine = 0; hudTo(g.phase === 'intro' ? 0 : 1); }
  setStage(g.stageId in LOOK ? g.stageId : 'library'); stage.g.visible = true; floor.visible = true; stage.g.position.x = floor.position.x = floor.material.userData.u.uGoff.value = 8.2;
  // the rules step in whole frames; after a knockout the picture shows the way between the last two steps (sub), so time here comes in fractions. dr counts real frames, nf: the rules have just moved
  const sub = g.sub == null ? 1 : g.sub, now = g.frame - 1 + sub, df = clamp(now - (g._f3 == null ? now : g._f3), 0, 4), nf = g.frame !== g._n3, skip = g.frame - g._n3 > 1, dr = clamp(g.rt - g._r3, 0, 4); g._f3 = now; g._n3 = g.frame; g._r3 = g.rt; tFrame += df; stage.react(g, df, G3.tier, vfx); const Xw = x => x / 100, Yw = y => (GR - y) / 100;
  const ay = GR + 34, z = view.zoom, lx = x => view.fx + (x - view.fx) / z - view.sx / z, ly = y => ay + (y - ay) / z - view.sy / z;
  const mid = (g.camX + W / 2) / 100;
  const A = [0, 1].map(i => actorFor(i, g.fighters[i].def)); const SF = G3.only;
  g.fighters.forEach((f, i) => {
    const a = A[i], o = g.fighters[1 - i]; if (!a.ready) return; const S = f.state, m = f.move, strike = S === 'attack' && m, stopped = f.hitstop > 0 || (g.freeze > 0 && g.freezeBy !== f), air = f.y < GR - 2;
    const wi = walkIn(f), reset = a.last && (Math.abs(a.last.x - f.x) > 200) || a.rd !== g.round && !(a.rd = 0) || !wi && a.wi > 3; a.wi = wi; a.rd = g.round; a.last = { x: f.x }; const dt = stopped ? 0 : df;
    let pose = smoothPose(f, g.frame), x = f.x, y = f.y; if (wi) { x -= f.drawFacing * wi; pose = walkPoseIn(f, pose, wi, x); } if (nf || !a.two) a.two = [skip || reset || !a.two ? null : a.two[1], { x, y, face: f.drawFacing, pose }];
    const q = a.two[0]; if (sub < 1 && q && q.face === f.drawFacing && Math.abs((q.pose.rot || 0) - (pose.rot || 0)) < 120 && Math.abs((q.pose.twist || 0) - (pose.twist || 0)) < 120) { x = lerp(q.x, x, sub); y = lerp(q.y, y, sub); pose = Object.assign(lerpPose(q.pose, pose, sub), { src: Object.create(f, { x: { value: x }, y: { value: y } }) }); }
    a.wx = Xw(x); a.wy = Math.max(0, Yw(y)); let glow = f.oc && f.hp > 0 ? .9 : 0, gc = '#FF5A2E'; if (strike && m.super || (g.freeze > 0 && g.freezeBy === f)) { glow = 1.2; gc = f.def.specials.super.fx || f.def.color; } else if (strike && m.special) { glow = 1; gc = f.def.color; }
    const lim = S === 'win' || S === 'intro', side = S === 'slip' ? f.slipDir * .62 * Math.sin(Math.PI * clamp(f.t / 24, 0, 1)) : 0; // a slip really steps out of the line
    const spin = pose.twist || 0;
    a.update(pose, { dt, face: f.drawFacing, x: a.wx, y: Yw(y), z: side, spin, scale: f.def.scale * 1.08 * (f.scaleMul || 1), grounded: !air && !['juggle', 'thrown', 'air', 'splat'].includes(S), strike: !!strike, expr: f.exprNow(), blink: (g.frame + i * 77) % 210 < 7, t: now, alpha: f.alpha, flash: [0, .03, .07][Math.min(2, Math.ceil(f.flashNow))], glow, glowC: gc, reset, yaw: lim ? 18 : null, yawK: S === 'win' ? .8 : .55 * (1 - .8 * clamp(wi / 20, 0, 1)), look: lim || g.freeze > 8 && g.freezeBy === f && who(f) !== 'deepseek' ? 40 : null });
  });
  const sh = (dir.dr = dr, pick(g)); hid = sh && sh.hide || null; if (hid && fightActors[hid.side]) fightActors[hid.side].root.visible = false; // whoever a shot is not about stands out of the picture, so nobody is cropped in front of the lens
  for (const a of fightActors) if (a) embers(a, nf ? 1 : 0);
  effects(g, Xw, Yw, nf ? 1 : 0, view, sub, df); vrest += df; const vn = Math.floor(vrest + 1e-4); vfx.step(vn); vrest -= vn; vfx.weather(stage.look.parts, stage.look.pc, mid, G3.tier < 2);
  fightCues(g, df); floor.material.userData.u.uDim.value = lerp(.25, 1, stage.dim.value);
  const E = fightEye(g, z, dr); lights((g.fighters[0].x + g.fighters[1].x) / 200, Math.abs(g.fighters[0].x - g.fighters[1].x) / 200 + 1.7); planeCam(Xw(lx(0) + g.camX), Xw(lx(W) + g.camX), Yw(ly(H)), Yw(ly(0)), mid + (view.fx - W / 2) / 100 * (1 - 1 / z) + E.x, E.y, DIST / z); if (E.r) { cam.rotation.z = E.r; cam.updateMatrixWorld(); }
  direct(g, sh, dr); const sm = post.fin.uniforms.smear.value; const pw = calmCam() || /^[ICW]|K[23]/.test(G3.cineId || '') ? 0 : g.frameFx ? .10 - .05 * G3.cine : g.freeze > 30 ? .06 : clamp((g.kz || 0) * .7, 0, .045) * (g.projs.some(p => p.isSuper) ? .2 : 1); /* many small blows in a row would keep the whole picture smeared */ sm.z += (pw - sm.z) * (pw > sm.z ? 1 : .25); if (sm.z < .004) sm.z = 0;
  const fx = g.koInfo && g.koInfo.t < 30 ? g.koInfo.def : g.freeze > 0 ? g.freezeBy : null; if (fx) { const q = new THREE.Vector3(Xw(fx.x), Yw(fx.y) + 1.1, 0).project(cam); sm.x = q.x * .5 + .5; sm.y = q.y * .5 + .5; } else { sm.x = .5; sm.y = .45; }
  present();
};
// Walking into the arena: real steps under his own entrance, at a pace that fits them, so no foot slides and he stops on his mark. Only the picture walks, the rules have him standing there all along.
// WALK: [frame he arrives, cm per frame, length of two steps in cm, how far the arms swing]
const WALK = { claude: [42, 2.4, 122, 0], gpt: [37, 2.7, 132, 15] };
function walkIn(f) { const w = f.state === 'intro' && !calmCam() && WALK[who(f)], r = w ? w[0] - Math.max(0, f.t - (f.side ? 78 : 0)) : 0; return r > 0 ? w[1] * (r > 12 ? r - 6 : r * r / 24) : 0; } // cm still to go; the last steps slow down
function walkPoseIn(f, p, cm, x) {
  const [, , L, sw] = WALK[who(f)], foot = u => { u -= Math.floor(u); return u < .4 ? [2 * sm3(u / .4) - 1, Math.sin(Math.PI * u / .4)] : [1 - 2 * (u - .4) / .6, 0]; }, k = Math.min(1, cm / 14), A = Math.asin(.3 * L / 90) * 57.3, [a, la] = foot(.4 - cm / L), [b, lb] = foot(.9 - cm / L);
  const leg = (q, l, was) => [lerp(was[0], A * q + 5 + 20 * l, k), lerp(was[1], A * q - 5 - 26 * l, k)], push = q => 26 * Math.max(0, -q - .35), d = a - b;
  return Object.assign({}, p, { src: Object.create(f, { x: { value: x } }), fl: leg(a, la, p.fl), bl: leg(b, lb, p.bl), ul: 6 * la * k, ur: 6 * lb * k, hl: lerp(p.hl, push(a), k), hr: lerp(p.hr, push(b), k), lean: p.lean + 2 * k, yh: p.yh + 4 * d * k, yc: p.yc - 5 * d * k, dy: (p.dy || 0) + 1.5 * Math.abs(d) * k, fa: [p.fa[0] - sw * a * k, p.fa[1] - sw * .6 * a * k], ba: [p.ba[0] - sw * .25 * b * k, p.ba[1]] });
}
// menus and fights sample the pose curves continuously; the rules step them
function smoothPose(f, frame) { window.POSE_SMOOTH = true; try { return f.currentPose(frame); } finally { window.POSE_SMOOTH = false; } }
// ---------- dramatic cameras ----------
// A shot says how big somebody is in the picture and where his head sits, so one table fits a whale and a plush toy alike. Each row goes from its first numbers to its second:
// degrees round him from the front of the stage towards where he faces, eye height and picture height (both in standing head heights), lens in degrees, head on screen (-1 to 1; x ahead of him), roll
const SHOT = {
  I1: [[40, .17, 1.42, 34, -.18, .60, -3], [30, .24, 1.30, 34, -.18, .60, -1.5]], I2: [[20, .94, .56, 24, -.20, .20, 0], [28, .97, .50, 24, -.20, .20, 0]], // entrance: whole body, face
  C: [[-22, .28, 1.72, 42, 0, .38, -3], [-8, .50, 1.62, 42, 0, .36, 0]],                                                                                       // face to face
  S1: [[-16, .50, 1.02, 34, -.10, .40, 4], [-6, .55, .92, 34, -.10, .38, 3]], S2: [[38, .86, .50, 26, -.16, .16, -5], [34, .88, .40, 26, -.16, .12, -6]],      // super: body, face
  T: [[22, .50, 1.45, 32, 0, .40, 3], [12, .34, 1.24, 32, 0, .40, 5]], TB: [[-10, .44, 1.52, 34, 0, .24, 2], [-27, .22, 1.62, 34, 0, .50, 5]], TS: [[24, .50, 1.56, 32, 0, .20, 3], [13, .24, 1.56, 34, 0, .54, 6]], // throw, seen from where he is thrown to; over the back: from the other side, down to the floor; lifted and slammed
  R1: [[14, .62, .95, 30, 0, .34, -4], [14, .62, .90, 30, 0, .34, -4]], R2: [[-40, .84, .66, 26, .14, .22, 3], [-40, .84, .60, 26, .14, .22, 3]],             // flurry: side, past his shoulder,
  R3: [[30, .30, .98, 36, 0, .44, -7], [24, .30, .98, 36, 0, .44, -7]], R4: [[-10, .20, 1.55, 36, 0, .46, 4], [-10, .20, 1.45, 36, 0, .46, 4]],                // low, the last blow
  K1: [[-18, .60, .86, 28, .04, .24, 5], [-18, .60, .78, 28, .04, .24, 5]], K2: [[-25, .14, 1.38, 34, .10, .08, -4], [-17, .16, 1.50, 34, .10, .08, -2]],      // knockout: the hit, the flight,
  K3: [[-30, .36, 1.62, 38, 0, .50, 0], [-24, .36, 1.62, 38, 0, .50, 0]],                                                                                      // one stands, one lies
  W1: [[34, .20, 1.45, 32, -.14, .64, -2], [22, .30, 1.32, 32, -.14, .62, 0]], W2: [[10, .90, .72, 24, -.18, .34, 0], [30, .94, .60, 24, -.18, .34, 0]],       // win: whole body, face
  W2H: [[-20, .98, .70, 28, -.12, .10, 8], [-10, .96, .58, 28, -.12, .12, 5]],                                                                                // the same for a man on his hands: down at the floor, his visor the wrong way up
};
// measured on the models, in model metres: [middle of the face over the head bone, highest point over the head bone (halo, fin, ears, hair), face ahead of the bone]
const FIG = { claude: [.07, .53, .05], gpt: [.075, .235, .07], gemini: [.10, .29, .05], grok: [.13, .31, .05], deepseek: [.06, .28, 0], muse: [.145, .54, .04] };
// the entrance's last big movement (frame), which the face waits for; frames back to the fight view
const BEAT = { deepseek: 58, grok: 50, gemini: 60, muse: 50, claude: 46, gpt: 40 }, BACK = { I: 20, C: 14, S: 8, T: 12, R: 12, K: 12, W: 0 };
// a big head needs a wider picture, and so does a flurry kicked from the floor: [whole body, face, flurry]. Room for halo, fin and ears comes from FIG
const WIDE = { claude: [1, 1.12, 1], muse: [1.12, 1.5, 1.15], deepseek: [1, 1.1, 1], grok: [1, 1, 1.4] }, wide = (f, i) => (WIDE[who(f)] || [1, 1, 1])[i];
// each fighter's own touch, added to the row of the table: az, h, size (x), lens, hx, hy, roll
const ACC = {
  deepseek: { S2: [0, -.24, 1.04, 4, 0, .04, 0], I2: [0, -.26, 1, 4, 0, .04, -2], W2: [0, -.30, 1, 4, 0, .04, 2], W1: [0, -.06, 1, 4, 0, 0, 0], T: [14, 0, 1, 0, 0, 0, 0] }, // a giant: always looked up at; the man in his arms is seen from further round
  muse: { R1: [-28, 0, 1.08, 0, 0, 0, 0], R3: [-41, 0, 1.1, 0, 0, 0, 0], R4: [-8, 0, 1, 0, 0, 0, 0], S1: [0, 0, 1.14, 0, 0, -.16, 0] }, // the super is thrown with his back to the foe: seen a little from his own side, so his face is in the picture and the foe is not behind him; raised arms need room
};
const who = f => (f.def.base || f.def).id, calmCam = () => typeof REDUCED_MOTION !== 'undefined' && REDUCED_MOTION, V3 = () => new THREE.Vector3(), view3 = () => ({ p: V3(), q: new THREE.Quaternion(), P: new THREE.Matrix4() });
const BROAD = /deepseek|muse/, figK = f => fightActors[f.side].b.k * f.def.scale * 1.08 * (f.scaleMul || 1), fig = (f, i) => FIG[who(f)][i] * figK(f), headH = f => fightActors[f.side].R.head.p.y * figK(f) + fig(f, 0), crown = f => fig(f, 1) - fig(f, 0); // standing, constant: no bobbing; crown: how far he reaches above his face
const shot = { p: V3(), t: V3() }, dir = { id: null, n: 0, bl: 0, c0: 0, t0: 0, side: 1, H: V3(), last: view3(), from: view3() }, hv = V3(); let hid = null; const MIDX = 8.2, ENDX = 7.95; // middle of the arena and how far from it a camera may stand (the walls begin at 8.4)
function frameShot(H, hh, side, o, up = 0, pw = 1.12) { // H head centre in the world; side +1 when the subject faces right
  const asp = G3.w / G3.h, port = asp < 1.3, T = Math.tan(o[3] * Math.PI / 360), d = o[2] * hh * (port ? pw : 1) / (2 * T);
  const sn = (clamp(H.x + Math.sin(o[0] * Math.PI / 180) * side * d, MIDX - ENDX, MIDX + ENDX) - H.x) / d; // never behind the wall at the end of the arena: there the camera swings round to his front
  shot.p.set(H.x + sn * d, Math.max(.22, o[1] * hh + up), H.z + Math.sqrt(Math.max(.1, 1 - sn * sn)) * d); const v = hv.copy(H).sub(shot.p);
  const th = Math.atan2(v.x, -v.z) - Math.atan(o[4] * side * (port ? .3 : 1) * T * asp), ph = Math.atan2(v.y, Math.hypot(v.x, v.z)) - Math.atan(o[5] * T);
  shot.t.set(Math.sin(th) * Math.cos(ph), Math.sin(ph), -Math.cos(th) * Math.cos(ph)).add(shot.p); shot.f = o[3]; shot.r = o[6] * Math.PI / 180 * side;
}
// which shot this moment wants, or null for the fight view. First match wins. It only reads the fight. u: how far through the shot (or len: its length in real frames), k: picture size, hide: who is left out, cr: what must fit above the face, w: how wide the two stand, low: aim at the heads where they are now (1 the higher one, 2 between them)
function pick(g) {
  const [a, b] = g.fighters, A = f => fightActors[f.side], other = f => f === a ? b : a, ph = g.phase, K = g.koInfo, e = g.endInfo, D = dir; if (!fightActors[0] || !fightActors[0].ready || !fightActors[1] || !fightActors[1].ready) return null;
  const self = (id, f, o) => { const s = f.drawFacing, h = headH(f); return Object.assign({ id, f, side: s, hh: h, cr: crown(f), x: A(f).wx + .05 * s, y: h + A(f).wy, fire: A(f).fire ? 1 : 0, hide: other(f), k: wide(f, 0) }, o); };
  const now = f => clamp(A(f).bones.head.getWorldPosition(hv).y + fig(f, 0), .6 * headH(f), headH(f)); // deep stances and bent backs: where his face is, never above standing
  const mid = (id, f, o) => { let h = Math.max(headH(a), headH(b)), y = h; const low = o && o.low; if (low) { const p = now(a), q = now(b); h = lerp(h, Math.max(p, q), .8); y = low > 1 ? lerp(h, (p + q) / 2, .9) : h; } return Object.assign({ id, f, side: f.facing, hh: h, soft: low ? 1 : 0, cr: Math.max(headH(a) + crown(a), headH(b) + crown(b)) - Math.max(headH(a), headH(b)), w: Math.abs(A(a).wx - A(b).wx) + 1.3 + (who(a) === 'deepseek' ? .5 : 0) + (who(b) === 'deepseek' ? .5 : 0), x: (A(a).wx + A(b).wx) / 2, y, fire: A(a).fire || A(b).fire ? .5 : 0 }, o, { k: (o && o.k || 1) * Math.max(wide(a, 0), wide(b, 0)) }); };
  const face = (id, f, o) => { const p = A(f).bones.head.getWorldPosition(V3()); return self(id, f, Object.assign({ x: p.x + fig(f, 2) * f.drawFacing, y: p.y + fig(f, 0), soft: 1, face: 1, hy: who(f) === 'muse' && id !== 'S1' ? (id === 'S2' ? -.06 : .1) : null, k: wide(f, 1) }, o)); }; // close-ups go where the head really is
  const bone = (id, att, f, k, o) => { const p = A(f).bones[k].getWorldPosition(V3()); return Object.assign(mid(id, att, { fire: 0 }), { hh: headH(f), x: p.x, y: p.y + (k === 'head' ? fig(f, 0) : 0), soft: 1 }, o); };
  if (K && !K.double && (ph === 'ko' || ph === 'roundEnd' && K.att.state !== 'win')) {
    const d = K.def, at = K.att, way = { side: Math.sign(A(d).wx - A(at).wx) || at.facing, az: BROAD.test(who(at)) ? 42 : 0 /* seen from behind, his back would hide the other one */ }, hit = d.hitstop > 0, t = g.rt - (g.koRt || 0);
    if (ph === 'ko') { if (D.id === 'R4' && hit) return mid('R4', at, { len: 40, low: 1 }); if (D.id !== 'R4' && D.id !== 'K2' && (hit || t < 18) && D.id !== 'K3') return Settings.cine === false ? null : mid('K1', at, Object.assign(way, { len: 18, low: 2, k: who(at) === 'muse' ? 1.3 : 1 /* long arms */ })); if (g.slow > 0) return bone('K2', at, d, 'hips', Object.assign(way, { hh: 2.05, len: 64, k: clamp((headH(at) + (A(at).fire ? .4 : 0)) / 1.75, 1, 1.35) * Math.max(wide(at, 0), wide(d, 0)), y: Math.max(.5, A(d).bones.hips.getWorldPosition(hv).y) })); }
    if (D.id !== 'K3') D.near = clamp(1.8 - Math.abs(A(a).wx - A(b).wx), 0, 1); // he fell at the winner's feet, or against the wall: seen from straight in front, or the legs hide him
    return mid('K3', at, Object.assign(way, { az: 30 * D.near, y: headH(at), hh: headH(at), cr: crown(at), k: Math.max(1, Math.abs(A(a).wx - A(b).wx) / 2.6), fire: A(at).fire ? 1 : 0, len: 60 }));
  }
  const full = typeof Settings === 'undefined' || Settings.cine !== false; // the option for a short camera: no cut while somebody can still act
  if (full && g.freeze > 0 && g.freezeBy) { const z = g.freeze; const c = g.freezeBy, hair = { gpt: 46, claude: 42, gemini: 26 }[who(c)] || 0; /* long hair, a raised arm: the face shows only from his front */ return z > 28 ? face('S1', c, { u: (46 - z) / 18, az: hair }) : z > 8 ? face('S2', c, { u: (28 - z) / 20, k: wide(c, 1) * (who(c) === 'muse' ? 1.15 : 1), az: { muse: -52, gpt: 2, gemini: -14 }[who(c)] /* past raised arms (his super is drawn turned round, so his front is the other way), never over 42 degrees: the stage ends there */ }) : null; }
  const L = a.lock ? a : b.lock ? b : null; if (full && L && L.state === 'superlock') { const { n, t } = L.lock; D.rush = L; D.hold = 8; const k = wide(L, 2); return n < 2 ? mid('R1', L, { u: t / 12, k, low: 2 }) : n < 4 ? bone('R2', L, other(L), 'head', { u: (t - 12) / 12, k: Math.max(k, wide(other(L), 1)) }) : t < 46 ? mid('R3', L, { u: (t - 24) / 22, k, low: 1, az: who(other(L)) === 'deepseek' ? -54 : 0 /* his back is a wall */ }) : mid('R4', L, { len: 40, low: 1 }); }
  if (D.id === 'R4' && D.rush && ph === 'fight') { if (a.hitstop > 0 || b.hitstop > 0) D.hold = 8; else D.hold -= D.dr; if (D.hold > 0) return mid('R4', D.rush, { len: 40, k: .92, low: 1 }); }
  if (full) for (const f of g.fighters) { const q = f.grab, t = q && q.t; if (q && f.state === 'throwing' && t >= (q.cmd ? 3 : 15) && (t < (q.cmd ? 34 : q.dur) || f.hitstop > 0)) return mid('T', f, { u: q.cmd ? (t - 3) / 29 : (t - 15) / 21, bl: q.cmd ? 4 : 7, row: q.cmd ? 'TS' : q.back ? 'TB' : 'T' }); }
  if ((ph === 'roundEnd' || ph === 'end') && e && e.winner && e.winner.state === 'win') { const w = e.winner, t = w.t, done = w.wins >= g.roundsToWin, hand = who(w) === 'grok' /* he ends on his hands */; if (e.time && t < 24) return null; return done && t >= 70 ? face('W2', w, Object.assign({ u: (t - 70) / 60 }, hand && { row: 'W2H', y: A(w).bones.head.getWorldPosition(hv).y - fig(w, 0) }))  : self('W1', w, Object.assign({ u: t / (done ? 69 : 130), beat: who(w) === 'deepseek' && t >= 46 }, who(w) === 'grok' && { k: 1.27 })); }
  if (ph === 'intro') { const f = g.pt < 78 ? a : b, t = g.pt - (f === b ? 78 : 0), bt = BEAT[who(f)] || 34; return t < bt ? self('I1', f, { u: t / bt, x: f.x / 100 + .05 * f.drawFacing /* he walks in, the camera waits on his mark */, beat: who(f) === 'deepseek' && t >= 50 }) : face('I2', f, { u: (t - bt) / 44 }); }
  if (ph === 'call' && g.round === 1 && !g.opts.quick && g.pt <= 34 && (g.roundsToWin > 1 || g.opts.boss)) return mid('C', a, { side: 1, u: g.pt / 34, low: 1 });
  return null;
}
// turns shots into a camera. A new shot is a cut, or a move from the last picture shown; the way back to the fight view is always a move, and never leaves the player in a close-up
function direct(g, s, dr) {
  const D = dir, calm = calmCam(), id = s ? s.id : null; G3.cineId = id;
  if (id !== D.id) {
    const was = D.id; D.id = id; D.bl = calm || D.fresh || D.round !== g.round ? 0 : s ? s.bl || 0 : BACK[was[0]] || 0; D.n = 0; D.t0 = g.rt; D.c0 = G3.cine || 0;
    D.from.p.copy(D.last.p); D.from.q.copy(D.last.q); D.from.P.copy(D.last.P); if (s) { D.side = s.side; D.H.set(s.x, s.y, 0); D.hh = s.hh; D.cr = s.cr || 0; D.jerk = 0; D.ln = 0; D.kk = s.k || 1; }
  }
  D.fresh = false; D.round = g.round; D.n += dr;
  if (s) {
    const q = 1 - Math.pow(.75, dr), v = calm ? 1 : clamp(s.len ? (g.rt - D.t0) / s.len : s.u, 0, 1), m = 1 - (1 - v) * (1 - v), [A, B] = SHOT[s.row || id], o = A.map((x, i) => lerp(x, B[i], m)); const ac = (ACC[who(s.f)] || {})[s.row || id]; if (ac) ac.forEach((x, i) => { if (i === 2) o[2] *= x; else o[i] += x; }); if (s.hy != null) o[5] = s.hy; if (s.az) o[0] += s.az; /* his arm is in the way */
    D.H.x += (s.x - D.H.x) * q; D.H.y += (s.y - D.H.y) * (s.soft ? q : 1); D.kk += ((s.k || 1) - D.kk) * (1 - Math.pow(.4, dr)); o[2] *= D.kk; D.hh += (s.hh - D.hh) * (1 - Math.pow(.92, dr)); if (s.fire) { o[2] *= 1 + .16 * s.fire; o[5] -= .14 * s.fire; } // flames need room above the head
    if (D.cr && /^(I1|W1|K3|C|R4|S1|T)$/.test(id)) { // from sole to halo: first the head sinks in the picture, then the picture gets wider
      const c = 2 * D.cr / D.hh, tall = id !== 'S1' && id !== 'T'; if (tall) o[2] = Math.max(o[2], (2 + c) / 1.82); o[5] = Math.min(o[5], Math.max(tall ? .3 : .22, .93 - c / o[2])); o[2] = Math.max(o[2], c / (.93 - o[5]), id === 'C' || id === 'R4' ? Math.min(2.1, s.w / D.hh / (G3.w / G3.h)) : 0);
    }
    const ln = s.f.lock ? s.f.lock.n : 0; if (id[0] === 'R' && ln > D.ln) { D.ln = ln; D.jerk = ln % 2 ? .8 : -.8; } o[6] += D.jerk; D.jerk *= Math.pow(.8, dr); if (calm) o[6] = 0; // every blow of the flurry tips the horizon
    if (s.beat && !D.beat && D.n > dr && !calm) D.thud = 1; D.beat = s.beat; D.thud = (D.thud || 0) * Math.pow(.82, dr); // a foot comes down and the ground jumps
    frameShot(D.H, D.hh, D.side, o, s.face ? D.H.y - D.hh : 0, id === 'C' ? 1.45 : id === 'T' ? s.row === 'T' ? 1.35 : 1.18 : s.hide ? 1.12 : 1.25); if (!calm) { shot.p.x += .02 * Math.sin(g.rt * .02); shot.p.y += .02 * Math.sin(g.rt * .017 + 1); const j = .05 * D.thud * Math.cos(g.rt * 1.9); shot.p.y += j; shot.t.y += j; } lookCam(shot.p, shot.t, shot.f, shot.r);
  }
  const e = D.bl ? ease(Math.min(1, D.n / D.bl)) : 1;
  if (e < 1) { cam.position.lerpVectors(D.from.p, cam.position, e); cam.quaternion.slerpQuaternions(D.from.q, cam.quaternion.clone(), e); cam.updateMatrixWorld(); const M = cam.projectionMatrix.elements; for (let i = 0; i < 16; i++) M[i] = lerp(D.from.P.elements[i], M[i], e); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
  D.last.p.copy(cam.position); D.last.q.copy(cam.quaternion); D.last.P.copy(cam.projectionMatrix); G3.cine = lerp(D.c0, s ? 1 : 0, e);
  hudTo(clamp(G3.hud + (/^[ICW]|K[23]/.test(id || '') ? -1 : 1) * .12 * dr, 0, 1));
}
// how much of the health bars is in the picture; the touch buttons step aside with them
function hudTo(h) { const off = h <= 0, was = G3.hud <= 0; G3.hud = h; if (off === was) return; document.body.classList.toggle('cine', off); const p = document.getElementById('pad'); if (p) { p.style.transition = 'opacity .15s'; p.style.opacity = off ? 0 : ''; } }
// the eye of the fight view: low, drifting a little, lower still when a body flies, and it leans to the side on launches, walls and heavy blows. The plane of the fight stays locked to the flat layer
const eye = { e: 0, h: 0, wall: 0, wd: 0, was: [] };
function fightEye(g, z, dr) {
  const E = eye, calm = calmCam(), k = g.kick, on = typeof Settings === 'undefined' || Settings.shake, hit = !calm && on && k && g.kz ? k.d * g.kz : 0; let to = calm ? 0 : .10 * Math.sin(g.rt * .008), up = 0;
  g.fighters.forEach((f, i) => { up = Math.max(up, fightActors[i] && fightActors[i].wy || 0); if (f.state === 'juggle' && !calm) to = -.7 * (f.opp ? f.opp.facing : 1); if (f.state === 'splat' && E.was[i] !== 'splat') { E.wall = 30; E.wd = f.x > 820 ? 1 : -1; } E.was[i] = f.state; });
  if (E.wall > 0) { E.wall -= dr; if (!calm) to = -E.wd; } E.e += (to - E.e) * (1 - Math.pow(.94, dr)); E.h += ((g.wide > 0 && g.wide < 46 ? 1.2 : clamp(up / 1.5, 0, 1)) - E.h) * (1 - Math.pow(.88, dr));
  return { x: E.e - hit * 2.7, y: Math.max(.75, 1.15 + .27 * clamp((1.55 - z) / .55, 0, 1) - .35 * E.h), r: g.tr && g.tr.hitbox ? 0 : clamp(hit * .25, -.028, .028) };
}
// where a world point lands on the overlay, for speech bubbles and numbers while a dramatic camera runs
G3.project = function (x, y, view) { const v = new THREE.Vector3(x / 100, (view.GROUND - y) / 100, 0).project(cam); return [(v.x * .5 + .5) * view.W, (.5 - v.y * .5) * view.H]; };
const SUPER = { gpt: '#2BE08A', gemini: '#8A6FFF', deepseek: '#39D8FF', claude: '#FF7A22', grok: '#CFEAF2', muse: '#FF9AA8' }; // the light each fighter's super is made of
const SOLID = { ram: 1, puff: 1, whale: 1, tsunami: 1, saturn: 1 }; let lastHit = -99; // multi-hit moves would otherwise pile flash on flash until nothing is visible
// fists and feet: where they are now and how far each one travelled against the hips in the last few pictures. rec: { t: [x, y, z, way] x 4 }, hands L R, feet L R
const TIP = [0, 1].map(() => ({ h: [], t: [0, 1, 2, 3].map(() => [0, 0, 0, 0]) })), OFF = { x: 0, y: 0, z: 0 };
function tips(i, df) {
  const a = fightActors[i], T = TIP[i]; if (!a || !a.ready) { T.h.length = 0; T.on = 0; return; } T.on = 1; const B = a.bones, h = B.hips.matrixWorld.elements, row = [];
  for (let j = 0; j < 4; j++) { const s = j % 2 ? 'R' : 'L', e = (j < 2 ? B['f20' + s] || B['hand' + s] : B['foot' + s]).matrixWorld.elements, t = T.t[j]; t[0] = e[12]; t[1] = e[13]; t[2] = e[14]; if (j > 1 && B['toe' + s]) { const o = B['toe' + s].matrixWorld.elements; for (let k = 0; k < 3; k++) t[k] = (t[k] + o[12 + k]) / 2; } row.push(t[0] - h[12], t[1] - h[13], t[2] - h[14]); }
  if (df || !T.h.length) { T.h.push(row); if (T.h.length > 6) T.h.shift(); } const o = T.h[0]; for (let j = 0; j < 4; j++) T.t[j][3] = Math.hypot(row[j * 3] - o[j * 3], row[j * 3 + 1] - o[j * 3 + 1], row[j * 3 + 2] - o[j * 3 + 2]);
}
// strikes leave a trail: when a blow is on its way, how strong it is, and whether the working limb is settled
const WAKE = { on: 0, mv: null, pw: 0, lock: 0, h: '', x: 0, again: 0 }, QUIET = { proj: 1, beam: 1, rain: 1, tsunami: 1, throw: 1, cmdgrab: 1, teleport: 1 };
function wakes(g, i, df) {
  const f = g.fighters[i], a = fightActors[i], T = TIP[i], w = WAKE; if (!T.on) return; const m = f.move, S = f.state, x = a.bones.hips.matrixWorld.elements[12], jump = T.x != null && Math.abs(x - T.x) > .55 * Math.max(1, df) || T.a !== a; T.x = x; T.a = a; w.on = w.again = 0; w.x = x; w.h = '';
  if (S === 'attack' && m && !QUIET[m.kind] && (m.box || m.special)) { w.on = f.mt >= m.su - (m.light ? 6 : 8) && f.mt <= m.su + m.ac + 2; w.mv = m; w.pw = m.special ? 2 : m.light ? 0 : 1; w.lock = f.mt > m.su; w.again = m.special || m.hits > 1 ? 1 : 0; if (m.special) w.h = m.sp && m.sp.fx; }
  else if (S === 'superlock' && f.lock) { w.on = w.lock = w.again = 1; w.mv = f.lock; w.pw = 2; w.h = f.def.specials.super.fx; }
  trails.sample(i, T.t, w, a.id, f.drawFacing, df, f.hitstop > 0 || g.freeze > 0 && g.freezeBy !== f, jump);
}
const GIRTH = { deepseek: .42, muse: .46, grok: .2, claude: .2 }; // how far the front of a body is from its middle
// the blow lands where the picture shows it: on the fist or foot that did the work, when it is near the spot the rules name
function contact3(g, p, x, y) {
  OFF.x = x; OFF.y = y; OFF.z = .12; const n = p.att ? g.fighters.indexOf(p.att) : -1, i = p.proj ? -1 : n, T = i < 0 ? null : TIP[i], V = n < 0 ? null : fightActors[1 - n]; if (!V || !V.ready) return OFF; let b = null, m = 1e9;
  if (T && T.on) for (const t of T.t) { const d = Math.hypot(t[0] - x, t[1] - y), s = d - t[3] * .6; if (d < .9 && s < m) { m = s; b = t; } }
  if (b) { const d = Math.hypot(b[0] - x, b[1] - y), k = d > .45 ? .5 : 0; OFF.x = b[0] + (x - b[0]) * k; OFF.y = b[1] + (y - b[1]) * k; OFF.z = b[2]; } // a limb further off than 45 cm meets the rules half way
  if (T && fightActors[i].id === 'muse' && b) { OFF.x += p.dir * .14; return OFF; } // his arms end well past the bone, and his own belly is in the way
  if (OFF.y > .6) { const B = V.bones, c = (OFF.y > 1.15 ? B.chest : B.hips).matrixWorld.elements[12] - p.dir * ((GIRTH[V.id] || .17) + (p.k === 'block' || p.k === 'parry' ? .14 : 0)); if ((OFF.x - c) * p.dir > 0) OFF.x = c; } return OFF; // never deeper than the skin
}
function effects(g, Xw, Yw, df, view, sub = 1, df0 = df) { // df is 1 when the rules have just moved, else 0: everything that is thrown out comes once per step
  const lite = G3.tier < 2; for (const i of [0, 1]) { tips(i, df); wakes(g, i, df0); } for (const p of g.parts) { if (p._3) continue; p._3 = 1; const x = Xw(p.x || 0), y = Yw(p.y || 0);
    if (p.type === 'burst') { // tagged by js/fighter.js: dir away from the attacker, pw 1-3, k kind, att who struck, who was struck. Untagged: a body against the wall
      const q = contact3(g, p, x, y), near = g.fighters.reduce((a, b) => Math.abs(a.x - p.x) < Math.abs(b.x - p.x) ? a : b), pw = p.pw || clamp(Math.round((p.size - 24) / 19), 1, 3), many = tFrame - lastHit < 9 && p.k !== 'final' && (p.proj || pw < 3); lastHit = tFrame;
      if (p.k) { const by = p.att && (p.att.def.base || p.att.def).id, lock = p.att && !p.proj && p.att.lock, h = SUPER[by] || p.col; vfx.hit(q.x, q.y, q.z, p.dir, many ? 1 : pw, many ? 'rapid' : p.k, p.who, by && p.k === 'final' ? h : p.col, by); if (p.k === 'rapid' && lock) vfx.rush(by, lock.n, q.x, q.y, q.z, p.dir, h); else if (p.k === 'final' && by) vfx.finale(by, q.x, q.y, q.z, p.dir, h); const K = g.koInfo; if (K && !K.double && K.t < 3 && !g._ko3) { g._ko3 = 1; vfx.ko(q.x, q.y, q.z, p.dir, h || '#FFB45A', by); } } else vfx.hit(x, y, .1, Math.sign(near.x - p.x) || 1, 3, 'wall', near.id); }
    else if (p.k === 'block') { const q = contact3(g, p, x, y); vfx.block(q.x, q.y, q.z, p.dir, p.pw, p.col); } else if (p.k === 'parry') { const q = contact3(g, p, x, y); vfx.parry(q.x, q.y, q.z, p.dir); }
    else if (p.k === 'armour') { const q = contact3(g, p, x, y); vfx.armour(q.x, q.y, q.z, p.dir, p.col); }
    else if (p.type === 'dust') vfx.dust(x, lite ? 1 : 2, .9); else if (p.type === 'flash' && p.size === 160 && g.freeze > 30 && g.freezeBy) { const f = g.freezeBy; vfx.ignite(x, y, SUPER[who(f)] || p.col); } else if (p.type === 'flash') { const k = clamp((p.size || 60) / 160, .3, 1); vfx.burst(x, y, p.col, (lite ? 20 : 60) * k, .13 * (.45 + .55 * k), k); } else if (p.type === 'shock') { vfx.dust(x, 5, 1.4); vfx.skirt(x, 14, .055); vfx.glints(x, .15, .1, 8, p.col || '#FFE2B0', .06, { vy: .03 }); }
    else if (p.type === 'ring' && p.size > 50) vfx.pulse(x, y, p.col, p.size / 100);
    else if (p.type === 'pillar') { const f = g.fighters.reduce((a, b) => Math.abs(a.x - p.x) < Math.abs(b.x - p.x) ? a : b); vfx.rise(x, p.col, (f.def.base || f.def).id, f.facing); }
    else if (p.type === 'flame' || p.type === 'dot' || p.type === 'spark') { if (lite && Math.random() < .5) continue; vfx.add(p.type === 'flame' ? 'glow' : 'spark', x, y, .15, { vx: (p.vx || 0) / 100, vy: -(p.vy || 0) / 100, s: (p.size || 3) / (p.type === 'flame' ? 40 : 75), st: p.type === 'spark' ? 1.5 : 0, tr: p.type === 'spark', life: p.life, c: vfx.col(p.col || '#fff', p.type === 'flame' ? .9 : 2.4) }); } }
  thrown.palm = f => { const A = fightActors[g.fighters.indexOf(f)]; if (!A || !A.ready) return null; const a = A.bones.handL.matrixWorld.elements, b = A.bones.handR.matrixWorld.elements; return [(f.drawFacing > 0 ? Math.max(a[12], b[12]) : Math.min(a[12], b[12])) + .08 * f.drawFacing, (a[13] + b[13]) / 2]; }; // a beam leaves from between the palms
  thrown.step(g, Xw, Yw, vfx, df); for (const [p, o] of thrown.live) { o.visible = !hid || p.owner !== hid; if (sub < 1 && !p.beam) o.position.x -= p.vx * (1 - sub) / 100; }
  // a heavy body: the floor answers his stomps, slams and charges, and the ritual stomp of his entrance and his win
  if (df) g.fighters.forEach((f, i) => { const A = fightActors[i]; if (f.def.style !== 'sumo' || !A) return; const m = f.state === 'attack' && f.move, x = Xw(f.x), s = f.drawFacing, at = (v, k) => v >= k && A._d3 < k; let v = m ? f.mt : f.state === 'intro' ? f.t - (f.side ? 78 : 0) : f.state === 'win' ? f.t : -1; if (A._dm !== f.state + (m ? m.anim : '')) { A._dm = f.state + (m ? m.anim : ''); A._d3 = -1; }
    if (m && at(v, m.su)) { const a = m.anim; if (a === 'lkick') vfx.dust(x + .9 * s, 8, 1.5); else if (a === 'slam' || a === 'sweep') vfx.dust(x + .6 * s, 4, 1.2); else if (a === 'lunge' || a === 'hkick' || a === 'crush') vfx.dust(x - .4 * s, 3, 1.1); } else if (f.state === 'intro' && at(v, 50) || f.state === 'win' && at(v, 46)) vfx.dust(x + .3 * s, 8, 1.5); A._d3 = v; });
  for (const p of g.projs) if (p.active && !p.beam && (!hid || p.owner !== hid)) { const x = Xw(p.x), y = Yw(p.y), c = p.col || (p.owner && p.owner.def.color) || '#fff'; if (df) { if (!SOLID[p.type]) vfx.add('glow', x, y, -.25, { s: Math.min(p.w / 46, 1.3), life: 3, c: vfx.col(c, .55) }); if (!lite) vfx.add('spark', x - p.dir * p.w / 220, y + (Math.random() - .5) * p.h / 110, .1, { vx: -p.vx / 400, vy: (Math.random() - .5) * .02, s: .03, st: 1.4, tr: 1, life: 14, c: vfx.col(c, 3) }); const l = vfx.lights[p.owner && p.owner.side ? 1 : 0]; const lv = SOLID[p.type] ? 2 : 3; if (l.v < lv) { l.p.position.set(x, y, 1.1); l.p.color.set(c); l.v = lv; } } }
  if (df && g._ko3 && !g.koInfo) g._ko3 = 0;
  if (df) g.fighters.forEach((f, i) => { const A = fightActors[i]; if (!A || !A.ready || f.hp <= 0 || f.alpha <= .5) { if (A) A._oc = 0; return; } const id = who(f), h = SUPER[id] || f.def.color; if (g.freeze > 0 && g.freezeBy === f) { if (!hid || hid !== f) vfx.gather(46 - g.freeze, A.bones, h, id); } else if (f.oc && hid !== f) vfx.aura(tFrame | 0, A.bones, h, id); if (f.oc && !A._oc) vfx.blaze(Xw(f.x), Yw(f.y) + 1.1, h); A._oc = f.oc ? 1 : 0;
    const m = f.state === 'attack' && f.move; if (m && m.rain && f.mt > 4 && f.mt < m.su + 14) vfx.summon(A.bones, f.mt - m.su); });
}

// ---------- menus: one or two fighters posed on their home stage ----------
// o: { stage, actors: [{ def, pose, x, y, z, yaw, face, expr, slot }], cam: { p:[], t:[], fov, roll }, dt }
G3.scene = function (o) {
  if (G3.lost) return; const nw = menu !== o.id; menu = o.id; if (fightScene) { fightScene = null; warm(); dropActors(); thrown.clear(); vrest = 0; G3.cine = 0; G3.cineId = null; hudTo(1); } setStage(o.stage in LOOK ? o.stage : 'library'); stage.g.position.x = floor.position.x = floor.material.userData.u.uGoff.value = 0; const df = o.dt == null ? 1 : o.dt; tFrame += df; stage.react(null, df, G3.tier); stage.dim.value += ((o.dim == null ? .55 : o.dim) - stage.dim.value) * (nw ? 1 : .15); floor.material.userData.u.uDim.value = lerp(.3, 1, stage.dim.value); cues({}, 99, stage.look);
  o.actors.forEach((q, i) => { const a = actorFor(i, q.def); if (!a.ready) return; a.update(q.pose, { dt: df, spin: q.pose.twist || 0, speed: q.speed || .2, face: q.face || 1, x: q.x || 0, y: q.y || 0, z: q.z || 0, scale: q.def.scale * 1.08, grounded: true, strike: false, expr: q.expr || 'normal', blink: tFrame % 230 < 7, t: tFrame, yaw: q.yaw == null ? 22 : q.yaw, yawK: q.yawK == null ? .9 : q.yawK, look: q.look == null ? 30 : q.look, reset: q.reset, glow: q.glow || 0, glowC: q.glowC });
    const r = rigOf(a.sway), ec = o.edge && o.edge[i], b = BASE[i ? 0 : 1]; r.uOwnL.value.setRGB(0, 0, 0); r.uOwnR.value.setRGB(0, 0, 0); if (ec) { cc.set(ec).multiplyScalar(7); r[i ? 'uOwnL' : 'uOwnR'].value.setRGB(cc.r - b.r, cc.g - b.g, cc.b - b.b); } }); // edge: the rival's colour on the side that faces him
  dropActors(o.actors.length);
  for (const a of fightActors) if (a) embers(a, df);
  vfx.step(df); vfx.weather(stage.look.parts, stage.look.pc, 0, G3.tier < 2); lights(0, o.actors.reduce((m, q) => Math.max(m, Math.abs(q.x || 0)), 0) + 1.7); const c = o.cam; if (c.plane) planeCam(...c.plane); else lookCam(new THREE.Vector3(...c.p), new THREE.Vector3(...c.t), c.fov || 32, c.roll || 0);
  const sm = post.fin.uniforms.smear.value; sm.z *= .8; if (sm.z < .004) sm.z = 0; present();
};
// ---------- portraits: each fighter photographed once per outfit, for tiles and the health-bar faces ----------
const shots = new Map(), queue = []; let studio, busy = false;
G3.portrait = function (def, expr = 'normal') {
  if (!G3.ok) return null;
  const id = (def.base || def).id, k = (def.isAGI ? 'agi-' + id : id) + '/' + (def.skin || 'std') + '/' + expr; let e = shots.get(k); if (e) return e.ok ? e.c : null;
  e = { c: document.createElement('canvas'), ok: false, def, expr, id }; shots.set(k, e); queue.push(e); pump(); return null;
};
G3.onPortrait = null;
function pump() { if (busy || !queue.length) return; busy = true; const e = queue.shift(); Promise.all([detail, model(e.id)]).then(() => setTimeout(() => { try { if (!G3.lost) snap(e); } catch (x) { console.error('[3D] portrait', x); } busy = false; pump(); }, 0), () => { busy = false; pump(); }); }
function snap(e) {
  const N = 448, BG = [13, 11, 17]; if (!studio) { const sc = new THREE.Scene(), L = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); sc.add(l); return l; };
    studio = { post: new Post(R), rt: new THREE.WebGLRenderTarget(N, N, { depthBuffer: false }), cut: new THREE.WebGLRenderTarget(N, N, { samples: 4 }), sc, cam: new THREE.PerspectiveCamera(20, 1, .1, 30), bg: new THREE.Color('#0d0b11') }; studio.post.size(N, N); studio.post.fin.uniforms.vig.value = 0;
    sc.environment = pm.fromScene(envScene('observatory'), .03).texture; L('#ffe6c4', 4.2, 2.5, 4, 5); studio.rim = L('#fff', 7, -4, 2.5, -4); L('#7fb4ff', 4.5, 5, 2.5, -3); }
  const { sc, post: P, rt, cut } = studio; P.size(N, N); clearTimeout(studio.rest); studio.rest = setTimeout(() => { P.free(); rt.dispose(); cut.dispose(); }, 3000); // 20 MB that nobody needs during a fight
  const a = new Actor3D(e.def, { lite: true, shells: 10 }); if (!a.bones || !a.bones.head) { a.dispose(); for (const [k, q] of shots) if (q === e) shots.delete(k); return; } /* its maps were given back to a fight meanwhile: the next question asks again */ studio.rim.color.set(e.def.color).lerp(new THREE.Color('#fff'), .4); sc.background = studio.bg; sc.add(a.root); const pose = idlePose(20, e.def);
  for (let i = 0; i < 3; i++) a.update(pose, { dt: 1, speed: 1, face: 1, x: 0, y: 0, z: 0, scale: 1, grounded: true, strike: false, expr: e.expr, blink: false, t: 20, yaw: 58, yawK: 1, look: 40, reset: true });
  a.root.updateMatrixWorld(true); const h = a.bones.head.getWorldPosition(new THREE.Vector3()), f = FRAME[e.id] || [0, -.03, 4.2]; studio.cam.position.set(h.x + f[0] + .25, h.y + f[1] + .02, f[2]); studio.cam.lookAt(h.x + f[0], h.y + f[1], 0); studio.cam.updateMatrixWorld();
  // two pictures: the finished one on a near-black ground, and the bare figure, whose alpha is the cut-out
  const tm = R.toneMapping, cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(), px = new Uint8Array(N * N * 4), al = new Uint8Array(N * N * 4); R.toneMapping = THREE.NoToneMapping; P.render(sc, studio.cam, rt); R.readRenderTargetPixels(rt, 0, 0, N, N, px);
  sc.background = null; R.setClearColor(0, 0); R.setRenderTarget(cut); R.clear(); R.render(sc, studio.cam); R.readRenderTargetPixels(cut, 0, 0, N, N, al); R.setRenderTarget(null); R.setClearColor(cc, ca); R.toneMapping = tm; sc.remove(a.root); a.dispose();
  // light without a body (flames, crystal, glow) counts by its brightness; the ground is taken back out of every edge pixel
  e.c.width = e.c.height = N; const x = e.c.getContext('2d'), im = x.createImageData(N, N), D = im.data; for (let y = 0; y < N; y++) for (let i = 0; i < N; i++) { const s = ((N - 1 - y) * N + i) * 4, d = (y * N + i) * 4, l = (Math.max(px[s], px[s + 1], px[s + 2]) - 26) / 255 * 1.4, k = Math.min(1, Math.max(al[s + 3] / 255, l)); if (k < .02) continue; for (let c = 0; c < 3; c++) D[d + c] = (px[s + c] - BG[c] * (1 - k)) / k; D[d + 3] = k * 255; }
  x.putImageData(im, 0, 0); e.ok = true; if (G3.onPortrait) G3.onPortrait();
}
// chest-up: the head fills under half of the picture and both shoulders are in it
const FRAME = { claude: [-.05, -.06, 2.95], gpt: [.02, -.07, 2.35], gemini: [0, -.05, 2.45], grok: [0, -.05, 2.5], deepseek: [0, 0, 3.45], muse: [.04, -.06, 4.3] };
G3.debug = () => ({ info: R.info.render, actors: fightActors, scene, cam, stage, R, post, THREE, vfx, makeMaterial, key });
