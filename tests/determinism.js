// The same inputs must give the same fight: twice in a row, after a rewind, at any screen size, with effects on or off,
// and in every browser. Usage: node tests/determinism.js [matches] [--browsers chromium,firefox,webkit]
'use strict';
const { fork } = require('child_process'), os = require('os'), path = require('path'), fs = require('fs');
if (process.argv[2] === 'worker') {
  const { api } = require('./load'), { detRun } = require('./det-core');
  const [a, b] = process.argv.slice(3).map(Number), one = detRun(api, a, b, { rewind: true }), two = detRun(api, a, b, { rewind: true });
  const errors = one.errors.slice(); one.hashes.forEach((h, i) => { if (h !== two.hashes[i]) errors.push('match ' + (a + i) + ' differs when played twice'); });
  process.send({ a, hashes: one.hashes, errors, frames: one.frames });
} else (async () => {
  const N = +process.argv[2] || 600, names = (process.argv.join(' ').match(/--browsers[ =]([\w,]+)/) || [, ''])[1].split(',').filter(Boolean), cores = Math.max(1, os.cpus().length), all = [], errors = [], t0 = Date.now(); let frames = 0;
  const step = Math.ceil(N / cores);
  await Promise.all(Array.from({ length: cores }, (_, i) => new Promise((ok, bad) => { const a = i * step, b = Math.min(N, a + step); if (a >= b) return ok(); const p = fork(__filename, ['worker', a, b]); p.on('message', m => { m.hashes.forEach((h, j) => { all[m.a + j] = h; }); errors.push(...m.errors); frames += m.frames; ok(); }); p.on('exit', c => c ? bad(new Error('worker failed')) : ok()); })));
  console.log(`node: ${N} matches, ${frames} frames, ${errors.length} differences, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  const core = fs.readFileSync(path.join(__dirname, 'det-core.js'), 'utf8');
  for (const name of names) {
    const br = await require('./browser')(name); let bad = 0; const t1 = Date.now();
    await Promise.all([[390, 844], [1280, 720], [2520, 1080]].map(async ([w, h], k) => {
      const p = await (await br.newContext({ viewport: { width: w, height: h } })).newPage(); await p.goto('file://' + path.join(__dirname, '..', 'index.html') + '?draw=0'); await p.waitForFunction(() => document.body.classList.contains('ready')); await p.evaluate(core + ';window.detRun = detRun; window.detApi = { FightScene, ROSTER, RuleRng, packInput, saveSim, loadSim, hashSim, Game };');
      for (let a = k * 40; a < N; a += 120) { const b = Math.min(N, a + 40), hs = await p.evaluate(([a, b]) => { Game.scene = null; return detRun(detApi, a, b, {}).hashes; }, [a, b]); hs.forEach((h2, i) => { if (h2 !== all[a + i]) { if (bad++ < 5) errors.push(`${name} ${w}x${h}: match ${a + i} differs from node`); } }); }
    }));
    console.log(`${name}: ${N} matches at phone, desktop and ultrawide sizes, ${bad} differences, ${((Date.now() - t1) / 1000).toFixed(0)}s`); await br.close();
  }
  errors.slice(0, 20).forEach(e => console.log('  FAIL ' + e)); process.exit(errors.length ? 1 : 0);
})();
