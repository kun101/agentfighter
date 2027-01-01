'use strict';
// ---- Kung fu: side-on and springy, a long lead hand, snapping back-fists, side kicks and a somersault kick ----
STYLES.kungfu = {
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
};
