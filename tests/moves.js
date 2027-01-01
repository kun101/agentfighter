// Checks the move data by playing it, then searches for infinites and for combos above the damage ceiling.
// Usage: node tests/moves.js [beam width] [fighter]
'use strict';
const { api } = require('./load'), { FightScene, CHARS, ROSTER, packInput, saveSim, loadSim, moveList, KITS, NORMALS, SIM, Game } = api;
const bad = [], ok = (c, m) => { if (!c) bad.push(m); };
const N = packInput({ dir: 5 }, 1);
function make(a, b, ax, bx, hp) {
  const g = new FightScene(CHARS[a], CHARS[b], 'library', { mode: 'versus', headless: true, two: true, seed: 5, rounds: 1, timer: 0, quick: true, onEnd() {} }); Game.scene = g; while (g.phase !== 'fight') g.simStep([N, N]);
  const [p, q] = g.fighters; p.x = ax; q.x = bx; if (hp) q.hp = q.dispHp = q.maxHp = hp; for (let i = 0; i < 3; i++) g.simStep([N, N]); return g;
}
const ask = (g, req, hold) => packInput({ dir: 5, req, hold }, g.fighters[0].facing), free = f => f.state === 'stand' || f.state === 'crouch';
// ---------- every grounded move, on hit and on block ----------
function play(id, key, block, lv) {
  const g = make(id, 'claude', 700, 700 + (key === 'throw' ? 76 : 88)), [p, q] = g.fighters, path = NORMALS[key] ? [key] : null; let r = { start: 0, adv: null };
  const guard = packInput(block ? { dir: lv === 'low' ? 2 : 5, guard: true, hold: { gd: true } } : { dir: 5 }, q.facing);
  for (let i = 0; i < 30; i++) g.simStep([N, guard]);
  if (path) g.simStep([ask(g, key), guard]); else { p.startMove(p.normal(key, g), g); g.simStep([N, guard]); }
  const f0 = g.frame; let pf = 0, qf = 0, hp = q.hp;
  for (let i = 0; i < 220; i++) { if (!r.start && (q.state === 'hit' || q.state === 'block' || q.state === 'juggle' || q.state === 'thrown')) { r.start = p.mt || NORMALS.throw.su + 1; r.state = q.state; } if (r.start && !pf && free(p)) pf = g.frame; if (r.start && !qf && free(q)) qf = g.frame; if (pf && qf) break; g.simStep([N, guard]); }
  r.adv = qf - pf; r.dmg = hp - q.hp; return r;
}
for (const c of ROSTER) for (const [key, m] of Object.entries(moveList(c))) {
  if (m.air || m.lv === 'none' || m.lv === 'throw' || key === 'gcan' || key === 'wake') continue;
  const h = play(c.id, key, false, m.lv), b = play(c.id, key, true, m.lv), at = `${c.id} ${key}`;
  ok(h.start === m.su + 1 || h.start > m.su && h.start <= m.su + m.ac, `${at}: should start on ${m.su + 1}, started on ${h.start}`);
  if (!m.kd) ok(h.adv === m.oh, `${at}: ${m.oh} on hit in the data, ${h.adv} in play`);
  if (m.lv !== 'high' || true) ok(b.adv === m.ob, `${at}: ${m.ob} on block in the data, ${b.adv} in play`);
  ok(m.kd || m.oh >= 0, `${at}: negative on hit`); if (m.kd && m.launch[1] < -11) ok(m.ob <= -12, `${at}: a launcher must be punishable (${m.ob})`);
  if (m.lv === 'low' && m.dmg > 60) ok(m.ob <= -14 && m.su >= 20, `${at}: big lows must be slow and unsafe`);
}
console.log(`move data: ${ROSTER.reduce((n, c) => n + Object.keys(moveList(c)).length, 0)} moves checked`);
ROSTER.forEach(c => ok(Object.keys(moveList(c)).length + 8 >= 32, c.id + ' has too few moves'));
// ---------- combo search ----------
// From each starter, keep the best few lines and try everything the fighter can do next. A combo is over once the foe could act.
function search(id, start, foe, wall, width, meter) {
  const g = make(id, foe, wall ? SIM.R - 260 : 560, wall ? SIM.R - 172 : 648, 9999), [p, q] = g.fighters, c = KITS[id].chain; if (meter) p.meter = 100;
  const ACT = ['sLP', 'sHP', 'sLK', 'cLP', 'cHP', 'fHP', 'fHK', 'fLK', 'sHK', 'bHK', 'cLK', 'dpH', 'qcfH', 'qcb', 'dash', ...(meter ? ['super', 'qcbX', 'dpX', 'oc'] : [])];
  const inCombo = () => q.combo > 0 || q.state === 'thrown' || q.state === 'splat';
  let best = { dmg: 0, hits: 0, line: [] }, beam = null;
  const settle = () => { // run until the attacker may choose again
    for (let i = 0; i < 90; i++) { if (!inCombo() && g.freeze <= 0 && q.state !== 'locked') return false; if (q.state === 'down' || q.state === 'getup') return false; const m = p.move, can = free(p) || p.state === 'dash' && p.t >= 6 || p.state === 'attack' && m && (p.contact && p.cancelLevel() === 1 && p.hitstop === 0 || c[m.key] && p.mt >= m.su + m.ac && p.mt < m.su + m.ac + 3 && p.hitstop === 0); if (can && g.freeze <= 0) return true; g.simStep([N, N]); } return false;
  };
  const note = line => { const dmg = 9999 - q.hp; if (dmg > best.dmg) best = { dmg, hits: p.stats.maxCombo, line, grey: Math.round(q.grey) }; };
  for (let i = 0; i < 40 && start !== 'x'; i++) { g.simStep([ask(g, start), N]); if (p.contact || q.combo) break; } if (!q.combo) return best;
  note([start]); beam = settle() ? [{ s: saveSim(g), line: [start], v: 0 }] : []; note([start]);
  for (let depth = 0; depth < 22 && beam.length; depth++) {
    const next = [];
    for (const b of beam) {
      loadSim(g, b.s); const m = p.move, opts = p.state === 'attack' && m ? [...Object.keys(c[m.key] || {}).map(k => 'n:' + k), ...ACT.filter(a => /^(dp|qc|super|oc)/.test(a))] : [...ACT, 'walk'];
      for (const a of opts) {
        loadSim(g, b.s); const hp0 = q.hp, id0 = g.mid; if (a === 'walk') { for (let i = 0; i < 6; i++) g.simStep([packInput({ dir: 6 }, p.facing), N]); } else { for (let i = 0; i < 4 && g.mid === id0 && p.state !== 'dash' && !p.ocUsed; i++) g.simStep([ask(g, a), N]); if (g.mid === id0 && a !== 'dash' && a !== 'oc') continue; }
        for (let i = 0; i < 60 && a !== 'walk' && inCombo() && p.state === 'attack' && !p.contact && p.move && p.mt <= p.move.su + p.move.ac; i++) g.simStep([N, N]);
        if (!inCombo() || free(q)) continue; // they got away first
        const line = b.line.concat(a), go = settle(); note(line); if (go) next.push({ s: saveSim(g), line, v: (9999 - q.hp) * (q.state === 'splat' ? 1.15 : 1) + (q.spun ? q.spinT * 2 : 30) + Math.max(0, 470 - q.y) * .2 - q.jug * 5 - (a === 'walk' ? 2 : 0) });
      }
    }
    next.sort((x, y) => y.v - x.v); beam = next.slice(0, width);
  }
  // let the last hits land and count them
  return best;
}
const W = +process.argv[2] || 8, only = process.argv[3]; const t0 = Date.now();
for (const c of ROSTER) { if (only && c.id !== only) continue;
  for (const [start, wall, meter, cap] of [['cHP', 0, 0, 420], ['cHP', 1, 0, 480], ['sLP', 0, 0, 330], ['cHP', 1, 1, 640]]) {
    const r = search(c.id, start, 'claude', wall, W, meter); console.log(`${c.id.padEnd(9)}${start}${wall ? ' wall' : ''}${meter ? ' meter' : ''}`.padEnd(26), String(r.dmg).padStart(4), 'damage', String(r.hits).padStart(2), 'hits  ', r.line.join(' '));
    ok(r.dmg <= cap, `${c.id}: ${r.dmg} damage from ${start}${wall ? ' at the wall' : ''}${meter ? ' with meter' : ''}, over the ${cap} ceiling`); ok(r.hits <= 24, `${c.id}: ${r.hits} hit combo`);
  } }
console.log(`${bad.length} problems, ${((Date.now() - t0) / 1000).toFixed(0)}s`); bad.slice(0, 60).forEach(b => console.log('  FAIL ' + b)); process.exit(bad.length ? 1 : 0);
