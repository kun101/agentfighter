'use strict';
// ---- Kung fu: side-on and springy, back heel up, a long lead hand, snapping back-fists, side kicks and a somersault kick ----
// yh / yc turn hips and chest, sc pulls the knee across into a side chamber, sk rolls the kicking foot onto its blade, bh lifts the back heel, gr 0 open palm .. 1 fist.
// Strikes are [wind-up, contact, follow-through]: a kick folds back to its chamber before the foot goes down.
{
  const K_ = o => P(Object.assign({ gr: .3 }, o));
  STYLES.kungfu = {
    label: 'KUNG FU', idle: { keys: ['stance', 'idleA', 'idleB', 'idleC'], n: 84 }, walk: { step: 1, rate: 1.57, k: .17 },
    poses: {
      // the idle is a loop through four keys: two soft sinks of the knees while the lead palm draws a small circle and the rear hand answers it. The feet are nailed down
      idleA: K_({ lean: 1, head: 2, fa: [64, 108], ba: [-4, 98], hb: -.95, fl: [56, -18], bl: [-26, -62], bh: 16, yh: 2, yc: 2, dx: -4, dy: 7, gr: .1 }),
      idleB: K_({ lean: 2, head: 1, fa: [66, 100], ba: [0, 91], hb: -.95, fl: [56, -18], bl: [-26, -62], bh: 20, yh: 1, yc: 0, dx: -5, dy: 3.5, gr: .05 }),
      idleC: K_({ lean: 5, head: -2, fa: [58, 98], ba: [3, 102], hb: -.95, fl: [56, -18], bl: [-26, -62], bh: 20, yh: 4, yc: 5, dx: 1, dy: 7, gr: .15 }),
      stance: K_({ lean: 4, head: 0, fa: [60, 106], ba: [-1, 99], hb: -.95, fl: [56, -18], bl: [-26, -62], bh: 22, yh: 3, yc: 4, dx: -1, dy: 6, gr: .12 }),
      crouch: K_({ lean: 16, head: -8, fa: [54, 112], ba: [36, 146], fl: [84, -16], bl: [14, -92], bh: 34, yh: -6 }),
      block: K_({ lean: -7, head: 12, fa: [66, 172], ba: [62, 156], hb: .2, fl: [38, -12], bl: [-22, -54], bh: 8, yc: 20, yh: 4, gr: .15 }),
      cblock: K_({ lean: 14, head: 6, fa: [74, 174], ba: [66, 160], hb: .2, fl: [84, -16], bl: [14, -92], bh: 30, yc: 18, gr: .15 }),
      dash: K_({ lean: 22, head: -16, fa: [70, 100], ba: [6, 96], fl: [72, 2], bl: [-42, -50], bh: 50, yh: -12, yc: -10, ul: 5, gr: .2 }),
      dash2: K_({ lean: 14, head: -10, fa: [60, 106], ba: [34, 122], fl: [62, -22], bl: [-16, -70], bh: 36, yh: -6, dy: 3, ur: 3, gr: .2 }),
      backdash: K_({ lean: -8, head: 6, fa: [70, 92], ba: [34, 124], fl: [50, 22], bl: [-34, -46], bh: 30, yh: -14, yc: -8, ur: 6, gr: .15 }),
      backdash2: K_({ lean: 2, head: -1, fa: [60, 104], ba: [38, 122], fl: [54, 4], bl: [2, -62], bh: 10, yh: -12, yc: -10, dy: 3, ul: 3, gr: .15 }),
      tuck: K_({ lean: 42, head: 24, fa: [66, 112], ba: [58, 104], fl: [112, -30], bl: [100, -42], fit: 0, gr: .3 }),
      run: K_({ lean: 26, head: -20, fa: [50, 120], ba: [-38, 52], fl: [60, 0], bl: [-50, -60], bh: 40 }),
      land: K_({ lean: 20, head: -12, fa: [44, 100], ba: [24, 118], fl: [70, -26], bl: [8, -78], bh: 26 }),
      jab: [K_({ lean: 2, head: 0, fa: [62, 176], ba: [32, 140], hf: .45, fl: [40, -14], bl: [-16, -52], bh: 14, yc: 14, yh: 4, gr: .8 }), K_({ lean: 11, head: -8, fa: [94, 97], ba: [44, 118], fl: [50, -6], bl: [-24, -50], bh: 34, yc: -14, yh: -10, gr: 1 }), K_({ lean: 7, head: -5, fa: [64, 132], ba: [30, 144], fl: [47, -9], bl: [-18, -51], bh: 26, gr: .8 })],
      straight: [K_({ lean: 7, head: -6, ba: [-62, 8], fa: [78, 98], fl: [46, -20], bl: [-4, -70], dx: -6, dy: 2, bh: 6, yc: -24, yh: -18, gr: .8, ul: 5 }), K_({ lean: 17, head: -12, ba: [99, 101], fa: [18, 150], fl: [58, -4], bl: [-36, -50], bh: 42, yc: 12, yh: 18, gr: 1, dx: 14, ur: 2 }), K_({ lean: 20, head: -13, ba: [66, 118], fa: [24, 146], fl: [60, -6], bl: [-30, -56], bh: 40, yc: 20, yh: 20, gr: 1, dx: 8 })],
      lkick: [K_({ lean: -10, head: 6, fl: [114, 40], bl: [4, -30], pr: -20, fa: [40, 118], ba: [34, 142], sc: 1.1, sk: 1, yh: -18, yc: 10 }), K_({ lean: -36, head: 29, fl: [82, 82], bl: [-8, -14], pr: -58, fa: [22, 72], ba: [44, 148], sk: 1, yh: -34, yc: -10, dx: 4 }), K_({ lean: -14, head: 10, fl: [122, 32], bl: [-2, -22], pr: -40, fa: [40, 112], ba: [36, 142], sc: .5, sk: 1, yh: -20 })],
      hkick: [K_({ lean: -16, head: 12, fl: [126, 44], bl: [4, -28], pr: -20, fa: [46, 124], ba: [34, 142], sc: 1.1, sk: 1, yh: -20, yc: 12 }), K_({ lean: -54, head: 46, fl: [126, 126], bl: [-10, -13], pr: -58, fa: [-4, 40], ba: [58, 150], sk: 1, yh: -44, yc: -12, dx: 4 }), K_({ lean: -26, head: 22, fl: [130, 34], bl: [-3, -22], pr: -45, fa: [24, 92], ba: [46, 146], sc: .5, sk: 1, yh: -24 })],
      roundhouse: [K_({ lean: 8, head: -2, fa: [30, 128], ba: [44, 150], fl: [88, 6], bl: [-4, -26], yh: 10, yc: -26, sk: .5 }), K_({ lean: -42, head: 36, fl: [112, 104], bl: [-16, -14], fa: [-34, 6], ba: [58, 142], zf: .1, sk: .8, yh: -24, yc: 10, turn: -360, whip: 6 }), K_({ lean: -14, head: 12, fl: [82, -8], bl: [-8, -24], fa: [-20, 34], ba: [44, 142], zf: -.12, sk: .6, yh: 24, yc: 20 })],
      stepknee: [K_({ lean: 2, head: 0, fl: [110, 38], bl: [-10, -36], fa: [44, 116], ba: [30, 142], sc: 1.1, sk: 1, yh: -14, bh: 30, ur: 4 }), K_({ lean: -22, head: 18, fl: [94, 94], bl: [-14, -20], pr: -55, fa: [16, 72], ba: [46, 148], sk: 1, yh: -36, yc: -10, bh: 24, dx: 8 }), K_({ lean: -6, head: 4, fl: [118, 34], bl: [-20, -36], fa: [40, 108], ba: [36, 142], sc: .5, sk: .8, yh: -16, bh: 20, dx: 6 })],
      lunge: [K_({ lean: -6, head: 2, ba: [-64, 4], fa: [78, 104], fl: [66, -28], bl: [-8, -46], bh: 10, yc: -30, yh: -16, gr: .9, ul: 9 }), K_({ lean: 26, head: -18, ba: [98, 100], fa: [-36, 34], fl: [72, -2], bl: [-50, -56], bh: 48, yc: 14, yh: 22, gr: 1, dx: 14, ur: 2 }), K_({ lean: 31, head: -20, ba: [70, 112], fa: [-20, 60], fl: [74, -6], bl: [-44, -62], bh: 46, yc: 22, yh: 24, gr: 1, dx: 14 })],
      crush: [K_({ lean: -12, head: 6, ba: [-26, 82], fa: [2, 102], fl: [46, -12], bl: [-18, -54], bh: 0, yc: 26, yh: 10, gr: .15, dx: -6, ul: 6 }), K_({ lean: 24, head: -18, ba: [92, 101], fa: [96, 104], fl: [68, -4], bl: [-46, -56], bh: 46, yc: 30, yh: 26, gr: .05, dx: 14, ur: 2 }), K_({ lean: 28, head: -20, ba: [70, 104], fa: [74, 106], fl: [70, -8], bl: [-40, -60], bh: 44, yc: 30, yh: 26, gr: .1, dx: 12 })],
      // somersault kick, on a clock: coil, off the back leg, the foot goes up through the chin on the first active frame (1.25), a whole turn backwards, and the knees take the landing
      hop: TK(K_({ lean: 28, head: -14, fa: [-34, 4], ba: [-42, -2], fl: [82, -42], bl: [30, -86], bh: 30 }), K_({ lean: -20, head: 30, fa: [20, 60], ba: [-44, -14], fl: [88, 80], bl: [-20, -38], rot: -38, fit: 0, dy: -29, yh: 10 }), [[.34, 0], [.66, 0],
        [.92, K_({ lean: 0, head: 8, fa: [60, 84], ba: [-50, -20], fl: [88, -10], bl: [-20, -34], bh: 60, rot: -10, fit: 1, dy: -3 })], [1.25, 1], [1.75, K_({ lean: -18, head: 20, fa: [30, 70], ba: [-30, 10], fl: [92, 88], bl: [-10, -46], rot: -88, fit: 0, dy: -46, yh: 10 })],
        [2.12, K_({ lean: 20, head: 20, fa: [56, 100], ba: [40, 84], fl: [96, 20], bl: [74, -44], rot: -184, fit: 0, dy: -52 })], [2.36, K_({ lean: 34, head: 14, fa: [64, 112], ba: [52, 110], fl: [98, -30], bl: [86, -44], rot: -290, fit: 0, dy: -34 })],
        [2.58, K_({ lean: 24, head: -12, fa: [58, 104], ba: [34, 116], fl: [70, -14], bl: [16, -54], bh: 40, rot: -352, fit: .6, dy: -6 })], [2.72, K_({ lean: 24, head: -16, fa: [50, 100], ba: [30, 118], fl: [74, -24], bl: [4, -78], bh: 34, rot: -360, dy: 2 })]], { end: { rot: -360 } }),
      sweep: [K_({ lean: 30, head: -14, fa: [44, 70], ba: [30, 90], fl: [80, -20], bl: [30, -94], yc: -24, bh: 30 }), K_({ lean: 44, head: -32, fa: [-44, -20], ba: [62, 118], pf: 1, fl: [80, 80], bl: [44, -102], turn: -360, whip: 9, turnK: 1.35, sk: .6, yc: 20, bh: 30 }), K_({ lean: 30, head: -20, fa: [-10, 60], ba: [44, 70], fl: [84, 10], bl: [32, -98], zf: -.15, yc: 24, bh: 32 })],
      cshort: [K_({ lean: 22, head: -14, fa: [60, 108], ba: [30, 130], fl: [108, -18], bl: [26, -92], sc: .7, sk: 1, bh: 30, yc: 10, dx: -6, ul: 14 }), K_({ lean: -16, head: 12, fa: [24, 82], ba: [40, 128], fl: [74, 76], bl: [28, -98], sk: 1, yh: -26, yc: -8, bh: 30 }), K_({ lean: 8, head: -2, fa: [48, 110], ba: [38, 130], fl: [92, -6], bl: [22, -94], sc: .5, sk: 1, bh: 30, ul: 5 })],
      cjab: [K_({ lean: 14, head: -8, fa: [50, 168], ba: [40, 130], hf: .3, fl: [86, -14], bl: [14, -92], bh: 30, yc: 12, dx: -5, gr: .8 }), K_({ lean: 36, head: -27, fa: [68, 71], ba: [46, 118], fl: [88, -14], bl: [6, -84], bh: 44, yc: -14, yh: -8, dx: 8, gr: 1 }), K_({ lean: 26, head: -18, fa: [60, 116], ba: [42, 128], fl: [86, -14], bl: [10, -90], bh: 38, dx: 2, gr: .8 })],
      cupper: [K_({ lean: 28, head: -16, ba: [-38, 6], fa: [60, 120], fl: [86, -18], bl: [14, -92], bh: 30, yc: -22, gr: .1 }), K_({ lean: 4, head: -10, dx: 8, whip: 5, ba: [112, 142], fa: [-10, 70], fl: [42, -10], bl: [-26, -44], bh: 46, yc: 16, yh: 20, gr: 0, dy: -4 }), K_({ lean: -8, head: -6, ba: [134, 156], fa: [-18, 60], fl: [36, -6], bl: [-26, -40], bh: 50, yc: 22, yh: 22, gr: 0, dy: -6 })],
      upper: [K_({ lean: 30, head: -16, fa: [4, 52], ba: [34, 146], fl: [82, -20], bl: [14, -90], bh: 30, yc: 20, gr: 1 }), K_({ lean: -8, head: -6, fa: [140, 162], ba: [-14, 62], fl: [98, -34], bl: [-12, -34], fit: 0, yc: -14, yh: -10, gr: 1 })],
      spinkick: [K_({ lean: 4, head: 0, fl: [104, 24], bl: [20, -56], fa: [50, 130], ba: [40, 128], fit: 0, turn: -360, sk: .7, sc: .8, dy: -10 }), K_({ lean: -32, head: 26, fl: [104, 104], bl: [56, -72], dy: -26, fa: [-14, 40], ba: [56, 130], fit: 0, sk: 1, yh: -30 })],
      ahkick: [K_({ lean: -2, head: 2, fl: [96, 6], bl: [44, -66], fa: [44, 120], ba: [34, 142], fit: 0, sc: 1.05, sk: 1, yh: -16 }), K_({ lean: -38, head: 32, fl: [78, 78], bl: [64, -76], fa: [4, 52], ba: [50, 148], fit: 0, sk: 1, yh: -36 })],
      akick: [K_({ lean: 8, head: -2, fl: [84, -40], bl: [40, -64], fa: [44, 120], ba: [30, 140], fit: 0 }), K_({ lean: 2, head: 0, fl: [72, 66], bl: [56, -60], fa: [36, 110], ba: [34, 142], fit: 0, sk: .6, yh: -14 })],
      // in the air: a knife of a back-fist, and a fist driven down from the shoulder
      ajab: [K_({ lean: 10, head: -4, fa: [56, 160], ba: [30, 140], hf: .4, fl: [88, -30], bl: [36, -66], fit: 0, yc: 12, gr: .8 }), K_({ lean: 20, head: -8, fa: [80, 84], ba: [44, 124], fl: [80, -34], bl: [30, -70], fit: 0, yc: -14, gr: 1 })],
      astraight: [K_({ lean: -6, head: 8, ba: [-62, 6], fa: [70, 90], fl: [90, -20], bl: [40, -60], fit: 0, yc: -24, yh: -10, gr: .9 }), K_({ lean: 34, head: -18, ba: [62, 65], fa: [-20, 70], fl: [70, -44], bl: [0, -84], fit: 0, yc: 16, yh: 16, gr: 1 })],
      jumpUp: K_({ lean: 4, head: -4, fa: [40, 30], ba: [-34, -20], fl: [74, -24], bl: [-8, -34], fit: 0, gr: 0 }),
      jump: K_({ lean: 10, head: -4, fa: [66, 100], ba: [-20, 40], fl: [98, -24], bl: [34, -72], fit: 0, gr: .1 }),
      fireball: [K_({ lean: -6, head: 2, fa: [-8, 78], ba: [-34, 62], fl: [40, -14], bl: [-10, -56], bh: 0, yc: -18, yh: -12, gr: .25, dx: -4 }), K_({ lean: 18, head: -12, fa: [94, 99], ba: [88, 98], fl: [62, -4], bl: [-38, -52], bh: 44, yc: 34, yh: 22, gr: 0, dx: 4 }), K_({ lean: 20, head: -13, fa: [80, 98], ba: [72, 100], fl: [62, -6], bl: [-34, -54], bh: 42, yc: 34, yh: 22, gr: 0, dx: 4 })],
      think: [K_({ lean: -2, head: 6, fa: [34, 150], ba: [30, 152], fl: [24, -10], bl: [-10, -34], bh: 0, yc: 24, yh: 12, gr: .1, ul: 4 }), K_({ lean: 22, head: -16, fa: [96, 102], ba: [92, 100], fl: [66, -4], bl: [-44, -54], bh: 46, yc: 32, yh: 24, gr: 0, dx: 14, ur: 2 }), K_({ lean: 24, head: -17, fa: [76, 104], ba: [70, 104], fl: [66, -6], bl: [-40, -56], bh: 44, yc: 32, yh: 24, gr: .05, dx: 12 })],
      shove: [K_({ lean: -4, head: 4, fa: [30, 140], ba: [24, 142], fl: [40, -12], bl: [-14, -52], yc: 24, gr: .1 }), K_({ lean: 22, head: -14, fa: [96, 101], ba: [90, 99], fl: [62, -4], bl: [-40, -52], bh: 42, yc: 32, yh: 24, gr: 0 })],
      wakekick: [K_({ lean: -26, head: 32, fl: [100, -32], bl: [40, -98], fa: [60, 90], ba: [-50, -36], pb: 1, bh: 30, yc: 6, dy: 14, sd: 8 }), K_({ lean: -62, head: 56, fl: [122, 122], bl: [42, -96], fa: [30, 70], ba: [-54, -40], pb: 1, sk: 1, yh: -24, bh: 30 })],
      // hooked hands catch both sleeves, then the one-inch punch or a turn of the waist sends him off
      grab: [K_({ lean: 2, head: 0, fa: [50, 128], ba: [40, 126], fl: [44, -14], bl: [-10, -54], bh: 16, yc: 18, yh: 6, gr: .05, ul: 3 }), K_({ lean: 20, head: -12, fa: [92, 90], ba: [84, 86], fl: [58, -6], bl: [-32, -52], bh: 38, yc: 30, yh: 18, gr: .25, ur: 1 })],
      throwSwing: K_({ lean: -8, head: 2, fa: [64, 96], ba: [-30, 24], fl: [50, -8], bl: [-20, -48], bh: 10, yc: -34, yh: -26, sd: 8, gr: .25 }),
      rushpunch: [K_({ lean: 2, head: -2, fa: [40, 140], ba: [-20, 90], fl: [46, -14], bl: [-10, -56], bh: 20, yc: -14, gr: .9, ul: 4 }), K_({ lean: 28, head: -20, fa: [92, 94], ba: [-16, 80], fl: [68, 0], bl: [-50, -58], bh: 48, yc: -12, gr: 1, ul: 3, ur: 3 })],
      flurryA: K_({ lean: 14, head: -10, fa: [90, 92], ba: [10, 128], fl: [50, -10], bl: [-26, -50], bh: 34, yc: -10, gr: 1 }),
      flurryB: K_({ lean: 18, head: -13, fa: [14, 132], ba: [88, 92], fl: [54, -8], bl: [-32, -52], bh: 42, yc: 14, yh: 14, gr: 1 }),
      flurryC: K_({ lean: -28, head: 24, fl: [100, 100], bl: [-12, -20], fa: [14, 68], ba: [46, 148], sk: 1, yh: -34 }),
      // the page turns: weight on the back leg, the front heel up, one palm to the foe and one over the head
      superPose: K_({ lean: -8, head: 6, fa: [84, 102], ba: [165, 215], fl: [60, -26], bl: [6, -66], hl: 38, bh: 0, yc: 14, yh: 4, gr: 0 }),
      win: K_({ lean: 1, head: 0, fa: [62, 90], ba: [-44, -2], hb: .55, fl: [16, -2], bl: [-10, -12], yc: 6, yh: 6, gr: 0 }),
      // beaten, not broken: he sinks onto the back knee, one palm on the lead knee, the other arm hangs
      lose: K_({ lean: 30, head: 14, fa: [-14, 70], ba: [16, 6], hf: .5, fl: [90, 0], bl: [4, -92], zb: -.22, pr: 74, bh: 62, dy: 4, yc: 8, gr: .15 }),
      taunt: K_({ lean: -3, head: 2, fa: [80, 96], ba: [-22, 30], fl: [46, -4], bl: [-10, -44], bh: 0, yh: -10, yc: -8, gr: 0 }),
    },
  };
  const A = STYLES.kungfu.poses, feet = { fl: [6, -4], bl: [-6, -6], bh: 0 };
  // rituals: fist in palm, the head bowed in thought; the head comes up, the open hand draws its circle, two beckons, and he sinks into the stance. Winning: fist in palm, a bow, and the hand that says "after you"
  const muse0 = K_({ lean: 5, head: 20, jn: 1, ...feet, yh: 14, yc: 16 }), muse1 = K_({ lean: 2, head: 3, jn: 1, ...feet, yh: 14, yc: 16 });
  const swirl = K_({ lean: 6, head: -2, fa: [30, 20], ba: [60, 120], fl: [26, -14], bl: [-10, -34], bh: 10, yc: 14, gr: 0 }), come = Object.assign({}, A.taunt, { fa: [80, 126], head: 4 });
  const salute = K_({ lean: 1, head: 2, jn: 1, ...feet, yh: 16, yc: 18 }), bow = K_({ lean: 24, head: 14, jn: 1, ...feet, yh: 16, yc: 18 });
  // the super: a chain of straight fists down the centre line, a rising palm, a side kick to the head, then both palms
  const mid = (a, b, k, o) => Object.assign(lerpPose(a, b, k), o), roll = (a, b) => mid(a, b, .5, { fa: [50, 120], ba: [44, 124] }), kick = A.flurryC, hit = (t, p) => [[t, p], [t + 2, p]];
  STYLES.kungfu.seq = {
    intro: [[0, muse0], [30, muse0], [44, muse1], [58, swirl], [70, 'taunt'], [80, come], [88, 'taunt'], [97, come], [106, 'taunt'], [126, 'stance']],
    win: [[0, 'stance'], [20, K_({ lean: 2, ...feet })], [34, salute], [42, salute], [60, bow], [68, bow], [86, salute], [108, 'win'], [150, Object.assign({}, A.win, { lean: A.win.lean + 1.2, fa: [A.win.fa[0] + 2, A.win.fa[1] - 1] })]], winLoop: [150, 84],
    lose: [[0, 'stance'], [14, K_({ lean: 34, head: 16, fa: [34, 60], ba: [14, 10], fl: [64, -16], bl: [-6, -66], bh: 40, pr: 30, yc: 8, gr: .1 })], [36, 'lose'], [80, Object.assign({}, A.lose, { lean: A.lose.lean + 4, head: 19 })]], loseLoop: [80, 88],
    lock: [[0, A.rushpunch[1]], [3, roll(A.flurryA, A.flurryB)], ...hit(5, A.flurryB), [9, roll(A.flurryB, A.flurryA)], ...hit(11, A.flurryA), [15, roll(A.flurryA, A.flurryB)], ...hit(17, A.flurryB), [21, roll(A.flurryB, A.flurryA)], ...hit(23, A.flurryA),
      [27, A.cupper[0]], ...hit(29, A.cupper[1]), [33, mid(A.cupper[2], A.hkick[0], .6)], ...hit(35, kick), [39, mid(A.lkick[2], A.lkick[0], .5)], ...hit(41, A.lkick[1]), [47, A.crush[0]], [49, A.crush[0]], [51, A.crush[1]], [53, A.crush[1]], [62, A.crush[2]]],
  };
}
