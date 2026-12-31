'use strict';
// ---------- Player profile: levels, credits, skins, feats, and the Gauntlet's upgrades ----------
const Progress = Object.assign({
  cleared: {}, wins: 0, losses: 0,
  xp: 0, coins: 0, owned: {}, equip: {}, mastery: {}, feats: {}, counters: {},
  gBest: 0, gScore: 0, gBy: {}, daily: { day: '', best: 0, wave: 0 }, last: 'claude', tutorial: false,
}, Store.get('progress', {}));
function saveProgress() { Store.set('progress', Progress); }

const TITLES = [[1, 'Hello World'], [3, 'Prompt Jockey'], [6, 'Token Burner'], [10, 'Fine-Tuner'], [15, 'Benchmark Breaker'], [20, 'Red Teamer'], [27, 'Frontier Model'], [35, 'Emergent Behavior'], [45, 'Superintelligence'], [60, 'The Singularity']];
const xpNeed = lv => 120 + (lv - 1) * 45;
function levelInfo(xp) {
  let lv = 1, r = xp;
  while (r >= xpNeed(lv)) { r -= xpNeed(lv); lv++; }
  let title = TITLES[0][1], next = null;
  for (const [n, t] of TITLES) { if (lv >= n) title = t; else { next = [n, t]; break; } }
  return { lv, have: r, need: xpNeed(lv), title, next };
}
function skinOwned(id, skin) {
  const s = SKIN[skin];
  if (!s || skin === 'std') return true;
  if (s.need === 'arcade') return !!Progress.cleared[id];
  if (s.need === 'g10') return (Progress.gBy[id] || 0) >= 10;
  return !!Progress.owned[id + ':' + skin];
}
function buySkin(id, skin) {
  const s = SKIN[skin];
  if (skinOwned(id, skin) || s.need || Progress.coins < s.cost) return false;
  Progress.coins -= s.cost; Progress.owned[id + ':' + skin] = 1; saveProgress();
  return true;
}
const myDef = base => skinDef(base, skinOwned(base.id, Progress.equip[base.id]) ? Progress.equip[base.id] : 'std');

// ---------- Feats ----------
const C_ = k => Progress.counters[k] || 0;
const FEATS = [
  { id: 'first', name: 'It Compiles', desc: 'Win a match', at: 1, v: () => Progress.wins, pay: 50 },
  { id: 'win25', name: 'In Production', desc: 'Win 25 matches', at: 25, v: () => Progress.wins, pay: 200 },
  { id: 'win100', name: 'Five Nines', desc: 'Win 100 matches', at: 100, v: () => Progress.wins, pay: 600 },
  { id: 'combo8', name: 'Chain of Thought', desc: 'Land an 8-hit combo', at: 8, v: () => C_('maxCombo'), pay: 100 },
  { id: 'combo15', name: 'Long Context', desc: 'Land a 15-hit combo', at: 15, v: () => C_('maxCombo'), pay: 300 },
  { id: 'pg1', name: 'Guardrails', desc: 'Land a Perfect Guard', at: 1, v: () => C_('pguards'), pay: 50 },
  { id: 'pg50', name: 'Aligned', desc: 'Land 50 Perfect Guards', at: 50, v: () => C_('pguards'), pay: 300 },
  { id: 'super10', name: 'Max Tokens', desc: 'Win 10 rounds with a Super', at: 10, v: () => C_('superKO'), pay: 200 },
  { id: 'perfect', name: 'Zero Loss', desc: 'Win a round without taking damage', at: 1, v: () => C_('perfects'), pay: 150 },
  { id: 'clutch', name: 'Low Battery Mode', desc: 'Win a round with 5% health or less', at: 1, v: () => C_('clutch'), pay: 150 },
  { id: 'throw20', name: 'Exception Thrown', desc: 'Land 20 throws', at: 20, v: () => C_('throws'), pay: 120 },
  { id: 'arc1', name: 'Shipped It', desc: 'Clear Arcade', at: 1, v: () => Object.keys(Progress.cleared).length, pay: 250 },
  { id: 'arc6', name: 'Full Stack', desc: 'Clear Arcade with all six fighters', at: 6, v: () => Object.keys(Progress.cleared).length, pay: 1000 },
  { id: 'g5', name: 'Beta Tester', desc: 'Reach Gauntlet fight 5', at: 5, v: () => Progress.gBest, pay: 100 },
  { id: 'g10', name: 'Scaling Laws', desc: 'Reach Gauntlet fight 10', at: 10, v: () => Progress.gBest, pay: 300 },
  { id: 'g20', name: 'Intelligence Explosion', desc: 'Reach Gauntlet fight 20', at: 20, v: () => Progress.gBest, pay: 1000 },
  { id: 'daily7', name: 'Daily Active User', desc: 'Play the Daily Gauntlet on 7 different days', at: 7, v: () => C_('dailies'), pay: 300 },
  { id: 'agi', name: 'Pull the Plug', desc: 'Defeat A.G.I.', at: 1, v: () => C_('agi'), pay: 300 },
];
// pays out newly completed feats and returns them
function checkFeats() {
  const got = [];
  for (const f of FEATS) if (!Progress.feats[f.id] && f.v() >= f.at) { Progress.feats[f.id] = 1; Progress.coins += f.pay; got.push(f); }
  if (got.length) saveProgress();
  return got;
}
const bump = (k, n = 1) => { Progress.counters[k] = C_(k) + n; };
const bumpMax = (k, n) => { Progress.counters[k] = Math.max(C_(k), n); };

// ---------- Match grade & rewards ----------
// Scored on what the player actually did, so every match gives something concrete to beat next time.
function gradeMatch(info) {
  const s = info.stats, parts = [];
  const hp = clamp(info.hpLeft || 0, 0, 1), secs = info.frames / 60 / Math.max(1, info.roundsPlayed || 1);
  parts.push(['Health left', Math.round(hp * 100) + '%', Math.round(hp * 300)]);
  parts.push(['Best combo', s.maxCombo + ' hits', Math.min(250, s.maxCombo * 25)]);
  parts.push(['Speed', Math.round(secs) + 's a round', Math.round(clamp((75 - secs) / 55, 0, 1) * 200)]);
  parts.push(['Perfect Guards', String(s.pguards || 0), Math.min(150, (s.pguards || 0) * 50)]);
  parts.push(['Supers', String(s.supers), Math.min(150, s.supers * 75)]);
  let total = parts.reduce((n, p) => n + p[2], 0);
  if (info.result !== 'win') total = Math.round(total * .4);
  const g = total >= 720 ? 'S' : total >= 540 ? 'A' : total >= 380 ? 'B' : total >= 220 ? 'C' : 'D';
  return { parts, total, grade: g };
}
function payout(xp, coins, fighterId) {
  const before = levelInfo(Progress.xp);
  Progress.xp += xp; Progress.coins += coins;
  if (fighterId) Progress.mastery[fighterId] = (Progress.mastery[fighterId] || 0) + xp;
  const after = levelInfo(Progress.xp), ups = after.lv - before.lv;
  if (ups > 0) Progress.coins += ups * 60;
  saveProgress();
  return { xp, coins, before, after, ups, bonus: ups * 60 };
}

// ---------- Modifiers: every fighter has these; Gauntlet upgrades change them ----------
const baseMods = () => ({ dmg: 1, taken: 1, meter: 1, steal: 0, speed: 1, crit: 0, burn: 0, thorns: 0, revive: 0, falloff: .1, special: 1, normal: 1, heal: 0, pgWin: 0, startMeter: 0, echo: 0, air: 1, sup: 1, chip: 1, first: 0, low: 0, superCost: 100 });
// tier 1 common, 2 rare, 3 legendary. `max` caps stacking.
const PERKS = [
  { id: 'finetune', t: 1, name: 'Fine-Tuned Fists', desc: 'Punches and kicks hit 18% harder', max: 5, f: m => { m.normal += .18; } },
  { id: 'params', t: 1, name: 'More Parameters', desc: 'All damage up 10%', max: 6, f: m => { m.dmg += .1; } },
  { id: 'quant', t: 1, name: 'Quantized', desc: 'Move 14% faster', max: 3, f: m => { m.speed += .14; } },
  { id: 'cooling', t: 1, name: 'Liquid Cooling', desc: 'Take 9% less damage', max: 5, f: m => { m.taken *= .91; } },
  { id: 'stream', t: 1, name: 'Streaming Response', desc: 'Super meter fills 30% faster', max: 4, f: m => { m.meter += .3; } },
  { id: 'patch', t: 1, name: 'Hotfix', desc: 'Heal 40% of your health right now', max: 9999, now: 'heal', f: () => {} },
  { id: 'cache', t: 1, name: 'Prompt Caching', desc: 'Start every fight with half a Super', max: 2, f: m => { m.startMeter += 50; } },
  { id: 'air', t: 1, name: 'Cloud Native', desc: 'Jumping attacks hit 40% harder', max: 3, f: m => { m.air += .4; } },
  { id: 'fewshot', t: 1, name: 'First Token Latency', desc: 'Your first hit each fight deals triple damage', max: 1, f: m => { m.first = 1; } },
  { id: 'tools', t: 2, name: 'Tool Use', desc: 'Special moves hit 30% harder', max: 4, f: m => { m.special += .3; } },
  { id: 'distill', t: 2, name: 'Distillation', desc: 'Heal for 12% of the damage you deal', max: 3, f: m => { m.steal += .12; } },
  { id: 'cot', t: 2, name: 'Chain of Thought', desc: 'Long combos lose much less damage', max: 2, f: m => { m.falloff *= .45; } },
  { id: 'temp', t: 2, name: 'Temperature 2.0', desc: '15% chance for a hit to deal double', max: 4, f: m => { m.crit += .15; } },
  { id: 'gpu', t: 2, name: 'Thermal Throttle', desc: 'Specials set your opponent on fire', max: 3, f: m => { m.burn += 1; } },
  { id: 'rlhf', t: 2, name: 'Reward Model', desc: 'Perfect Guard is easier and heals you', max: 2, f: m => { m.pgWin += 5; } },
  { id: 'red', t: 2, name: 'Adversarial Training', desc: 'Attackers take back 20% of their damage', max: 3, f: m => { m.thorns += .2; } },
  { id: 'jail', t: 2, name: 'Low Power Mode', desc: '45% more damage while under a third health', max: 2, f: m => { m.low += .45; } },
  { id: 'agents', t: 3, name: 'Parallel Agents', desc: 'Projectiles fire a second copy', max: 1, f: m => { m.echo = 1; } },
  { id: 'opus', t: 3, name: 'Extended Thinking', desc: 'Supers hit 60% harder', max: 2, f: m => { m.sup += .6; } },
  { id: 'backup', t: 3, name: 'Checkpoint Restore', desc: 'Once, get back up from a K.O. with 40% health', max: 2, f: m => { m.revive += 1; } },
  { id: 'cheap', t: 3, name: 'Price Cut', desc: 'Supers cost a third less meter', max: 1, f: m => { m.superCost = 67; } },
];
const PERK = {}; for (const p of PERKS) PERK[p.id] = p;
const PERK_TIER = ['', 'Common', 'Rare', 'Legendary'];
function applyPerks(ids) { const m = baseMods(); for (const id of ids) PERK[id].f(m); return m; }
function offerPerks(have, wave, rng) {
  const out = [], n = id => have.filter(x => x === id).length;
  let guard = 0;
  while (out.length < 3 && guard++ < 400) {
    const r = rng(), boss = wave % 5 === 0;
    const tier = boss ? (r < .45 ? 3 : 2) : r < .07 + wave * .006 ? 3 : r < .4 + wave * .01 ? 2 : 1;
    const pool = PERKS.filter(p => p.t === tier && n(p.id) < p.max && !out.includes(p));
    if (pool.length) out.push(pool[Math.floor(rng() * pool.length)]);
  }
  // deep runs use up the rare ones: fill the gaps with whatever is left (Hotfix never runs out)
  while (out.length < 3) { const pool = PERKS.filter(p => n(p.id) < p.max && !out.includes(p)); if (!pool.length) break; out.push(pool[Math.floor(rng() * pool.length)]); }
  return out;
}
const today = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const daySeed = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) || 7; };
