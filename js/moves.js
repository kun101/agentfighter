'use strict';
// ---------- Moves are data ----------
// su  frames before the move can hit (an "i10" jab has su 9: its first active frame is the 10th)
// ac  frames it can hit for     rc  frames before you can act again
// lv  high (crouchers duck it) | mid (must be blocked standing) | low (must be blocked crouching) | over (jump attack, stand) | any
// oh / ob  frame advantage on hit / on block. Exact, whichever active frame lands. hs / bs: fixed stun, for air moves and projectiles
// hit hitstop   push knockback   cancel 1: a special may follow on contact   step forward speed while attacking
// kd knocks down   launch [vx, vy] starts an air combo   ch what a counter hit does: launch | crumple
// home catches a Slip   lc / hc [from, to] goes over lows / under highs   armor [from, to] absorbs highs and mids
// spin once per combo, spins an airborne foe for an extension   wall sends them into the wall
const NORMALS = {
  sLP: { name: 'Jab', anim: 'jab', su: 9, ac: 2, rc: 14, lv: 'high', dmg: 26, oh: 8, ob: 1, hit: 7, push: 4, box: [24, -152, 62, 26], cancel: 1, light: 1, step: 1.2 },
  sHP: { name: 'Straight', anim: 'straight', su: 15, ac: 3, rc: 20, lv: 'mid', dmg: 78, oh: 7, ob: -6, hit: 12, push: 7, box: [24, -150, 80, 34], cancel: 1, step: 3 },
  sLK: { name: 'Check kick', anim: 'lkick', su: 12, ac: 3, rc: 16, lv: 'mid', dmg: 42, oh: 5, ob: -3, hit: 8, push: 5, box: [20, -108, 78, 30], cancel: 1, light: 1, step: 1.2 },
  sHK: { name: 'High kick', anim: 'hkick', su: 17, ac: 3, rc: 22, lv: 'high', dmg: 92, oh: 0, ob: -6, kd: 1, launch: [4.5, -6.5], hit: 12, push: 9, box: [20, -176, 94, 40], home: 1, ch: 'launch', step: 1.5 },
  cLP: { name: 'Low jab', anim: 'cjab', su: 9, ac: 2, rc: 14, lv: 'any', dmg: 20, oh: 6, ob: -2, hit: 7, push: 4, box: [24, -94, 62, 24], cancel: 1, crouch: 1, light: 1 },
  cHP: { name: 'Launcher', anim: 'cupper', su: 14, ac: 4, rc: 27, lv: 'mid', dmg: 68, oh: 0, ob: -13, kd: 1, launch: [1.9, -13.4], hit: 16, push: 6, box: [8, -215, 66, 150], crouch: 1, aa: 1, starter: 1, step: 2.2 },
  cLK: { name: 'Low kick', anim: 'cshort', su: 15, ac: 2, rc: 19, lv: 'low', dmg: 32, oh: 2, ob: -12, hit: 8, push: 5, box: [22, -32, 78, 30], crouch: 1, light: 1 },
  cHK: { name: 'Sweep', anim: 'sweep', su: 22, ac: 3, rc: 30, lv: 'low', dmg: 74, oh: 0, ob: -17, kd: 1, launch: [1.5, -4], hit: 12, push: 6, box: [22, -32, 106, 30], crouch: 1 },
  jLP: { name: 'Air jab', anim: 'ajab', su: 4, ac: 10, rc: 4, lv: 'over', dmg: 34, hs: 18, bs: 12, hit: 7, push: 4, box: [14, -125, 58, 40], air: 1, light: 1 },
  jHP: { name: 'Air hammer', anim: 'astraight', su: 7, ac: 7, rc: 6, lv: 'over', dmg: 74, hs: 24, bs: 15, hit: 12, push: 5, box: [16, -112, 68, 50], air: 1 },
  jLK: { name: 'Air knee', anim: 'akick', su: 4, ac: 12, rc: 4, lv: 'over', dmg: 38, hs: 18, bs: 12, hit: 7, push: 4, box: [12, -80, 66, 42], air: 1, light: 1 },
  jHK: { name: 'Air kick', anim: 'ahkick', su: 7, ac: 7, rc: 6, lv: 'over', dmg: 80, hs: 25, bs: 15, hit: 12, push: 5, box: [16, -76, 84, 46], air: 1 },
  // direction + button
  fHP: { name: 'Lunge', anim: 'lunge', su: 17, ac: 3, rc: 24, lv: 'mid', dmg: 92, oh: 0, ob: -9, kd: 1, launch: [8.5, -5.5], wall: 1, hit: 14, push: 11, box: [20, -152, 92, 50], step: 5.4, ch: 'crumple' },
  fHK: { name: 'Overdrive Spin', anim: 'roundhouse', su: 16, ac: 4, rc: 25, lv: 'mid', dmg: 70, oh: 0, ob: -10, kd: 1, launch: [3, -7], spin: 1, hit: 12, push: 9, box: [4, -170, 100, 90], home: 1, step: 3.6 },
  fLK: { name: 'Step kick', anim: 'stepknee', su: 13, ac: 3, rc: 18, lv: 'mid', dmg: 46, oh: 6, ob: -4, hit: 9, push: 5, box: [16, -128, 76, 44], cancel: 1, step: 4.6 },
  bHP: { name: 'Power crush', anim: 'crush', su: 20, ac: 3, rc: 26, lv: 'mid', dmg: 104, oh: 0, ob: -12, kd: 1, launch: [6, -7], wall: 1, hit: 16, push: 11, box: [14, -165, 92, 70], armor: [6, 20], step: 3 },
  bHK: { name: 'Hop kick', anim: 'hop', su: 16, ac: 4, rc: 27, lv: 'mid', dmg: 62, oh: 0, ob: -14, kd: 1, launch: [1.9, -13], hit: 15, push: 6, box: [10, -190, 78, 120], lc: [7, 28], starter: 1, step: 2.6 },
  // universal
  throw: { name: 'Throw', anim: 'grab', su: 11, ac: 3, rc: 25, lv: 'throw', dmg: 130, range: 96, step: 1.6, hit: 0, push: 0 },
  gcan: { name: 'Guard cancel', anim: 'shove', su: 7, ac: 4, rc: 22, lv: 'mid', dmg: 24, oh: 0, ob: -6, kd: 1, launch: [8, -5], hit: 10, push: 16, box: [0, -170, 100, 120], inv: [1, 12] },
  wake: { name: 'Rising attack', anim: 'wakekick', su: 15, ac: 3, rc: 26, lv: 'mid', dmg: 52, oh: 0, ob: -15, kd: 1, launch: [5, -6], hit: 11, push: 8, box: [14, -130, 84, 80], inv: [1, 8], lc: [6, 20] },
};
// A. box presets for string moves
const BX = { hi: [24, -152, 72, 28], md: [20, -140, 84, 46], lk: [20, -112, 86, 34], hk: [20, -178, 98, 42], lo: [22, -32, 92, 30], up: [6, -215, 68, 150], big: [6, -170, 104, 100] };
const mv_ = (name, anim, su, ac, rc, lv, dmg, oh, ob, bx, x) => Object.assign({ name, anim, su, ac, rc, lv, dmg, oh, ob, box: BX[bx] || bx, hit: dmg > 55 ? 12 : 8, push: dmg > 55 ? 7 : 4, step: 2.4, str: 1 }, x);
const KD = { kd: 1, launch: [5, -6] }, WALL = { kd: 1, launch: [8, -5.5], wall: 1, hit: 14, push: 10 }, SPIN = { kd: 1, launch: [3, -7], spin: 1 };

// Each fighter: chain = what can follow what (from > button), moves = string hits and the signature move.
// Signature is Guard + Light Kick for everybody, and nobody else has anything like it.
const KITS = {
  claude: {
    chain: { sLP: { lp: 'q1' }, q1: { hp: 'q2', lk: 'q3', lp: 'q4' }, q4: { hk: 'q5' }, sLK: { hp: 'w1' }, w1: { hk: 'w2' }, fLK: { lk: 'e1' }, cLP: { hp: 'r1' } },
    moves: {
      q1: mv_('Second Draft', 'straight', 8, 2, 16, 'high', 22, 7, -1, 'hi', { light: 1, cancel: 1 }), q2: mv_('Final Answer', 'lunge', 15, 3, 22, 'mid', 58, 0, -10, 'md', WALL),
      q3: mv_('Fine Print', 'sweep', 18, 3, 24, 'low', 34, 3, -13, 'lo', { crouch: 1 }), q4: mv_('Clarification', 'jab', 9, 2, 17, 'mid', 24, 6, -3, 'md', { light: 1, cancel: 1 }), q5: mv_('Citation Needed', 'roundhouse', 16, 4, 23, 'mid', 52, 0, -11, 'big', SPIN),
      w1: mv_('Counterpoint', 'straight', 13, 3, 19, 'mid', 48, 6, -7, 'md', { cancel: 1 }), w2: mv_('Conclusion', 'hkick', 16, 3, 24, 'high', 60, 0, -8, 'hk', Object.assign({ home: 1 }, KD)),
      e1: mv_('Follow-Up', 'hkick', 13, 3, 20, 'high', 44, 5, -6, 'hk', { ch: 'launch', home: 1 }), r1: mv_('From First Principles', 'cupper', 17, 4, 27, 'mid', 50, 0, -14, 'up', { kd: 1, launch: [1.9, -11.5] }),
      sig: mv_('Extended Thinking', 'think', 12, 4, 24, 'mid', 62, 6, -8, 'big', { charge: 70, step: 4, cancel: 0, hit: 13 }),
    },
  },
  gpt: {
    chain: { sLP: { lp: 'q1' }, q1: { hp: 'q2', hk: 'q3', lp: 'q4' }, q4: { hp: 'q5' }, sLK: { lk: 'w1' }, w1: { hp: 'w2' }, fLK: { hp: 'e1' }, cLP: { lk: 'r1' } },
    moves: {
      q1: mv_('Next Token', 'straight', 8, 2, 16, 'high', 22, 7, -1, 'hi', { light: 1, cancel: 1, push: 6 }), q2: mv_('Stop Sequence', 'rushpunch', 15, 3, 23, 'mid', 56, 0, -9, [20, -150, 110, 44], WALL),
      q3: mv_('Top Spin', 'roundhouse', 16, 4, 24, 'mid', 50, 0, -11, 'big', SPIN), q4: mv_('Autocomplete', 'jab', 9, 2, 17, 'high', 22, 6, -3, 'hi', { light: 1, cancel: 1 }), q5: mv_('Full Response', 'cupper', 18, 4, 27, 'mid', 48, 0, -14, 'up', { kd: 1, launch: [1.9, -11.5] }),
      w1: mv_('Long Context', 'hkickB', 14, 3, 21, 'mid', 44, 5, -8, [20, -130, 118, 36], { push: 9 }), w2: mv_('Rate Limit', 'straight', 16, 3, 22, 'mid', 50, 0, -10, 'md', WALL),
      e1: mv_('Push Notification', 'rushpunch', 14, 3, 22, 'mid', 50, 0, -9, 'md', KD), r1: mv_('Terms Changed', 'sweep', 18, 3, 25, 'low', 36, 3, -14, 'lo', { crouch: 1 }),
      sig: mv_('Generate', 'think', 8, 50, 8, 'none', 0, 0, 0, null, { gen: 1, step: 0 }),
    },
  },
  gemini: {
    chain: { sLP: { lk: 'q1', lp: 'q4' }, q1: { hp: 'q2', lk: 'q3' }, q4: { lk: 'q5' }, q5: { hp: 'q6' }, sLK: { hp: 'w1' }, w1: { hk: 'w2' }, fLK: { hp: 'e1' }, cLP: { hk: 'r1' } },
    moves: {
      q1: mv_('Ember', 'lkickM', 9, 2, 17, 'mid', 26, 7, -3, 'lk', { light: 1, cancel: 1 }), q2: mv_('Flashover', 'rushpunch', 14, 3, 22, 'mid', 60, 0, -11, 'md', WALL), q3: mv_('Undertow', 'sweep', 17, 3, 24, 'low', 34, 3, -14, 'lo', { crouch: 1 }),
      q4: mv_('Spark', 'straight', 8, 2, 16, 'high', 22, 7, -1, 'hi', { light: 1, cancel: 1 }), q5: mv_('Cinder', 'lkickM', 10, 2, 18, 'mid', 26, 6, -5, 'lk', { light: 1, cancel: 1 }), q6: mv_('Backdraft', 'cupper', 16, 4, 27, 'mid', 50, 0, -14, 'up', { kd: 1, launch: [1.9, -11.5] }),
      w1: mv_('One-Two Blaze', 'straight', 12, 3, 19, 'mid', 46, 6, -7, 'md', { cancel: 1 }), w2: mv_('Comet Kick', 'roundhouse', 15, 4, 24, 'mid', 54, 0, -11, 'big', SPIN),
      e1: mv_('Burning Palm', 'rushpunch', 13, 3, 21, 'mid', 52, 0, -10, 'md', KD), r1: mv_('Wildfire Sweep', 'hkickM', 17, 3, 25, 'mid', 48, 0, -12, 'lk', KD),
      sig: mv_('Flare', 'superPose', 17, 4, 26, 'mid', 56, 5, -9, [-30, -200, 150, 190], { flare: 1, step: 0, hit: 15 }),
    },
  },
  grok: {
    chain: { sLP: { lp: 'q1' }, q1: { lp: 'q2', hp: 'q3' }, q2: { hk: 'q4', lk: 'q5' }, sLK: { hp: 'w1' }, sHP: { hp: 'w2' }, fLK: { hp: 'e1' }, cLP: { lp: 'r1' }, r1: { hp: 'r2' } },
    moves: {
      q1: mv_('Hot Take', 'straight', 8, 2, 15, 'high', 26, 7, 0, 'hi', { light: 1, cancel: 1 }), q2: mv_('Ratio', 'jab', 9, 2, 17, 'mid', 26, 7, -2, 'md', { light: 1, cancel: 1 }), q3: mv_('Haymaker', 'rushpunch', 15, 3, 23, 'mid', 66, 0, -10, 'md', WALL),
      q4: mv_('Spin Doctor', 'roundhouse', 15, 4, 23, 'mid', 54, 0, -10, 'big', SPIN), q5: mv_('Shin Breaker', 'sweep', 17, 3, 23, 'low', 38, 4, -13, 'lo', { crouch: 1 }),
      w1: mv_('Dirty Hook', 'straight', 12, 3, 19, 'mid', 54, 6, -6, 'md', { cancel: 1, ch: 'crumple' }), w2: mv_('Double Down', 'crush', 17, 3, 24, 'mid', 66, 0, -11, 'md', WALL),
      e1: mv_('Headbutt', 'headbutt', 12, 3, 20, 'high', 50, 7, -5, 'hi', { ch: 'launch' }), r1: mv_('Body Blow', 'cjab', 9, 2, 16, 'any', 24, 7, -3, [24, -100, 72, 30], { light: 1, crouch: 1, cancel: 1 }), r2: mv_('Upper Cut Off', 'cupper', 14, 4, 26, 'mid', 52, 0, -14, 'up', { kd: 1, launch: [1.9, -11.5] }),
      sig: mv_('Unfiltered', 'taunt', 10, 22, 8, 'none', 0, 0, 0, null, { wild: 1, step: 0 }),
    },
  },
  deepseek: {
    chain: { sLP: { hp: 'q1', lp: 'q4' }, q1: { hp: 'q2' }, q4: { hp: 'q5' }, sLK: { hp: 'w1' }, w1: { hk: 'w2' }, fLK: { hp: 'e1' }, cLP: { hp: 'r1' } },
    moves: {
      q1: mv_('Pressure', 'straight', 12, 3, 19, 'mid', 48, 6, -6, 'md', { cancel: 1 }), q2: mv_('Crush Depth', 'crush', 17, 3, 25, 'mid', 62, 0, -11, 'md', WALL), q4: mv_('Sounding', 'straight', 9, 2, 17, 'high', 26, 7, -1, 'hi', { light: 1, cancel: 1 }), q5: mv_('Undertow Palm', 'cupper', 17, 4, 27, 'mid', 52, 0, -14, 'up', { kd: 1, launch: [1.9, -11.5] }),
      w1: mv_('Tidal Fist', 'lunge', 14, 3, 21, 'mid', 52, 5, -8, 'md', {}), w2: mv_('Whirlpool', 'roundhouse', 17, 4, 25, 'mid', 56, 0, -11, 'big', SPIN),
      e1: mv_('Anchor', 'slam', 16, 3, 24, 'mid', 62, 0, -10, 'md', Object.assign({ ch: 'crumple' }, KD)), r1: mv_('Riptide', 'sweep', 18, 3, 25, 'low', 42, 4, -14, 'lo', { crouch: 1 }),
      sig: mv_('Trench Walk', 'grab', 24, 4, 26, 'mid', 72, 7, -7, 'big', { armor: [3, 26], step: 4.2, drag: 1, hit: 14 }),
    },
  },
  muse: {
    chain: { sLP: { lp: 'q1' }, q1: { hp: 'q2', lk: 'q3', lp: 'q4' }, q4: { hk: 'q5' }, sLK: { hp: 'w1' }, fLK: { hk: 'e1' }, sHP: { hk: 'w2' }, cLP: { hp: 'r1' } },
    moves: {
      q1: mv_('Bap', 'straight', 8, 2, 16, 'high', 24, 7, -1, 'hi', { light: 1, cancel: 1 }), q2: mv_('Belly Bump', 'bump', 14, 4, 22, 'mid', 60, 0, -9, 'big', WALL), q3: mv_('Toe Nibble', 'cshort', 17, 3, 23, 'low', 36, 4, -13, 'lo', { crouch: 1 }),
      q4: mv_('Boop', 'jab', 9, 2, 17, 'mid', 24, 6, -3, 'md', { light: 1, cancel: 1 }), q5: mv_('Tumble Dry', 'roundhouse', 16, 4, 24, 'mid', 48, 0, -10, 'big', SPIN),
      w1: mv_('Pillow Fight', 'straight', 13, 3, 20, 'mid', 52, 6, -6, 'md', { cancel: 1 }), w2: mv_('Seat Taken', 'hkick', 16, 4, 24, 'mid', 60, 0, -11, 'big', Object.assign({ turn: 1 }, WALL)),
      e1: mv_('Bounce House', 'hop', 15, 4, 26, 'mid', 48, 0, -14, 'up', { kd: 1, launch: [1.9, -11.5] }), r1: mv_('Spring Loaded', 'cupper', 16, 4, 26, 'mid', 50, 0, -13, 'up', { kd: 1, launch: [1.9, -11.5] }),
      sig: mv_('Squish', 'squish', 26, 5, 24, 'mid', 48, 0, -9, 'big', { squish: [2, 26], kd: 1, launch: [3, -10], step: 0, hit: 14 }),
    },
  },
};
// how each style bends the shared moves: reach, weight and speed. Longer or stronger is always slower or riskier
const STYLE_MOVES = {
  kungfu: { sLP: { name: 'Back-fist', dmg: 26 }, sHP: { name: 'One-Inch Punch' }, sLK: { name: 'Side Kick' }, sHK: { name: 'High Side Kick' }, cLK: { name: 'Ankle Kick' }, cHK: { name: 'Spinning Sweep' }, fHP: { name: 'Dragon Fist' }, fHK: { name: 'Spinning Hook Kick' }, fLK: { name: 'Entering Side Kick' }, bHP: { name: 'Double Palm' }, bHK: { name: 'Somersault Kick' }, cHP: { name: 'Rising Palm' } },
  boxing: { sLP: { box: [24, -152, 88, 24], dmg: 24 }, sHP: { name: 'Cross', box: [24, -150, 112, 32], dmg: 72 }, sLK: { name: 'Body Jab', su: 13, box: [20, -76, 106, 30] }, sHK: { name: 'Lead Hook', su: 18, box: [20, -182, 118, 40], dmg: 88 }, cLK: { name: 'Low Body Shot', su: 16, box: [24, -30, 94, 28] }, cHK: { su: 23, box: [24, -30, 124, 30] }, fHP: { name: 'Lunging Cross', dmg: 84 }, cHP: { name: 'Uppercut' }, fHK: { name: 'Spinning Back-fist' }, fLK: { name: 'Check Hook' }, bHP: { name: 'Haymaker' }, bHK: { name: 'Gazelle Punch' }, jHK: { name: 'Superman Punch' }, jLK: { name: 'Air Body Shot' }, throw: { name: 'Clinch Throw' }, wake: { name: 'Get-up Uppercut' } },
  sumo: { sLP: { name: 'Palm Thrust', su: 10, box: [24, -160, 94, 30], dmg: 30 }, sHP: { name: 'Double Palm', su: 16, dmg: 92, box: [30, -185, 94, 60] }, sLK: { name: 'Shiko Stomp', su: 15, lv: 'low', ob: -12, oh: 2, box: [20, -46, 104, 36], dmg: 40, cancel: 0 }, sHK: { name: 'Belly Charge', su: 18, dmg: 102, box: [16, -200, 112, 96], push: 12 }, cHP: { name: 'Double Lift', su: 15 }, cHK: { name: 'Tail Sweep', su: 23, box: [20, -34, 132, 34] }, bHP: { name: 'Mountain Slap', dmg: 116 }, throw: { name: 'Belt Throw', dmg: 136, range: 102 }, fHP: { name: 'Tachiai Charge' }, fHK: { name: 'Tail Whip' }, fLK: { name: 'Shoulder Check' }, bHK: { name: 'Leaping Lift' } },
  taekwondo: { sLP: { dmg: 24 }, sHP: { name: 'Snap Kick', dmg: 72 }, sLK: { name: 'Roundhouse', su: 11, box: [22, -150, 90, 32], dmg: 42 }, sHK: { name: 'Head Roundhouse', su: 16, box: [20, -185, 104, 50], dmg: 96 }, fLK: { name: 'Push Side Kick', su: 12 }, jHK: { box: [16, -80, 98, 46] }, cHP: { name: 'Vertical Kick' }, fHP: { name: 'Flying Side Kick' }, fHK: { name: 'Spinning Heel Kick' }, bHP: { name: 'Axe Kick' }, bHK: { name: 'Jumping Front Kick' } },
  capoeira: { sLP: { name: 'Galopante', dmg: 29 }, sHP: { name: 'Push Kick', dmg: 94, oh: 8 }, sHK: { name: 'Armada', lv: 'mid', home: 0, box: [20, -130, 100, 46], wall: 1, launch: [8, -5], dmg: 96, ob: -9 }, fHP: { name: 'Flying Headbutt', dmg: 102 }, bHP: { name: 'Aerial Cartwheel', su: 19, dmg: 112 }, throw: { dmg: 138 }, sLK: { name: 'Meia Lua' }, cHP: { name: 'Handstand Kick' }, cLK: { name: 'Floor Kick' }, cHK: { name: 'Rasteira' }, fHK: { name: 'Cartwheel Kick' }, fLK: { name: 'Flying Knee' }, bHK: { name: 'Macaco' }, wake: { name: 'Handspring Kick' } },
  plush: { sLP: { box: [20, -152, 70, 40], dmg: 28 }, sHP: { box: [10, -150, 88, 96], dmg: 82, push: 9 }, sHK: { lv: 'mid', box: [6, -150, 100, 96], turn: true, dmg: 90, home: 1 }, cHK: { box: [10, -48, 108, 48], turn: true }, jHK: { box: [4, -100, 90, 76], turn: true }, cHP: { box: [-10, -230, 78, 170] }, fHP: { box: [0, -165, 104, 110] }, bHK: { su: 15 } },
};
function moveList(d) { // every move a fighter has, for the move list, training and the automatic checks
  const k = KITS[d.id], out = {}; for (const n in NORMALS) out[n] = Object.assign({}, NORMALS[n], STYLE_MOVES[d.style || 'kungfu'][n], (d.normals || {})[n]); for (const n in k.moves) out[n] = Object.assign({}, k.moves[n]); return out;
}

// ---------- poses for the new moves: [wind-up, contact] in the same limb angles as the rest ----------
Object.assign(POSES, {
  lunge: [P({ lean: -8, head: 4, ba: [-50, 110], fa: [70, 150], fl: [60, -20], bl: [-20, -20] }), P({ lean: 36, head: -16, ba: [94, 92], fa: [-30, 90], fl: [66, 14], bl: [-58, -46] })],
  roundhouse: [P({ lean: -4, head: 2, fa: [80, 150], ba: [60, 150], fl: [60, -60], bl: [-8, -14] }), P({ lean: -34, head: 14, fl: [112, 108], bl: [-16, -6], fa: [-40, 20], ba: [60, 130] })],
  stepknee: [P({ lean: 4, fl: [78, -50], bl: [-20, -24], fa: [70, 150], ba: [30, 150] }), P({ lean: -12, head: 2, fl: [90, 84], bl: [-22, -18], fa: [20, 130], ba: [60, 150] })],
  crush: [P({ lean: -20, head: 10, ba: [-120, -60], fa: [80, 150], fl: [44, 0], bl: [-30, -24] }), P({ lean: 42, head: -20, ba: [104, 88], fa: [-20, 60], fl: [60, 8], bl: [-54, -44] })],
  hop: [P({ lean: 24, head: -6, fl: [70, -60], bl: [40, -80], fa: [40, 130], ba: [20, 130] }), P({ lean: -24, head: 8, fl: [120, 112], bl: [20, -60], fa: [30, 120], ba: [-50, 0], fit: 0, dy: -34 })],
  shove: [P({ lean: -6, fa: [60, 160], ba: [50, 160] }), P({ lean: 30, head: -12, fa: [94, 92], ba: [90, 90], fl: [52, 8], bl: [-46, -36] })],
  wakekick: [P({ lean: 50, head: -20, fl: [60, -60], bl: [40, -90], fa: [60, 40], ba: [30, 20] }), P({ lean: -30, head: 14, fl: [104, 100], bl: [10, -70], fa: [-20, 20], ba: [-50, -10] })],
  think: [P({ lean: -4, head: 10, fa: [40, 172], ba: [-16, 60], fl: [18, 0], bl: [-16, -8] }), P({ lean: 34, head: -14, fa: [96, 92], ba: [92, 90], fl: [58, 10], bl: [-50, -40] })],
  headbutt: [P({ lean: -26, head: -24, fa: [70, 120], ba: [60, 120], fl: [34, 0], bl: [-26, -20] }), P({ lean: 46, head: 24, fa: [80, 110], ba: [70, 110], fl: [56, 8], bl: [-44, -36] })],
  bump: [P({ lean: -24, head: -6, fa: [30, 90], ba: [20, 90], fl: [30, 0], bl: [-24, -14] }), P({ lean: -20, head: -10, fa: [-40, -10], ba: [-50, -20], fl: [60, 12], bl: [-44, -36], dx: 18 })],
  squish: [P({ lean: 30, head: 24, fa: [60, 150], ba: [50, 150], fl: [84, -20], bl: [30, -95] }), P({ lean: -14, head: -24, fa: [160, 170], ba: [150, 170], fl: [20, 0], bl: [-20, -6] })],
  crumple: P({ lean: 46, head: 40, fa: [30, 110], ba: [20, 100], fl: [64, -30], bl: [6, -90] }),
  splat: P({ lean: -16, head: -28, fa: [120, 130], ba: [-110, -120], fl: [26, 16], bl: [-30, -10], fit: 0 }),
  spun: P({ lean: 16, head: -20, fa: [100, 120], ba: [-80, -60], fl: [30, 10], bl: [-26, -40], fit: 0 }),
  hitGut: P({ lean: 46, head: 10, fa: [40, 60], ba: [30, 50], fl: [26, 10], bl: [-34, -30], dx: -8 }),
  hitHard: P({ lean: -38, head: -34, fa: [50, 90], ba: [-50, -10], fl: [34, 10], bl: [-38, -30], dx: -10 }),
  hitLeg: P({ lean: 26, head: -6, fa: [60, 80], ba: [-20, 30], fl: [50, -60], bl: [-18, -24] }),
  slip: P({ lean: 14, head: -6, fa: [50, 150], ba: [30, 160], fl: [34, -16], bl: [-10, -46] }),
  parry: P({ lean: 24, head: -4, fa: [60, 20], ba: [20, 150], fl: [70, -10], bl: [6, -80] }),
  run: P({ lean: 32, head: -18, fa: [60, 130], ba: [-50, 40], fl: [60, 0], bl: [-50, -60] }),
});
