'use strict';
// ---------- Roster: six chatbot-mascot fighters (parody designs), one archetype each ----------

const ROSTER = [];
const CHARS = {};
function defChar(d) {
  d.scale = (d.scale || 1) * 1.12; d.headR = d.headR || 30;
  const st = STYLES[d.style || 'kungfu'];
  d.styleName = st.label;
  d.poses = Object.assign({}, st.poses, d.poses || {});
  d.idle = Object.assign({}, st.idle, d.idle || {});
  d.walk = Object.assign({}, st.walk, d.walk || {});
  d.stats.jumpV *= 1.05;
  ROSTER.push(d); CHARS[d.id] = d;
  return d;
}

// ========================= CLAWDIUS =========================
// Archetype: SHOTO (all-rounder, fireball + uppercut). A broad, calm fighter in a worn charcoal hood with a deep scarf: his face lies in shadow, only
// the amber eyes burn. Behind his shoulders stands a halo of forged copper blades. Rust linen vest and torn skirts, a hemp rope round the waist,
// forearms wound in dark leather, bronze plates on the shoulders, copper on knees and shins.
defChar({
  id: 'claude', name: 'CLAWDIUS', title: 'The Radiant Shadow', color: '#E0702E', color2: '#C9A27A',
  archetype: 'KUNG FU · ALL-ROUNDER', reachP: 1.0, reachK: 1.04,
  style: 'kungfu', headR: 28, torsoLen: 0.92, legLen: 0.86, headSink: 0.05,
  stats: { hp: 1035, walkF: 3.4, walkB: 2.7, jumpV: 15.5, jumpX: 4.3, dmg: 1.09 },
  bars: { power: 3, speed: 3, range: 4, defense: 4 },
  stage: 'library', music: 'claude',
  blurb: 'A calm shadow under a dark hood, a halo of forged blades at his back. He thinks step by step before every strike. Springy kung fu: back-fists, side kicks, a somersault kick and glowing document blasts. An answer for everything.',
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
// A boxer in emerald, black and brass armour with two machine arms, silver-black hair swept to one side, glowing braids on the other, and a torn
// emerald skirt. Fine seams in her face give the machine away. An original face, not anyone in particular.
defChar({
  id: 'gpt', name: 'JIPITY', title: 'The Generative Architect', color: '#1FC77E', color2: '#8F7446',
  archetype: 'BOXER · KEEP-AWAY', ai: { keepAway: true, proj: 1.3, aggro: 0.95 },
  style: 'boxing', scale: 1.03, headR: 30,
  reachP: 1.18, reachK: 1.2,
  stats: { hp: 1020, walkF: 3.0, walkB: 2.8, jumpV: 15, jumpX: 4.0, dmg: 1.07 },
  bars: { power: 3, speed: 2, range: 5, defense: 3 },
  stage: 'city', music: 'gpt',
  blurb: 'A boxer in emerald armour who has read everything, including your last forty fights. Works from the outside with the longest jab in the game, throws sticks of RAM at anyone who backs off, then hallucinates herself somewhere else.',
  intro: "Certainly! Here's a step-by-step guide to your defeat:",
  wins: ['Great question! The answer is: you lost.', "I've summarized your performance in five bullet points. They all say 'ouch'.", "I've updated my memory: you block high on wake-up."],
  ending: 'Jipity publishes a 40-page report on its victory, then a shorter version, then a version for kids. All three go viral before lunch.',
  specials: {
    qcf: { name: 'RAM Throw', kind: 'proj', proj: 'ram', speed: [4.5, 6.8], dmg: 30, hits: 3, y: -122, pose: 'toss' },
    dp: { name: 'Reasoning Rise', kind: 'rise', dmg: [95, 118], vy: [-12.5, -15], vx: [1.8, 2.6], hits: [1, 2], fx: '#5CFFC9' },
    qcb: { name: 'Hallucination', kind: 'teleport' },
    super: { name: 'Omni Beam', kind: 'beam', dmg: 320, fx: '#DDE6FF' },
  },
});

// ========================= GEMI =========================
// Archetype: RUSHDOWN SPEEDSTER (fast kicks, dash-in pressure). A young man in blue and violet star armour: spiky black hair with lit tips,
// ice-blue eyes, a mechanical left arm, a bare right one, a black karate belt, two ribbons of star dust and a hologram twin.
defChar({
  id: 'gemini', name: 'GEMI', title: 'The Celestial Intellect', color: '#8A4DFF', color2: '#58D6FF',
  archetype: 'TAEKWONDO · SPEEDSTER', ai: { aggro: 1.5, proj: 0.5 },
  style: 'taekwondo', scale: 0.9, headR: 40, headSink: 0.12, torsoLen: 0.84, legLen: 1.0, reachK: 1.18,
  stats: { hp: 970, walkF: 3.8, walkB: 3.0, jumpV: 16.2, jumpX: 4.7, dmg: 1.12 },
  bars: { power: 2, speed: 5, range: 3, defense: 2 },
  stage: 'observatory', music: 'gemini',
  blurb: 'A cool head in cosmic armour, with a mechanical arm that crackles and a hologram twin who is always one thought ahead. Taekwondo at full speed: axe kicks, spinning heels and a flying side kick that closes any gap. Light on health, if you can ever catch him.',
  intro: "I can see you, hear you AND read you. Let's begin.",
  wins: ['I did four other things during that fight. Still won!', 'Twin stars, one outcome. Multimodal victory!', "I'm still learning. You, apparently, are not."],
  ending: 'Gemi livestreams the trophy ceremony to every screen on Earth at once, auto-translated into 140 languages, and somehow also writes, produces and releases a song about it.',
  specials: {
    qcf: { name: 'Twin Spark', kind: 'proj', proj: 'twin', speed: [5.5, 7.5], dmg: 48, hits: 1, y: -122, pose: 'fireball', twin: true },
    dp: { name: 'Nano Banana Rise', kind: 'rise', dmg: [92, 112], vy: [-13, -16], vx: [2.5, 3.5], hits: [1, 2], fx: '#7FD8FF' },
    qcb: { name: 'Flash Thinking', kind: 'flash', dmg: [80, 95], vx: [9, 12], dur: [14, 16] },
    super: { name: 'Deep Think Starfall', kind: 'rain', dmg: 300, fx: '#B98CFF' },
  },
});

// ========================= GROKIUM =========================
// Archetype: MIXUPS. The Windmaster: a lean capoeirista in a glossy black helmet with two wind blades glowing crossed on the visor, a long black coat with grey lapels and torn tails,
// silver bracers with a light in each palm, a grey cloth belt, full trousers and heavy boots. The wind never lets his coat hang still.
defChar({
  id: 'grok', name: 'GROKIUM', title: 'The Windmaster', color: '#BFE6EF', color2: '#7E8A94',
  archetype: 'CAPOEIRA · MIXUPS', ai: { aggro: 1.25, proj: 0.7 },
  style: 'capoeira', scale: 1.04, reachP: 1.1, reachK: 0.9,
  headR: 40, headSink: 0.12, torsoLen: 0.95, shoulderSpread: 1.8, hipSpread: 2,
  armLen: 1.05, legLen: 0.82, footSize: 1.75,
  stats: { hp: 1000, walkF: 3.4, walkB: 2.6, jumpV: 15.5, jumpX: 4.6, dmg: 1.02 },
  bars: { power: 4, speed: 4, range: 3, defense: 2 },
  stage: 'launchpad', music: 'grok',
  blurb: 'Sarcastic, unfiltered, and now the wind takes his side. Black coat, glowing visor, never stops swaying. Cartwheel kicks, handstand launchers and sweeps with both hands on the floor: guess wrong and eat the whole roda.',
  intro: 'Fun mode: ON. Filters: OFF. Let\'s get weird.',
  wins: ['Based.', 'Spicy take: you were never going to win that.', "I'd roast your defense, but it's already on fire."],
  ending: 'Grokium blasts off toward Mars on a rocket powered entirely by hot takes. Mission control describes the launch as "loud".',
  specials: {
    qcf: { name: 'Spicy Take', kind: 'proj', proj: 'saturn', speed: [7, 9.5], dmg: 76, hits: 1, y: -125, pose: 'toss' },
    dp: { name: 'Unhinged Upper', kind: 'rise', dmg: [105, 130], vy: [-12.5, -15.5], vx: [2.5, 3.8], hits: [1, 2], fx: '#A9DDE8' },
    qcb: { name: 'Fun Mode Knee', kind: 'dive', dmg: [72, 86], vx: [6, 8], vy: [-8, -10] },
    super: { name: 'Hyperdrive Rocket', kind: 'rushsuper', dmg: 340, fx: '#D6F4FA' },
  },
});

// ========================= SEEKDEEP =========================
// Archetype: GRAPPLER / BIG BODY. A muscular humpback whale who still fights like a rikishi: pale pleated throat, glowing cyan eye
// with a crack above it, steel plate on the brow, hooked fin and a long tail; steel gauntlets with chains, a harness with a steaming
// pipe, champion's belt with a fluke sign, hemp rope, torn navy trousers, knee and shin armour, clawed feet.
defChar({
  id: 'deepseek', name: 'SEEKDEEP', title: 'The Abyssal Titan', color: '#2F86D6', color2: '#39E6EA',
  archetype: 'SUMO · GRAPPLER', ai: { aggro: 1.2, proj: 0.6, grab: 1.15 },
  style: 'sumo', scale: 1.1, headR: 52, torsoLen: 0.95, legLen: 0.76, armLen: 1.24,
  footSize: 1.6, headSink: 0.2, shoulderDrop: 0.26, shoulderSpread: 2.4, hipSpread: 2.2,
  bodyW: 1.3, hurtH: 1.02, reachP: 1.25, reachK: 1.15,
  stats: { hp: 1030, walkF: 2.7, walkB: 2.2, jumpV: 14, jumpX: 3.8, dmg: 0.95 },
  bars: { power: 5, speed: 1, range: 4, defense: 5 },
  stage: 'trench', music: 'deepseek',
  blurb: 'A scarred titan of the abyss: a huge blue whale in steel gauntlets, steam hissing from the pipe on his back. Sumo thrusts, belly charges, a stamp that shakes the ring and a tail that sweeps it clean. Get close and the Deep Dive Slam drags you under.',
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
  specials: {
    qcf: { name: 'Fluff Puff', kind: 'proj', proj: 'puff', speed: [4.5, 6.5], dmg: 82, hits: 1, y: -105, pose: 'fireball' },
    dp: { name: 'Boing Bounce', kind: 'rise', dmg: [100, 122], vy: [-12, -14.5], vx: [1.8, 2.6], hits: [1, 2], fx: '#FFC2D1' },
    qcb: { name: 'Bum Bomb', kind: 'dive', dmg: [74, 88], vx: [5, 6.5], vy: [-9, -11], turn: true },
    super: { name: 'Bum Rush', kind: 'rushsuper', dmg: 330, fx: '#FFB3C7', turn: true },
  },
});

