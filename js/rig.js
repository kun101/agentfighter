'use strict';
// ---------- Skeletal pose system ----------
// Angles in degrees. Limbs: [upper, lower], measured from straight DOWN, positive = toward facing direction.
// lean: torso lean forward (deg). head: extra head tilt. rot: whole body rotation about hip. fit: snap lowest point to feet line.
// For the 3D body only: twist turns it about its own axis, hf / hb bend the front / back arm into a hook, zf / zb swing the front / back leg out sideways.
// On a strike: turn = degrees spun while winding up, flip = where the rotation ends after the move (360 finishes a somersault).
const BASE_POSE = { lean: 8, head: -4, fa: [35, 150], ba: [15, 160], fl: [24, -2], bl: [-18, -14], rot: 0, fit: 1, dy: 0, dx: 0, hipH: 0, twist: 0, hf: 0, hb: 0, zf: 0, zb: 0 };
function P(o) { return Object.assign({}, BASE_POSE, o); }
function lerpPose(a, b, t) {
  const o = {};
  for (const k in a) {
    const va = a[k], vb = b[k] == null ? va : b[k];
    if (Array.isArray(va)) o[k] = [va[0] + (vb[0] - va[0]) * t, va[1] + (vb[1] - va[1]) * t];
    else o[k] = va + (vb - va) * t;
  }
  return o;
}

const POSES = {
  stance: P({}),
  crouch: P({ lean: 22, head: -10, fa: [55, 160], ba: [35, 165], fl: [82, -8], bl: [25, -95] }),
  jump: P({ lean: 6, fa: [60, 150], ba: [40, 165], fl: [75, -25], bl: [45, -55], fit: 0 }),
  jumpUp: P({ lean: 4, fa: [30, 170], ba: [10, 170], fl: [40, -10], bl: [-10, -40], fit: 0 }),
  tuck: P({ lean: 30, head: 10, fa: [80, 170], ba: [70, 170], fl: [100, -20], bl: [85, -35], fit: 0 }),
  land: P({ lean: 18, head: -6, fa: [50, 155], ba: [30, 160], fl: [55, -10], bl: [5, -60] }),
  dash: P({ lean: 26, head: -14, fa: [20, 120], ba: [-40, 60], fl: [55, 10], bl: [-45, -30] }),
  backdash: P({ lean: -14, head: 6, fa: [50, 150], ba: [30, 160], fl: [30, 5], bl: [-10, -50] }),
  block: P({ lean: -6, head: 8, fa: [70, 170], ba: [55, 175], fl: [26, 0], bl: [-24, -16] }),
  cblock: P({ lean: 14, head: 0, fa: [80, 175], ba: [65, 178], fl: [82, -8], bl: [25, -95] }),
  hitHigh: P({ lean: -22, head: -25, fa: [10, 60], ba: [-20, 40], fl: [16, 2], bl: [-30, -20] }),
  hitLow: P({ lean: 38, head: 22, fa: [20, 30], ba: [5, 20], fl: [20, 8], bl: [-24, -20] }),
  hitCrouch: P({ lean: 8, head: -20, fa: [20, 70], ba: [0, 50], fl: [80, -6], bl: [22, -95] }),
  juggle: P({ lean: -40, head: -30, fa: [140, 170], ba: [120, 160], fl: [40, 10], bl: [10, -30], fit: 0 }),
  down: P({ lean: 0, head: 6, fa: [140, 160], ba: [160, 150], fl: [12, 0], bl: [-8, -20], rot: -90, fit: 1 }),
  getup: P({ lean: 30, head: 0, fa: [60, 140], ba: [10, 30], fl: [75, -10], bl: [30, -90] }),
  win: P({ lean: -4, head: -12, fa: [175, 175], ba: [20, 150], fl: [18, 0], bl: [-16, -4] }),
  win2: P({ lean: 0, head: -8, fa: [80, 160], ba: [70, 165], fl: [14, 0], bl: [-14, 0] }),
  taunt: P({ lean: 2, head: -6, fa: [100, 30], ba: [-30, 0], fl: [16, 0], bl: [-14, 0] }),
  lose: P({ lean: 34, head: 26, fa: [-5, -5], ba: [-10, -10], fl: [10, -5], bl: [-8, -14] }),
  dizzy: P({ lean: 20, head: 20, fa: [30, 20], ba: [10, 10], fl: [20, 0], bl: [-20, -10] }),
  // --- grounded normals: [windup, strike]
  jab: [P({ lean: 10, fa: [45, 165] }), P({ lean: 14, head: -6, fa: [88, 90], ba: [10, 165], fl: [28, 0], bl: [-22, -14] })],
  straight: [P({ lean: 2, ba: [-25, 150], fa: [45, 160] }), P({ lean: 24, head: -10, ba: [92, 92], fa: [20, 150], fl: [40, 6], bl: [-34, -26] })],
  lkick: [P({ lean: 0, fl: [70, -20], fa: [50, 160] }), P({ lean: -8, head: -2, fl: [88, 92], bl: [-6, -6], fa: [40, 150], ba: [-10, 120] })],
  hkick: [P({ lean: -6, fl: [95, 0], fa: [60, 160] }), P({ lean: -26, head: 10, fl: [125, 122], bl: [-14, -8], fa: [40, 120], ba: [-40, 10] })],
  cjab: [P({ lean: 22, head: -10, fa: [55, 165], ba: [35, 165], fl: [82, -8], bl: [25, -95] }), P({ lean: 26, head: -14, fa: [90, 90], ba: [30, 165], fl: [82, -8], bl: [25, -95] })],
  cupper: [P({ lean: 24, head: -6, ba: [-10, 40], fa: [50, 160], fl: [82, -8], bl: [25, -95] }), P({ lean: -2, head: -28, ba: [150, 166], fa: [40, 150], fl: [60, -10], bl: [10, -70] })],
  cshort: [P({ lean: 20, head: -8, fa: [55, 160], ba: [35, 165], fl: [60, -30], bl: [25, -95] }), P({ lean: 10, head: -12, fa: [55, 160], ba: [30, 165], fl: [72, 78], bl: [25, -100] })],
  sweep: [P({ lean: 30, head: -8, fa: [60, 40], ba: [40, 30], fl: [70, -40], bl: [30, -95] }), P({ lean: 36, head: -16, fa: [70, 20], ba: [50, 10], fl: [82, 86], bl: [32, -100] })],
  ajab: [P({ lean: 10, fa: [50, 160], fl: [70, -30], bl: [40, -60], fit: 0 }), P({ lean: 16, fa: [100, 100], ba: [30, 160], fl: [70, -30], bl: [40, -60], fit: 0 })],
  astraight: [P({ lean: 0, ba: [-20, 150], fa: [60, 160], fl: [70, -30], bl: [40, -60], fit: 0 }), P({ lean: 28, head: -6, ba: [110, 110], fa: [30, 160], fl: [60, -20], bl: [30, -60], fit: 0 })],
  akick: [P({ lean: 6, fl: [80, -30], bl: [40, -60], fit: 0 }), P({ lean: 0, fl: [80, 80], bl: [50, -50], fa: [50, 160], fit: 0 })],
  ahkick: [P({ lean: -4, fl: [70, -40], bl: [30, -60], fit: 0 }), P({ lean: -14, head: 6, fl: [100, 100], bl: [-20, -70], fa: [40, 120], ba: [-20, 20], fit: 0 })],
  // --- specials
  fireball: [P({ lean: -8, head: 4, fa: [-30, 40], ba: [-40, 30], fl: [30, 4], bl: [-28, -20] }), P({ lean: 16, head: -8, fa: [92, 90], ba: [86, 86], fl: [40, 8], bl: [-38, -28] })],
  toss: [P({ lean: -12, head: 6, fa: [-60, -10], ba: [40, 150], fl: [30, 4], bl: [-28, -20] }), P({ lean: 22, head: -10, fa: [110, 100], ba: [10, 150], fl: [40, 8], bl: [-38, -28] })],
  upper: [P({ lean: 30, head: -10, fa: [10, 40], ba: [30, 150], fl: [70, -10], bl: [10, -80] }), P({ lean: -4, head: -30, fa: [152, 168], ba: [20, 60], fl: [30, -5], bl: [-20, -80], fit: 0 })],
  rushpunch: [P({ lean: 4, fa: [-30, 120], ba: [40, 150], fl: [40, 0], bl: [-30, -30] }), P({ lean: 34, head: -16, fa: [95, 92], ba: [-30, 60], fl: [55, 10], bl: [-55, -40] })],
  spinkick: [P({ lean: 0, fl: [80, -10], bl: [-10, -30], fa: [60, 150], ba: [50, 150], fit: 0 }), P({ lean: -4, head: 0, fl: [92, 92], bl: [-10, -40], fa: [70, 140], ba: [40, 150], fit: 0 })],
  slide: [P({ lean: 10, fl: [60, -10], bl: [0, -80] }), P({ lean: -40, head: 20, fl: [78, 80], bl: [50, -40], fa: [-30, -20], ba: [-50, -40], rot: -10 })],
  ball: [P({ lean: 30, head: 10, fa: [80, 170], ba: [70, 170], fl: [100, -20], bl: [85, -35], fit: 0 }), P({ lean: 40, head: 16, fa: [90, 175], ba: [80, 175], fl: [110, -30], bl: [95, -40], fit: 0 })],
  dive: [P({ lean: 10, fa: [60, 150], fl: [75, -25], bl: [45, -55], fit: 0 }), P({ lean: 34, head: -10, fa: [110, 100], ba: [80, 90], fl: [-20, -60], bl: [-30, -50], fit: 0 })],
  knee: [P({ lean: 10, fl: [80, -30], bl: [30, -40], fit: 0 }), P({ lean: 16, head: -8, fl: [110, -10], bl: [-30, -60], fa: [-30, 30], ba: [-40, 20], fit: 0 })],
  claw: [P({ lean: 20, head: -10, fa: [130, 120], ba: [50, 160], fl: [50, 5], bl: [-40, -30] }), P({ lean: 32, head: -16, fa: [70, 50], ba: [110, 110], fl: [55, 10], bl: [-50, -40] })],
  grab: [P({ lean: 10, fa: [70, 110], ba: [60, 120] }), P({ lean: 24, head: -10, fa: [95, 85], ba: [88, 80], fl: [40, 6], bl: [-34, -26] })],
  lift: P({ lean: -14, head: -16, fa: [175, 178], ba: [165, 172], fl: [20, 0], bl: [-20, -10] }),
  slam: P({ lean: 40, head: 10, fa: [100, 100], ba: [95, 95], fl: [50, 0], bl: [-40, -30] }),
  superPose: P({ lean: -10, head: -16, fa: [150, 175], ba: [-40, 20], fl: [36, 0], bl: [-36, -20] }),
  rainPose: P({ lean: -14, head: -24, fa: [172, 178], ba: [160, 175], fl: [26, 0], bl: [-26, -10] }),
  beamPose: P({ lean: 14, head: -6, fa: [95, 92], ba: [88, 88], fl: [48, 8], bl: [-44, -30] }),
};

function walkCycle(def) { const r = (def && def.walk && def.walk.rate) || 1; return Math.max(8, Math.round(2 * Math.PI / (0.2 * r) / 2) * 2); }
function idleCycle(def) { const r = (def && def.idle && def.idle.rate) || 0.08; return Math.max(16, Math.round(2 * Math.PI / r / 4) * 4); }
// a fighter's own version of a pose (from its fighting style), falling back to the shared library
function poseOf(def, name) { return (def && def.poses && def.poses[name]) || POSES[name]; }

// walking cycle generated procedurally around the fighter's own stance
// the renderer samples these curves continuously; the rules step through them in whole frames
var POSE_SMOOTH = false;
const stepK = (x, n) => POSE_SMOOTH ? x : Math.round(x * n) / n;
const stepT = (t, n) => POSE_SMOOTH ? t : Math.floor(t / n) * n;
function walkPose(t, dir, speed, def) {
  const W = (def && def.walk) || {};
  // a looping cycle of a whole number of frames
  const N = walkCycle(def);
  t = (stepT(t, 2) % N + N) % N;
  const p = (t / N) * Math.PI * 2 * (dir || 1);
  const s = Math.sin(p), c = Math.cos(p);
  const b = poseOf(def, 'stance'), A = W.amp == null ? 22 : W.amp, lift = W.lift == null ? 26 : W.lift;
  return P({
    lean: b.lean + 1 + Math.sin(p * 2) * (W.sway == null ? 1.5 : W.sway), head: b.head,
    fa: [b.fa[0] + c * 6, b.fa[1]], ba: [b.ba[0] - c * 6, b.ba[1]],
    fl: [b.fl[0] - 10 + s * A, b.fl[1] - 4 + s * A - lift * Math.max(0, Math.sin(p + 1.7))],
    bl: [b.bl[0] + 14 - s * A, b.bl[1] - s * A - lift * Math.max(0, Math.sin(p + 1.7 + Math.PI))],
    dy: (b.dy || 0) + (W.bob ? Math.round(Math.abs(Math.sin(p)) * -W.bob / 2) * 2 : 0),
  });
}
function idlePose(t, def) {
  const I = (def && def.idle) || {};
  const N = idleCycle(def);
  t = (stepT(t, 4) % N + N) % N;
  const b = Math.sin((t / N) * Math.PI * 2);
  const base = I.alt ? lerpPose(poseOf(def, 'stance'), poseOf(def, I.alt), .5 - .5 * Math.cos((t / N) * Math.PI * 2)) : poseOf(def, 'stance'); // alt: a second stance to sway into and back
  return P(Object.assign({}, base, {
    lean: base.lean + b * 1.6, head: base.head - b * 1.5,
    fa: [base.fa[0] + b * 4, base.fa[1] - b * 3], ba: [base.ba[0] + b * 3, base.ba[1] - b * 4],
    fl: [base.fl[0] + b * 1.5, base.fl[1] - b * 1.5], bl: [base.bl[0] - b * 1, base.bl[1] - b * 2],
    dy: (base.dy || 0) + (I.bob ? Math.round(b * I.bob / 2) * 2 : 0),
  }));
}

// ---------- Skeleton ----------
// joint positions for a pose, used to place swipes at the right hand or foot
function computeRig(def, pose, face) {
  const s = def.scale;
  const L = { torso: 56 * s * (def.torsoLen || 1), ua: 30 * s * (def.armLen || 1), la: 30 * s * (def.armLen || 1), ul: 44 * s * (def.legLen || 1), ll: 44 * s * (def.legLen || 1), hr: def.headR * s };
  const rot = (pose.rot || 0) * D2R * face;
  const cr = Math.cos(rot), sr = Math.sin(rot);
  const R = p => ({ x: p.x * cr - p.y * sr, y: p.x * sr + p.y * cr });
  const lean = pose.lean * D2R;
  const dir = { x: Math.sin(lean) * face, y: -Math.cos(lean) };
  const neck = { x: dir.x * L.torso, y: dir.y * L.torso };
  const sd = def.shoulderDrop != null ? L.torso * def.shoulderDrop : 9 * s;
  const shoulder = { x: neck.x - dir.x * sd, y: neck.y - dir.y * sd };
  const hl = (lean + pose.head * D2R);
  const hd = L.hr * (0.92 - (def.headSink || 0));
  const headC = { x: neck.x + Math.sin(hl) * face * hd, y: neck.y - Math.cos(hl) * hd };
  function limb(o, a, l1, l2) {
    const a1 = a[0] * D2R, a2 = a[1] * D2R;
    const j = { x: o.x + Math.sin(a1) * face * l1, y: o.y + Math.cos(a1) * l1 };
    const e = { x: j.x + Math.sin(a2) * face * l2, y: j.y + Math.cos(a2) * l2 };
    return [o, j, e];
  }
  const sp = def.shoulderSpread || 1, hp = def.hipSpread || 1;
  const fsh = { x: shoulder.x + 3 * s * face * sp, y: shoulder.y }, bsh = { x: shoulder.x - 5 * s * face * sp, y: shoulder.y + 1 };
  const fhip = { x: 4 * s * face * hp, y: 2 }, bhip = { x: -5 * s * face * hp, y: 0 };
  const FA = limb(fsh, pose.fa, L.ua, L.la), BA = limb(bsh, pose.ba, L.ua, L.la);
  const FL = limb(fhip, pose.fl, L.ul, L.ll), BL = limb(bhip, pose.bl, L.ul, L.ll);
  const all = [neck, shoulder, headC, ...FA, ...BA, ...FL, ...BL];
  const rig = { def, L, s, face, neck: R(neck), shoulder: R(shoulder), headC: R(headC), FA: FA.map(R), BA: BA.map(R), FL: FL.map(R), BL: BL.map(R),
    torsoAng: (pose.lean + (pose.rot || 0)) * D2R * face, headAng: (pose.lean + pose.head + (pose.rot || 0)) * D2R * face, legA: [pose.fl[1], pose.bl[1]], rot: (pose.rot || 0) };
  // lowest point for ground fitting
  let maxY = -1e9;
  const foot = 7 * s;
  for (const p of [rig.FL[2], rig.BL[2]]) maxY = Math.max(maxY, p.y + foot * (def.footSize || 1));
  for (const p of [rig.FL[1], rig.BL[1]]) maxY = Math.max(maxY, p.y + 8 * s);
  for (const p of [rig.FA[2], rig.BA[2], rig.FA[1], rig.BA[1]]) maxY = Math.max(maxY, p.y + 6 * s);
  maxY = Math.max(maxY, rig.headC.y + L.hr * 0.9, rig.neck.y + 10 * s, (def.bodyBottom || 10) * s);
  if (def.torsoShape === 'ball') {
    // the whole body is one ball centred ballY up the spine: keep it above the ground too
    const bc = R({ x: dir.x * def.ballY * s, y: dir.y * def.ballY * s });
    maxY = Math.max(maxY, bc.y + def.ballR * s + 2.5);
  }
  rig.maxY = maxY;
  void all;
  return rig;
}

// where both fists and both feet are in a pose, relative to the fighter's origin (facing right)
function limbTips(def, pose) {
  const rig = computeRig(def, pose, 1), s = rig.s, ox = (pose.dx || 0) * s;
  const oy = pose.fit ? -rig.maxY + (pose.dy || 0) - (def.hover || 0) * s : -(rig.L.ul + rig.L.ll) * 0.88 + (pose.dy || 0);
  return [rig.FA, rig.BA, rig.FL, rig.BL].map(L => ({ x: L[2].x + ox, y: L[2].y + oy }));
}
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k) ? o[k] : null;
