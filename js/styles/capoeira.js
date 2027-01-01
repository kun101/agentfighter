'use strict';
// ---- Capoeira: the ginga never stops. Cartwheels, handstand kicks and sweeps with both hands on the floor ----
STYLES.capoeira = {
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
};
