// A saved match must play back exactly: same result, same health, same fingerprint on every frame, with no CPU running.
'use strict';
const { api } = require('./load'), { FightScene, ROSTER, hashSim, packReplay, openReplay, Game, applyPerks, PERKS } = api;
let bad = 0, n = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('  FAIL ' + m); } };
ROSTER.forEach((a, i) => [1, 3].forEach((k, j) => {
  const b = ROSTER[(i + k) % 6], mods = j ? applyPerks([PERKS[i].id, 'temp', 'agents', 'rlhf']) : undefined; let end = null, h = [], h2 = [];
  // the "person" here is a second CPU, reading the fight and pressing buttons
  const g = new FightScene(a, b, b.stage, { mode: 'gauntlet', headless: true, level: 1 + j * 1.5, rounds: 1, timer: 60, mods1: mods, hp2: 1.1, startHp: j ? .8 : 0, onEnd: r => { end = r; } }); Game.scene = g;
  const you = new api.CPU(g.fighters[0], 2, g); g.humanIntent = () => you.think();
  for (let f = 0; f < 15000 && !end; f++) { g.update(); h.push(hashSim(g)); }
  const r = JSON.parse(JSON.stringify(packReplay(g, end.result))), size = JSON.stringify(r).length; let end2 = null;
  const q = openReplay(r, { headless: true, onEnd: x => { end2 = x; } }); Game.scene = q; for (let f = 0; f < 15000 && !end2; f++) { q.update(); h2.push(hashSim(q)); }
  const d = h.findIndex((x, t) => x !== h2[t]); ok(end2 && end2.result === end.result && d < 0 && h.length === h2.length, `${a.id} against ${b.id}: replay differs from frame ${d}`);
  ok(size < 120000, `${a.id} against ${b.id}: replay takes ${size} bytes`); if (i === 0) console.log(`  ${h.length} frames saved in ${(size / 1024).toFixed(1)} KB`);
}));
console.log(bad ? `${bad} failed` : `replays: ${n} checks passed`);

// the offline copy must hold every script the page loads
{ const fs = require('fs'), path = require('path'), at = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  const core = new Function(at('sw.js').match(/^const CORE = .*$/m)[0] + ' return CORE;')(), miss = [...at('index.html').matchAll(/src="(js\/[^"?]+)"/g)].map(m => m[1]).filter(f => !core.includes(f));
  if (miss.length) { console.log('FAIL offline copy is missing ' + miss.join(', ')); bad++; } else console.log('offline copy: every script is included'); }
process.exit(bad ? 1 : 0);
