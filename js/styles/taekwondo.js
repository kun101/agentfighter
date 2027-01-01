'use strict';
// ---- Taekwondo: side-on and bouncing on the balls of the feet, hands low. Everything is a kick, and most of them are aimed at the head ----
// Who kicks with what: the lead leg (fl) is quick: lkick, stepknee, lunge, cupper, cshort, akick, wakekick. The rear leg (bl) brings the whole hip round and shows his back.
// dx on a contact pose draws the hips back a little, so that at close range the foot ends on the foe and not behind him.
// Each strike is [chamber, contact, re-chamber]: the knee comes up first, the shin snaps out, and it snaps back before the foot goes down.
STYLES.taekwondo = {
  label: 'TAEKWONDO', idle: { mode: 'tkd', n: 112, beats: 4, bob: 2.5, rate: .2, alt: 'stanceB' },
  walk: { mode: 'box', n: 16, swing: .42, step: 11.3, stepB: 8.9, lag: .5, up: 5, knee: 9, hop: 4, amp: 21, lift: 42, bob: 5, rate: 1.35 },
  poses: {
    // ---- footwork
    stance: S_({ lean: -3, head: 3, fa: [56, 146], ba: [-36, 84], fl: [42, 0], bl: [-20, -42], yc: 10, hr: 16 }),
    stanceB: S_({ lean: 0, head: 0, fa: [48, 138], ba: [-30, 92], fl: [43, 2], bl: [-18, -40], dx: -3, yc: 14, hr: 20 }),
    crouch: S_({ lean: 14, head: -12, fa: [44, 118], ba: [6, 122], fl: [82, -6], bl: [20, -92], hr: 30 }),
    block: S_({ lean: -8, head: 8, fa: [64, 166], ba: [46, 170], fl: [36, 3], bl: [-12, -37], yc: 18, hr: 12 }),
    cblock: S_({ lean: 10, head: 0, fa: [72, 168], ba: [54, 172], fl: [82, -6], bl: [20, -92], yc: 14, hr: 30 }),
    dash: S_({ lean: 12, head: -10, fa: [20, 96], ba: [-34, 70], fl: [76, 4], bl: [-34, -58], yh: 10, hr: 34, ul: 5, ur: 3 }),
    backdash: S_({ lean: -10, head: 10, fa: [52, 120], ba: [4, 116], fl: [52, 30], bl: [-34, -40], dy: -6, ul: 4, ur: 6, hr: 20 }),
    run: S_({ lean: 18, head: -14, fa: [40, 110], ba: [-40, 50], fl: [60, 0], bl: [-50, -60], hr: 30 }),
    slip: S_({ lean: 2, head: 0, sd: 12, yc: 14, fa: [30, 106], ba: [0, 108], fl: [34, -22], bl: [0, -44], hr: 26 }),
    jumpUp: S_({ lean: 2, head: 0, fa: [20, 100], ba: [-20, 90], fl: [70, -40], bl: [-4, -30], fit: 0 }),
    jump: S_({ lean: 4, head: -2, fa: [44, 112], ba: [0, 100], fl: [84, -30], bl: [34, -70], fit: 0 }),
    land: S_({ lean: 10, head: -8, fa: [10, 84], ba: [-34, 70], fl: [60, -18], bl: [6, -62], hr: 30 }),
    // ---- the only jab he throws
    jab: [S_({ lean: -4, head: 2, fa: [6, 126], ba: [-8, 104], fl: [38, -6], bl: [-28, -28], yc: -14, hr: 10 }), S_({ lean: 8, head: -6, fa: [87, 88], ba: [-38, 92], fl: [48, 2], bl: [-31, -33], yc: 14, yh: 12, hr: 26 }), S_({ lean: 2, head: 0, fa: [44, 122], ba: [-16, 100], fl: [44, 0], bl: [-28, -26], hr: 16 })],
    cjab: [S_({ lean: 10, head: -8, fa: [10, 124], ba: [0, 112], fl: [82, -6], bl: [20, -92], yc: -10, hr: 30 }), S_({ lean: 20, head: -14, fa: [88, 89], ba: [-34, 90], fl: [84, -2], bl: [14, -92], yc: 12, hr: 30 })],
    // ---- front snap kick, rear leg, where others would punch
    straight: [S_({ lean: -6, head: 4, bl: [112, -34], fl: [6, -12], fa: [44, 116], ba: [-26, 50], yh: 40, yc: 20, kr: 20, pl: 20 }), S_({ lean: -20, head: 16, bl: [98, 99], dx: -8, fl: [-8, -12], fa: [52, 120], ba: [-56, -20], yh: 24, yc: 14, kr: 32, pl: 40 }), S_({ lean: -8, head: 6, bl: [98, -24], fl: [4, -12], fa: [40, 112], ba: [-30, 40], yh: 30, yc: 14, kr: 20, pl: 20 })],
    // ---- lead-leg roundhouse, and the same kick at belt height
    lkick: [S_({ lean: -14, head: 10, fl: [86, -50], wl: .8, zf: .22, bl: [0, -10], fa: [30, 100], ba: [-20, 70], yh: 20, kl: 30, pr: -40 }), S_({ lean: -42, head: 32, fl: [97, 98], bl: [6, 2], fa: [46, 62], ba: [14, 138], dx: -10, yh: -10, yc: -10, vl: 75, kl: 42, pr: -100 }), S_({ lean: -26, head: 20, fl: [90, -34], wl: .75, zf: .1, bl: [0, -8], fa: [36, 98], ba: [2, 122], kl: 30, pr: -70 })],
    lkickM: [S_({ lean: -12, head: 8, fl: [78, -50], wl: .8, zf: .22, bl: [0, -10], fa: [30, 100], ba: [-20, 70], yh: 20, kl: 30, pr: -40 }), S_({ lean: -32, head: 24, fl: [78, 79], bl: [6, 2], fa: [40, 58], ba: [12, 134], dx: -8, yh: -10, yc: -10, vl: 75, kl: 42, pr: -100 }), S_({ lean: -18, head: 13, fl: [82, -34], wl: .75, zf: .1, bl: [0, -8], fa: [34, 98], ba: [0, 120], kl: 30, pr: -70 })],
    // ---- rear-leg roundhouse to the head: the standing heel ends up pointing at the foe
    hkick: [S_({ lean: -14, head: 10, bl: [98, -50], wr: .8, zb: .2, fl: [4, -10], fa: [56, 110], ba: [-40, 30], yh: 50, yc: 30, kr: 30, pl: 60 }), S_({ lean: -50, head: 36, bl: [116, 118], fl: [-5, -9], fa: [60, 130], ba: [-50, -24], yh: 62, yc: 24, vr: 80, kr: 44, pl: 125 }), S_({ lean: -26, head: 20, bl: [104, -20], wr: .7, zb: .1, fl: [0, -8], fa: [44, 110], ba: [-34, 20], yh: 50, yc: 20, kr: 30, pl: 90 })],
    hkickM: [S_({ lean: -10, head: 7, bl: [84, -50], wr: .8, zb: .2, fl: [4, -10], fa: [56, 110], ba: [-40, 30], yh: 50, yc: 30, kr: 30, pl: 60 }), S_({ lean: -32, head: 24, bl: [76, 77], fl: [-5, -9], fa: [60, 130], ba: [-50, -24], yh: 62, yc: 24, vr: 80, kr: 44, pl: 125 }), S_({ lean: -18, head: 14, bl: [88, -20], wr: .7, zb: .1, fl: [0, -8], fa: [44, 110], ba: [-34, 20], yh: 50, yc: 20, kr: 30, pl: 90 })],
    // ---- push side kick: knee to the chest, then the heel drives out
    stepknee: [S_({ lean: -12, head: 8, fl: [122, -6], wl: .1, zf: .1, bl: [2, -14], fa: [40, 110], ba: [-10, 100], yh: -20, kl: -14, vl: 70, pr: -40 }), S_({ lean: -40, head: 32, fl: [85, 86], dx: -14, bl: [12, 6], fa: [60, 74], ba: [-20, 90], yh: -40, yc: -16, vl: 100, kl: -16, pr: -110 }), S_({ lean: -20, head: 14, fl: [112, 0], bl: [4, -8], fa: [40, 100], ba: [-10, 100], yh: -20, vl: 60, kl: -10, pr: -60 })],
    // ---- spinning heel kick
    // the knee rises while he looks over his shoulder, the leg opens behind his back and comes round long and straight, heel first, and hooks through
    roundhouse: TK(S_({ lean: -14, head: 10, bl: [80, -36], wr: .2, fl: [3, -9], fa: [40, 122], ba: [10, 118], yh: 24, yc: 16, kr: -14, twist: -196, hl: 16, dx: 7 }), S_({ lean: -52, head: 38, bl: [106, 108], fl: [-7, -11], dx: -12, fa: [30, 100], ba: [-44, -10], yh: 80, yc: 60, vr: 80, kr: -14, twist: -360, turn: -360 }), [
      [.2, S_({ lean: 10, head: -8, fl: [34, -14], bl: [-4, -42], fa: [6, 108], ba: [14, 116], yc: -18, twist: -24, hr: 30 })], [.56, 0],
      [.82, S_({ lean: -44, head: 32, bl: [104, 92], fl: [-3, -10], fa: [44, 112], ba: [-20, 60], yh: 56, yc: 36, vr: 64, kr: -14, twist: -290, dx: 5, hl: 8 })], [1.25, 1],
      [2, S_({ lean: -48, head: 35, bl: [104, 84], dx: -12, fl: [-6, -11], fa: [26, 92], ba: [-50, -16], yh: 80, yc: 60, vr: 70, kr: -6, twist: -374 })],
      [2.34, S_({ lean: -24, head: 18, bl: [88, -36], dx: -8, wr: .4, fl: [0, -10], fa: [34, 104], ba: [-20, 60], yh: 56, yc: 30, twist: -382 })], [2.66, S_({ lean: 8, head: -6, bl: [22, -34], fl: [18, -26], fa: [20, 96], ba: [-20, 90], yh: 20, yc: 6, twist: -374, hr: 24 })]], { end: { twist: -360 } }),
    // ---- flying side kick
    lunge: TK(S_({ lean: -16, head: 12, fl: [118, -6], bl: [62, -56], wl: .15, fa: [70, 120], ba: [20, 110], fit: 0, dy: -24, yh: -14, vl: 60, kl: -10 }), S_({ lean: -46, head: 36, fl: [92, 93], dx: -14, bl: [84, -62], wr: .1, zb: .1, fa: [64, 84], ba: [-46, -10], fit: 0, dy: -30, yh: -36, yc: -14, vl: 100, kl: -16 }), [
      [.2, S_({ lean: 20, head: -14, fl: [64, -24], bl: [0, -66], fa: [-24, 40], ba: [-50, 10], hr: 34 })],                 // sinks and throws the arms back
      [.5, S_({ lean: 8, head: -6, fl: [104, -16], bl: [-26, -34], fa: [60, 110], ba: [30, 100], fit: .35, dy: -4, hr: 50 })], // leaps off the rear foot
      [.86, 0], [1.333, 1], [2, S_({ lean: -42, head: 33, fl: [90, 89], dx: -12, bl: [80, -58], wr: .1, zb: .1, fa: [64, 84], ba: [-46, -10], fit: 0, dy: -20, yh: -36, yc: -14, vl: 96, kl: -14 })],
      [2.3, S_({ lean: -10, head: 8, fl: [84, -4], bl: [30, -50], fa: [50, 106], ba: [-24, 64], fit: 0, dy: 0, yh: -10 })], [2.56, S_({ lean: 14, head: -12, fl: [60, -14], bl: [-4, -62], fa: [6, 80], ba: [-40, 50], hr: 34 })]]),
    // ---- axe kick: straight up, then the heel comes down
    crush: TK(S_({ lean: -12, head: 10, bl: [170, 172], fl: [-4, -10], fa: [50, 110], ba: [-50, -10], yh: 24, yc: 10, pl: 30, hl: 10 }), S_({ lean: -8, head: 6, bl: [106, 107], fl: [0, -12], fa: [30, 90], ba: [-60, -30], yh: 16, kr: -14, pl: 20 }), [
      [.18, S_({ lean: 0, head: 0, bl: [50, -44], fl: [12, -16], fa: [30, 100], ba: [-30, 40], yh: 20, pl: 10 })], [.46, 0],
      [.84, S_({ lean: -18, head: 15, bl: [176, 178], fl: [-4, -6], fa: [64, 120], ba: [-56, -20], yh: 26, yc: 12, kr: -10, pl: 34, hl: 24 })], // hangs at the top, up on the ball of the foot
      [1.333, 1], [2, S_({ lean: 6, head: -4, bl: [84, 84], fl: [2, -20], fa: [10, 80], ba: [-60, -30], yh: 16, kr: -14, pl: 20 })], [2.28, S_({ lean: 22, head: -16, bl: [46, 30], fl: [-18, -40], fa: [-6, 70], ba: [-40, 20], yh: 16, hl: 30 })], [2.5, S_({ lean: 16, head: -12, bl: [38, 4], fl: [-16, -44], fa: [0, 84], ba: [-30, 60], yh: 12, hl: 30 })]]),
    // ---- jumping front kick, a scissor: the lead knee goes up, the rear foot strikes
    hop: TK(S_({ lean: 2, head: 0, fl: [118, -14], bl: [26, -60], fa: [-20, 60], ba: [60, 110], fit: 0, dy: -16, yh: 20, kr: 20 }), S_({ lean: -24, head: 18, bl: [114, 115], fl: [44, -74], dx: -8, fa: [44, 100], ba: [-60, -30], fit: 0, dy: -26, yh: 20, kr: 36 }), [
      [.2, S_({ lean: 22, head: -16, fl: [70, -30], bl: [14, -76], fa: [-30, 30], ba: [-46, 10], hr: 34 })], [.45, S_({ lean: 2, head: -2, fl: [98, -16], bl: [-10, -24], fa: [40, 110], ba: [30, 100], fit: .35, dy: -4, hr: 54 })], [.74, 0], [1.25, 1],
      [2, S_({ lean: -22, head: 17, bl: [110, 109], dx: -8, fl: [48, -70], fa: [44, 100], ba: [-60, -30], fit: 0, dy: -20, yh: 20, kr: 36 })], [2.3, S_({ lean: -2, head: 2, bl: [72, -30], fl: [34, -40], fa: [40, 110], ba: [-30, 30], fit: 0, dy: 0, yh: 16 })], [2.55, S_({ lean: 16, head: -12, fl: [58, -22], bl: [8, -62], fa: [6, 80], ba: [-40, 50], hr: 34 })]]),
    // ---- launcher: a vertical kick out of a crouch
    cupper: TK(S_({ lean: 2, head: -2, fl: [130, -20], bl: [4, -40], fa: [50, 120], ba: [-10, 100], hr: 20 }), S_({ lean: -38, head: 30, fl: [156, 157], bl: [-4, -8], fa: [-20, 30], ba: [-46, 0], yh: -16, kl: 30, pr: -50 }), [
      [.32, S_({ lean: 28, head: -20, fl: [86, -12], bl: [26, -98], fa: [34, 126], ba: [-8, 112], hr: 34 })], [.76, 0], [1.25, 1], [2, S_({ lean: -40, head: 31, fl: [158, 159], bl: [-5, -7], fa: [-26, 20], ba: [-50, -10], yh: -18, kl: 30, pr: -60, hr: 14 })],
      [2.34, S_({ lean: -12, head: 9, fl: [118, -16], bl: [-2, -18], fa: [20, 90], ba: [-30, 60], kl: 20, pr: -20 })], [2.66, S_({ lean: 14, head: -11, fl: [78, -10], bl: [12, -74], fa: [40, 112], ba: [-4, 100], hr: 30 })]]),
    // ---- low: a heel to the ankle, and a turning sweep
    cshort: TK(S_({ lean: -16, head: 12, fl: [108, -28], ul: 24, bl: [30, -96], fa: [52, 120], ba: [-40, -14], pb: 1, yh: -10, vl: 50, kl: -12, go: .3 }), S_({ lean: -30, head: 24, fl: [76, 77], dx: -12, bl: [32, -98], fa: [28, 96], ba: [-44, -16], pb: 1, yh: -28, yc: -8, vl: 90, kl: -14, go: .3 }), [
      [.5, 0], [.76, S_({ lean: -12, head: 9, fl: [112, -40], ul: 26, bl: [30, -97], fa: [48, 122], ba: [-40, -14], pb: 1, yh: -4, vl: 50, kl: -12, go: .3 })], [1.5, 1], [2.1, 1], [2.45, S_({ lean: -10, head: 8, fl: [102, -30], ul: 16, bl: [26, -96], fa: [44, 116], ba: [-34, 10], pb: .6, yh: -6, vl: 30, kl: -6, go: .2 })], [2.8, S_({ lean: 12, head: -10, fl: [84, -8], bl: [20, -92], fa: [44, 118], ba: [0, 112], hr: 30 })]]),
    // drops over his hands with his back turned, and the long leg comes round along the floor
    sweep: TK(S_({ lean: 50, head: -20, fl: [70, -84], bl: [70, 8], fa: [52, 20], ba: [40, 12], pf: 1, pb: 1, yh: 10, twist: -170, go: .6, hl: 40 }), S_({ lean: -34, head: 26, bl: [66, 67], fl: [34, -98], fa: [44, 88], ba: [-46, -20], pb: 1, yh: 64, yc: 24, vr: 80, kr: -14, twist: -360, turn: -360, hl: 40 }), [
      [.2, S_({ lean: 34, head: -22, fl: [84, -30], bl: [18, -88], fa: [50, 70], ba: [10, 50], yc: -16, twist: -36, hr: 40 })], [.52, 0],
      [.8, S_({ lean: 20, head: -8, fl: [56, -96], bl: [68, 62], fa: [40, 30], ba: [-10, -10], pf: .6, pb: 1, yh: 50, yc: 10, vr: 50, kr: -14, twist: -284, go: .6, hl: 40 })], [1.333, 1],
      [2, S_({ lean: -28, head: 21, bl: [64, 60], fl: [34, -98], fa: [40, 84], ba: [-46, -20], pb: 1, yh: 64, yc: 24, vr: 76, kr: -14, twist: -374, hl: 40 })],
      [2.45, S_({ lean: 2, head: -2, bl: [58, -20], ur: 8, fl: [60, -60], fa: [44, 104], ba: [-26, 40], pb: .3, yh: 30, yc: 8, twist: -372, hl: 30 })], [2.72, S_({ lean: 18, head: -14, fl: [80, -14], bl: [20, -88], ur: 3, fa: [40, 114], ba: [0, 108], twist: -364, hr: 30 })]], { end: { twist: -360 } }),
    // ---- in the air
    ajab: [S_({ lean: -2, head: 2, fa: [6, 126], ba: [-10, 100], fl: [96, -20], bl: [20, -70], yc: -14, fit: 0 }), S_({ lean: 18, head: -13, fa: [73, 74], ba: [-40, 80], fl: [100, -10], bl: [6, -64], yc: 14, yh: 10, fit: 0 })],
    astraight: [S_({ lean: -12, head: 9, bl: [158, 160], fl: [44, -60], fa: [56, 110], ba: [-50, -10], yh: 24, kr: -10, fit: 0 }), S_({ lean: 0, head: 0, bl: [88, 88], fl: [64, -74], fa: [20, 80], ba: [-60, -30], yh: 16, kr: -14, fit: 0 })], // the air hammer is his heel
    akick: [S_({ lean: 2, fl: [108, -40], bl: [30, -60], fa: [40, 110], ba: [-10, 90], fit: 0 }), S_({ lean: -16, head: 12, fl: [74, 75], bl: [60, -70], fa: [30, 100], ba: [-30, 40], fit: 0, kl: 30 })],
    ahkick: [S_({ lean: -6, head: 4, bl: [92, -50], wr: .7, zb: .2, fl: [50, -40], fa: [50, 110], ba: [-30, 40], yh: 50, yc: 20, fit: 0 }), S_({ lean: -42, head: 32, bl: [72, 73], fl: [64, -74], fa: [56, 120], ba: [-50, -20], yh: 60, yc: 24, vr: 80, kr: 42, fit: 0 })],
    wakekick: [S_({ lean: 46, head: -24, fa: [60, 40], ba: [20, 10], fl: [74, -50], bl: [26, -92] }), S_({ lean: -30, head: 24, fl: [92, 93], bl: [-4, -44], dx: -10, fa: [0, 60], ba: [-56, -20], yh: -30, vl: 90, kl: -14, pr: -80 }), S_({ lean: 2, head: 0, fl: [90, -20], bl: [0, -40], fa: [30, 100], ba: [-20, 80] })],
    // ---- specials and super
    upper: [S_({ lean: 12, head: -8, fl: [60, -20], bl: [10, -70], fa: [10, 90], ba: [-30, 60] }), S_({ lean: -34, head: 24, bl: [164, 165], fl: [30, -60], fa: [30, 80], ba: [-60, -30], yh: 20, kr: 36, fit: 0 })],
    fireball: [S_({ lean: -12, head: 8, bl: [96, -40], wr: .7, zb: .2, fl: [0, -10], fa: [40, 100], ba: [-40, 30], yh: 20, kr: 20 }), S_({ lean: -30, head: 22, bl: [110, 111], fl: [-8, -6], fa: [-20, 30], ba: [-60, -20], yh: 30, vr: 40, kr: 30, pl: 60 })],
    rushpunch: [S_({ lean: -2, head: 2, fl: [60, -20], bl: [-20, -40], fa: [70, 110], ba: [-50, 40], yc: -14, hr: 14 }), S_({ lean: 22, head: -16, fl: [64, 2], bl: [-43, -45], fa: [-20, 70], ba: [88, 88], yh: 20, yc: 10, hr: 44 })],
    shove: [S_({ lean: -8, head: 6, fl: [118, -8], bl: [2, -16], fa: [50, 120], ba: [20, 120], kl: -14, pr: -20 }), S_({ lean: -24, head: 19, fl: [92, 93], bl: [4, -2], dx: -10, fa: [30, 70], ba: [-50, 0], yh: 16, kl: -16, pr: -50 }), S_({ lean: -8, head: 6, fl: [100, -14], bl: [0, -12], fa: [34, 104], ba: [-20, 90], pr: -20 })], // guard cancel: a push kick with the sole
    grab: [S_({ lean: 4, head: -2, fa: [64, 104], ba: [40, 104], fl: [44, -6], bl: [-22, -30], yc: 10, hr: 20, go: .6 }), S_({ lean: 14, head: -10, fa: [92, 86], ba: [84, 92], fl: [54, 0], bl: [-34, -40], yh: 20, yc: 20, hr: 34, go: .3 })],
    throwSwing: S_({ lean: -24, head: 14, fa: [120, 130], ba: [100, 112], fl: [34, 0], bl: [-22, -36], yh: -30 }),
    superPose0: S_({ lean: 26, head: 12, fa: [34, 128], ba: [22, 134], hf: .5, hb: .6, fl: [62, -26], bl: [-14, -66], hr: 20, go: -1 }),          // folds up round the star
    superPose: S_({ lean: -14, head: -4, fa: [82, 108], ba: [-72, -50], hf: -.25, hb: -.25, fl: [54, -12], bl: [-36, -46], yw: 16, hr: 20, go: -1 }), // and throws it open, low and wide
    rainPose0: S_({ lean: 20, head: 6, fa: [10, 60], ba: [-44, 20], fl: [66, -30], bl: [-6, -66], hr: 26, go: -1 }),
    rainPose: S_({ lean: -14, head: -6, fa: [148, 158], ba: [-50, 10], hf: -.2, hb: -.3, fl: [116, -20], bl: [-4, -8], kl: 24, hr: 16, go: -1 }),      // crane on one leg, fist to the sky
    // ---- struck in the body: he folds and his hips go back, so the big head of fire does not end up inside the foe
    hitLow: S_({ lean: 24, head: 10, fa: [34, 92], ba: [24, 88], hf: .3, hb: .3, fl: [32, -2], bl: [-18, -42], dx: -12, hr: 26 }),
    hitGut: S_({ lean: 33, head: 14, fa: [30, 88], ba: [20, 84], hf: .4, hb: .4, fl: [40, 6], bl: [-22, -46], dx: -18, hr: 34 }),
    // ---- rituals
    taunt: S_({ lean: -12, head: 10, fa: [44, 112], ba: [-14, 96], fl: [104, -14], wl: .3, bl: [-2, -8], kl: 24, pr: -30 }),
    win: S_({ lean: -4, head: 2, fa: [62, 154], ba: [-44, 72], fl: [54, 4], bl: [-34, -50], yc: 6, yh: -30, hr: 18 }),                                          // low and wide, metal hand open, fist at the hip, his twin behind him
    lose: S_({ lean: 26, head: 16, fa: [46, 70], ba: [4, 2], fl: [84, -4], bl: [2, -90], hr: 34, go: .4 }),                                        // down on one knee, forearm on the other
    winA: S_({ lean: -30, head: 24, bl: [128, 130], fl: [-4, -8], fa: [50, 110], ba: [-50, -20], yh: 50, yc: 20, vr: 70, kr: 40, pl: 110 }),
    winB: S_({ lean: -10, head: 8, bl: [100, -40], fl: [2, -8], fa: [40, 110], ba: [-30, 60], yh: 30, pl: 60 }),
  },
};
{ // poses that are also used under another name, and the rituals built from them
  const T = STYLES.taekwondo, p = T.poses;
  p.flashkick = [p.lunge[0], Object.assign({}, p.lunge[1], { dy: -22 })]; p.flurryA = p.straight[1]; p.flurryB = p.hkick[1]; p.flurryC = p.lkick[1];
  T.seq = {
    intro: [[0, 'stance'], [18, 'taunt'], [23, p.lkick[1]], [30, 'taunt'], [38, 'stance'], [45, p.hkick[0]], [49, p.hkick[1]], [56, p.hkick[1]], [62, p.hkick[2]], [76, 'win']],
    win: [[0, 'stance'], [12, p.hkick[0]], [24, 'winA'], [50, 'winA'], [62, 'winB'], [76, 'stance'], [92, 'win']],
  };
}
