'use strict';
// ---------- Fighting styles ----------
// One real martial art per fighter: its own stance, rhythm, walk, guard and attacks (pose overrides). Frame data per style lives in moves.js.
// Pose angles: limbs [upper, lower] from straight down, positive = toward the facing direction. hf / hb hook the front / back arm,
// zf / zb swing the front / back leg out to the side, rot turns the body head over heels, turn spins it into the strike, flip completes a somersault.
const S_ = P; // shorthand

const STYLES = {
  // ---- Kung fu: side-on and springy, a long lead hand, snapping back-fists, side kicks and a somersault kick ----
  kungfu: {
    label: 'KUNG FU', idle: { rate: 0.16, bob: 4 }, walk: { amp: 16, lift: 14, rate: 1.15, bob: 4, sway: .5 },
    poses: {
      stance: S_({ lean: 2, head: -2, fa: [66, 104], ba: [30, 138], fl: [34, -10], bl: [-26, -26] }),
      crouch: S_({ lean: 12, head: -4, fa: [70, 100], ba: [30, 140], fl: [78, -4], bl: [18, -98] }),
      block: S_({ lean: -8, head: 6, fa: [72, 168], ba: [64, 96], fl: [26, 0], bl: [-28, -20] }),
      dash: S_({ lean: 22, head: -12, fa: [88, 96], ba: [-30, 70], fl: [62, 0], bl: [-50, -54] }),
      // back-fist, then the one-inch punch off the back foot
      jab: [S_({ lean: 0, fa: [70, 190], ba: [30, 138], hf: .5, fl: [30, -6], bl: [-26, -24] }), S_({ lean: 12, head: -4, fa: [92, 96], ba: [20, 142], fl: [38, 2], bl: [-32, -24] })],
      straight: [S_({ lean: -6, fa: [84, 92], ba: [-40, 108], fl: [30, -4], bl: [-22, -22] }), S_({ lean: 20, head: -8, ba: [92, 91], fa: [30, 158], fl: [50, 2], bl: [-50, -40] })],
      // side kicks: the knee comes up across the body and the heel drives straight out
      lkick: [S_({ lean: -6, fl: [104, -10], bl: [-4, -10], fa: [40, 120], ba: [20, 140], zf: .1 }), S_({ lean: -28, head: 14, fl: [78, 80], bl: [-10, -12], fa: [10, 70], ba: [40, 150] })],
      hkick: [S_({ lean: -14, fl: [128, 20], bl: [-4, -6], fa: [50, 130], ba: [20, 140], zf: .15 }), S_({ lean: -52, head: 28, fl: [126, 126], bl: [-16, -12], fa: [0, 50], ba: [60, 150] })],
      // spinning hook kick
      roundhouse: [S_({ lean: 6, fa: [60, 150], ba: [40, 150], fl: [70, -60], bl: [-10, -24] }), S_({ lean: -44, head: 24, fl: [118, 104], bl: [-16, -10], fa: [-30, 10], ba: [60, 140], zf: .12 })],
      stepknee: [S_({ lean: 6, fl: [80, -50], bl: [-26, -44], fa: [60, 120], ba: [20, 140] }), S_({ lean: -22, head: 10, fl: [92, 92], bl: [-30, -26], fa: [20, 90], ba: [50, 150] })],
      lunge: [S_({ lean: -10, head: 4, ba: [-60, 60], fa: [84, 100], fl: [60, -30], bl: [-16, -24] }), S_({ lean: 30, head: -14, ba: [92, 92], fa: [-50, -20], fl: [72, 6], bl: [-60, -52] })],
      crush: [S_({ lean: -16, head: 6, ba: [-60, -20], fa: [-40, 0], fl: [50, -6], bl: [-34, -28] }), S_({ lean: 30, head: -14, ba: [88, 92], fa: [84, 92], fl: [64, 6], bl: [-56, -46] })],
      // the somersault kick
      hop: [S_({ lean: 10, head: 4, fa: [150, 170], ba: [140, 165], fl: [60, -60], bl: [40, -80], rot: 0 }), S_({ lean: -18, head: -20, fa: [150, 160], ba: [140, 150], fl: [128, 120], bl: [60, -10], rot: -72, fit: 0, dy: -46, flip: -360 })],
      sweep: [S_({ lean: 34, head: -8, fa: [60, 30], ba: [40, 20], fl: [60, -50], bl: [34, -96] }), S_({ lean: 42, head: -22, fa: [-20, -10], ba: [64, 20], fl: [80, 84], bl: [46, -104], turn: -360 })],
      cshort: [S_({ lean: 14, head: -8, fa: [55, 150], ba: [35, 150], fl: [64, -30], bl: [25, -95] }), S_({ lean: -8, head: 4, fa: [40, 130], ba: [20, 60], fl: [74, 78], bl: [30, -102] })],
      upper: [S_({ lean: 30, head: -10, fa: [10, 40], ba: [30, 150], fl: [70, -10], bl: [10, -80] }), S_({ lean: -6, head: -30, fa: [158, 172], ba: [10, 50], fl: [64, -40], bl: [-20, -50], fit: 0 })],
      spinkick: [S_({ lean: 0, fl: [90, 0], bl: [-10, -30], fa: [60, 150], ba: [50, 150], fit: 0, turn: -360 }), S_({ lean: -30, head: 12, fl: [96, 94], bl: [30, -80], fa: [0, 60], ba: [60, 150], fit: 0 })],
      ahkick: [S_({ lean: -4, fl: [100, -30], bl: [50, -50], fit: 0 }), S_({ lean: -40, head: 20, fl: [88, 88], bl: [60, -70], fa: [0, 50], ba: [50, 150], fit: 0 })],
      win: S_({ lean: 0, head: -6, fa: [80, 128], ba: [70, 132], fl: [14, 0], bl: [-14, 0] }),                       // open palms, bows out
      taunt: S_({ lean: -4, head: -4, fa: [92, 96], ba: [20, 150], fl: [40, -6], bl: [-30, -24] }),                  // "come on, then"
    },
  },

  // ---- Boxing: tall guard, chin tucked, always bouncing. Jabs, crosses, hooks and a gazelle punch ----
  boxing: {
    label: 'BOXING', idle: { rate: 0.2, bob: 6 }, walk: { amp: 12, lift: 8, rate: 1.35, bob: 6, sway: 2 },
    poses: {
      stance: S_({ lean: 8, head: 2, fa: [56, 156], ba: [30, 166], fl: [26, -10], bl: [-26, -32] }),
      crouch: S_({ lean: 34, head: -14, fa: [64, 166], ba: [44, 172], fl: [80, -14], bl: [18, -84] }),
      block: S_({ lean: 2, head: 14, fa: [64, 174], ba: [56, 176], fl: [24, -8], bl: [-26, -28] }),
      cblock: S_({ lean: 30, head: 4, fa: [74, 174], ba: [64, 176], fl: [80, -14], bl: [18, -84] }),
      dash: S_({ lean: 30, head: -14, fa: [60, 162], ba: [34, 166], fl: [60, 0], bl: [-46, -50] }),
      backdash: S_({ lean: -18, head: 10, fa: [60, 158], ba: [36, 166], fl: [34, 8], bl: [-20, -50] }),
      jab: [S_({ lean: 8, fa: [48, 150], ba: [34, 168], fl: [26, -8], bl: [-26, -28] }), S_({ lean: 14, head: -2, fa: [93, 91], ba: [36, 170], fl: [36, 0], bl: [-32, -28] })],
      straight: [S_({ lean: 4, head: 2, ba: [0, 160], fa: [58, 162], fl: [26, -6], bl: [-26, -28] }), S_({ lean: 26, head: -6, ba: [94, 92], fa: [44, 168], fl: [44, 2], bl: [-46, -54] })],
      // where others kick, he digs to the body and hooks to the head
      lkick: [S_({ lean: 26, head: -4, fa: [10, 110], ba: [40, 170], fl: [60, -24], bl: [-16, -60], dx: -2 }), S_({ lean: 44, head: -20, fa: [82, 86], ba: [44, 168], fl: [66, -14], bl: [-34, -62], dx: 8 })],
      hkick: [S_({ lean: 2, head: 4, fa: [30, 120], ba: [40, 170], hf: .9, fl: [30, -6], bl: [-28, -30], dx: -4 }), S_({ lean: 20, head: -4, fa: [104, 96], ba: [34, 168], hf: .42, fl: [48, 4], bl: [-50, -60], dx: 10 })],
      // spinning back-fist
      roundhouse: [S_({ lean: 8, fa: [60, 160], ba: [-20, 100], fl: [30, -10], bl: [-26, -30] }), S_({ lean: 10, head: -4, ba: [96, 94], fa: [20, 120], fl: [44, 0], bl: [-42, -40], turn: -360 })],
      stepknee: [S_({ lean: 10, fa: [20, 110], ba: [36, 168], hf: .8, fl: [56, -40], bl: [-30, -44] }), S_({ lean: 18, head: -4, fa: [90, 88], ba: [36, 170], hf: .55, fl: [54, 6], bl: [-50, -52] })],
      lunge: [S_({ lean: -4, head: 2, ba: [-30, 130], fa: [60, 160], fl: [56, -30], bl: [-20, -30] }), S_({ lean: 38, head: -14, ba: [96, 93], fa: [36, 160], fl: [70, 10], bl: [-62, -62] })],
      // the haymaker nobody is supposed to fall for
      crush: [S_({ lean: -16, head: 8, ba: [-120, -150], fa: [70, 150], hb: .3, fl: [44, 0], bl: [-34, -34] }), S_({ lean: 44, head: -16, ba: [108, 78], fa: [10, 130], hb: .15, fl: [64, 6], bl: [-58, -60] })],
      // gazelle punch: a leaping uppercut
      hop: [S_({ lean: 34, head: -8, fa: [0, 80], ba: [40, 168], fl: [78, -30], bl: [20, -84] }), S_({ lean: 2, head: -20, fa: [128, 164], ba: [30, 160], fl: [70, -50], bl: [-26, -60], fit: 0, dy: -38 })],
      cjab: [S_({ lean: 34, head: -14, fa: [50, 160], ba: [44, 172], fl: [80, -14], bl: [18, -84] }), S_({ lean: 40, head: -18, fa: [90, 90], ba: [44, 172], fl: [82, -10], bl: [14, -84] })],
      cupper: [S_({ lean: 42, head: -12, ba: [-20, 70], fa: [56, 166], fl: [80, -14], bl: [18, -84] }), S_({ lean: -2, head: -24, ba: [140, 172], fa: [30, 150], fl: [44, -6], bl: [-26, -46] })],
      cshort: [S_({ lean: 50, head: -24, fa: [0, 70], ba: [44, 168], fl: [84, -16], bl: [20, -88] }), S_({ lean: 66, head: -44, fa: [66, 62], ba: [40, 160], fl: [88, -6], bl: [4, -84] })],
      wakekick: [S_({ lean: 50, head: -20, fl: [70, -50], bl: [30, -90], fa: [20, 70], ba: [30, 150] }), S_({ lean: 4, head: -20, fa: [134, 160], ba: [30, 160], fl: [54, -4], bl: [-36, -50] })],
      ahkick: [S_({ lean: -6, ba: [-60, 60], fa: [70, 150], fl: [70, -40], bl: [10, -70], fit: 0 }), S_({ lean: 40, head: -14, ba: [96, 92], fa: [20, 140], fl: [70, -50], bl: [-40, -60], fit: 0 })],
      akick: [S_({ lean: 10, fa: [10, 100], ba: [40, 168], fl: [70, -30], bl: [40, -60], fit: 0 }), S_({ lean: 24, fa: [70, 66], ba: [40, 168], fl: [70, -30], bl: [30, -60], fit: 0 })],
      upper: [S_({ lean: 40, head: -14, fa: [0, 60], ba: [40, 168], fl: [78, -14], bl: [14, -84] }), S_({ lean: -4, head: -28, fa: [156, 170], ba: [34, 150], fl: [40, -20], bl: [-20, -70], fit: 0 })],
      // RAM special: cocked behind the ear like a throwing knife
      toss: [S_({ lean: -14, head: 8, fa: [70, 120], ba: [-150, -170], fl: [44, 0], bl: [-34, -28] }), S_({ lean: 30, head: -12, ba: [100, 86], fa: [-20, 60], fl: [56, 6], bl: [-50, -50] })],
      win: S_({ lean: -4, head: -4, fa: [58, 178], ba: [16, 60], fl: [14, 0], bl: [-14, 0] }),                      // pushes his glasses back up
      taunt: S_({ lean: -2, head: -6, fa: [60, 180], ba: [-16, 40], fl: [18, -2], bl: [-16, -8] }),
    },
  },

  // ---- Sumo: enormously low and wide. Open-hand thrusts, belly charges, a ring-shaking stamp and a tail whip ----
  sumo: {
    label: 'SUMO', idle: { rate: 0.05, bob: 2 }, walk: { amp: 12, lift: 6, rate: 0.7, sway: 5, bob: 2 },
    poses: {
      stance: S_({ lean: 22, head: -14, fa: [56, 104], ba: [34, 104], fl: [58, -22], bl: [-52, 2], zf: .14, zb: .14 }),
      crouch: S_({ lean: 34, head: -18, fa: [50, 40], ba: [36, 30], fl: [88, -28], bl: [-4, -92], zf: .2, zb: .2 }),
      block: S_({ lean: 8, head: 4, fa: [72, 172], ba: [60, 174], fl: [54, -16], bl: [-50, -2], zf: .14, zb: .14 }),
      dash: S_({ lean: 44, head: -24, fa: [70, 90], ba: [56, 84], fl: [70, -14], bl: [-56, -40], zf: .1, zb: .1 }),
      jab: [S_({ lean: 20, head: -12, fa: [30, 130], ba: [40, 110], fl: [56, -20], bl: [-50, 0], zf: .12, zb: .12 }), S_({ lean: 32, head: -16, fa: [96, 94], ba: [30, 120], fl: [62, -12], bl: [-54, -14], zf: .12, zb: .12 })],
      straight: [S_({ lean: 10, head: -6, fa: [20, 126], ba: [16, 124], fl: [56, -16], bl: [-48, 0], zf: .12, zb: .12 }), S_({ lean: 40, head: -18, fa: [96, 92], ba: [92, 90], fl: [70, -6], bl: [-58, -30], zf: .12, zb: .12, dx: 8 })],
      // shiko: the leg goes up, the floor regrets it
      lkick: [S_({ lean: -8, head: 2, fl: [104, 60], bl: [-10, -8], fa: [50, 20], ba: [40, 20], zf: .55 }), S_({ lean: 30, head: -12, fl: [66, -4], bl: [-54, -4], fa: [60, 30], ba: [40, 20], zf: .16, zb: .14 })],
      // belly charge
      hkick: [S_({ lean: -4, head: -4, fa: [-20, 30], ba: [-30, 20], fl: [56, -10], bl: [-44, -6], dx: -10 }), S_({ lean: -22, head: -8, fa: [-60, -30], ba: [-70, -40], fl: [76, 4], bl: [-52, -50], dx: 26, zf: .1, zb: .1 })],
      // tail whip
      roundhouse: [S_({ lean: 26, head: -10, fa: [60, 90], ba: [50, 90], fl: [58, -20], bl: [-50, 0] }), S_({ lean: 40, head: -22, fa: [70, 40], ba: [60, 40], fl: [60, -10], bl: [-52, -10], zf: .14, zb: .14, twist: 180, turn: -540 })],
      stepknee: [S_({ lean: 14, fl: [84, -30], bl: [-30, -30], fa: [40, 120], ba: [36, 120] }), S_({ lean: 40, head: 10, fa: [30, 110], ba: [20, 110], fl: [70, 2], bl: [-58, -40], zf: .1, zb: .1, dx: 8 })],
      lunge: [S_({ lean: 30, head: -12, fa: [50, 30], ba: [40, 20], fl: [84, -30], bl: [-10, -80], zf: .16, zb: .16 }), S_({ lean: 48, head: -22, fa: [98, 92], ba: [94, 90], fl: [76, -2], bl: [-64, -52], zf: .1, zb: .1, dx: 10 })],
      crush: [S_({ lean: -18, head: 8, ba: [170, 176], fa: [150, 170], fl: [56, -12], bl: [-46, 0], zf: .14, zb: .14 }), S_({ lean: 46, head: -18, ba: [84, 72], fa: [88, 76], fl: [68, -6], bl: [-58, -26], zf: .14, zb: .14 })],
      hop: [S_({ lean: 38, head: -18, fl: [88, -30], bl: [-4, -92], fa: [40, 30], ba: [30, 20], zf: .2, zb: .2 }), S_({ lean: -10, head: -16, fa: [140, 160], ba: [130, 150], fl: [70, -40], bl: [-40, -60], fit: 0, dy: -30, zf: .2, zb: .2 })],
      cupper: [S_({ lean: 40, head: -16, ba: [20, 50], fa: [30, 50], fl: [88, -28], bl: [-4, -92], zf: .2, zb: .2 }), S_({ lean: -4, head: -20, ba: [140, 150], fa: [148, 158], fl: [56, -14], bl: [-50, -8], zf: .14, zb: .14 })],
      sweep: [S_({ lean: 40, head: -18, fa: [60, 30], ba: [50, 20], fl: [88, -28], bl: [-4, -92], zf: .2, zb: .2 }), S_({ lean: 56, head: -34, fa: [66, 20], ba: [60, 14], fl: [90, -30], bl: [-10, -96], zf: .2, zb: .2, twist: 180, turn: -540 })],
      rushpunch: [S_({ lean: 10, fa: [20, 126], ba: [90, 100], fl: [60, -14], bl: [-48, -6] }), S_({ lean: 42, head: -18, fa: [98, 93], ba: [20, 120], fl: [74, 0], bl: [-60, -40] })],
      fireball: [S_({ lean: -10, head: 4, fa: [-30, 40], ba: [-40, 30], fl: [56, -14], bl: [-48, -4], zf: .12, zb: .12 }), S_({ lean: 26, head: -12, fa: [92, 92], ba: [86, 88], fl: [66, -6], bl: [-56, -22], zf: .12, zb: .12 })],
      win: S_({ lean: -6, head: -10, fa: [100, 100], ba: [-100, -100], fl: [46, -14], bl: [-46, 14], zf: .14, zb: .14 }),     // chiri-chozu: arms out, palms shown
      taunt: S_({ lean: -14, head: 4, fa: [60, 24], ba: [40, 20], fl: [96, 70], bl: [-10, -6], zf: .6 }),                   // the slow leg raise
    },
  },

  // ---- Taekwondo: side-on and bouncing, hands low. Everything is a kick, and most of them are aimed at the head ----
  taekwondo: {
    label: 'TAEKWONDO', idle: { rate: 0.18, bob: 6 }, walk: { amp: 18, lift: 20, bob: 4, rate: 1.25 },
    poses: {
      stance: S_({ lean: -2, head: 0, fa: [42, 122], ba: [18, 130], fl: [28, -8], bl: [-30, -28] }),
      crouch: S_({ lean: 16, head: -8, fa: [50, 130], ba: [24, 140], fl: [80, -8], bl: [22, -94] }),
      block: S_({ lean: -12, head: 10, fa: [66, 170], ba: [44, 168], fl: [60, -30], bl: [-16, -14] }),
      dash: S_({ lean: 4, head: -4, fa: [30, 110], ba: [0, 90], fl: [84, -40], bl: [-40, -52] }),
      jab: [S_({ lean: 2, fa: [60, 150], ba: [18, 130] }), S_({ lean: 8, head: -4, fa: [90, 94], ba: [10, 120], fl: [34, 0], bl: [-30, -24] })],
      // a front snap kick where others would punch
      straight: [S_({ lean: -6, fl: [104, -14], bl: [-6, -8], fa: [30, 110], ba: [6, 90] }), S_({ lean: -26, head: 12, fl: [98, 98], bl: [-12, -10], fa: [10, 70], ba: [-30, 20] })],
      lkick: [S_({ lean: -8, fl: [96, -20], fa: [28, 112], ba: [8, 96], bl: [-6, -8], zf: .4 }), S_({ lean: -24, head: 10, fl: [88, 92], bl: [-10, -8], fa: [0, 60], ba: [-24, 50] })],
      hkick: [S_({ lean: -12, head: 4, fl: [124, 10], bl: [-6, -6], fa: [40, 100], ba: [-10, 50], zf: .45 }), S_({ lean: -48, head: 26, fl: [134, 132], bl: [-16, -10], fa: [-20, 30], ba: [-40, 10] })],
      // spinning heel kick
      roundhouse: [S_({ lean: 4, fa: [60, 130], ba: [40, 130], fl: [80, -60], bl: [-10, -16] }), S_({ lean: -56, head: 30, fl: [122, 118], bl: [-18, -10], fa: [-50, 0], ba: [20, 90], zf: .2, turn: -540, twist: 0 })],
      stepknee: [S_({ lean: -2, fl: [110, -40], bl: [-26, -30], fa: [40, 120], ba: [10, 110] }), S_({ lean: -20, head: 8, fl: [104, 102], bl: [-28, -20], fa: [10, 80], ba: [-30, 30] })],
      // flying side kick
      lunge: [S_({ lean: 10, head: -4, fl: [90, -60], bl: [-10, -50], fa: [60, 130], ba: [30, 120] }), S_({ lean: -50, head: 30, fl: [92, 92], bl: [70, -80], fa: [30, 110], ba: [-50, -20], fit: 0, dy: -30 })],
      // axe kick: straight up, then straight down
      crush: [S_({ lean: -20, head: 8, fl: [168, 170], bl: [-8, -6], fa: [20, 90], ba: [-30, 30] }), S_({ lean: 8, head: -8, fl: [70, 62], bl: [-28, -24], fa: [-20, 30], ba: [-60, -20] })],
      // jumping front kick
      hop: [S_({ lean: 20, head: -6, fl: [76, -60], bl: [40, -80], fa: [40, 130], ba: [20, 130] }), S_({ lean: -24, head: 6, fl: [142, 140], bl: [60, -70], fa: [0, 60], ba: [-50, 0], fit: 0, dy: -44 })],
      // launcher: a vertical kick from a crouch
      cupper: [S_({ lean: 24, head: -8, fl: [84, -40], bl: [26, -94], fa: [50, 130], ba: [20, 130] }), S_({ lean: -40, head: 20, fl: [166, 166], bl: [-14, -10], fa: [-30, 10], ba: [-50, -10] })],
      cjab: [S_({ lean: 16, fl: [70, -20], bl: [22, -94], fa: [50, 130], ba: [24, 140] }), S_({ lean: 22, head: -12, fa: [90, 90], ba: [20, 130], fl: [80, -8], bl: [22, -94] })],
      ahkick: [S_({ lean: -4, fl: [100, -40], bl: [30, -60], fit: 0, zf: .3 }), S_({ lean: -44, head: 24, fl: [98, 98], bl: [40, -90], fa: [0, 60], ba: [-40, 0], fit: 0 })],
      akick: [S_({ lean: 0, fl: [110, -40], bl: [30, -60], fit: 0 }), S_({ lean: -14, head: 6, fl: [84, 80], bl: [50, -70], fa: [20, 100], ba: [-10, 60], fit: 0 })],
      flashkick: [S_({ lean: 14, head: -6, fl: [90, -60], bl: [-10, -50], fa: [60, 130], ba: [30, 120] }), S_({ lean: -54, head: 32, fl: [92, 92], bl: [64, -90], fa: [30, 110], ba: [-50, -20], fit: 0, dy: -20 })],
      flurryA: S_({ lean: -30, head: 14, fl: [98, 98], bl: [-12, -10], fa: [0, 60], ba: [-30, 20] }), flurryB: S_({ lean: -50, head: 28, fl: [136, 134], bl: [-16, -10], fa: [-20, 30], ba: [-40, 10] }), flurryC: S_({ lean: -12, head: 4, fl: [110, -10], bl: [-8, -6], fa: [30, 110], ba: [0, 90], zf: .4 }),
      win: S_({ lean: -10, head: -10, fa: [150, 168], ba: [-20, 70], fl: [112, -40], bl: [-4, -4] }),                 // one leg up, fist in the air
      taunt: S_({ lean: -8, head: -6, fa: [60, 128], ba: [20, 120], fl: [100, -30], bl: [-4, -6], zf: .2 }),         // the crane: a knee held high
    },
  },

  // ---- Capoeira: the ginga never stops. Cartwheels, handstand kicks and sweeps with both hands on the floor ----
  capoeira: {
    label: 'CAPOEIRA', idle: { rate: 0.085, alt: 'ginga', bob: 2 }, walk: { amp: 24, lift: 20, rate: 0.95, sway: 7, bob: 3 },
    poses: {
      stance: S_({ lean: 20, head: -12, fa: [62, 140], ba: [-46, -14], fl: [58, -24], bl: [-50, -44] }),
      ginga: S_({ lean: 24, head: -14, fa: [-50, -20], ba: [66, 142], fl: [-44, -42], bl: [56, -22] }),
      crouch: S_({ lean: 44, head: -24, fa: [60, 24], ba: [-30, -60], fl: [88, -30], bl: [6, -96], zf: .15 }),          // negativa
      block: S_({ lean: 4, head: 8, fa: [78, 166], ba: [60, 170], fl: [44, -14], bl: [-40, -30] }),
      cblock: S_({ lean: 40, head: -10, fa: [84, 170], ba: [40, 10], fl: [88, -30], bl: [6, -96], zf: .15 }),
      dash: S_({ lean: 40, head: -24, fa: [70, 130], ba: [-70, -40], fl: [74, -10], bl: [-56, -62] }),
      backdash: S_({ lean: 30, head: 10, fa: [160, 170], ba: [150, 166], rot: -90, fl: [30, -20], bl: [0, -50] }),    // backs off through a handspring
      // open-hand slap, then the push kick
      jab: [S_({ lean: 18, fa: [20, 110], ba: [-40, -10], hf: .9, fl: [52, -16], bl: [-46, -36] }), S_({ lean: 24, head: -10, fa: [98, 92], ba: [-50, -20], hf: .15, fl: [56, -10], bl: [-48, -40] })],
      straight: [S_({ lean: 0, fl: [110, -30], bl: [-14, -14], fa: [-20, 40], ba: [30, 110] }), S_({ lean: -34, head: 18, fl: [94, 94], bl: [-18, -16], fa: [-60, -40], ba: [-40, 0] })],
      // meia lua: one hand goes to the floor and the heel comes over the top
      lkick: [S_({ lean: 30, fl: [70, -40], bl: [-20, -40], fa: [40, 20], ba: [-30, 0], zf: .4 }), S_({ lean: -50, head: 30, fl: [84, 86], bl: [-4, -40], fa: [30, 90], ba: [-44, -30] })],
      hkick: [S_({ lean: 40, head: -10, fa: [50, 20], ba: [20, 60], fl: [20, -40], bl: [-50, -30], zf: .5 }), S_({ lean: -74, head: 44, fl: [124, 122], bl: [-12, -24], fa: [20, 90], ba: [-50, -36], turn: -360 })],
      // cartwheel kick
      roundhouse: [S_({ lean: 50, head: -10, fa: [120, 130], ba: [100, 120], fl: [20, -20], bl: [-50, -40], rot: 20 }), S_({ lean: 8, head: 10, fa: [168, 174], ba: [190, 184], fl: [-40, -30], bl: [-104, -96], rot: 168, turn: 0, flip: 360 })],
      stepknee: [S_({ lean: 10, fl: [70, -50], bl: [-30, -40], fa: [-30, 20], ba: [50, 130] }), S_({ lean: 26, head: -8, fl: [108, -14], bl: [-40, -44], fa: [-50, -10], ba: [60, 130] })],
      // cabecada: the flying headbutt
      lunge: [S_({ lean: 24, head: -10, fa: [-30, 20], ba: [-40, 10], fl: [80, -40], bl: [-10, -70] }), S_({ lean: 78, head: 6, fa: [-70, -50], ba: [-80, -60], fl: [62, 0], bl: [-66, -60], dx: 12 })],
      // aerial cartwheel that lands heels first
      crush: [S_({ lean: 60, head: -10, fa: [110, 110], ba: [90, 100], fl: [30, -10], bl: [-60, -50], rot: 30 }), S_({ lean: 10, head: 20, fa: [150, 150], ba: [160, 160], fl: [-64, -58], bl: [-84, -80], rot: 196, turn: 0, flip: 360, fit: 0, dy: -60 })],
      // handstand, both feet up through the chin
      cupper: [S_({ lean: 50, head: -14, fa: [70, 30], ba: [50, 20], fl: [70, -50], bl: [20, -90], rot: 24 }), S_({ lean: 0, head: 10, fa: [172, 178], ba: [188, 182], fl: [-20, -10], bl: [-36, -40], rot: 160 })],
      // macaco: over backwards on one hand
      hop: [S_({ lean: 20, head: 10, fa: [60, 100], ba: [-60, -40], fl: [80, -60], bl: [40, -90] }), S_({ lean: -20, head: -20, fa: [150, 170], ba: [176, 180], fl: [96, 90], bl: [50, 20], rot: -120, flip: -360 })],
      sweep: [S_({ lean: 60, head: -20, fa: [60, 20], ba: [40, 10], fl: [60, -60], bl: [30, -100] }), S_({ lean: 74, head: -40, fa: [64, 14], ba: [46, 4], fl: [86, 88], bl: [60, -104], turn: -360 })],
      cshort: [S_({ lean: 40, head: -20, fa: [50, 20], ba: [-30, -50], fl: [70, -40], bl: [20, -98] }), S_({ lean: -46, head: 30, fa: [20, 80], ba: [-56, -40], fl: [76, 80], bl: [60, -70] })],
      wakekick: [S_({ lean: 50, head: -20, fl: [60, -60], bl: [40, -90], fa: [60, 20], ba: [40, 10] }), S_({ lean: 0, head: 10, fa: [172, 178], ba: [188, 182], fl: [-50, -40], bl: [-80, -70], rot: 150, flip: 360 })],
      // the strings' big finisher: meia lua de compasso
      rushpunch: [S_({ lean: 60, head: -10, fa: [60, 30], ba: [40, 20], fl: [40, -20], bl: [-50, -40] }), S_({ lean: -84, head: 50, fl: [112, 110], bl: [-6, -34], fa: [30, 100], ba: [-46, -30], turn: -360 })],
      upper: [S_({ lean: 40, head: -14, fa: [40, 20], ba: [30, 10], fl: [70, -30], bl: [16, -90] }), S_({ lean: 0, head: 0, fa: [150, 170], ba: [170, 176], fl: [-10, 0], bl: [-50, -60], rot: 170, fit: 0, turn: 0 })],
      ahkick: [S_({ lean: 20, fl: [60, -50], bl: [10, -70], fa: [60, 110], ba: [-20, 20], fit: 0 }), S_({ lean: -60, head: 34, fl: [84, 84], bl: [40, -60], fa: [0, 50], ba: [-60, -30], fit: 0, turn: -360 })],
      flurryA: S_({ lean: -60, head: 36, fl: [110, 108], bl: [-10, -24], fa: [20, 90], ba: [-50, -36] }), flurryB: S_({ lean: 74, head: -40, fa: [64, 14], ba: [46, 4], fl: [86, 88], bl: [60, -104] }), flurryC: S_({ lean: 8, head: 10, fa: [168, 174], ba: [190, 184], fl: [-40, -30], bl: [-104, -96], rot: 168 }),
      win: S_({ lean: 0, head: 10, fa: [176, 180], ba: [186, 182], fl: [24, -50], bl: [-20, -4], rot: 180 }),       // holds a handstand
      taunt: S_({ lean: 34, head: -20, fa: [100, 130], ba: [-60, -30], fl: [64, -30], bl: [-52, -50] }),
    },
  },

  // ---- Plush: bouncy belly bumps, paw bops and butt bounces ----
  plush: {
    label: 'PLUSH POWER',
    idle: { rate: 0.12, bob: 4 }, walk: { amp: 14, lift: 10, bob: 6, rate: 1.1, sway: 4 },
    poses: {
      stance: S_({ lean: 0, head: 0, fa: [14, 22], ba: [8, 16], fl: [10, 0], bl: [-10, 0] }),
      crouch: S_({ lean: 6, head: 4, fa: [50, 70], ba: [40, 60], fl: [80, -60], bl: [40, -100], dy: 6 }),
      block: S_({ lean: -8, head: 10, fa: [100, 150], ba: [90, 150], fl: [12, 0], bl: [-14, 0] }),
      cblock: S_({ lean: 2, head: 6, fa: [100, 150], ba: [90, 150], fl: [80, -60], bl: [40, -100], dy: 6 }),
      jab: [S_({ lean: -4, fa: [60, 120], ba: [24, 40] }), S_({ lean: 8, head: -4, fa: [96, 96], ba: [20, 40], dx: 6 })],
      // Bum Bump: turn around, bend over, bump
      straight: [S_({ lean: 24, head: -24, fa: [30, 40], ba: [20, 30], fl: [16, 0], bl: [-16, 0], dx: 4 }), S_({ lean: 52, head: -40, fa: [60, 60], ba: [50, 50], fl: [20, 0], bl: [-34, -20], dx: -26 })],
      lkick: [S_({ lean: -4, fl: [60, 20] }), S_({ lean: -12, fl: [90, 90], bl: [-8, -4], fa: [50, 70], ba: [20, 40] })],
      // Butt Bounce: hop and bounce backside-first
      hkick: [S_({ lean: 30, head: -30, fa: [100, 120], ba: [90, 120], fl: [40, -30], bl: [10, -50], dy: -14, dx: 2 }), S_({ lean: 62, head: -46, fa: [120, 130], ba: [110, 120], fl: [50, -10], bl: [0, -40], dy: -8, dx: -32 })],
      cjab: [S_({ lean: 6, fa: [60, 90], ba: [40, 60], fl: [80, -60], bl: [40, -100], dy: 6 }), S_({ lean: 12, fa: [92, 92], ba: [40, 60], fl: [80, -60], bl: [40, -100], dy: 6, dx: 6 })],
      cupper: [S_({ lean: 10, fa: [40, 60], ba: [30, 50], fl: [80, -60], bl: [40, -100], dy: 6 }), S_({ lean: -14, head: -20, fa: [170, 170], ba: [160, 170], fl: [20, 0], bl: [-20, -10], dy: -16 })],
      cshort: [S_({ lean: 6, fl: [80, -60], bl: [40, -100], dy: 6 }), S_({ lean: -6, fl: [80, 84], bl: [40, -100], dy: 6 })],
      // Bum Slide: sit down and slide in bottom-first
      sweep: [S_({ lean: 10, fl: [80, -60], bl: [40, -100], dy: 6 }), S_({ lean: -34, head: 14, fa: [-30, -20], ba: [-40, -30], fl: [80, 84], bl: [70, 76], dx: -30, dy: 10 })],
      // Bum Bomb: cannonball backside-first
      knee: [S_({ lean: 20, head: -20, fa: [140, 160], ba: [130, 150], fl: [80, -40], bl: [60, -60], fit: 0 }), S_({ lean: 58, head: -40, fa: [150, 170], ba: [140, 160], fl: [90, -20], bl: [70, -40], fit: 0, dx: -18 })],
      ahkick: [S_({ lean: 20, fl: [80, -40], bl: [60, -60], fit: 0 }), S_({ lean: 56, head: -40, fa: [140, 160], ba: [130, 150], fl: [86, -20], bl: [66, -40], fit: 0, dx: -16 })],
      // Bum Rush super: charge backwards, then a flurry of bum bumps
      rushpunch: [S_({ lean: 30, head: -30, fa: [60, 70], ba: [50, 60] }), S_({ lean: 50, head: -40, fa: [80, 90], ba: [70, 80], fl: [40, 0], bl: [-40, -20], dx: -20 })],
      flurryA: S_({ lean: 54, head: -40, fa: [60, 60], ba: [50, 50], fl: [20, 0], bl: [-34, -20], dx: -24 }),
      flurryB: S_({ lean: 36, head: -30, fa: [40, 50], ba: [30, 40], fl: [16, 0], bl: [-20, -6], dx: -8 }),
      flurryC: S_({ lean: 62, head: -46, fa: [120, 130], ba: [110, 120], fl: [50, -10], bl: [0, -40], dy: -8, dx: -30 }),
      win: S_({ lean: -4, head: -10, fa: [165, 170], ba: [24, 40], fl: [14, 0], bl: [-14, 0] }),
    },
  },
};
