'use strict';
// ---- Sumo: feet wide and turned out, back flat, hips low and never rising. Tsuppari palms, tachi-ai, the shiko stomp, belt throws, and a tail that hits like a wave ----
// Strikes are [wind-up, contact, follow-through]. Eyes stay on the foe: head is about minus lean. pl / pr turn knees and feet out, tl lifts (+) or stretches (-) the tail,
// go opens the hand so that the heel of the palm leads.
{
  // the base: knees over the toes. hf / hb move the elbows round his big belly here; the chest would follow a hook, so the trunk is turned back by the same amount
  const U = o => { const p = P(Object.assign({ zf: .18, zb: .18, pl: 12, pr: -46, go: .5, tl: o.fl && o.fl[0] > 95 || o.fit === 0 ? 0 : -24 }, o)); p.yc += 36 * p.hf - 68 * p.hb; p.yh += 12 * p.hf - 37 * p.hb; return p; };
  const H = o => P(Object.assign({ zf: .18, zb: .18, pl: 12, pr: -46, go: .5 }, o)); // hit, blocking or getting up: the arms do not turn the chest there
  STYLES.sumo = { label: 'SUMO', idle: { rate: .055, bob: 4, alt: 'stance2' }, walk: { suri: 1, amp: 24, kf: .27, kb: .1, lift: 14, rate: .98, sway: 5, bob: 1.5 },
    seq: { // [frame, pose]
      // one slow shiko at the entrance; after a win the stomp again, then out of a deep squat with the arms spreading, palms shown
      intro: [[0, 'stance'], [12, 'koshi'], [34, 'taunt'], [46, 'taunt'], [50, 'shikoDown'], [60, 'shikoDown'], [76, 'stance']],
      win: [[0, 'stance'], [10, 'koshi'], [30, 'taunt'], [42, 'taunt'], [46, 'shikoDown'], [56, 'shikoDown'], [66, 'seriagari'], [104, 'win'], [150, 'win2']], winLoop: [150, 96] },
  };
  STYLES.sumo.poses = {
    // as in the picture: wide squat on armoured legs, chest open to the camera, steel fists hanging low and wide, tail trailing just above the floor
    stance: U({ lean: 6, head: -10, fa: [10, 38], ba: [-18, 16], fl: [60, -6], bl: [-60, -4], hf: -1, hb: -1.06, go: -1, tl: -52, yw: 20 }),
    stance2: U({ lean: 11, head: -13, fa: [13, 45], ba: [-15, 21], fl: [62, -4], bl: [-64, -4], sd: 5, dx: 3, yc: 4, hf: -1, hb: -1.06, go: -1, tl: -46, yw: 18 }),
    crouch: U({ lean: 53, head: -44, fa: [-7, 66], ba: [-5, 56], fl: [88, -30], bl: [-97, 34], zf: .3, zb: .3, pl: 20, pr: -44, go: -.5, hb: -1.1 }),
    cblock: H({ lean: 44, head: -18, fa: [60, 97], ba: [56, 95], fl: [98, -34], bl: [-100, 34], zf: .3, zb: .3, pl: 20, pr: -44, hf: .4, hb: .2 }),
    block: H({ lean: 15, head: -4, fa: [61, 117], ba: [53, 112], fl: [78, -14], bl: [-76, -2], hf: .4, hb: .3, go: 1, dx: -15 }),
    dash: U({ lean: 54, head: -46, fa: [56, 98], ba: [56, 92], fl: [88, -10], bl: [-56, -50], pr: -10, hb: .5 }),
    dash2: U({ lean: 38, head: -32, fa: [44, 100], ba: [50, 94], fl: [88, -26], bl: [-74, 12], dy: 8, hb: .5 }),
    backdash2: U({ lean: 20, head: -16, fa: [46, 102], ba: [52, 96], fl: [72, -28], bl: [-84, 14], hb: .5 }),
    backdash: U({ lean: 12, head: -10, fa: [58, 110], ba: [60, 104], fl: [76, 14], bl: [-84, 10], hb: .5 }),
    run: U({ lean: 42, head: -34, fa: [62, 104], ba: [56, 98], fl: [80, -10], bl: [-60, -40], pr: -14, hb: .5 }),
    land: U({ lean: 34, head: -28, fa: [44, 60], ba: [40, 62], fl: [92, -28], bl: [-90, 24], zf: .26, zb: .26, hb: .5 }),
    jumpUp: U({ lean: 10, head: -10, fa: [34, 50], ba: [26, 42], fl: [40, -20], bl: [-30, -40], fit: 0, hb: -1.1, hf: -1 }),
    jump: U({ lean: 22, head: -16, fa: [62, 92], ba: [58, 88], fl: [80, -40], bl: [20, -70], fit: 0, dy: -24, hb: .55, hf: .3 }),
    jab: [
      U({ lean: 36, head: -31, fa: [5, 112], ba: [44, 92], fl: [63, -16], bl: [-72, 9], yc: 16, yh: 6, dx: -1, hf: -.9, hb: .5 }),
      U({ lean: 36, head: -31, fa: [98, 123], ba: [-24, 80], fl: [55, -4], bl: [-57, -26], yc: -4, dx: -12, go: 1, hb: -1.1 }),
      U({ lean: 30, head: -25, fa: [85, 130], ba: [-35, 70], fl: [56, -9], bl: [-62, -16], dx: -9, go: 1, hb: -1.3 })],
    straight: [
      U({ lean: 23, head: -21, fa: [1, 105], ba: [-30, 84], fl: [62, -23], bl: [-76, 22], dx: 10, hf: -1, hb: -1.1 }),
      U({ lean: 26, head: -21, fa: [64, 121], ba: [64, 112], fl: [69, -3], bl: [-52, -50], pr: -10, dx: 22, go: 1, hf: .2, hb: .28 }),
      U({ lean: 32, head: -26, fa: [58, 120], ba: [58, 111], fl: [83, -9], bl: [-50, -41], pr: -12, dx: 16, go: 1, hf: .2, hb: .28 })],
    lkick: [
      U({ lean: -29, head: 23, fa: [36, 4], ba: [-30, -20], fl: [104, 104], bl: [-2, -1], zf: .25, yc: -34, yh: -40, pr: -50, hb: -1, dx: 22 }),
      U({ lean: 29, head: -25, fa: [52, -4], ba: [2, 2], fl: [81, -19], bl: [-40, 0], zf: .2, zb: .2, dx: 11, dy: 6, hb: -1 }),
      U({ lean: 24, head: -22, fa: [61, 16], ba: [16, 17], fl: [76, -21], bl: [-26, 5], zf: .2, zb: .2, dx: 11, dy: 10, hb: -.9 })],
    hkick: [
      U({ lean: 34, head: -31, fa: [-32, 24], ba: [-46, 10], fl: [52, -15], bl: [-79, 26], dx: -10, go: -.5, hb: -.8 }),
      U({ lean: 15, head: -24, fa: [-50, 10], ba: [-66, 0], fl: [60, 3], bl: [-40, -52], pr: -10, yc: 24, yh: 20, dx: 46 }),
      U({ lean: 8, head: -16, fa: [-30, 20], ba: [-50, 0], fl: [75, -4], bl: [-42, -32], yc: 16, dx: 38, hb: -.8 })],
    cjab: [
      U({ lean: 42, head: -36, fa: [-6, 110], ba: [14, 4], fl: [86, -33], bl: [-95, 34], zf: .3, zb: .3, pl: 20, pr: -44, hb: -1, dx: -1 }),
      U({ lean: 47, head: -41, fa: [65, 139], ba: [10, 3], fl: [88, -24], bl: [-91, 20], zf: .3, zb: .3, pl: 20, pr: -44, dx: 6, go: 1, hb: -1 })],
    cshort: [
      U({ lean: 34, head: -29, fa: [-9, 60], ba: [-6, 54], fl: [82, -20], bl: [-92, 34], zf: .2, zb: .3, dy: 6, hb: -1.1, dx: 4 }),
      U({ lean: 19, head: -17, fa: [10, 30], ba: [-50, -30], fl: [78, 69], bl: [-103, 40], zf: .02, zb: .3, yh: -20, dx: 21, dy: -1, kl: -8 }),
      U({ lean: 24, head: -22, fa: [20, 30], ba: [-36, -20], fl: [68, 34], bl: [-101, 38], zf: .34, zb: .3, yh: -8, dx: 21, dy: 8, ul: 2, pl: 10, hb: -.7 })],
    cupper: [
      U({ lean: 25, head: -18, fa: [-32, 68], ba: [-7, 54], fl: [60, -17], bl: [-83, 33], zf: .26, zb: .26, dy: 6, hb: -1 }),
      U({ lean: -4, head: -12, fa: [83, 143], ba: [93, 133], fl: [60, -10], bl: [-48, -22], dx: 6, hf: .3, hb: .35 }),
      U({ lean: -6, head: -10, fa: [90, 133], ba: [100, 123], fl: [50, -8], bl: [-42, -16], dx: 2, hf: .35, hb: .4 })],
    sweep: [
      U({ lean: 46, head: -32, fa: [-16, 65], ba: [-5, 54], fl: [88, -26], bl: [-94, 32], zf: .3, zb: .3, twist: -24, tl: -50, hb: -1.1 }),
      U({ lean: 28, head: -18, fa: [52, 83], ba: [8, 72], fl: [78, -43], bl: [-70, 58], zf: .3, zb: .3, twist: 200, turn: 0, spinAt: .3, spinEnd: 360, tl: -97, dx: 9, lk: -30, hb: -1.1 }),
      U({ lean: 25, head: -17, fa: [21, 68], ba: [16, 56], fl: [98, -35], bl: [-98, 32], zf: .3, zb: .3, twist: 200, tl: -90, dx: 13, lk: -30, hb: -1.1 })],
    roundhouse: [
      U({ lean: 25, head: -15, fa: [70, 100], ba: [-30, 8], fl: [57, -14], bl: [-69, 8], twist: -28, yc: -14, tl: 24, hb: -1, dx: 4 }),
      U({ lean: 35, head: -22, fa: [60, 70], ba: [54, 83], fl: [74, -12], bl: [-62, -6], twist: 208, turn: 0, spinAt: .12, spinEnd: 360, tl: -18, dx: 36, lk: -24, hb: .6 }),
      U({ lean: 29, head: -18, fa: [60, 70], ba: [51, 81], fl: [76, -16], bl: [-65, 0], twist: 208, tl: -6, dx: 30, lk: -24, hb: .6 })],
    lunge: [
      U({ lean: 37, head: -31, fa: [-20, 67], ba: [-3, 56], fl: [58, -18], bl: [-82, 31], zf: .26, zb: .26, pl: 20, pr: -30, dx: -8, go: -.5, hb: -1 }),
      U({ lean: 31, head: -28, fa: [54, 91], ba: [60, 76], fl: [87, -1], bl: [-39, -49], zf: .1, zb: .1, pr: 0, dx: 24, go: 1, hf: .2, hb: .28 }),
      U({ lean: 34, head: -30, fa: [54, 111], ba: [56, 102], fl: [83, -5], bl: [-48, -42], pr: -10, dx: 11, go: 1, hf: .2, hb: .28 })],
    crush: [
      U({ lean: 19, head: -16, fa: [76, 137], ba: [173, 205], hb: .6, fl: [59, -26], bl: [-84, 28], yc: -36, yh: -16, dx: 4 }),
      U({ lean: 42, head: -34, fa: [-20, 50], ba: [74, 110], fl: [82, -6], bl: [-43, -45], yc: 16, yh: 10, pr: 0, dx: -3, go: 1, hb: .1, hf: -1 }),
      U({ lean: 46, head: -37, fa: [-23, 44], ba: [58, 59], fl: [80, -12], bl: [-39, -43], yc: 34, yh: 12, pr: 0, dx: -8, go: 1, hf: -1 })],
    stepknee: [
      U({ lean: 32, head: -25, fa: [20, 120], ba: [44, 100], fl: [80, -44], bl: [-66, 5], yc: 14, hf: -.5, hb: .5, dx: 4 }),
      U({ lean: 23, head: -12, fa: [58, 175], ba: [-58, 1], fl: [82, -2], bl: [-33, -39], yc: -40, yh: -16, pr: -6, dx: 29, hb: -1.4, hf: .3 })],
    hop: [
      U({ lean: 32, head: -25, fa: [-12, 66], ba: [0, 55], fl: [50, -17], bl: [-80, 35], zf: .26, zb: .26, dy: 4, hb: -1.1, dx: -1 }),
      U({ lean: -3, head: -13, fa: [119, 119], ba: [96, 125], fl: [86, -30], bl: [-58, -24], fit: 0, dy: -4, dx: -14, zf: .3, zb: .3, hf: .35, hb: .4 })],
    rushpunch: [
      U({ lean: 12, head: -10, fa: [6, 112], ba: [50, 96], fl: [72, -18], bl: [-76, 8], yc: 16, hf: -.9, hb: .5 }),
      U({ lean: 34, head: -27, fa: [92, 118], ba: [-20, 80], fl: [88, -4], bl: [-58, -50], pr: -8, dx: -8, go: 1, hb: -1.1 })],
    fireball: [
      U({ lean: 24, head: -21, fa: [-34, 60], ba: [-48, 51], fl: [54, -14], bl: [-79, 28], dy: 4, hb: -.7, dx: 8 }),
      U({ lean: 28, head: -24, fa: [51, 111], ba: [58, 102], fl: [81, -7], bl: [-52, -19], dx: -4, go: 1, hf: .3, hb: .5 })],
    upper: [
      U({ lean: 46, head: -37, fa: [-10, 59], ba: [-7, 54], fl: [98, -36], bl: [-98, 34], zf: .24, zb: .24, hb: -1.1 }),
      U({ lean: 24, head: -44, fa: [-65, -23], ba: [-58, -36], hf: -.3, hb: -.3, fl: [12, -45], bl: [-31, -70], fit: 0, zf: .04, zb: .04, tl: -50, go: 1, dy: -19, dx: 0 })],
    grab: [
      U({ lean: 35, head: -30, fa: [71, 99], ba: [57, 89], hf: .4, hb: .4, go: 1, fl: [45, -24], bl: [-75, 21], dx: -2, dy: 4 }),
      U({ lean: 36, head: -24, fa: [50, 118], ba: [44, 101], fl: [85, -6], bl: [-49, -39], pr: -12, dx: 2, hf: .5, hb: .4 })],
    lift: U({ lean: -16, head: -4, fa: [112, 140], ba: [100, 138], fl: [56, -12], bl: [-54, -4], dx: 4, hf: .3, hb: .5 }),
    slam: [ // the last one is also the end of the lift and slam throw
      U({ lean: -12, head: 2, fa: [138, 158], ba: [150, 170], fl: [66, -26], bl: [-72, 8], dx: -6, hf: .2, hb: -1.3 }),
      U({ lean: 42, head: -34, fa: [56, 76], ba: [67, 74], fl: [86, -19], bl: [-55, -2], zf: .2, zb: .2, dx: -1, dy: 2, hf: .3, hb: .45 }),
      U({ lean: 36, head: -21, fa: [48, 48], ba: [61, 61], fl: [83, -32], bl: [-47, 6], zf: .24, zb: .24, dx: -2, dy: 6, hf: .3, hb: .45 })],
    throwSwing: U({ lean: 20, head: -4, fa: [64, 44], ba: [-60, -40], fl: [84, -10], bl: [-70, 4], yc: -56, yh: -44, dy: 6, go: 1, hb: -1.2 }),
    shove: [
      U({ lean: 25, head: -19, fa: [3, 104], ba: [-14, 93], fl: [66, -13], bl: [-77, 17], hf: -1, hb: -1.1, dx: 7 }),
      U({ lean: 28, head: -23, fa: [62, 123], ba: [59, 110], fl: [76, -1], bl: [-42, -37], dx: 7, go: 1, hf: .2, hb: .28 })],
    wakekick: [
      U({ lean: 38, head: -29, fa: [-11, 64], ba: [-3, 53], fl: [57, -21], bl: [-84, -39], zf: .24, zb: .2, hb: -1, dx: -1 }),
      U({ lean: 29, head: -24, fa: [66, 121], ba: [63, 110], fl: [84, -5], bl: [-46, -45], dx: 13, go: 1, hf: .2, hb: .28 })],
    ajab: [
      U({ lean: 16, fa: [20, 104], ba: [46, 92], fl: [80, -40], bl: [20, -70], fit: 0, dy: -22, hf: -.8, hb: .5 }),
      U({ lean: 30, head: -20, fa: [74, 116], ba: [-20, 60], fl: [76, -40], bl: [10, -70], fit: 0, dy: -22, go: 1, hb: -1, dx: -20 })],
    astraight: [
      U({ lean: 4, head: -6, fa: [122, 150], ba: [118, 148], fl: [70, -40], bl: [20, -60], fit: 0, dy: -22, hf: .3, hb: .9 }),
      U({ lean: 35, head: -22, fa: [61, 94], ba: [71, 72], fl: [54, -20], bl: [-11, -61], fit: 0, dy: -22, hf: .4, hb: .4, dx: -22 })],
    akick: [
      U({ lean: 6, fl: [88, -50], bl: [60, -70], fa: [50, 88], ba: [46, 84], fit: 0, dy: -22, hb: .5 }),
      U({ lean: -22, head: 14, fl: [84, 70], bl: [74, 56], fa: [-30, 10], ba: [-40, 0], fit: 0, dy: -6, hb: -.7, hf: -.5, dx: 10 })],
    ahkick: [
      U({ lean: 10, head: -6, fa: [62, 92], ba: [58, 88], fl: [70, -50], bl: [10, -80], fit: 0, dy: -22, hf: .4, hb: .55 }),
      U({ lean: 81, head: -64, fa: [23, 31], ba: [37, 35], hf: -1.2, hb: -1.2, fl: [40, -62], bl: [8, -78], fit: 0, dy: -10, go: 1, dx: -18 })],
    slip: U({ lean: 34, head: -28, fa: [64, 100], ba: [50, 88], fl: [86, -16], bl: [-82, 12], sd: 16, yc: 18, yh: 10, dy: 3, go: 1, hb: .5, hf: .4 }), // henka: a big man steps off the line
    hitHigh: H({ lean: -8, head: -20, fa: [20, 70], ba: [-14, 40], fl: [64, 4], bl: [-70, -8], yc: -14, hb: -1 }),
    hitHard: H({ lean: -24, head: -24, fa: [50, 80], ba: [-40, 4], fl: [58, 16], bl: [-72, -18], yc: -22, dx: -14, hb: -.8 }),
    hitLow: H({ lean: 38, head: 6, fa: [24, 50], ba: [10, 34], fl: [74, -8], bl: [-72, -4], dx: -6, hb: -1 }),
    hitGut: H({ lean: 38, head: 4, fa: [52, 66], ba: [-10, 30], fl: [74, -4], bl: [-70, -12], dx: -14, hb: -1.1, hf: 0 }),
    hitUp: H({ lean: -24, head: -40, fa: [72, 44], ba: [-14, -18], fl: [62, -4], bl: [-56, -14], dx: -6, hr: 16, hb: -1 }),
    splat: H({ lean: -14, head: -26, fa: [112, 128], ba: [-104, -116], fl: [50, 14], bl: [-52, -8], fit: 0 }),
    spun: H({ lean: 18, head: -20, fa: [96, 112], ba: [-80, -60], fl: [50, 12], bl: [-46, -40], fit: 0 }),
    crumple: H({ lean: 50, head: 30, fa: [34, 104], ba: [-10, 30], fl: [92, -44], bl: [-72, 4], zf: .26, zb: .22, dy: 4, hb: -1, hf: .3 }),
    // lying down: a round back and a big head need more room than a lean man's, so the whole body rides higher
    airUp: P({ lean: -16, head: -26, fa: [58, 34], ba: [-14, -24], hf: .1, hb: -1, fl: [26, -16], bl: [-10, -44], rot: -34, fit: 0, go: .7 }),
    airFall: P({ lean: 6, head: 2, dy: -11, fa: [112, 128], ba: [28, 8], hf: .35, hb: -1, fl: [56, 6], bl: [26, -26], zf: .1, zb: .2, rot: -84, fit: 0, go: .7 }),
    slap: P({ lean: 10, head: 20, dy: -11, fa: [118, 92], ba: [44, 16], hf: .5, hb: -1, fl: [62, 24], bl: [40, -4], zf: .1, zb: .2, rot: -90, go: 1 }),
    down: P({ lean: 8, head: 12, dy: -11, fa: [152, 176], ba: [30, 8], hf: .25, hb: -1, fl: [30, -72], bl: [-10, -18], zf: .12, zb: .2, rot: -90, go: .6 }),
    up1: P({ lean: 34, head: 14, dy: -8, fa: [70, 66], ba: [-50, -40], hf: .3, pb: 1, fl: [104, -14], bl: [74, -44], zf: .2, zb: .24, rot: -58, go: .6, hb: -.8 }),
    up2: H({ lean: 46, head: -16, fa: [52, 20], ba: [-10, -6], hb: -1, pb: .8, fl: [98, -10], bl: [20, -96], zf: .24, zb: .24, rot: -6, go: .4 }),
    tuck: U({ lean: 50, head: -14, fa: [66, 30], ba: [60, 26], hf: -.4, hb: -.8, fl: [108, 4], bl: [100, -6], zf: .34, zb: .34, fit: 0 }),
    hitLeg: H({ lean: 30, head: -10, fa: [50, 40], ba: [-14, 36], fl: [92, -60], bl: [-72, 0], sd: 10, hb: -1 }),
    hitCrouch: H({ lean: 36, head: -40, fa: [30, 60], ba: [10, 34], fl: [94, -26], bl: [-94, 28], zf: .28, zb: .28, hb: -1 }),
    lose: U({ lean: 50, head: 8, fa: [44, 0], ba: [26, 2], fl: [80, -20], bl: [-78, 10], hf: -.6, hb: -.9 }),
    getup: H({ lean: 56, head: -30, fa: [-7, 68], ba: [-12, 50], fl: [96, -34], bl: [-90, -50], zf: .24, zb: .2, hb: -1 }),
    superPose: U({ lean: -4, head: 0, fa: [92, 96], ba: [-34, 60], fl: [90, -28], bl: [-90, 28], yc: -22, yh: -22, pr: -64, pl: -4, go: 1, hb: -1.3 }),
    koshi: U({ lean: 10, head: -8, fa: [44, -16], ba: [-34, 20], fl: [92, -28], bl: [-92, 28], yc: -30, yh: -34, pr: -70, pl: -4, hb: -1.1, hf: -.6 }),
    shikoDown: U({ lean: 22, head: -18, fa: [50, -20], ba: [-30, 24], fl: [100, -36], bl: [-98, 34], yc: -26, yh: -30, pr: -70, pl: -4, dy: 2, hb: -1.1, hf: -.5 }),
    seriagari: U({ lean: 26, head: -22, fa: [88, 92], ba: [-84, -88], fl: [104, -40], bl: [-104, 40], yc: -10, yh: -10, pr: -84, pl: -10, dy: 4, go: 1 }),
    win: U({ lean: 0, head: 0, fa: [90, 94], ba: [-90, -94], fl: [92, -30], bl: [-92, 30], zf: .12, zb: .12, pl: -14, pr: -88, go: 1 }),
    win2: U({ lean: 6, head: -7, fa: [84, 92], ba: [-84, -92], fl: [95, -33], bl: [-95, 33], zf: .12, zb: .12, dy: 5, pl: -14, pr: -88, go: 1 }),
    taunt: U({ lean: -34, head: 28, fa: [20, -20], ba: [-36, -10], fl: [116, 112], bl: [-16, -14], zf: .2, yc: -38, yh: -44, pr: -52, hb: -.8, hf: -1 }),  };
}
