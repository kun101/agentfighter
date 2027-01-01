// Tech Fighter 3D: owns the WebGL canvas under the 2D overlay and mirrors whatever the fight or menu is doing into a lit 3D scene.
// 100 game units = 1 metre, and the plane the fighters move in (z = 0) lines up with the 2D overlay to the pixel.
import * as THREE from 'three';
import { Actor3D, model, modelReady } from './actor.js';
import { loadDetail, makeMaterial, RIG, rigOf } from './materials.js';
import { data, hasData } from './assets.js';
import { Stage3D, LOOK, envScene } from './stage.js';
import { Post } from './post.js';
import { VFX } from './vfx.js';
import { Shots } from './shots.js';

const clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), DIST = 9.2, EYE = 1.42;
const G3 = { ok: false, tier: 2, px: 1 }; window.G3 = G3;
let R, canvas, post, scene, cam, key, vfx, thrown, stage, stageKey, envs = new Map(), pm, floor, shadow, refl, detail, fightActors = [], fightScene = null, tFrame = 0, menu = null;

G3.init = function (cv, lite) {
  canvas = cv;
  try { R = new THREE.WebGLRenderer({ canvas, antialias: !!lite, alpha: false, powerPreference: 'high-performance', stencil: false }); } catch (e) { return false; }
  if (!R.capabilities.isWebGL2) return false;
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.setClearColor(0x07060c, 1); R.info.autoReset = true;
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); G3.lost = true; }); canvas.addEventListener('webglcontextrestored', restored);
  pm = new THREE.PMREMGenerator(R); scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(30, 1, .1, 200); // never parented: three strips mirroring from a camera it updates itself
  key = new THREE.DirectionalLight(0xffffff, 3); key.castShadow = true; key.shadow.mapSize.set(lite ? 1024 : 2048, lite ? 1024 : 2048); Object.assign(key.shadow.camera, { left: -4.6, right: 4.6, top: 4.2, bottom: -2.2, near: 1, far: 22 }); key.shadow.bias = -.0004; key.shadow.normalBias = .02; key.shadow.radius = lite ? 3 : 4; scene.add(key, key.target);
  vfx = new VFX(scene); thrown = new Shots(scene); post = new Post(R); G3.tier = lite ? 1 : 2;
  floor = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), floorMat()); floor.receiveShadow = true; floor.renderOrder = -5; scene.add(floor);
  detail = loadDetail().catch(e => console.error('[3D] detail', e)); G3.ok = true; return true;
};
// what was baked on the graphics chip (room light, mirrors, the portrait studio) is gone after a loss: bake it again on next use
function restored() { G3.lost = false; envs.clear(); pm.dispose(); pm = new THREE.PMREMGenerator(R); refl = null; studio = null; if (stageKey) scene.environment = envOf(stageKey); }
function envOf(k) { if (!envs.has(k)) envs.set(k, pm.fromScene(envScene(k), .03).texture); return envs.get(k); }
// what stands on or near the floor darkens it: a few balls per fighter (ankles, toes and hips; then chest and head, which phones leave out)
const CON = Array.from({ length: 14 }, () => new THREE.Vector4()), BALLS = [['footL', .12], ['footR', .12], ['toeL', .11], ['toeR', .11], ['hips', .26], ['chest', .24], ['head', .15]], cv = new THREE.Vector3();
function contact() {
  floor.material.userData.u.uConN.value = G3.tier > 1 ? 14 : 10;
  for (let i = 0; i < 2; i++) { const a = fightActors[i], on = a && a.ready && a.root.visible, k = on ? Math.abs(a.body.scale.y) : 1;
    BALLS.forEach(([b, r], j) => { const q = CON[j < 5 ? i * 5 + j : 5 + i * 2 + j], o = on && a.bones[b]; if (!o) { q.w = 0; return; } cv.setFromMatrixPosition(o.matrixWorld); q.set(cv.x, Math.max(cv.y, .05), cv.z, r * k); }); }
}
function floorMat() {
  const u = { uRef: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uGloss: { value: 0 }, uFade: { value: new THREE.Color() }, uDim: { value: 1 }, uBaked: { value: 0 }, uGmap: { value: null }, uGproj: { value: new THREE.Matrix4() }, uGoff: { value: 0 }, uGgain: { value: 1 }, uGsat: { value: 1 }, uGk: { value: 1 }, uCon: { value: CON }, uConN: { value: 14 } }, m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, metalness: 0, envMapIntensity: .5 }); m.userData.u = u;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); s.vertexShader = 'varying vec3 vWp;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = 'varying vec3 vWp; uniform sampler2D uRef; uniform vec2 uRes; uniform float uGloss, uDim, uBaked; uniform vec3 uFade; uniform sampler2D uGmap; uniform mat4 uGproj; uniform float uGoff, uGgain, uGsat, uGk; uniform vec4 uCon[14]; uniform int uConN;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `
      { vec3 base = diffuseColor.rgb; float sh = 1.; if (uBaked > .5) { vec4 q = uGproj * vec4(vWp.x - uGoff, vWp.yz, 1.); vec3 t = texture2D(uGmap, clamp(vec2(1. - abs(1. - abs(q.x / q.w * .5 + .5)), q.y / q.w * .5 + .5), .001, .998)).rgb; t = (t * t * (t * .305306011 + .682171111) + t * .012522878) * uGgain * uGk; base = mix(vec3(dot(t, vec3(.3, .59, .11))), t, uGsat); }
        float oc = 1.; for (int i = 0; i < 14; i++) { if (i >= uConN) break; vec3 d = uCon[i].xyz - vWp; float q = dot(d, d) + 1e-5; oc *= 1. - clamp(uCon[i].w * uCon[i].w * max(d.y, 0.) / (q * sqrt(q)), 0., 1.) * .88; }
        #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
          sh = getShadowMask();
        #endif
        if (uBaked > .5) outgoingLight = base * 1.15 * mix(vec3(.30, .31, .38), vec3(1.), sh);
        outgoingLight *= mix(vec3(.10, .10, .14), vec3(1.), oc);
        vec2 uv = gl_FragCoord.xy / uRes; float fr = .25 + .75 * pow(1. - saturate(dot(normalize(vViewPosition), normal)), 3.);
        if (uGloss > .01) { vec3 r = vec3(0.); float ld = mix(4.2, 1.8, uGloss); vec2 tp = vec2(1. / uRes.y * 9.) * vec2(.6, 1.6); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -.5 : .5, i == 1 || i == 2 ? -.5 : .5); r += textureLod(uRef, vec2(1. - uv.x, uv.y) + o * tp, ld).rgb; } outgoingLight += r * .25 * uGloss * fr * .9 * mix(.5, 1., oc); }
        float e = uBaked > .5 ? 0. : smoothstep(6., 16., -vWp.z); outgoingLight = mix(outgoingLight, uFade, e) * uDim; }
      #include <opaque_fragment>`).replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>');
  };
  return m;
}
G3.size = function (w, h) { G3.w = Math.max(2, w | 0); G3.h = Math.max(2, h | 0); R.setPixelRatio(1); R.setSize(G3.w, G3.h, false); if (G3.tier > 0) post.size(G3.w, G3.h, G3.tier > 1 ? 4 : 2); else post.free(); };
// t: 0 light, 1 phone, 2 full. bare: no shadows either, for devices with almost no graphics power
G3.setTier = function (t, bare) { if (!G3.ok) return; key.castShadow = !bare; if (G3.tier === t) return; G3.tier = t; G3.size(G3.w || 2, G3.h || 2); };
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
  const c = new THREE.Color(L.sky[1]).multiplyScalar(.25); scene.background = c; const fu = floor.material.userData.u; fu.uGloss.value = L.gloss; fu.uFade.value.copy(c); floor.material.map = null; floor.material.color.set(L.floor); floor.material.roughness = 1 - L.gloss * .6; floor.material.needsUpdate = true; fu.uGsat.value = L.gsat; fu.uGk.value = L.gk; cue.d = cue.k = cue.r = 1; cue.l = cue.rr = 0; fu.uBaked.value = 0; floor.scale.set(60, 1, 60); floor.position.set(8, 0, -24); stage.g.position.x = 0;
  grade(post, L); vfx.clear(); const s = stage;
  s.p.then(() => { if (stage !== s || !s.ready) return; if (s.ground) { fu.uGmap.value = s.ground.map; fu.uGproj.value.copy(s.ground.proj); fu.uGgain.value = s.ground.gain; fu.uBaked.value = 1; } });
}
// pictures behind the fighters go soft like a long lens: a touch in a fight on full graphics, clearly in the dramatic cameras and menus
let blurK = 0;
function blur() { const t = menu ? 1 : G3.cine > 0 ? 1 : 0; blurK += (t - blurK) * (menu ? 1 : .16); if (blurK < .01) blurK = 0; stage.blur(blurK, G3.tier > 1 ? 2.4 : 0); }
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
function planeCam(x0, x1, y0, y1, ex, ey, d) { cam.position.set(ex, ey, d); cam.rotation.set(0, 0, 0); cam.updateMatrixWorld(); const n = .3, k = n / d; cam.near = n; cam.far = 160; cam.projectionMatrix.makePerspective((x0 - ex) * k, (x1 - ex) * k, (y1 - ey) * k, (y0 - ey) * k, n, 160, cam.coordinateSystem); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
function lookCam(p, t, fov, roll = 0) { cam.position.copy(p); cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.lookAt(t); cam.updateMatrixWorld(); cam.near = .1; cam.far = 160; cam.fov = fov; cam.aspect = G3.w / G3.h; cam.updateProjectionMatrix(); }
const mir = new THREE.PerspectiveCamera(), FLIP = new THREE.Matrix4().makeScale(1, -1, 1);
function reflect() {
  const fu = floor.material.userData.u; if (G3.tier < 1 || stage.look.gloss < .2) { fu.uGloss.value = 0; return; } fu.uGloss.value = stage.look.gloss;
  const half = G3.tier > 1 ? 1 : 2, w = G3.w >> half, h = G3.h >> half; if (!refl || refl.width !== w || refl.height !== h) { if (refl) refl.dispose(); refl = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); } fu.uRef.value = refl.texture; fu.uRes.value.set(G3.w, G3.h);
  // draw the world upside down through the floor; the winding flips with it
  const v = floor.visible, sh = key.castShadow, V = cam.matrixWorldInverse.clone(), M = cam.matrixWorld.clone(); floor.visible = false; cam.matrixAutoUpdate = false; R.shadowMap.autoUpdate = false; const P = cam.projectionMatrix.clone(); cam.matrixWorldInverse.copy(V).multiply(FLIP); cam.matrixWorld.copy(cam.matrixWorldInverse).invert();
  cam.projectionMatrix.premultiply(new THREE.Matrix4().makeScale(-1, 1, 1)); cam.matrixWorldAutoUpdate = false; R.setRenderTarget(refl); R.render(scene, cam); R.setRenderTarget(null); fu.uRef.value = refl.texture;
  cam.projectionMatrix.copy(P); cam.matrixWorld.copy(M); cam.matrixWorldInverse.copy(V); cam.matrixAutoUpdate = true; cam.matrixWorldAutoUpdate = true; floor.visible = v; R.shadowMap.autoUpdate = true;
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
const LAMP = { claude: ['head', '#ff9a3c', .9], grok: ['head', '#b9a8ff', 1.1], gpt: ['head', '#3fe0a0', .35] }, FIRES = ['#ffb060', '#ff5fb0', '#5fb4ff'].map(c => new THREE.Color(c));
function lamps() {
  for (const a of fightActors) if (a && a.ready) { const r = rigOf(a.sway), q = LAMP[a.id], c = r.uLampC.value, k = 1 + Math.min(1, a.glow || 0); if (a.fireP) { const t = tFrame / 60 % 3, i = t | 0; cv.copy(a.fireP); c.copy(FIRES[i]).lerp(FIRES[(i + 1) % 3], t - i).multiplyScalar(2.2 * k); } else if (q && a.bones[q[0]]) { cv.setFromMatrixPosition(a.bones[q[0]].matrixWorld); c.set(q[1]).multiplyScalar(q[2] * k); } else { c.setRGB(0, 0, 0); continue; } r.uLampP.value.copy(cv).applyMatrix4(cam.matrixWorldInverse); }
}
function present() {
  fronts(); lamps(); contact(); blur(); vfx.flush(tFrame); const U = post.fin.uniforms; U.time.value = tFrame % 997; U.sharp.value = G3.tier > 1 ? .3 : 0; if (stage) { stage.time.value = tFrame; }
  if (G3.tier > 0) { R.toneMapping = THREE.NoToneMapping; reflect(); post.render(scene, cam); } else { reflect(); R.toneMapping = THREE.CustomToneMapping; R.toneMappingExposure = 1; R.setRenderTarget(null); R.render(scene, cam); }
}
function actorFor(slot, def, opts) { let a = fightActors[slot]; if (!a || a.def !== def || a.lite !== (G3.tier < 2)) { if (a) a.dispose(); a = fightActors[slot] = new Actor3D(def, Object.assign({ lite: G3.tier < 2 }, opts)); a.lite = G3.tier < 2; scene.add(a.root); } return a; }
const EMBER = ['#FF3A4A', '#FF9A2A', '#FFE04A', '#3FE08A', '#3FB8FF', '#A05BFF', '#FF4FB0'];
function embers(a, df) { // sparks lifting off a burning head
  if (!df || !a.fireP || !a.root.visible || Math.random() > (G3.tier < 2 ? .12 : .26) * df) return; const p = a.fireP, k = a.fire.userData.u.uK.value;
  vfx.add('spark', p.x + (Math.random() - .5) * .3 * k, p.y + (.05 + Math.random() * .4) * k, p.z + (Math.random() - .5) * .25, { vx: (Math.random() - .5) * .006, vy: .008 + Math.random() * .012, s: .012 + Math.random() * .01, st: 1.3, tr: 1, life: 26 + Math.random() * 20, c: vfx.col(EMBER[Math.random() * 7 | 0], 3) });
}
function dropActors(n = 0) { for (let i = n; i < fightActors.length; i++) if (fightActors[i]) { fightActors[i].dispose(); fightActors[i] = null; } }

// ---------- fight ----------
const shot = { k: 0, p: new THREE.Vector3(), t: new THREE.Vector3(), f: 30, r: 0 };
G3.fight = function (g, view) { // view: { W, H, GROUND, zoom, fx, sx, sy }
  if (G3.lost) return; const { W, H, GROUND: GR } = view, first = fightScene !== g; if (first) { fightScene = g; menu = null; dropActors(); thrown.clear(); g._f3 = g.frame; g._fx = new Set(); shot.k = 0; }
  setStage(g.stageId in LOOK ? g.stageId : 'library'); stage.g.visible = true; floor.visible = true; stage.g.position.x = floor.position.x = floor.material.userData.u.uGoff.value = 8;
  const df = clamp(g.frame - g._f3, 0, 4); g._f3 = g.frame; tFrame += Math.max(df, g.freeze > 0 ? 1 : 0); const Xw = x => x / 100, Yw = y => (GR - y) / 100;
  const ay = GR + 34, z = view.zoom, lx = x => view.fx + (x - view.fx) / z - view.sx / z, ly = y => ay + (y - ay) / z - view.sy / z;
  const mid = (g.camX + W / 2) / 100;
  const A = [0, 1].map(i => actorFor(i, g.fighters[i].def)); const SF = G3.only;
  g.fighters.forEach((f, i) => {
    const a = A[i], o = g.fighters[1 - i]; if (!a.ready) return; const S = f.state, m = f.move, strike = S === 'attack' && m, stopped = f.hitstop > 0 || (g.freeze > 0 && g.freezeBy !== f), air = f.y < GR - 2;
    let sp = .42; if (strike) { const t = f.mt; const wh = Math.min(3, m.su * .35); sp = t > m.su - wh && t <= m.su + m.ac ? 1 : t <= m.su ? .6 : t < m.su + m.ac + m.rc * .3 ? .45 : .26; } else if (S === 'hit' || S === 'locked' || S === 'block') sp = f.t < 5 ? 1 : .5; else if (S === 'juggle') sp = f.t < 5 ? .9 : .5; else if (S === 'splat') sp = .95; else if (S === 'slip' || S === 'run') sp = .7; else if (S === 'stand' && Math.abs(f.vx) > .5) sp = .5; else if (S === 'stand') sp = .22; else if (S === 'dash') sp = .8; else if (S === 'throwing' || S === 'superlock') sp = .8; else if (S === 'down' || S === 'ko' || S === 'getup') sp = .35; else if (S === 'win' || S === 'intro' || S === 'lose') sp = .16;
    const reset = a.last && (Math.abs(a.last.x - f.x) > 200) || a.rd !== g.round && !(a.rd = 0); a.rd = g.round; a.last = { x: f.x }; const dt = stopped ? 0 : Math.max(df, g.freezeBy === f && g.freeze > 0 ? 1 : 0);
    if (f.hitstop > 0 && !a.hs && f.shakeT > 0) a.hit(-f.facing * f.drawFacing, .05 + f.hitstop * .012); a.hs = f.hitstop > 0;
    const jx = f.hitstop > 0 && f.shakeT > 0 ? (tFrame % 2 ? 1 : -1) * Math.min(.05, .015 + f.hitstop * .004) : 0; if (f.hitstop > 0 && f.shakeT > 0 && df === 0) tFrame += .5;
    const pose = smoothPose(f, g.frame); let glow = f.oc && f.hp > 0 ? .9 : 0, gc = '#FF5A2E'; if (strike && m.super || (g.freeze > 0 && g.freezeBy === f)) { glow = 2.2; gc = f.def.specials.super.fx || f.def.color; } else if (strike && m.special) { glow = 1; gc = f.def.color; }
    const lim = S === 'win' || S === 'intro', side = S === 'slip' ? f.slipDir * .62 * Math.sin(Math.PI * clamp(f.t / 24, 0, 1)) : 0; // a slip really steps out of the line
    const spin = pose.twist || 0;
    a.update(pose, { dt, speed: sp, face: f.drawFacing, x: Xw(f.x) + jx, y: Yw(f.y), z: side, spin, scale: f.def.scale * 1.08 * (f.scaleMul || 1), grounded: !air && !['juggle', 'thrown', 'air', 'splat'].includes(S), strike: !!strike, expr: f.exprNow(), blink: (g.frame + i * 77) % 210 < 7, t: g.frame, alpha: f.alpha, flash: [0, .1, .26][Math.min(2, Math.ceil(f.flashNow))], glow, glowC: gc, reset, yaw: lim ? 18 : null, yawK: S === 'win' ? .8 : .55, look: lim ? 40 : null });
  });
  const over = (g.phase === 'roundEnd' && g.endInfo) ? null : null; void over; void o3;
  for (const a of fightActors) if (a) embers(a, df);
  effects(g, Xw, Yw, df, view); vfx.step(Math.max(df, g.freeze > 0 ? 1 : 0)); vfx.weather(stage.look.parts, stage.look.pc, mid, G3.tier < 2);
  fightCues(g, df); floor.material.userData.u.uDim.value = lerp(.25, 1, stage.dim.value);
  lights((g.fighters[0].x + g.fighters[1].x) / 200, Math.abs(g.fighters[0].x - g.fighters[1].x) / 200 + 1.7); planeCam(Xw(lx(0) + g.camX), Xw(lx(W) + g.camX), Yw(ly(H)), Yw(ly(0)), mid + (view.fx - W / 2) / 100 * (1 - 1 / z), EYE, DIST / z);
  cine(g, view, df); const sm = post.fin.uniforms.smear.value; const pw = g.frameFx ? .16 : g.freeze > 30 ? .10 : clamp(g.punch * 1.1, 0, .07); sm.z += (pw - sm.z) * (pw > sm.z ? 1 : .25); if (sm.z < .004) sm.z = 0;
  const fx = g.koInfo && g.koInfo.t < 30 ? g.koInfo.def : g.freeze > 0 ? g.freezeBy : null; if (fx) { const q = new THREE.Vector3(Xw(fx.x), Yw(fx.y) + 1.1, 0).project(cam); sm.x = q.x * .5 + .5; sm.y = q.y * .5 + .5; } else { sm.x = .5; sm.y = .45; }
  present();
};
const o3 = 0;
// menus and fights sample the pose curves continuously; the rules step them
function smoothPose(f, frame) { window.POSE_SMOOTH = true; try { return f.currentPose(frame); } finally { window.POSE_SMOOTH = false; } }
// dramatic cameras: entrance, super activation, knockout and win pose. The HUD and fight logic never notice.
let headY = 0, headOn = null;
function cine(g, view, df) {
  const K = (k, p, t, f, r = 0) => { shot.p.copy(p); shot.t.copy(t); shot.f = f; shot.r = r; return k; }; let k = 0; const port = G3.w / G3.h < 1.3, [a, b] = g.fighters, P = f => fightActors[g.fighters.indexOf(f)], V = (x, y, z) => new THREE.Vector3(x, y, z), X = f => f.x / 100, hy = f => (view.GROUND - f.y) / 100;
  // keep heads clear of the health bars: lift the aim when a fighter's head would rise into them (d metres away, fov f)
  const clear = (f, y, d, fv) => { const A = P(f), h = A && A.ready ? A.bones.head.getWorldPosition(new THREE.Vector3()).y + (A.fire ? .74 : .52) * f.def.scale : 0, want = Math.min(y + .75, Math.max(y, h - d * Math.tan(fv * Math.PI / 360) * (port ? .74 : .7))); headY = g.freeze > 0 || g.phase === 'roundEnd' || g.phase === 'intro' || g.phase === 'ko' ? (headOn === f ? headY + (want - headY) * .12 : want) : want; headOn = f; return headY; };
  if (g.phase === 'intro' && g.pt < 158) { const f = g.pt < 78 ? a : b, u = clamp((g.pt < 78 ? g.pt : g.pt - 78) / 78, 0, 1), s = f.facing, h = f.def.scale; k = K(1, V(X(f) + s * lerp(1.5, 1.05, ease(u)), lerp(.7, 1.25, ease(u)) * h, lerp(3.9, 3.3, u) * (port ? 1.25 : 1)), V(X(f) + s * (port ? 0 : .32), clear(f, lerp(1.38, 1.5, u) * h, 3.5 * (port ? 1.25 : 1), 36), 0), 36, s * .03); }
  else if (g.freeze > 0 && g.freezeBy) { const f = g.freezeBy, u = clamp((46 - g.freeze) / 46, 0, 1), s = f.drawFacing; k = K(1, V(X(f) + s * lerp(1.35, .95, ease(u)), .72 + hy(f), lerp(2.5, 2.9, u) * (port ? 1.3 : 1)), V(X(f) + s * (port ? 0 : .18), clear(f, 1.36 * f.def.scale + hy(f), 2.9 * (port ? 1.3 : 1), 39), 0), 39, -s * .09); }
  else if (g.phase === 'ko' && g.koInfo && g.koInfo.t > 3 && g.koInfo.t < 96 && !g.koInfo.double) { const d = g.koInfo.def, at = g.koInfo.att, u = clamp(g.koInfo.t / 92, 0, 1), s = Math.sign(d.x - at.x) || 1, m = (X(d) * .62 + X(at) * .38); k = K(clamp((96 - g.koInfo.t) / 14, 0, 1), V(m + s * lerp(-1.9, -.5, ease(u)), lerp(.55, .9, u), lerp(4.1, 4.9, u) * (port ? 1.5 : 1)), V(m, clear(at, 1.24 + hy(d) * .5, 4.6 * (port ? 1.5 : 1), 37), 0), 37, s * .05); }
  else if (g.phase === 'roundEnd' && g.endInfo && g.endInfo.winner && g.pt > 26) { const w = g.endInfo.winner, u = ease(clamp((g.pt - 26) / 40, 0, 1)), s = w.drawFacing, q = (g.pt - 26) * .0016; k = K(u, V(X(w) + s * (1.3 - q * 2), .95, (P(w) && P(w).fire ? 4.7 : 4.1) * (port ? 1.35 : 1)), V(X(w) + s * (port ? 0 : .35), clear(w, 1.16 * w.def.scale, (P(w) && P(w).fire ? 4.7 : 4.1) * (port ? 1.35 : 1), 35), 0), 35, 0); }
  G3.cine = k; if (k <= 0) return; if (k >= 1) { lookCam(shot.p, shot.t, shot.f, shot.r); return; }
  const p0 = cam.position.clone(), M0 = cam.projectionMatrix.clone(), q0 = cam.quaternion.clone(); lookCam(shot.p, shot.t, shot.f, shot.r * k); const e = ease(k); cam.position.lerpVectors(p0, shot.p, e); cam.quaternion.slerpQuaternions(q0, cam.quaternion.clone(), e); cam.updateMatrixWorld(); for (let i = 0; i < 16; i++) cam.projectionMatrix.elements[i] = lerp(M0.elements[i], cam.projectionMatrix.elements[i], e); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
}
// where a world point lands on the overlay, for speech bubbles and numbers while a dramatic camera runs
G3.project = function (x, y, view) { const v = new THREE.Vector3(x / 100, (view.GROUND - y) / 100, 0).project(cam); return [(v.x * .5 + .5) * view.W, (.5 - v.y * .5) * view.H]; };
const SOLID = { ram: 1, puff: 1, whale: 1, tsunami: 1, saturn: 1 }; let lastHit = -99; // multi-hit moves would otherwise pile flash on flash until nothing is visible
function effects(g, Xw, Yw, df, view) {
  const lite = G3.tier < 2; for (const p of g.parts) { if (p._3) continue; p._3 = 1; const x = Xw(p.x || 0), y = Yw(p.y || 0);
    if (p.type === 'burst') vfx.hit(x, y, p.dir || (Math.cos(p.rot || 0) > 0 ? 1 : -1), Math.min(clamp(Math.round((p.size - 24) / 19), 1, 3), tFrame - lastHit < 9 ? 1 : 3), p.col || '#ffb060'), lastHit = tFrame;
    else if (p.type === 'dust') vfx.dust(x, lite ? 1 : 2, .9); else if (p.type === 'flash') { const k = clamp((p.size || 60) / 160, .3, 1); vfx.burst(x, y, p.col, (lite ? 20 : 60) * k, .13 * (.45 + .55 * k), k); } else if (p.type === 'shock') { vfx.dust(x, 8, 1.5); vfx.burst(x, .2, p.col, 24, .1); }
    else if (p.type === 'ring' && p.size > 50) vfx.add('ring', x, y, .2, { s: p.size / 120, grow: p.size / 900, life: p.life, c: vfx.col(p.col, 2), a: .8 });
    else if (p.type === 'pillar') { for (let i = 0; i < 26; i++) vfx.add('spark', x + (Math.random() - .5) * .7, Math.random() * .4, .1, { vx: .01 * (Math.random() - .5), vy: .06 + Math.random() * .12, d: .97, s: .05, st: 2, tr: 1, life: 24, c: vfx.col(p.col, 4) }); vfx.light(x, 1, 1, p.col, 6); }
    else if (p.type === 'flame' || p.type === 'dot' || p.type === 'spark') { if (lite && Math.random() < .5) continue; vfx.add(p.type === 'flame' ? 'glow' : 'spark', x, y, .15, { vx: (p.vx || 0) / 100, vy: -(p.vy || 0) / 100, s: (p.size || 3) / (p.type === 'flame' ? 40 : 75), st: p.type === 'spark' ? 1.5 : 0, tr: p.type === 'spark', life: p.life, c: vfx.col(p.col || '#fff', p.type === 'flame' ? 1.6 : 3) }); } }
  thrown.step(g, Xw, Yw, vfx, df);
  for (const p of g.projs) if (p.active && !p.beam) { const x = Xw(p.x), y = Yw(p.y), c = p.col || (p.owner && p.owner.def.color) || '#fff'; if (df) { if (!SOLID[p.type]) vfx.add('glow', x, y, -.25, { s: Math.min(p.w / 46, 1.3), life: 3, c: vfx.col(c, .55) }); if (!lite) vfx.add('spark', x - p.dir * p.w / 220, y + (Math.random() - .5) * p.h / 110, .1, { vx: -p.vx / 400, vy: (Math.random() - .5) * .02, s: .03, st: 1.4, tr: 1, life: 14, c: vfx.col(c, 3) }); const l = vfx.lights[p.owner && p.owner.side ? 1 : 0]; const lv = SOLID[p.type] ? 2 : 3; if (l.v < lv) { l.p.position.set(x, y, 1.1); l.p.color.set(c); l.v = lv; } } }
  for (const f of g.fighters) if (f.hp > 0 && f.alpha > .5) { if ((g.freeze > 0 && g.freezeBy === f)) vfx.charge(Xw(f.x), Yw(f.y) + 1.1, f.def.specials.super.fx || f.def.color, 1.5); else if (f.oc && df && tFrame % 3 < 1) vfx.add('spark', Xw(f.x) + (Math.random() - .5) * .6, .2 + Math.random() * 1.4, (Math.random() - .5) * .5, { vx: 0, vy: .03, s: .022, st: 2, tr: 1, life: 24, c: vfx.col('#FF6A2E', 4) }); }
}

// ---------- menus: one or two fighters posed on their home stage ----------
// o: { stage, actors: [{ def, pose, x, y, z, yaw, face, expr, slot }], cam: { p:[], t:[], fov, roll }, dt }
G3.scene = function (o) {
  if (G3.lost) return; const nw = menu !== o.id; menu = o.id; if (fightScene) { fightScene = null; dropActors(); thrown.clear(); } setStage(o.stage in LOOK ? o.stage : 'library'); stage.g.position.x = floor.position.x = floor.material.userData.u.uGoff.value = 0; const df = o.dt == null ? 1 : o.dt; tFrame += df; stage.dim.value += ((o.dim == null ? .55 : o.dim) - stage.dim.value) * (nw ? 1 : .15); floor.material.userData.u.uDim.value = lerp(.3, 1, stage.dim.value); cues({}, 99, stage.look);
  o.actors.forEach((q, i) => { const a = actorFor(i, q.def); if (!a.ready) return; a.update(q.pose, { dt: df, spin: q.pose.twist || 0, speed: q.speed || .2, face: q.face || 1, x: q.x || 0, y: q.y || 0, z: q.z || 0, scale: q.def.scale * 1.08, grounded: true, strike: false, expr: q.expr || 'normal', blink: tFrame % 230 < 7, t: tFrame, yaw: q.yaw == null ? 22 : q.yaw, yawK: q.yawK == null ? .9 : q.yawK, look: q.look == null ? 30 : q.look, reset: q.reset, glow: q.glow || 0, glowC: q.glowC }); }); dropActors(o.actors.length);
  for (const a of fightActors) if (a) embers(a, df);
  vfx.step(df); vfx.weather(stage.look.parts, stage.look.pc, 0, G3.tier < 2); lights(0, o.actors.reduce((m, q) => Math.max(m, Math.abs(q.x || 0)), 0) + 1.7); const c = o.cam; if (c.plane) planeCam(...c.plane); else lookCam(new THREE.Vector3(...c.p), new THREE.Vector3(...c.t), c.fov || 32, c.roll || 0); if (c.shift) { cam.setViewOffset(G3.w, G3.h, c.shift[0] * G3.w, c.shift[1] * G3.h, G3.w, G3.h); cam.updateProjectionMatrix(); cam.clearViewOffset(); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
  const sm = post.fin.uniforms.smear.value; sm.z *= .8; if (sm.z < .004) sm.z = 0; present();
};
// ---------- portraits: each fighter photographed once per outfit, for tiles and the health-bar faces ----------
const shots = new Map(), queue = []; let studio, busy = false;
G3.portrait = function (def, expr = 'normal') {
  if (!G3.ok) return null;
  const id = (def.base || def).id, k = (def.isAGI ? 'agi' : id) + '/' + (def.skin || 'std') + '/' + expr; let e = shots.get(k); if (e) return e.ok ? e.c : null;
  e = { c: document.createElement('canvas'), ok: false, def, expr, id }; shots.set(k, e); queue.push(e); pump(); return null;
};
G3.onPortrait = null;
function pump() { if (busy || !queue.length) return; busy = true; const e = queue.shift(); Promise.all([detail, model(e.id)]).then(() => setTimeout(() => { try { if (!G3.lost) snap(e); } catch (x) { console.error('[3D] portrait', x); } busy = false; pump(); }, 0), () => { busy = false; pump(); }); }
function snap(e) {
  const N = 448, BG = [13, 11, 17]; if (!studio) { const sc = new THREE.Scene(), L = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); sc.add(l); return l; };
    studio = { post: new Post(R), rt: new THREE.WebGLRenderTarget(N, N, { depthBuffer: false }), cut: new THREE.WebGLRenderTarget(N, N, { samples: 4 }), sc, cam: new THREE.PerspectiveCamera(20, 1, .1, 30), bg: new THREE.Color('#0d0b11') }; studio.post.size(N, N); studio.post.fin.uniforms.vig.value = 0;
    sc.environment = pm.fromScene(envScene('observatory'), .03).texture; L('#ffe6c4', 4.2, 2.5, 4, 5); studio.rim = L('#fff', 7, -4, 2.5, -4); L('#7fb4ff', 4.5, 5, 2.5, -3); }
  const { sc, post: P, rt, cut } = studio, a = new Actor3D(e.def, { lite: true, shells: 10 }); studio.rim.color.set(e.def.color).lerp(new THREE.Color('#fff'), .4); sc.background = studio.bg; sc.add(a.root); const pose = idlePose(20, e.def);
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
const FRAME = { claude: [-.05, -.06, 2.95], gpt: [.02, -.07, 2.35], gemini: [0, .08, 3.6], grok: [0, -.05, 2.5], deepseek: [0, 0, 3.45], muse: [.04, -.06, 4.3] };
G3.debug = () => ({ info: R.info.render, actors: fightActors, scene, cam, stage, R, post, THREE, vfx, makeMaterial, key });
