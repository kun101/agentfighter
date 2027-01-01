'use strict';
// ---- Sumo: enormously low and wide. Open-hand thrusts, belly charges, a ring-shaking stamp and a tail whip ----
STYLES.sumo = {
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
};
