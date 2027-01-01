'use strict';
// ---- Boxing: tall guard, chin tucked, always bouncing. Jabs, crosses, hooks and a gazelle punch ----
STYLES.boxing = {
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
};
