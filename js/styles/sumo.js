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
    crouch: U({ lean: 62, head: -52, fa: [-7, 66], ba: [-5, 56], fl: [98, -34], bl: [-100, 34], zf: .3, zb: .3, pl: 20, pr: -44, go: -.5, hb: -1.1 }),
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
      U({ lean: 14, head: -12, fa: [6, 112], ba: [44, 92], fl: [72, -18], bl: [-76, 8], yc: 16, yh: 6, dx: -4, hf: -.9, hb: .5 }),
      U({ lean: 30, head: -26, fa: [111, 119], ba: [-24, 80], fl: [80, -4], bl: [-66, -26], yc: -4, dx: -14, go: 1, hb: -1.1 }),
      U({ lean: 26, head: -22, fa: [84, 130], ba: [-34, 70], fl: [78, -8], bl: [-70, -16], dx: -18, go: 1, hb: -1.3 })],
    straight: [
      U({ lean: 8, head: -8, fa: [2, 104], ba: [-30, 84], fl: [74, -26], bl: [-82, 22], dx: -8, hf: -1, hb: -1.1 }),
      U({ lean: 26, head: -21, fa: [70, 122], ba: [69, 114], fl: [86, -4], bl: [-58, -50], pr: -10, dx: 20, go: 1, hf: .2, hb: .28 }),
      U({ lean: 32, head: -26, fa: [58, 119], ba: [57, 111], fl: [88, -10], bl: [-60, -48], pr: -12, dx: 16, go: 1, hf: .2, hb: .28 })],
    lkick: [
      U({ lean: -28, head: 22, fa: [36, 0], ba: [-30, -20], fl: [106, 104], bl: [-14, -12], zf: .25, yc: -34, yh: -40, pr: -50, hb: -1 }),
      U({ lean: 30, head: -26, fa: [52, -4], ba: [2, 2], fl: [92, -16], bl: [-74, 0], zf: .2, zb: .2, dx: 8, dy: 6, hb: -1 }),
      U({ lean: 36, head: -32, fa: [63, 16], ba: [16, 16], fl: [96, -22], bl: [-82, 10], zf: .2, zb: .2, dx: 6, dy: 10, hb: -.9 })],
    hkick: [
      U({ lean: 14, head: -14, fa: [-32, 24], ba: [-46, 10], fl: [74, -28], bl: [-86, 26], dx: -16, go: -.5, hb: -.8 }),
      U({ lean: -20, head: 6, fa: [-50, 10], ba: [-66, 0], fl: [78, 4], bl: [-50, -56], pr: -10, yc: 24, yh: 20, dx: 44 }),
      U({ lean: -8, head: -2, fa: [-30, 20], ba: [-50, 0], fl: [80, -4], bl: [-60, -44], yc: 16, dx: 36, hb: -.8 })],
    cjab: [
      U({ lean: 54, head: -46, fa: [-6, 110], ba: [14, 4], fl: [98, -34], bl: [-100, 34], zf: .3, zb: .3, pl: 20, pr: -44, hb: -1 }),
      U({ lean: 60, head: -52, fa: [82, 145], ba: [10, 2], fl: [98, -28], bl: [-94, 20], zf: .3, zb: .3, pl: 20, pr: -44, dx: 4, go: 1, hb: -1 })],
    cshort: [
      U({ lean: 40, head: -34, fa: [-9, 60], ba: [-7, 54], fl: [98, -30], bl: [-100, 34], zf: .2, zb: .3, dy: 6, hb: -1.1 }),
      U({ lean: 16, head: -14, fa: [10, 30], ba: [-50, -30], fl: [84, 70], bl: [-106, 40], zf: .02, zb: .3, yh: -20, dx: 19, dy: -1, kl: -8 }),
      U({ lean: 24, head: -22, fa: [20, 30], ba: [-36, -20], fl: [78, 34], bl: [-104, 38], zf: .34, zb: .3, yh: -8, dx: 21, dy: 8, ul: 2, pl: 10, hb: -.7 })],
    cupper: [
      U({ lean: 56, head: -44, fa: [-33, 67], ba: [-8, 54], fl: [98, -34], bl: [-98, 32], zf: .26, zb: .26, dy: 6, hb: -1 }),
      U({ lean: -4, head: -12, fa: [83, 143], ba: [93, 133], fl: [60, -10], bl: [-48, -22], dx: 6, hf: .3, hb: .35 }),
      U({ lean: -6, head: -10, fa: [90, 133], ba: [100, 123], fl: [50, -8], bl: [-42, -16], dx: 2, hf: .35, hb: .4 })],
    sweep: [
      U({ lean: 60, head: -44, fa: [-16, 65], ba: [-6, 54], fl: [98, -34], bl: [-98, 32], zf: .3, zb: .3, twist: -24, tl: -50, hb: -1.1 }),
      U({ lean: 66, head: -50, fa: [26, 71], ba: [16, 60], fl: [98, -34], bl: [-98, 32], zf: .3, zb: .3, twist: 200, turn: 0, spinAt: .3, spinEnd: 360, tl: -98, dx: 4, lk: -30, hb: -1.1 }),
      U({ lean: 62, head: -48, fa: [26, 69], ba: [16, 56], fl: [98, -34], bl: [-98, 32], zf: .3, zb: .3, twist: 200, tl: -90, dx: 2, lk: -30, hb: -1.1 })],
    roundhouse: [
      U({ lean: 26, head: -16, fa: [70, 100], ba: [-30, 8], fl: [76, -20], bl: [-76, 8], twist: -28, yc: -14, tl: 24, hb: -1 }),
      U({ lean: 44, head: -30, fa: [60, 70], ba: [44, 80], fl: [78, -12], bl: [-72, -6], twist: 208, turn: 0, spinAt: .12, spinEnd: 360, tl: -18, dx: 34, lk: -24, hb: .6 }),
      U({ lean: 38, head: -26, fa: [60, 70], ba: [44, 80], fl: [80, -16], bl: [-76, 0], twist: 208, tl: -6, dx: 30, lk: -24, hb: .6 })],
    lunge: [
      U({ lean: 64, head: -54, fa: [-21, 66], ba: [-7, 54], fl: [98, -36], bl: [-98, 30], zf: .26, zb: .26, pl: 20, pr: -30, dx: -10, go: -.5, hb: -1 }),
      U({ lean: 46, head: -41, fa: [64, 112], ba: [64, 105], fl: [92, -2], bl: [-62, -62], zf: .1, zb: .1, pr: 0, dx: 16, go: 1, hf: .2, hb: .28 }),
      U({ lean: 42, head: -37, fa: [54, 111], ba: [54, 104], fl: [88, -8], bl: [-64, -48], pr: -10, dx: 12, go: 1, hf: .2, hb: .28 })],
    crush: [
      U({ lean: -4, head: 4, fa: [70, 142], ba: [174, 204], hb: .6, fl: [70, -30], bl: [-88, 28], yc: -36, yh: -16, dx: -10 }),
      U({ lean: 42, head: -34, fa: [-20, 50], ba: [86, 110], fl: [88, -6], bl: [-58, -54], yc: 16, yh: 10, pr: 0, dx: -6, go: 1, hb: .1, hf: -1 }),
      U({ lean: 50, head: -40, fa: [-24, 44], ba: [58, 58], fl: [90, -12], bl: [-60, -50], yc: 34, yh: 12, pr: 0, dx: -8, go: 1, hf: -1 })],
    stepknee: [
      U({ lean: 12, head: -8, fa: [20, 120], ba: [44, 100], fl: [82, -44], bl: [-72, 6], yc: 14, hf: -.5, hb: .5 }),
      U({ lean: 44, head: -30, fa: [57, 178], ba: [-60, 0], fl: [90, -2], bl: [-56, -54], yc: -40, yh: -16, pr: -6, dx: 23, hb: -1.4, hf: .3 })],
    hop: [
      U({ lean: 50, head: -40, fa: [-12, 65], ba: [-4, 54], fl: [98, -36], bl: [-98, 34], zf: .26, zb: .26, dy: 4, hb: -1.1 }),
      U({ lean: -6, head: -10, fa: [119, 119], ba: [99, 124], fl: [82, -30], bl: [-58, -24], fit: 0, dy: -4, dx: -11, zf: .3, zb: .3, hf: .35, hb: .4 })],
    rushpunch: [
      U({ lean: 12, head: -10, fa: [6, 112], ba: [50, 96], fl: [72, -18], bl: [-76, 8], yc: 16, hf: -.9, hb: .5 }),
      U({ lean: 34, head: -27, fa: [92, 118], ba: [-20, 80], fl: [88, -4], bl: [-58, -50], pr: -8, dx: -8, go: 1, hb: -1.1 })],
    fireball: [
      U({ lean: 4, head: -4, fa: [-34, 60], ba: [-48, 50], fl: [78, -28], bl: [-88, 28], dy: 4, hb: -.7 }),
      U({ lean: 28, head: -24, fa: [58, 115], ba: [67, 106], fl: [84, -10], bl: [-66, -28], dx: -5, go: 1, hf: .3, hb: .5 })],
    upper: [
      U({ lean: 50, head: -40, fa: [-10, 59], ba: [-7, 54], fl: [98, -36], bl: [-98, 34], zf: .24, zb: .24, hb: -1.1 }),
      U({ lean: 26, head: -46, fa: [-65, -23], ba: [-58, -36], hf: -.3, hb: -.3, fl: [-8, -52], bl: [-24, -70], fit: 0, zf: .04, zb: .04, tl: -50, go: 1, dy: -23, dx: -5 })],
    grab: [
      U({ lean: 16, head: -14, fa: [70, 100], ba: [58, 90], hf: .4, hb: .4, go: 1, fl: [82, -26], bl: [-88, 20], dx: -6, dy: 4 }),
      U({ lean: 30, head: -19, fa: [60, 118], ba: [50, 106], fl: [90, -6], bl: [-62, -44], pr: -12, dx: -1, hf: .5, hb: .4 })],
    lift: U({ lean: -16, head: -4, fa: [112, 140], ba: [100, 138], fl: [56, -12], bl: [-54, -4], dx: 4, hf: .3, hb: .5 }),
    slam: [ // the last one is also the end of the lift and slam throw
      U({ lean: -12, head: 2, fa: [138, 158], ba: [150, 170], fl: [66, -26], bl: [-72, 8], dx: -6, hf: .2, hb: -1.3 }),
      U({ lean: 44, head: -36, fa: [76, 75], ba: [76, 81], fl: [94, -18], bl: [-78, -4], zf: .2, zb: .2, dx: -9, dy: 2, hf: .3, hb: .45 }),
      U({ lean: 56, head: -38, fa: [54, 47], ba: [53, 53], fl: [98, -32], bl: [-90, 16], zf: .24, zb: .24, dx: -17, dy: 6, hf: .3, hb: .45 })],
    throwSwing: U({ lean: 20, head: -4, fa: [64, 44], ba: [-60, -40], fl: [84, -10], bl: [-70, 4], yc: -56, yh: -44, dy: 6, go: 1, hb: -1.2 }),
    shove: [
      U({ lean: 14, head: -10, fa: [2, 104], ba: [-14, 92], fl: [76, -20], bl: [-80, 16], hf: -1, hb: -1.1 }),
      U({ lean: 26, head: -21, fa: [72, 123], ba: [70, 113], fl: [84, -4], bl: [-62, -38], dx: 3, go: 1, hf: .2, hb: .28 })],
    wakekick: [
      U({ lean: 60, head: -48, fa: [-12, 66], ba: [-5, 53], fl: [98, -36], bl: [-98, -40], zf: .24, zb: .2, hb: -1 }),
      U({ lean: 26, head: -21, fa: [73, 122], ba: [69, 113], fl: [86, -6], bl: [-62, -46], dx: 12, go: 1, hf: .2, hb: .28 })],
    ajab: [
      U({ lean: 16, fa: [20, 104], ba: [46, 92], fl: [80, -40], bl: [20, -70], fit: 0, dy: -22, hf: -.8, hb: .5 }),
      U({ lean: 30, head: -20, fa: [74, 116], ba: [-20, 60], fl: [76, -40], bl: [10, -70], fit: 0, dy: -22, go: 1, hb: -1, dx: -20 })],
    astraight: [
      U({ lean: 4, head: -6, fa: [122, 150], ba: [118, 148], fl: [70, -40], bl: [20, -60], fit: 0, dy: -22, hf: .3, hb: .9 }),
      U({ lean: 40, head: -26, fa: [62, 94], ba: [71, 72], fl: [50, -30], bl: [-10, -60], fit: 0, dy: -22, hf: .4, hb: .4, dx: -28 })],
    akick: [
      U({ lean: 6, fl: [88, -50], bl: [60, -70], fa: [50, 88], ba: [46, 84], fit: 0, dy: -22, hb: .5 }),
      U({ lean: -22, head: 14, fl: [84, 70], bl: [74, 56], fa: [-30, 10], ba: [-40, 0], fit: 0, dy: -6, hb: -.7, hf: -.5, dx: 10 })],
    ahkick: [
      U({ lean: 10, head: -6, fa: [62, 92], ba: [58, 88], fl: [70, -50], bl: [10, -80], fit: 0, dy: -22, hf: .4, hb: .55 }),
      U({ lean: 76, head: -60, fa: [32, 31], ba: [37, 35], hf: -1.2, hb: -1.2, fl: [-50, -62], bl: [-62, -78], fit: 0, dy: -10, go: 1, dx: -17 })],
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
    down: P({ lean: 8, head: 12, dy: -11, fa: [152, 176], ba: [30, 8], hf: .25, hb: -1, fl: [44, -36], bl: [8, -4], zf: .12, zb: .2, rot: -90, go: .6 }),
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
