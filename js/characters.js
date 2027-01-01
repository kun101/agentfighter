'use strict';
// ---------- Roster: six chatbot-mascot fighters (parody designs), one archetype each ----------

const ROSTER = [];
const CHARS = {};
function defChar(d) {
  d.scale = (d.scale || 1) * 1.12; d.headR = d.headR || 30;
  const st = STYLES[d.style || 'karate'];
  d.styleName = st.label;
  d.poses = Object.assign({}, st.poses, d.poses || {});
  d.idle = Object.assign({}, st.idle, d.idle || {});
  d.walk = Object.assign({}, st.walk, d.walk || {});
  d.stats.jumpV *= 1.05;
  ROSTER.push(d); CHARS[d.id] = d;
  return d;
}

// ========================= CLAWDIUS =========================
// Archetype: SHOTO (all-rounder, fireball + uppercut). A calm hooded mystic: a great orange asterisk halo behind a
// cream pointed hood, a black face void with glowing eyes, orange scarf, cream capelet and long coat tails with
// orange triangle trim, a dark inner robe, gold bead belt and tassel, charcoal gloves, cream shin wraps.
defChar({
  id: 'claude', name: 'CLAWDIUS', title: 'The Thoughtful Spark', color: '#F07B2E', color2: '#F2E4CF',
  archetype: 'SHOTO · ALL-ROUNDER', reachP: 1.0, reachK: 1.04,
  style: 'karate', headR: 28, torsoLen: 0.92, legLen: 0.86, headSink: 0.05,
  stats: { hp: 1035, walkF: 3.4, walkB: 2.7, jumpV: 15.5, jumpX: 4.3, dmg: 1.09 },
  poses: {
    // calm, open hands low and turned up, knees soft
    stance: P({ lean: 6, head: -4, fa: [44, 100], ba: [30, 112], fl: [32, -6], bl: [-28, -18] }),
    taunt: P({ lean: 0, head: -8, fa: [74, 120], ba: [66, 124], fl: [18, 0], bl: [-16, -8] }),
    win: P({ lean: 0, head: -6, fa: [80, 128], ba: [70, 132], fl: [14, 0], bl: [-14, 0] }),
  },
  bars: { power: 3, speed: 3, range: 4, defense: 4 },
  stage: 'library', music: 'claude',
  blurb: 'A calm, hooded mystic who thinks step by step before every strike. The textbook all-rounder: glowing document blasts for range, an uppercut for jumpers, an answer for everything.',
  intro: "Before we begin, let me think this through... Okay. Ready.",
  wins: ["I'd be happy to help you up. Shall we talk about what went wrong?", 'I considered several approaches. That one seemed most helpful.', 'Thank you for the thoughtful match. Your guard has a few gaps worth reflecting on.'],
  ending: 'Clawdius spends the evening writing a long, gentle post-match analysis for every opponent, complete with citations. Nobody asked. Everybody read it.',
  specials: {
    qcf: { name: 'Artifact Blast', kind: 'proj', proj: 'artifact', speed: [6, 9], dmg: 85, hits: 1, y: -120, pose: 'fireball' },
    dp: { name: 'Constitutional Uppercut', kind: 'rise', dmg: [100, 125], vy: [-12, -15.5], vx: [2.2, 3.2], hits: [1, 2], fx: '#FFB08A' },
    qcb: { name: 'Long Context Kick', kind: 'spin', dmg: [38, 36], hits: [2, 3], vx: [4.6, 6], dur: [22, 30] },
    super: { name: 'Magnum Opus', kind: 'rushsuper', dmg: 330, fx: '#FF9A6B' },
  },
});

// ========================= JIPITY =========================
// Archetype: ZONER (keeps you out with long pokes and projectiles, teleports away).
// A sleepy little know-it-all: a soft, glossy yellow gumdrop-triangle wearing round black glasses and a bow tie,
// with stubby arms in white gloves and short legs in black shoes. The face lives on the body itself.
defChar({
  id: 'gpt', name: 'JIPITY', title: 'The Know-It-All', color: '#FFD21F', color2: '#141416',
  archetype: 'ZONER · KEEP-AWAY', ai: { keepAway: true, proj: 1.3, aggro: 0.95 },
  style: 'zoner', scale: 1.14, torsoLen: 1.9, legLen: 0.72, armLen: 0.82,
  headR: 24, footSize: 2.1, shoulderDrop: 0.6, shoulderSpread: 6.6, hipSpread: 4.8, bodyBottom: 13,
  // keep the zoner's long reach: hitboxes are unchanged even though the arms and legs are now stubby
  reachP: 1.18, reachK: 1.2,
  stats: { hp: 1020, walkF: 3.0, walkB: 2.8, jumpV: 15, jumpX: 4.0, dmg: 1.07 },
  poses: {
    // boxer's guard: lead fist up in front of the body, rear fist low
    stance: P({ lean: 2, head: -6, fa: [40, 104], ba: [-84, -30], fl: [20, -4], bl: [-16, -8] }),
    taunt: P({ lean: 0, head: -10, fa: [70, 182], ba: [-24, 30], fl: [16, -2], bl: [-12, -6] }),
    win: P({ lean: -4, head: -12, fa: [52, -88], ba: [44, -80], fl: [14, 0], bl: [-14, 0] }),
  },
  bars: { power: 3, speed: 2, range: 5, defense: 3 },
  stage: 'city', music: 'gpt',
  blurb: 'A sleepy, fuzzy yellow know-it-all in round glasses, a bow tie and fresh sneakers. It knows everything (it says). Keeps you at arm\'s length with token streams and endless pokes, then hallucinates itself somewhere else.',
  intro: "Certainly! Here's a step-by-step guide to your defeat:",
  wins: ['Great question! The answer is: you lost.', "I've summarized your performance in five bullet points. They all say 'ouch'.", "I've updated my memory: you block high on wake-up."],
  ending: 'Jipity publishes a 40-page report on its victory, then a shorter version, then a version for kids. All three go viral before lunch.',
  specials: {
    qcf: { name: 'Token Stream', kind: 'proj', proj: 'tokens', speed: [4.5, 6.8], dmg: 30, hits: 3, y: -122, pose: 'fireball' },
    dp: { name: 'Reasoning Rise', kind: 'rise', dmg: [95, 118], vy: [-12.5, -15], vx: [1.8, 2.6], hits: [1, 2], fx: '#FFE45C' },
    qcb: { name: 'Hallucination', kind: 'teleport' },
    super: { name: 'Omni Beam', kind: 'beam', dmg: 320, fx: '#DDE6FF' },
  },
});

// ========================= GEMI =========================
// Archetype: RUSHDOWN SPEEDSTER (fast kicks, dash-in pressure). A powerhouse with a head of multicoloured fire and a star on his chest:
// glowing slanted eyes, white & gold gi with a trailing scarf, purple gloves, baggy purple pants, white tabards.
defChar({
  id: 'gemini', name: 'GEMI', title: 'The Twin Star', color: '#8A4DFF', color2: '#FFD92E',
  archetype: 'RUSHDOWN · SPEEDSTER', ai: { aggro: 1.5, proj: 0.5 },
  style: 'taekwondo', scale: 0.9, headR: 40, headSink: 0.12, torsoLen: 0.84, legLen: 1.0, reachK: 1.18,
  stats: { hp: 970, walkF: 3.8, walkB: 3.0, jumpV: 16.2, jumpX: 4.7, dmg: 1.12 },
  poses: {
    // low, coiled guard: front claw up, rear fist loaded at the hip
    stance: P({ lean: 9, head: 2, fa: [64, 128], ba: [-34, 112], fl: [44, 0], bl: [-40, -22] }),
    taunt: P({ lean: -4, head: -10, fa: [168, 176], ba: [20, 100], fl: [30, 0], bl: [-28, -14] }),
    win: P({ lean: -8, head: -14, fa: [160, 172], ba: [150, 166], fl: [34, 10], bl: [-20, -70] }),
  },
  bars: { power: 2, speed: 5, range: 3, defense: 2 },
  stage: 'observatory', music: 'gemini',
  blurb: 'A living blaze with a star burning on his chest. Fastest walk in the game, long whip-fast kicks, and a dash kick that closes any gap. Light on health, if you can ever catch him.',
  intro: "I can see you, hear you AND read you. Let's begin.",
  wins: ['I did four other things during that fight. Still won!', 'Twin stars, one outcome. Multimodal victory!', "I'm still learning. You, apparently, are not."],
  ending: 'Gemi livestreams the trophy ceremony to every screen on Earth at once, auto-translated into 140 languages, and somehow also writes, produces and releases a song about it.',
  specials: {
    qcf: { name: 'Twin Spark', kind: 'proj', proj: 'twin', speed: [5.5, 7.5], dmg: 48, hits: 1, y: -122, pose: 'fireball', twin: true },
    dp: { name: 'Nano Banana Rise', kind: 'rise', dmg: [92, 112], vy: [-13, -16], vx: [2.5, 3.5], hits: [1, 2], fx: '#FFE432' },
    qcb: { name: 'Flash Thinking', kind: 'flash', dmg: [80, 95], vx: [9, 12], dur: [14, 16] },
    super: { name: 'Deep Think Starfall', kind: 'rain', dmg: 300, fx: '#B98CFF' },
  },
});

// ========================= GROKIUM =========================
defChar({
  id: 'grok', name: 'GROKIUM', title: 'The Unfiltered', color: '#A8E02E', color2: '#A98BFF',
  archetype: 'BRAWLER · MIXUPS', ai: { aggro: 1.25, proj: 0.7 },
  style: 'brawler', scale: 1.04, reachP: 1.1, reachK: 0.9,
  headR: 40, headSink: 0.12, torsoLen: 0.95, shoulderSpread: 1.8, hipSpread: 2,
  armLen: 1.05, legLen: 0.82, footSize: 1.75,
  stats: { hp: 1000, walkF: 3.4, walkB: 2.6, jumpV: 15.5, jumpX: 4.6, dmg: 1.02 },
  poses: {
    // fists-up street guard, wide base
    stance: P({ lean: 10, head: -6, fa: [64, 156], ba: [14, 100], fl: [44, -6], bl: [-44, -20] }),
    taunt: P({ lean: 6, head: 10, fa: [44, 112], ba: [34, 104], fl: [30, 0], bl: [-28, -14] }),
    win: P({ lean: -12, head: -8, fa: [52, -88], ba: [44, -80], fl: [24, 0], bl: [-24, -8] }),
  },
  bars: { power: 4, speed: 4, range: 3, defense: 2 },
  stage: 'launchpad', music: 'grok',
  blurb: 'A sarcastic, unfiltered street ninja with a head like a black hole. Loose-armed haymakers, a big boot, and a flying knee that hits overhead: guess wrong and eat the whole combo.',
  intro: 'Fun mode: ON. Filters: OFF. Let\'s get weird.',
  wins: ['Based.', 'Spicy take: you were never going to win that.', "I'd roast your defense, but it's already on fire."],
  ending: 'Grokium blasts off toward Mars on a rocket powered entirely by hot takes. Mission control describes the launch as "loud".',
  specials: {
    qcf: { name: 'Spicy Take', kind: 'proj', proj: 'saturn', speed: [7, 9.5], dmg: 76, hits: 1, y: -125, pose: 'toss' },
    dp: { name: 'Unhinged Upper', kind: 'rise', dmg: [105, 130], vy: [-12.5, -15.5], vx: [2.5, 3.8], hits: [1, 2], fx: '#A98BFF' },
    qcb: { name: 'Fun Mode Knee', kind: 'dive', dmg: [72, 86], vx: [6, 8], vy: [-8, -10] },
    super: { name: 'Hyperdrive Rocket', kind: 'rushsuper', dmg: 340, fx: '#B9A6FF' },
  },
});

// ========================= SEEKDEEP =========================
// Archetype: GRAPPLER / BIG BODY. A chunky blue whale karateka: big whale head with a white grooved jaw, a navy
// mouth band and a forward-hooked dorsal fin; tail flukes; a battle-torn white gi with a purple belt, red boxing
// gloves, thick blue arms and big bare blue feet.
defChar({
  id: 'deepseek', name: 'SEEKDEEP', title: 'The Leviathan', color: '#4D6BFE', color2: '#7B3FD6',
  archetype: 'GRAPPLER · BIG BODY', ai: { aggro: 1.2, proj: 0.6, grab: 1.15 },
  style: 'whale', scale: 1.1, headR: 52, torsoLen: 0.95, legLen: 0.76, armLen: 1.24,
  footSize: 1.6, headSink: 0.2, shoulderDrop: 0.26, shoulderSpread: 2.4, hipSpread: 2.2,
  bodyW: 1.3, hurtH: 1.02, reachP: 1.25, reachK: 1.15,
  stats: { hp: 1030, walkF: 2.7, walkB: 2.2, jumpV: 14, jumpX: 3.8, dmg: 0.95 },
  bars: { power: 5, speed: 1, range: 4, defense: 5 },
  stage: 'trench', music: 'deepseek',
  blurb: 'A huge blue whale in a battle-torn gi, risen from the abyss. Slow to start, impossible to move, and anything that gets close gets dragged under by the Deep Dive Slam.',
  intro: '...The deep is patient. Bow, then begin.',
  wins: ['Trained on a fraction of your budget. Still enough.', '...The deep was patient. So was I.', 'Open weights. Heavy hands. You lost.'],
  ending: 'SeekDeep sinks back into the trench and open-sources the secrets of the abyss. By morning the whole world is diving for them, and the markets briefly panic.',
  specials: {
    qcf: { name: 'Abyssal Spout', kind: 'proj', proj: 'whale', speed: [4.5, 6.5], dmg: 90, hits: 1, y: -105, pose: 'fireball' },
    dp: { name: 'Breach', kind: 'rise', dmg: [115, 140], vy: [-11, -13.5], vx: [1.5, 2.2], hits: [1, 2], fx: '#5CF0FF' },
    qcb: { name: 'Deep Dive Slam', kind: 'cmdgrab', dmg: [118, 136], range: [100, 86] },
    super: { name: 'Abyss Tsunami', kind: 'tsunami', dmg: 330, fx: '#5CF0FF' },
  },
});

// ========================= MUSIE =========================
defChar({
  id: 'muse', name: 'MUSIE', title: 'The Cuddly Colossus', color: '#FFA99B', color2: '#6A3BE0',
  style: 'plush', archetype: 'UNORTHODOX · BIG BODY', turnSuper: true,
  scale: 1.04, headR: 33, torsoShape: 'blob', torsoLen: 1.45,
  legLen: 0.34, armLen: 0.66, footSize: 1.5,
  headSink: 0.92, shoulderDrop: 0.5, shoulderSpread: 9.5, hipSpread: 3.6,
  bodyW: 1.28, hurtH: 0.92, reachP: 1.0, reachK: 0.95,
  stats: { hp: 1070, walkF: 3.1, walkB: 2.4, jumpV: 14.8, jumpX: 4.0, dmg: 1.06 },
  bars: { power: 4, speed: 2, range: 2, defense: 5 },
  stage: 'plaza', music: 'muse',
  blurb: 'A huge, impossibly soft plush who hugs first and asks questions never. Paw bops up close, but its real weapon is its fluffy bum: bumps, bounces, slides and a cannonball Bum Bomb.',
  intro: 'Hiii! Can I have a hug? ...Too late!',
  wins: ['Aww, you look sleepy. Sweet dreams!', 'Fluff is undefeated. Fluff is eternal.', 'Hugged to victory. That one totally counts!'],
  ending: 'Musie tours every plaza on the planet, handing out hugs to anyone who stands still long enough. Global stress levels drop by forty percent. Nobody can explain it.',
  poses: {
    // paws up, ready to bop
    stance: P({ lean: 3, head: 0, fa: [46, 82], ba: [-24, 20], fl: [11, 0], bl: [-11, 0] }),
    taunt: P({ lean: -4, head: -8, fa: [160, 172], ba: [24, 40], fl: [14, 0], bl: [-14, 0] }),
    win: P({ lean: -6, head: -10, fa: [165, 172], ba: [150, 170], fl: [14, 0], bl: [-14, 0] }),
  },
  specials: {
    qcf: { name: 'Fluff Puff', kind: 'proj', proj: 'puff', speed: [4.5, 6.5], dmg: 82, hits: 1, y: -105, pose: 'fireball' },
    dp: { name: 'Boing Bounce', kind: 'rise', dmg: [100, 122], vy: [-12, -14.5], vx: [1.8, 2.6], hits: [1, 2], fx: '#FFC2D1' },
    qcb: { name: 'Bum Bomb', kind: 'dive', dmg: [74, 88], vx: [5, 6.5], vy: [-9, -11], turn: true },
    super: { name: 'Bum Rush', kind: 'rushsuper', dmg: 330, fx: '#FFB3C7', turn: true },
  },
});

