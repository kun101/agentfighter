'use strict';
// ---- Taekwondo: side-on and bouncing, hands low. Everything is a kick, and most of them are aimed at the head ----
STYLES.taekwondo = {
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
};
