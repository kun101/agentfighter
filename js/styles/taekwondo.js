'use strict';
// ---- Taekwondo: side-on and bouncing on the balls of the feet, hands low. Everything is a kick, and most of them are aimed at the head ----
// Who kicks with what: the lead leg (fl) is quick: lkick, stepknee, lunge, cupper, cshort, akick, wakekick. The rear leg (bl) brings the whole hip round and shows his back.
// Each strike is [chamber, contact, re-chamber]: the knee comes up first, the shin snaps out, and it snaps back before the foot goes down.
STYLES.taekwondo = {
  label: 'TAEKWONDO', idle: { mode: 'tkd', n: 112, beats: 4, bob: 2.5, rate: .2, alt: 'stanceB' },
  walk: { mode: 'box', n: 16, swing: .42, step: 11.3, stepB: 8.9, lag: .5, up: 5, knee: 9, hop: 4, amp: 15, lift: 20, bob: 4, rate: 1.35 },
  poses: {
    // ---- footwork
    stance: S_({ lean: -2, head: 2, fa: [34, 108], ba: [-12, 102], fl: [34, 5], bl: [-10, -33], hr: 14 }),
    stanceB: S_({ lean: 1, head: -1, fa: [24, 92], ba: [-4, 112], fl: [36, 7], bl: [-8, -31], dx: -3, yc: 8, hr: 18 }),
    crouch: S_({ lean: 14, head: -12, fa: [44, 118], ba: [6, 122], fl: [82, -6], bl: [20, -92], hr: 30 }),
    block: S_({ lean: -8, head: 8, fa: [64, 166], ba: [46, 170], fl: [36, 3], bl: [-12, -37], yc: 18, hr: 12 }),
    cblock: S_({ lean: 10, head: 0, fa: [72, 168], ba: [54, 172], fl: [82, -6], bl: [20, -92], yc: 14, hr: 30 }),
    dash: S_({ lean: 12, head: -10, fa: [20, 96], ba: [-34, 70], fl: [76, 4], bl: [-34, -58], yh: 10, hr: 34 }),
    backdash: S_({ lean: -10, head: 10, fa: [52, 120], ba: [4, 116], fl: [52, 30], bl: [-34, -40], dy: -6 }),
    run: S_({ lean: 18, head: -14, fa: [40, 110], ba: [-40, 50], fl: [60, 0], bl: [-50, -60], hr: 30 }),
    slip: S_({ lean: 2, head: 0, fa: [30, 106], ba: [0, 108], fl: [30, -14], bl: [-4, -36], hr: 16 }),
    jumpUp: S_({ lean: 2, head: 0, fa: [20, 100], ba: [-20, 90], fl: [70, -40], bl: [-4, -30], fit: 0 }),
    jump: S_({ lean: 4, head: -2, fa: [44, 112], ba: [0, 100], fl: [84, -30], bl: [34, -70], fit: 0 }),
    // ---- the only jab he throws
    jab: [S_({ lean: -4, head: 2, fa: [6, 126], ba: [-8, 104], fl: [38, -6], bl: [-28, -28], yc: -14, hr: 10 }), S_({ lean: 8, head: -6, fa: [90, 91], ba: [-38, 92], fl: [48, 2], bl: [-31, -33], yc: 14, yh: 12, hr: 26 }), S_({ lean: 2, head: 0, fa: [44, 122], ba: [-16, 100], fl: [44, 0], bl: [-28, -26], hr: 16 })],
    cjab: [S_({ lean: 10, head: -8, fa: [10, 124], ba: [0, 112], fl: [82, -6], bl: [20, -92], yc: -10, hr: 30 }), S_({ lean: 20, head: -14, fa: [88, 89], ba: [-34, 90], fl: [84, -2], bl: [14, -92], yc: 12, hr: 30 })],
    // ---- front snap kick, rear leg, where others would punch
    straight: [S_({ lean: -6, head: 4, bl: [112, -34], fl: [6, -12], fa: [44, 116], ba: [-26, 50], yh: 40, yc: 20, kr: 20, pl: 20 }), S_({ lean: -20, head: 16, bl: [98, 99], fl: [-8, -12], fa: [52, 120], ba: [-56, -20], yh: 24, yc: 14, kr: 32, pl: 40 }), S_({ lean: -8, head: 6, bl: [98, -24], fl: [4, -12], fa: [40, 112], ba: [-30, 40], yh: 30, yc: 14, kr: 20, pl: 20 })],
    // ---- lead-leg roundhouse, and the same kick at belt height
    lkick: [S_({ lean: -14, head: 10, fl: [86, -50], wl: .8, zf: .22, bl: [0, -10], fa: [30, 100], ba: [-20, 70], yh: 20, kl: 30, pr: -40 }), S_({ lean: -28, head: 22, fl: [97, 98], bl: [6, 2], fa: [-10, 40], ba: [-4, 110], yh: -10, yc: -10, vl: 75, kl: 42, pr: -100 }), S_({ lean: -18, head: 14, fl: [88, -30], wl: .75, zf: .1, bl: [0, -8], fa: [20, 90], ba: [-14, 90], kl: 30, pr: -70 })],
    lkickM: [S_({ lean: -12, head: 8, fl: [78, -50], wl: .8, zf: .22, bl: [0, -10], fa: [30, 100], ba: [-20, 70], yh: 20, kl: 30, pr: -40 }), S_({ lean: -20, head: 16, fl: [78, 79], bl: [6, 2], fa: [-10, 40], ba: [-4, 110], yh: -10, yc: -10, vl: 75, kl: 42, pr: -100 }), S_({ lean: -12, head: 9, fl: [80, -30], wl: .75, zf: .1, bl: [0, -8], fa: [20, 90], ba: [-14, 90], kl: 30, pr: -70 })],
    // ---- rear-leg roundhouse to the head: the standing heel ends up pointing at the foe
    hkick: [S_({ lean: -14, head: 10, bl: [98, -50], wr: .8, zb: .2, fl: [4, -10], fa: [56, 110], ba: [-40, 30], yh: 50, yc: 30, kr: 30, pl: 60 }), S_({ lean: -50, head: 36, bl: [116, 118], fl: [-5, -9], fa: [60, 130], ba: [-50, -24], yh: 62, yc: 24, vr: 80, kr: 44, pl: 125 }), S_({ lean: -26, head: 20, bl: [104, -20], wr: .7, zb: .1, fl: [0, -8], fa: [44, 110], ba: [-34, 20], yh: 50, yc: 20, kr: 30, pl: 90 })],
    hkickM: [S_({ lean: -10, head: 7, bl: [84, -50], wr: .8, zb: .2, fl: [4, -10], fa: [56, 110], ba: [-40, 30], yh: 50, yc: 30, kr: 30, pl: 60 }), S_({ lean: -32, head: 24, bl: [76, 77], fl: [-5, -9], fa: [60, 130], ba: [-50, -24], yh: 62, yc: 24, vr: 80, kr: 44, pl: 125 }), S_({ lean: -18, head: 14, bl: [88, -20], wr: .7, zb: .1, fl: [0, -8], fa: [44, 110], ba: [-34, 20], yh: 50, yc: 20, kr: 30, pl: 90 })],
    // ---- push side kick: knee to the chest, then the heel drives out
    stepknee: [S_({ lean: -12, head: 8, fl: [122, -6], wl: .1, zf: .1, bl: [2, -14], fa: [40, 110], ba: [-10, 100], yh: -20, kl: -14, vl: 70, pr: -40 }), S_({ lean: -40, head: 32, fl: [85, 86], bl: [12, 6], fa: [60, 74], ba: [-20, 90], yh: -40, yc: -16, vl: 100, kl: -16, pr: -110 }), S_({ lean: -20, head: 14, fl: [112, 0], bl: [4, -8], fa: [40, 100], ba: [-10, 100], yh: -20, vl: 60, kl: -10, pr: -60 })],
    // ---- spinning heel kick
    roundhouse: [S_({ lean: -6, head: 4, bl: [70, -50], wr: .3, fl: [6, -10], fa: [30, 110], ba: [10, 110], kr: -14 }), S_({ lean: -52, head: 38, bl: [106, 108], fl: [-7, -11], fa: [30, 100], ba: [-44, -10], yh: 80, yc: 60, vr: 80, kr: -14, turn: 360, whip: 4, early: 2 }), S_({ lean: -24, head: 18, bl: [84, -10], fl: [0, -10], fa: [0, 60], ba: [10, 100], kr: 0 })],
    // ---- flying side kick
    lunge: [S_({ lean: 2, head: 0, fl: [112, -20], bl: [30, -70], fa: [70, 120], ba: [20, 110], fit: 0, dy: -6, yh: -10, kl: -10 }), S_({ lean: -46, head: 36, fl: [92, 93], bl: [84, -62], wr: .1, zb: .1, fa: [64, 84], ba: [-46, -10], fit: 0, dy: -18, yh: -36, yc: -14, vl: 100, kl: -16 }), S_({ lean: -14, head: 10, fl: [70, 10], bl: [30, -60], fa: [50, 110], ba: [-20, 70], fit: 0, dy: 10 })],
    // ---- axe kick: straight up, then the heel comes down
    crush: [S_({ lean: -14, head: 12, bl: [172, 174], fl: [-4, -10], fa: [50, 110], ba: [-50, -10], yh: 24, yc: 10, kr: 0, pl: 30 }), S_({ lean: -10, head: 8, bl: [106, 107], fl: [0, -10], fa: [30, 90], ba: [-60, -30], yh: 16, yc: 0, kr: -14, pl: 20 }), S_({ lean: 16, head: -12, bl: [52, 30], fl: [-22, -34], fa: [0, 70], ba: [-50, -10], yh: 20, kr: -10 })],
    // ---- jumping front kick, a scissor: the lead knee goes up, the rear foot strikes
    hop: [S_({ lean: 2, head: 0, fl: [112, -10], bl: [10, -50], fa: [-20, 60], ba: [60, 110], fit: 0, dy: -4, yh: 20, kr: 20 }), S_({ lean: -24, head: 18, bl: [114, 115], fl: [44, -74], fa: [44, 100], ba: [-60, -30], fit: 0, dy: -26, yh: 20, kr: 36 }), S_({ lean: -6, head: 4, bl: [84, -16], fl: [30, -40], fa: [40, 110], ba: [-30, 30], fit: 0, dy: -6, yh: 20 })],
    // ---- launcher: a vertical kick out of a crouch
    cupper: [S_({ lean: 10, head: -8, fl: [126, -24], bl: [8, -44], fa: [50, 120], ba: [-10, 100] }), S_({ lean: -38, head: 30, fl: [156, 157], bl: [-4, -8], fa: [-20, 30], ba: [-46, 0], yh: -16, kl: 30, pr: -50 }), S_({ lean: -14, head: 10, fl: [118, -10], bl: [-4, -14], fa: [20, 90], ba: [-30, 60], kl: 20 })],
    // ---- low: a heel to the ankle, and a turning sweep
    cshort: [S_({ lean: 4, head: -2, fl: [92, -36], bl: [26, -94], fa: [40, 112], ba: [0, 96], kl: -10 }), S_({ lean: -16, head: 14, fl: [76, 77], bl: [30, -100], fa: [20, 90], ba: [-46, -10], yh: -24, vl: 90, kl: -14 })],
    sweep: [S_({ lean: 26, head: -18, fl: [84, -8], bl: [30, -70], wr: .5, zb: .3, fa: [60, 70], ba: [20, 60] }), S_({ lean: -6, head: 4, bl: [74, 75], fl: [34, -92], fa: [50, 90], ba: [-50, -24], yh: 70, yc: 40, vr: 80, kr: -14, turn: 360, whip: 4, early: 2 })],
    // ---- in the air
    akick: [S_({ lean: 2, fl: [108, -40], bl: [30, -60], fa: [40, 110], ba: [-10, 90], fit: 0 }), S_({ lean: -16, head: 12, fl: [74, 75], bl: [60, -70], fa: [30, 100], ba: [-30, 40], fit: 0, kl: 30 })],
    ahkick: [S_({ lean: -6, head: 4, bl: [92, -50], wr: .7, zb: .2, fl: [50, -40], fa: [50, 110], ba: [-30, 40], yh: 50, yc: 20, fit: 0 }), S_({ lean: -42, head: 32, bl: [72, 73], fl: [64, -74], fa: [56, 120], ba: [-50, -20], yh: 60, yc: 24, vr: 80, kr: 42, fit: 0 })],
    wakekick: [S_({ lean: 46, head: -24, fa: [60, 40], ba: [20, 10], fl: [74, -50], bl: [26, -92] }), S_({ lean: -30, head: 24, fl: [92, 93], bl: [-4, -44], fa: [0, 60], ba: [-56, -20], yh: -30, vl: 90, kl: -14, pr: -80 }), S_({ lean: 2, head: 0, fl: [90, -20], bl: [0, -40], fa: [30, 100], ba: [-20, 80] })],
    // ---- specials and super
    upper: [S_({ lean: 12, head: -8, fl: [60, -20], bl: [10, -70], fa: [10, 90], ba: [-30, 60] }), S_({ lean: -34, head: 24, bl: [164, 165], fl: [30, -60], fa: [30, 80], ba: [-60, -30], yh: 20, kr: 36, fit: 0 })],
    fireball: [S_({ lean: -12, head: 8, bl: [96, -40], wr: .7, zb: .2, fl: [0, -10], fa: [40, 100], ba: [-40, 30], yh: 20, kr: 20 }), S_({ lean: -30, head: 22, bl: [110, 111], fl: [-8, -6], fa: [-20, 30], ba: [-60, -20], yh: 30, vr: 40, kr: 30, pl: 60 })],
    rushpunch: [S_({ lean: -2, head: 2, fl: [60, -20], bl: [-20, -40], fa: [70, 110], ba: [-50, 40], yc: -14, hr: 14 }), S_({ lean: 22, head: -16, fl: [64, 2], bl: [-43, -45], fa: [-20, 70], ba: [92, 92], yh: 20, yc: 10, hr: 44 })],
    throwSwing: S_({ lean: -24, head: 14, fa: [120, 130], ba: [100, 112], fl: [34, 0], bl: [-22, -36], yh: -30 }),
    superPose: S_({ lean: 4, head: -6, fa: [30, 84], ba: [-30, 62], fl: [44, -14], bl: [-30, -34], yh: -14, yc: -10 }),
    rainPose: S_({ lean: -12, head: 4, fa: [150, 172], ba: [-30, 40], fl: [112, -14], bl: [-4, -8], kl: 24 }),
    // ---- rituals
    taunt: S_({ lean: -12, head: 10, fa: [44, 112], ba: [-14, 96], fl: [104, -14], wl: .3, bl: [-2, -8], kl: 24, pr: -30 }),
    win: S_({ lean: -2, head: -2, fa: [172, 176], ba: [-14, 96], fl: [20, 2], bl: [-12, -16] }),
    winA: S_({ lean: -30, head: 24, bl: [128, 130], fl: [-4, -8], fa: [50, 110], ba: [-50, -20], yh: 50, yc: 20, vr: 70, kr: 40, pl: 110 }),
    winB: S_({ lean: -10, head: 8, bl: [100, -40], fl: [2, -8], fa: [40, 110], ba: [-30, 60], yh: 30, pl: 60 }),
  },
};
{ // poses that are also used under another name, and the rituals built from them
  const T = STYLES.taekwondo, p = T.poses;
  p.flashkick = [p.lunge[0], p.lunge[1]]; p.flurryA = p.straight[1]; p.flurryB = p.hkick[1]; p.flurryC = p.lkick[1];
  T.seq = {
    intro: [[0, 'stance'], [22, 'taunt'], [27, p.lkick[1]], [31, 'taunt'], [32, p.hkickM[0]], [35, p.hkickM[1]], [46, 'taunt'], [60, 'stance']],
    win: [[0, 'stance'], [12, p.hkick[0]], [24, 'winA'], [50, 'winA'], [62, 'winB'], [76, 'stance'], [92, 'win']],
  };
}
