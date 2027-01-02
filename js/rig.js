'use strict';
// ---------- Skeletal pose system ----------
// Angles in degrees. Limbs: [upper, lower], measured from straight DOWN, positive = toward facing direction.
// lean: torso lean forward (deg). head: extra head tilt. rot: whole body rotation about hip. fit: snap lowest point to feet line.
// For the 3D body only: twist turns it about its own axis, hf / hb bend the front / back arm into a hook, zf / zb swing the front / back leg out sideways.
// On a strike: turn = degrees spun while winding up, flip = where the rotation ends after the move (360 finishes a somersault).
//
// SHARED 3D CHANNELS. One name each, every default is 0 = "not used". fa / fl = LEFT limb = far side, ba / bl = RIGHT limb = camera side.
// Written out with examples, and with what each move spec calls them, in /home/user/work3d/CHANNELS.md. Degrees unless it says otherwise.
//   trunk  yh, yc    extra hip / chest yaw. + brings the rear (camera side) hip / shoulder toward the foe, 90 is square to him, more shows the back
//          yw        opens chest, hips, knees and feet together toward the camera
//          sd        side bend, + toward the rear shoulder (the camera), about the chest's own forward axis
//          ro        side roll of the trunk about the line of the fight, + = head toward the camera
//          lk        extra head yaw, + toward the foe and past him
//          rot, tip  whole body pitch, MINUS = backwards. tip keeps the feet under the body (plush toy), rot carries them along
//          rl        whole body side roll, + = head toward the camera
//          sq        height change at constant volume, -.32 to .20 (-.2 = squashed to 80 %). Has its own bouncy spring
//          tl        tail lift, + up, - stretched back and down
//   feet   hl, hr    heel lift of the front / back foot, the ball stays on the floor
//          pl, pr    pivot of the standing foot and its knee, + turns the toes toward the foe
//          ul, ur    lift of the whole front / back foot in cm. Above .5 the foot is in the air and may travel
//   kicks  wl, wr    shin swung out sideways, 0 to .9 (sine of the angle)
//          vl, vr    kicking leg rolled about its own axis: 0 toes up, 90 flat (roundhouse, or the blade of the foot)
//          kl, kr    toes of the kicking foot: + pointed (instep lands), - pulled back (heel lands)
//   hands  go        1 open palm .. 0 this fighter's usual hand .. -1 hard fist
//          pf, pb    0 to 1 puts the front / back palm flat on the floor, fingers away from the hips
//          jn        0 to 1 joins both hands in front of the chest, right fist in left palm
// Strike poses may be [wind-up, contact] or [wind-up, contact, follow-through]. On the contact pose: whip = frames of the strike itself, early = frames it is finished before
// the hit, turnK = how late the spin speeds up, arc [cm, frames before contact, frames] = a real hop, spinAt / spinEnd = when the twist starts / where it ends. TK() makes a key track.
const BASE_POSE = { lean: 8, head: -4, fa: [35, 150], ba: [15, 160], fl: [24, -2], bl: [-18, -14], rot: 0, fit: 1, dy: 0, dx: 0, hipH: 0, twist: 0, hf: 0, hb: 0, zf: 0, zb: 0,
  yh: 0, yc: 0, yw: 0, sd: 0, ro: 0, lk: 0, tip: 0, rl: 0, sq: 0, tl: 0, hl: 0, hr: 0, pl: 0, pr: 0, ul: 0, ur: 0, wl: 0, wr: 0, vl: 0, vr: 0, kl: 0, kr: 0, go: 0, pf: 0, pb: 0, jn: 0 };
// older names from the single-style specs, turned into the shared ones while the pose is built
const OLD_NAMES = { bh: 'hr', lf: 'ul', lb: 'ur', ht: 'lk' };
function P(o) {
  const p = Object.assign({}, BASE_POSE, o);
  for (const k in OLD_NAMES) if (k in p) { p[OLD_NAMES[k]] += p[k]; delete p[k]; }
  if ('gr' in p) { p.go = p.gr < 0 ? 0 : p.gr <= .35 ? 1 - p.gr / .35 : -(p.gr - .35) / .65; delete p.gr; } // 0 open .. 1 fist, around the open hand's usual .35
  if ('sk' in p) { p.vl += 90 * p.sk; delete p.sk; }                                                         // side-kick roll: the blade of the foot lands
  if ('sc' in p) { p.zf -= .8 * p.sc; p.wl += 1.42 * p.sc; delete p.sc; }                                    // side chamber: knee across, foot back on the fight line
  return p;
}
function lerpPose(a, b, t) {
  const o = {};
  for (const k in a) {
    const va = a[k], vb = b[k] == null ? va : b[k];
    if (Array.isArray(va)) o[k] = [va[0] + (vb[0] - va[0]) * t, va[1] + (vb[1] - va[1]) * t];
    else o[k] = va + (vb - va) * t;
  }
  return o;
}

// ---- key tracks: a whole move as poses on a clock, t 0 to 1 start-up, 1 to 2 active, 2 to 3 recovery ----
// TK(windup, contact, [[t, pose | 0 = windup | 1 = contact], ...], { end: {twist: 360}, from: 'down' }). Still reads as [windup, contact] for everyone else
const TK = (w, c, keys, o) => Object.assign([w, c], { tr: keys.map(([t, p]) => [t, p === 0 ? w : p === 1 ? c : p]) }, o);
// a smooth curve through uneven keys that never overshoots a key
function hermite(a, b, c, d, t0, t1, t2, t3, t) {
  const h = t2 - t1 || 1e-6, u = (t - t1) / h, s = (c - b) / h, lim = m => s === 0 || m * s < 0 ? 0 : Math.sign(s) * Math.min(Math.abs(m), 2.4 * Math.abs(s));
  const m1 = lim(t1 > t0 ? (c - a) / (t2 - t0) : 0), m2 = lim(t3 > t2 ? (d - b) / (t3 - t1) : 0), u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * b + (u3 - 2 * u2 + u) * h * m1 + (3 * u2 - 2 * u3) * c + (u3 - u2) * h * m2;
}
// four neighbouring keys [time, pose], and the time between the middle two
function mixKeys(K, t) {
  const o = {}, T = K.map(k => k[0]), B = K[1][1];
  for (const q in B) { const g = f => hermite(f(K[0]), f(K[1]), f(K[2]), f(K[3]), T[0], T[1], T[2], T[3], t); if (Array.isArray(B[q])) { if (B[q].length === 2) o[q] = [g(k => k[1][q][0]), g(k => k[1][q][1])]; } else if (typeof B[q] === 'number') o[q] = g(k => k[1][q] || 0); }
  return o;
}
function sampleKeys(ks, t) { let i = 0; while (i < ks.length - 2 && ks[i + 1][0] <= t) i++; const at = j => ks[Math.max(0, Math.min(ks.length - 1, j))], K = [at(i - 1), at(i), at(i + 1), at(i + 2)]; return mixKeys(K, Math.max(K[1][0], Math.min(t, K[2][0]))); }
// a closed loop of evenly spaced poses, u 0 to 1
function loopKeys(ps, u) { const n = ps.length, x = ((u % 1) + 1) % 1 * n, i = Math.floor(x); return mixKeys([-1, 0, 1, 2].map(j => [j, ps[(i + j + n) % n]]), x - i); }
function trackPose(A, base, mt, su, ac, rc, from) {
  const fr = t => t <= 1 ? t * su : t <= 2 ? su + (t - 1) * ac : su + ac + (t - 2) * rc;
  return sampleKeys([[0, from || base], ...A.tr.map(([t, p]) => [fr(t), p]), [fr(3), Object.assign({}, base, A.end)]], mt);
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
  down: P({ lean: 0, head: 2, fa: [152, 176], ba: [12, 2], hf: .25, hb: .45, fl: [40, -38], bl: [5, -4], zf: .06, zb: .1, rot: -90, go: .6 }),
  // thrown up: the limbs trail below. Coming down: they trail above. Then the back slaps the floor, one knee stays up, and he gets up over a hand and a foot
  airUp: P({ lean: -16, head: -26, fa: [58, 34], ba: [4, -18], hf: .1, fl: [26, -16], bl: [-10, -44], rot: -34, fit: 0, go: .7 }),
  airTop: P({ lean: -28, head: -34, fa: [146, 136], ba: [108, 96], hf: .15, hb: .25, fl: [6, -28], bl: [-14, -58], rot: -74, fit: 0, go: .7 }), // the highest point: bent back over the blow, head and shins hang
  airFall: P({ lean: -4, head: -18, fa: [112, 128], ba: [78, 100], hf: .35, hb: .45, fl: [64, 8], bl: [32, -18], rot: -84, fit: 0, go: .7 }),
  slump: P({ lean: 16, head: 30, fa: [26, 12], ba: [-4, -12], fl: [84, 2], bl: [66, -34], zf: .08, zb: .12, rot: -12, dy: 50, fit: 0, go: .6 }), // sits against the wall he was thrown into
  slap: P({ lean: 10, head: 20, fa: [118, 92], ba: [72, 58], hf: .6, hb: .7, fl: [62, 24], bl: [40, -4], rot: -90, go: 1 }),
  up1: P({ lean: 34, head: 14, fa: [70, 66], ba: [-38, -30], hb: .3, pb: 1, fl: [104, -14], bl: [74, -44], rot: -58, go: .6 }),
  up2: P({ lean: 42, head: -10, fa: [72, 40], ba: [-34, -8], hb: .3, pb: .8, fl: [92, 2], bl: [46, -98], rot: -8, go: .4 }),
  up3: P({ lean: 38, head: -22, fa: [58, 128], ba: [24, 120], fl: [72, -16], bl: [2, -76] }),
  hitUp: P({ lean: -26, head: -44, fa: [70, 40], ba: [20, -20], fl: [20, 4], bl: [-24, -34], dy: -4, hl: 10, hr: 30 }),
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

function walkCycle(def) { const W = (def && def.walk) || {}; return W.n || Math.max(8, Math.round(2 * Math.PI / (0.2 * (W.rate || 1)) / 2) * 2); }
function idleCycle(def) { const I = (def && def.idle) || {}; return I.n || Math.max(16, Math.round(2 * Math.PI / (I.rate || 0.08) / 4) * 4); }
// a fighter's own version of a pose (from its fighting style), falling back to the shared library
function poseOf(def, name) { return (def && def.poses && def.poses[name]) || POSES[name]; }

// walking cycle generated procedurally around the fighter's own stance
// the renderer samples these curves continuously; the rules step through them in whole frames
var POSE_SMOOTH = false;
const stepK = (x, n) => POSE_SMOOTH ? x : Math.round(x * n) / n;
const stepT = (t, n) => POSE_SMOOTH ? t : Math.floor(t / n) * n;
const sm3 = x => x * x * (3 - 2 * x), add2 = (a, x, y) => [a[0] + x, a[1] + (y == null ? x : y)];
// one foot of a step cycle, u 0 to 1: it swings forward for the share s of the time, then stands still on the floor while the body passes over it
const footOf = (u, s) => { u -= Math.floor(u); return u < s ? [-1 + 2 * sm3(u / s), Math.sin(Math.PI * u / s)] : [1 - 2 * (u - s) / (1 - s), 0]; };
// The walks that real footwork needs. W.mode: 'box' lead foot steps and the rear follows, 'step' the same for side-on kung fu, 'suri' sumo's sliding feet,
// 'waddle' the toy, 'arm' low capoeira walk with the arms against the legs
const WALKS = {
  box(t, N, dir, b, W) {
    const u = t / N, A = dir > 0 ? W.step : -(W.stepB || W.step), f = ph => footOf(u - ph, W.swing || .4), lag = W.lag || .46, [La, Ll] = f(dir > 0 ? 0 : lag), [Ra, Rl] = f(dir > 0 ? lag : 0), w = Math.sin(u * 2 * Math.PI), K = W.knee || 8;
    return { lean: b.lean + (dir > 0 ? 3 : -4), head: b.head - (dir > 0 ? 2 : -3), fa: add2(b.fa, 2 * w, -2 * w), ba: add2(b.ba, -2 * w, 0), fl: add2(b.fl, A * La + K * Ll, A * La - K * 1.6 * Ll), bl: add2(b.bl, A * Ra + K * Rl, A * Ra - K * 1.2 * Rl),
      ul: (W.up || 4) * Ll, ur: (W.up || 4) * Rl, hl: 12 * Ll, hr: b.hr + (dir > 0 ? 16 : -8) * Math.max(0, -Ra), yc: b.yc + 3 * La * dir, dy: (b.dy || 0) - (W.hop || 0) * Math.max(0, Math.sin(u * 4 * Math.PI)) };
  },
  step(t, N, dir, b, W, S) {
    const u = t / N, A = (dir > 0 ? S.walkF : S.walkB) * N * (W.k || .2), [f, Lf] = footOf(dir > 0 ? u : u + .5, .5), [r, Lr] = footOf(dir > 0 ? u + .5 : u, .5);
    return { lean: b.lean + (dir > 0 ? 2 : -3) + 1.2 * Math.sin(4 * Math.PI * u), yh: b.yh + 2 * (f - r) * dir, yc: b.yc - 1.5 * (f - r) * dir, ul: (W.up || 9) * Lf, ur: (W.up || 9) * .78 * Lr, hr: b.hr + 14 * Lr, fl: add2(b.fl, dir * A * f), bl: add2(b.bl, dir * A * r),
      fa: add2(b.fa, 2.5 * f * dir, -3.5 * f * dir), ba: add2(b.ba, -2 * r * dir, 3 * r * dir) }; // the hands trail the step. W.up: how high the feet come, in cm
  },
  suri(t, N, dir, b, W, S) {
    const u = t / N * dir, foot = q => { q -= Math.floor(q); return q < .5 ? 1 - 4 * q : 2 * Ease.inOut((q - .5) * 2) - 1; }, A = W.amp * (dir < 0 ? S.walkB / S.walkF : 1), f = foot(u) * A, r = foot(u + .5) * A, s = Math.sin(u * 2 * Math.PI), c2 = Math.cos(u * 4 * Math.PI);
    const lift = q => { q -= Math.floor(q); return q < .5 ? 0 : 1.6 * Math.sin(Math.PI * (q - .5) * 2); }; // the soles barely leave the floor
    return { lean: b.lean + 3 * dir + c2 * .8, head: b.head - 3 * dir, sd: b.sd - s * W.sway, dy: (b.dy || 0) + 2 + c2 * W.bob, yc: b.yc + s * 4, ul: lift(u), ur: lift(u + .5), fa: add2(b.fa, f * .3, f * .2), ba: add2(b.ba, r * .3, r * .2), fl: add2(b.fl, f * W.kf, f), bl: add2(b.bl, r * W.kb, r) };
  },
  waddle(t, N, d, b, W, S) {
    const v = d > 0 ? S.walkF : S.walkB, K = W.knee, A = Math.asin(Math.min(.6, v * N / 4 / W.waddle)) / D2R, [f, lf] = footOf(t / N, .5), [r, lr] = footOf(t / N + .5, .5), w = lf - lr; // step length comes from the real speed
    return { fl: [f * A * d + K * lf, f * A * d - K * lf], bl: [r * A * d + K * lr, r * A * d - K * lr], ul: 2 * lf, ur: 2 * lr, tip: b.tip + 4 * d, rl: W.roll * w, twist: W.yaw * f * d, lk: -W.yaw * f * d, sq: (W.sq || 0) * (Math.abs(w) * 2 - 1), fa: add2(b.fa, -14 * f * d, -10 * f * d), ba: add2(b.ba, -14 * r * d, -10 * r * d) };
  },
  arm(t, N, dir, b, W, S) {
    const p = t / N * 2 * Math.PI * dir * (dir < 0 ? S.walkB / S.walkF : 1), s = Math.sin(p), L = x => Math.max(0, Math.sin(p + x)), a = W.arm, c0 = W.c0 == null ? 24 : W.c0, c1 = W.c1 == null ? -38 : W.c1, l1 = L(1.7), l2 = L(1.7 + Math.PI);
    return { lean: b.lean + 1 + (W.sway || 0) * Math.sin(2 * p), fa: [8 - a * s, 70 - a * .9 * s], ba: [8 + a * s, 70 + a * .9 * s], hf: .15, hb: .15, yw: 5 - (W.yaw || 0) * s, zf: .07, zb: .07, go: .55, fl: [c0 + W.amp * s, c1 + W.amp * s - W.lift * l1], bl: [c0 - W.amp * s, c1 - W.amp * s - W.lift * l2], ul: 12 * l1, ur: 12 * l2 };
  },
};
function walkPose(t, dir, speed, def) { // speed 2: the legs of a run, always the plain cycle
  const W = (def && def.walk) || {}, b = poseOf(def, 'stance'), N = walkCycle(def), mode = W.mode || (W.suri ? 'suri' : W.waddle ? 'waddle' : W.arm ? 'arm' : W.step ? 'step' : null); dir = dir < 0 ? -1 : 1;
  if (mode && WALKS[mode] && speed !== 2) return P(Object.assign({}, b, WALKS[mode](stepT(t, 2), N, dir, b, W, def.stats || { walkF: 3.2, walkB: 2.6 })));
  // a looping cycle of a whole number of frames
  const n = mode ? Math.max(8, Math.round(Math.PI * 10 / (W.rate || 1) / 2) * 2) : N; t = (stepT(t, 2) % n + n) % n;
  const p = (t / n) * Math.PI * 2 * dir, s = Math.sin(p), c = Math.cos(p), A = W.amp == null ? 22 : W.amp, lift = W.lift == null ? 26 : W.lift, l1 = Math.max(0, Math.sin(p + 1.7)), l2 = Math.max(0, Math.sin(p + 1.7 + Math.PI));
  return P(Object.assign({}, b, {
    lean: b.lean + 1 + Math.sin(p * 2) * (W.sway == null ? 1.5 : W.sway),
    fa: [b.fa[0] + c * 6, b.fa[1]], ba: [b.ba[0] - c * 6, b.ba[1]],
    fl: [b.fl[0] - 10 + s * A, b.fl[1] - 4 + s * A - lift * l1], bl: [b.bl[0] + 14 - s * A, b.bl[1] - s * A - lift * l2], ul: Math.max(4, lift * .3) * l1, ur: Math.max(4, lift * .3) * l2,
    dy: (b.dy || 0) + (W.bob ? Math.abs(Math.sin(p)) * -W.bob * .5 : 0),
  }));
}
// how a stance stays alive. I.keys: a loop through whole poses (ginga). I.mode 'box' / 'tkd': soft knee bounces with the hands on their own time. Otherwise a slow sway
const IDLES = {
  box(u, I, d) { // four knee bounces per weight shift, one lead-hand twitch and one rear-glove reset per loop
    const T = Math.PI * 2, b = poseOf(d, 'stance'), be = Math.sin(u * T * I.beats), dn = .5 - .5 * Math.cos(u * T * I.beats), w = Math.sin(u * T), h = Math.sin(u * T * 2), g = (c, k) => sm3(Math.max(0, 1 - Math.abs((u - c) / k))), f = g(.62, .05), r = g(.3, .06), k = -.89 * w - .67 * be; // k turns the legs back as the hips move, so the feet stay put
    return { lean: b.lean + 1.2 * w + .8 * be + 2 * f, head: b.head - 1.2 * w - .5 * be - f, sd: b.sd + 3 * w, yc: b.yc + 4 * h - 5 * f, yh: b.yh + 3 * w, dx: 1.6 * w + 1.2 * be, fa: add2(b.fa, 2.5 * h + 6 * f, -2.5 * h - 9 * f), ba: add2(b.ba, 2 * be - 3 * r, -2 * be + 6 * r),
      fl: add2(b.fl, k + 5 * dn, k - 5.3 * dn), bl: add2(b.bl, k + 5.5 * dn, k - 6.5 * dn), hr: b.hr + 8 * (1 - dn) + 4 * w, hl: 3 * (1 - dn), dy: (b.dy || 0) - I.bob * Math.max(0, 1 - 2 * dn) };
  },
  tkd(u, I, d) { // bounces: push off, sink. The last of the loop is a real little hop. The hands trail the body
    const T = Math.PI * 2, q = u * I.beats, s = Math.sin(q * T), h = Math.sin((q - .12) * T), up = Math.max(0, s), dn = Math.max(0, -s), hop = q >= I.beats - 1 ? 1 : 0, k = 7 * dn - 3 * up, b = lerpPose(poseOf(d, 'stance'), poseOf(d, I.alt || 'stanceB') || poseOf(d, 'stance'), .5 - .5 * Math.cos(u * T));
    return Object.assign({}, b, { lean: b.lean + 1.2 * dn, head: b.head - 1.2 * dn, fa: add2(b.fa, 2.5 * h, -4 * h), ba: add2(b.ba, -2 * h, 3 * h), fl: add2(b.fl, k, -k), bl: add2(b.bl, k, -k), dy: (b.dy || 0) - I.bob * (1 + hop) * up, hl: 8 * up, hr: b.hr + 12 * up - 8 * dn, ul: 3 * hop * up, ur: 3 * hop * up });
  },
};
function idlePose(t, def) {
  const I = (def && def.idle) || {}, N = idleCycle(def), base = poseOf(def, 'stance'); t = (stepT(t, 4) % N + N) % N; const u = t / N, T = Math.PI * 2;
  if (I.keys && I.keys.every(k => poseOf(def, k))) return loopKeys(I.keys.map(k => poseOf(def, k)), u);
  if (IDLES[I.mode]) return P(Object.assign({}, base, IDLES[I.mode](u, I, def)));
  const b = Math.sin(u * T), h = Math.sin((u - .15) * T) + .809, alt = I.alt && poseOf(def, I.alt); // the hands come a little after the trunk; both start from the stance itself
  const mix = x => alt ? lerpPose(base, alt, .5 - .5 * Math.cos(x * T)) : base, p = mix(u), q = alt ? mix(Math.max(0, u - .08)) : p, bob = I.bob ? b * I.bob / 2 : 0;
  return P(Object.assign({}, p, {
    lean: p.lean + b * 1.6, head: p.head - b * 1.5, fa: add2(q.fa, h * 3, -h * 2.4), ba: add2(q.ba, h * 2.4, -h * 3),
    tip: p.tip + (I.rock || 0) * (Math.sin(u * T - 1) + .8415), sq: p.sq + (I.puff || 0) * b, dy: (p.dy || 0) + bob,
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
