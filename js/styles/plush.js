'use strict';
// ---- Plush: bouncy belly bumps, paw bops and butt bounces ----
STYLES.plush = {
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
};
