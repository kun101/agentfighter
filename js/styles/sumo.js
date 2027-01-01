'use strict';
// ---- Sumo: feet wide and turned out, back flat, hips low and never rising. Tsuppari palms, tachi-ai, the shiko stomp, belt throws, and a tail that hits like a wave ----
// Strikes are [wind-up, contact, follow-through]. Eyes stay on the foe: head is about minus lean. pl / pr turn knees and feet out, tl lifts (+) or stretches (-) the tail,
// go opens the hand so that the heel of the palm leads.
{
  const U = o => P(Object.assign({ zf: .18, zb: .18, pl: 12, pr: -46, go: .5 }, o)); // the base: knees over the toes
  STYLES.sumo = { label: 'SUMO', idle: { rate: .05, bob: 2, alt: 'stance2' }, walk: { suri: 1, amp: 24, kf: .27, kb: .1, lift: 0, rate: .98, sway: 5, bob: 1.5 },
    seq: { // [frame, pose]
      // one slow shiko at the entrance; after a win the stomp again, then out of a deep squat with the arms spreading, palms shown
      intro: [[0, 'stance'], [12, 'koshi'], [34, 'taunt'], [46, 'taunt'], [50, 'shikoDown'], [60, 'shikoDown'], [76, 'stance']],
      win: [[0, 'stance'], [10, 'koshi'], [30, 'taunt'], [42, 'taunt'], [46, 'shikoDown'], [56, 'shikoDown'], [66, 'seriagari'], [104, 'win'], [150, 'win']] },
  };
  STYLES.sumo.poses = {
    stance: U({ lean: 20, head: -16, fa: [40, 98], ba: [20, 92], fl: [80, -18], bl: [-80, 6] }),
    stance2: U({ lean: 24, head: -20, fa: [32, 88], ba: [30, 100], fl: [76, -8], bl: [-86, 0], sd: 5, dx: 4 }),
    crouch: U({ lean: 62, head: -52, fa: [10, -8], ba: [6, 4], fl: [98, -34], bl: [-100, 34], zf: .3, zb: .3, pl: 20, pr: -44, go: -.5 }),
    cblock: U({ lean: 44, head: -18, fa: [64, 158], ba: [52, 156], fl: [98, -34], bl: [-100, 34], zf: .3, zb: .3, pl: 20, pr: -44 }),
    block: U({ lean: 24, head: -4, fa: [60, 156], ba: [48, 154], fl: [78, -14], bl: [-76, -2] }),
    dash: U({ lean: 54, head: -46, fa: [50, 96], ba: [34, 90], fl: [88, -10], bl: [-56, -50], pr: -10 }),
    dash2: U({ lean: 38, head: -32, fa: [44, 100], ba: [26, 94], fl: [88, -26], bl: [-74, 12], dy: 8 }),
    backdash2: U({ lean: 20, head: -16, fa: [46, 102], ba: [28, 96], fl: [72, -28], bl: [-84, 14] }),
    backdash: U({ lean: 12, head: -10, fa: [58, 110], ba: [44, 104], fl: [76, 14], bl: [-84, 10] }),
    run: U({ lean: 42, head: -34, fa: [62, 104], ba: [40, 98], fl: [80, -10], bl: [-60, -40], pr: -14 }),
    land: U({ lean: 34, head: -28, fa: [44, 60], ba: [24, 52], fl: [92, -28], bl: [-90, 24], zf: .26, zb: .26 }),
    jumpUp: U({ lean: 10, head: -10, fa: [120, 150], ba: [100, 140], fl: [40, -20], bl: [-30, -40], fit: 0 }),
    jump: U({ lean: 22, head: -16, fa: [70, 110], ba: [50, 104], fl: [80, -40], bl: [20, -70], fit: 0 }),
    jab: [
      U({ lean: 14, head: -12, fa: [2, 120], ba: [42, 98], fl: [72, -18], bl: [-76, 8], yc: 16, yh: 6, dx: -4 }),
      U({ lean: 30, head: -26, fa: [115, 113], ba: [4, 104], fl: [80, -4], bl: [-66, -26], yc: -4, dx: 16, go: 1 }),
      U({ lean: 26, head: -22, fa: [88, 124], ba: [10, 98], fl: [78, -8], bl: [-70, -16], dx: 12, go: 1 })],
    straight: [
      U({ lean: 8, head: -8, fa: [2, 120], ba: [-10, 116], fl: [74, -26], bl: [-82, 22], dx: -8 }),
      U({ lean: 36, head: -30, fa: [112, 113], ba: [108, 111], fl: [86, -4], bl: [-58, -50], pr: -10, dx: 30, go: 1 }),
      U({ lean: 44, head: -38, fa: [90, 100], ba: [84, 98], fl: [88, -10], bl: [-60, -48], pr: -12, dx: 26, go: 1 })],
    lkick: [
      U({ lean: -28, head: 22, fa: [36, 0], ba: [-30, -4], fl: [106, 104], bl: [-14, -12], zf: .25, yc: -34, yh: -40, pr: -50 }),
      U({ lean: 30, head: -26, fa: [52, -4], ba: [16, 2], fl: [92, -16], bl: [-74, 0], zf: .2, zb: .2, dx: 16, dy: 6 }),
      U({ lean: 36, head: -32, fa: [50, -6], ba: [14, 0], fl: [96, -22], bl: [-82, 10], zf: .2, zb: .2, dx: 14, dy: 10 })],
    hkick: [
      U({ lean: 14, head: -14, fa: [-30, 40], ba: [-44, 30], fl: [74, -28], bl: [-86, 26], dx: -16, go: -.5 }),
      U({ lean: -20, head: 6, fa: [-50, 10], ba: [-66, 0], fl: [78, 4], bl: [-50, -56], pr: -10, yc: 24, yh: 20, dx: 52 }),
      U({ lean: -8, head: -2, fa: [-30, 20], ba: [-44, 10], fl: [80, -4], bl: [-60, -44], yc: 16, dx: 44 })],
    cjab: [
      U({ lean: 54, head: -46, fa: [-6, 110], ba: [10, 4], fl: [98, -34], bl: [-100, 34], zf: .3, zb: .3, pl: 20, pr: -44 }),
      U({ lean: 60, head: -52, fa: [112, 106], ba: [4, 2], fl: [98, -28], bl: [-94, 20], zf: .3, zb: .3, pl: 20, pr: -44, dx: 14, go: 1 })],
    cshort: [
      U({ lean: 40, head: -34, fa: [30, 10], ba: [-20, -10], fl: [98, -30], bl: [-100, 34], zf: .2, zb: .3, dy: 6 }),
      U({ lean: 16, head: -14, fa: [10, 30], ba: [-50, -30], fl: [84, 70], bl: [-106, 40], zf: .02, zb: .3, yh: -20, dx: 16, dy: -1, kl: -8 }),
      U({ lean: 24, head: -22, fa: [20, 30], ba: [-36, -20], fl: [78, 34], bl: [-104, 38], zf: .34, zb: .3, yh: -8, dx: 18, dy: 8, ul: 2, pl: 10 })],
    cupper: [
      U({ lean: 56, head: -44, fa: [30, 20], ba: [16, 24], fl: [98, -34], bl: [-98, 32], zf: .26, zb: .26, dy: 6 }),
      U({ lean: -4, head: -12, fa: [122, 142], ba: [112, 138], fl: [60, -10], bl: [-48, -22], dx: 20 }),
      U({ lean: -14, head: -8, fa: [150, 162], ba: [140, 158], fl: [50, -8], bl: [-42, -16], dx: 16 })],
    sweep: [
      U({ lean: 60, head: -44, fa: [20, 10], ba: [0, -4], fl: [98, -34], bl: [-98, 32], zf: .3, zb: .3, twist: -24, tl: -50 }),
      U({ lean: 66, head: -50, fa: [24, -6], ba: [10, -10], fl: [98, -34], bl: [-98, 32], zf: .3, zb: .3, twist: 200, turn: 0, spinAt: .3, spinEnd: 360, tl: -94, dx: 38, lk: -30 }),
      U({ lean: 62, head: -48, fa: [24, -6], ba: [10, -10], fl: [98, -34], bl: [-98, 32], zf: .3, zb: .3, twist: 200, tl: -80, dx: 34, lk: -30 })],
    roundhouse: [
      U({ lean: 26, head: -16, fa: [70, 100], ba: [-20, 60], fl: [76, -20], bl: [-76, 8], twist: -28, yc: -14, tl: 24 }),
      U({ lean: 44, head: -30, fa: [60, 70], ba: [40, 60], fl: [78, -12], bl: [-72, -6], twist: 208, turn: 0, spinAt: .12, spinEnd: 360, tl: -42, dx: 34, lk: -24 }),
      U({ lean: 38, head: -26, fa: [60, 70], ba: [40, 60], fl: [80, -16], bl: [-76, 0], twist: 208, tl: -30, dx: 30, lk: -24 })],
    lunge: [
      U({ lean: 64, head: -54, fa: [14, -4], ba: [4, 0], fl: [98, -36], bl: [-98, 30], zf: .26, zb: .26, pl: 20, pr: -30, dx: -10, go: -.5 }),
      U({ lean: 56, head: -50, fa: [112, 106], ba: [106, 104], fl: [92, -2], bl: [-62, -62], zf: .1, zb: .1, pr: 0, dx: 30, go: 1 }),
      U({ lean: 50, head: -44, fa: [94, 100], ba: [88, 98], fl: [88, -8], bl: [-64, -48], pr: -10, dx: 26, go: 1 })],
    crush: [
      U({ lean: -4, head: 4, fa: [70, 142], ba: [186, 216], hb: .3, fl: [70, -30], bl: [-88, 28], yc: -36, yh: -16, dx: -10 }),
      U({ lean: 42, head: -34, fa: [-10, 80], ba: [108, 98], fl: [88, -6], bl: [-58, -54], yc: 16, yh: 10, pr: 0, dx: 24, go: 1 }),
      U({ lean: 50, head: -40, fa: [-16, 70], ba: [72, 44], fl: [90, -12], bl: [-60, -50], yc: 34, yh: 12, pr: 0, dx: 22, go: 1 })],
    stepknee: [
      U({ lean: 12, head: -8, fa: [10, 130], ba: [40, 110], fl: [82, -44], bl: [-72, 6], yc: 14 }),
      U({ lean: 44, head: -30, fa: [74, 168], ba: [-10, 70], fl: [90, -2], bl: [-56, -54], yc: -40, yh: -16, pr: -6, dx: 30 })],
    hop: [
      U({ lean: 50, head: -40, fa: [24, 10], ba: [8, 4], fl: [98, -36], bl: [-98, 34], zf: .26, zb: .26, dy: 8 }),
      U({ lean: -6, head: -10, fa: [126, 146], ba: [116, 142], fl: [52, -22], bl: [-34, -56], fit: 0, dy: -4, dx: 16, zf: .24, zb: .24 })],
    rushpunch: [
      U({ lean: 12, head: -10, fa: [4, 120], ba: [60, 100], fl: [72, -18], bl: [-76, 8], yc: 16 }),
      U({ lean: 42, head: -34, fa: [106, 104], ba: [6, 104], fl: [88, -4], bl: [-58, -50], pr: -8, dx: 22, go: 1 })],
    fireball: [
      U({ lean: 4, head: -4, fa: [-34, 70], ba: [-50, 60], fl: [78, -28], bl: [-88, 28], dy: 4 }),
      U({ lean: 28, head: -24, fa: [84, 94], ba: [78, 92], fl: [84, -10], bl: [-66, -28], dx: 10, go: 1 })],
    upper: [
      U({ lean: 50, head: -40, fa: [10, 10], ba: [-10, 0], fl: [98, -36], bl: [-98, 34], zf: .24, zb: .24 }),
      U({ lean: 26, head: -46, fa: [-46, -28], ba: [-58, -36], hf: -.3, hb: -.3, fl: [-8, -34], bl: [-24, -52], fit: 0, zf: .04, zb: .04, tl: -50, go: 1 })],
    grab: [
      U({ lean: 16, head: -14, fa: [92, 118], ba: [46, 112], hf: -.4, hb: -.4, go: 1, fl: [82, -26], bl: [-88, 20], dx: -6, dy: 4 }),
      U({ lean: 40, head: -26, fa: [76, 98], ba: [64, 104], fl: [90, -6], bl: [-62, -44], pr: -12, dx: 22 })],
    lift: U({ lean: -16, head: -4, fa: [112, 140], ba: [100, 138], fl: [56, -12], bl: [-54, -4], dx: 4 }),
    slam: [ // the last one is also the end of the lift and slam throw
      U({ lean: -12, head: 2, fa: [148, 176], ba: [136, 170], fl: [66, -26], bl: [-72, 8], dx: -6 }),
      U({ lean: 44, head: -36, fa: [92, 68], ba: [85, 64], fl: [94, -18], bl: [-78, -4], zf: .2, zb: .2, dx: 22, dy: 2 }),
      U({ lean: 56, head: -38, fa: [70, 40], ba: [62, 36], fl: [98, -32], bl: [-90, 16], zf: .24, zb: .24, dx: 14, dy: 6 })],
    throwSwing: U({ lean: 20, head: -4, fa: [64, 44], ba: [-46, -24], fl: [84, -10], bl: [-70, 4], yc: -56, yh: -44, dy: 6, go: 1 }),
    shove: [
      U({ lean: 14, head: -10, fa: [10, 126], ba: [-4, 122], fl: [76, -20], bl: [-80, 16] }),
      U({ lean: 34, head: -28, fa: [92, 97], ba: [88, 95], fl: [84, -4], bl: [-62, -38], dx: 14, go: 1 })],
    wakekick: [
      U({ lean: 60, head: -48, fa: [20, 0], ba: [6, 0], fl: [98, -36], bl: [-98, -40], zf: .24, zb: .2 }),
      U({ lean: 30, head: -26, fa: [100, 106], ba: [94, 104], fl: [86, -6], bl: [-62, -46], dx: 22, go: 1 })],
    ajab: [
      U({ lean: 16, fa: [20, 120], ba: [30, 100], fl: [80, -40], bl: [20, -70], fit: 0 }),
      U({ lean: 30, head: -20, fa: [84, 80], ba: [10, 100], fl: [76, -40], bl: [10, -70], fit: 0, go: 1 })],
    astraight: [
      U({ lean: -10, head: 4, fa: [150, 178], ba: [140, 172], fl: [70, -40], bl: [20, -60], fit: 0 }),
      U({ lean: 46, head: -30, fa: [72, 50], ba: [66, 46], fl: [50, -30], bl: [-10, -60], fit: 0 })],
    akick: [
      U({ lean: 6, fl: [88, -50], bl: [60, -70], fa: [40, 90], ba: [20, 80], fit: 0 }),
      U({ lean: -22, head: 14, fl: [84, 70], bl: [74, 56], fa: [-30, 10], ba: [-40, 0], fit: 0, dy: 16 })],
    ahkick: [
      U({ lean: 10, head: -6, fa: [120, 150], ba: [100, 140], fl: [70, -50], bl: [10, -80], fit: 0 }),
      U({ lean: 76, head: -60, fa: [108, 92], ba: [72, 56], hf: -.3, hb: -.3, fl: [-50, -62], bl: [-62, -78], fit: 0, dy: 32, go: 1 })],
    slip: U({ lean: 34, head: -28, fa: [64, 120], ba: [30, 84], fl: [86, -16], bl: [-82, 12], sd: 16, yc: 18, yh: 10, dy: 3, go: 1 }), // henka: a big man steps off the line
    hitHigh: U({ lean: -8, head: -20, fa: [20, 70], ba: [-6, 60], fl: [64, 4], bl: [-70, -8], yc: -14 }),
    hitHard: U({ lean: -24, head: -24, fa: [50, 80], ba: [-40, 10], fl: [58, 16], bl: [-72, -18], yc: -22, dx: -14 }),
    hitLow: U({ lean: 38, head: 6, fa: [24, 50], ba: [6, 40], fl: [74, -8], bl: [-72, -4], dx: -6 }),
    hitGut: U({ lean: 38, head: 4, fa: [50, 30], ba: [32, 24], fl: [74, -4], bl: [-70, -12], dx: -14 }),
    hitUp: U({ lean: -24, head: -40, fa: [72, 44], ba: [14, -18], fl: [62, -4], bl: [-56, -14], dx: -6, hl: 8, hr: 16 }),
    splat: U({ lean: -14, head: -26, fa: [112, 128], ba: [-104, -116], fl: [50, 14], bl: [-52, -8], fit: 0 }),
    spun: U({ lean: 18, head: -20, fa: [96, 112], ba: [-80, -60], fl: [50, 12], bl: [-46, -40], fit: 0 }),
    crumple: U({ lean: 50, head: 30, fa: [34, 104], ba: [22, 96], fl: [92, -44], bl: [-72, 4], zf: .26, zb: .22, dy: 4 }),
    hitLeg: U({ lean: 30, head: -10, fa: [50, 40], ba: [-10, 40], fl: [92, -60], bl: [-72, 0], sd: 10 }),
    hitCrouch: U({ lean: 36, head: -40, fa: [30, 60], ba: [10, 40], fl: [94, -26], bl: [-94, 28], zf: .28, zb: .28 }),
    lose: U({ lean: 50, head: 8, fa: [44, 0], ba: [20, 4], fl: [80, -20], bl: [-78, 10] }),
    getup: U({ lean: 56, head: -30, fa: [40, 10], ba: [14, 6], fl: [96, -34], bl: [-90, -50], zf: .24, zb: .2 }),
    superPose: U({ lean: -4, head: 0, fa: [92, 96], ba: [-20, 110], fl: [90, -28], bl: [-90, 28], yc: -22, yh: -22, pr: -64, pl: -4, go: 1 }),
    koshi: U({ lean: 10, head: -8, fa: [40, -20], ba: [-34, 26], fl: [92, -28], bl: [-92, 28], yc: -30, yh: -34, pr: -70, pl: -4 }),
    shikoDown: U({ lean: 22, head: -18, fa: [46, -24], ba: [-30, 30], fl: [100, -36], bl: [-98, 34], yc: -26, yh: -30, pr: -70, pl: -4, dy: 2 }),
    seriagari: U({ lean: 26, head: -22, fa: [88, 92], ba: [-84, -88], fl: [104, -40], bl: [-104, 40], yc: -10, yh: -10, pr: -84, pl: -10, dy: 4, go: 1 }),
    win: U({ lean: 0, head: 0, fa: [90, 94], ba: [-90, -94], fl: [92, -30], bl: [-92, 30], zf: .12, zb: .12, pl: -14, pr: -88, go: 1 }),
    taunt: U({ lean: -34, head: 28, fa: [30, -6], ba: [-36, -8], fl: [116, 112], bl: [-16, -14], zf: .2, yc: -38, yh: -44, pr: -52 }),  };
}
