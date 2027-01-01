// Frame pacing of a CPU-vs-CPU fight in the built single file, on a phone-sized screen.
// Usage: node tests/perf.js [width] [height] [cpu slowdown]    e.g. node tests/perf.js 390 844 4
'use strict';
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [w, h, rate] = [+process.argv[2] || 390, +process.argv[3] || 844, +process.argv[4] || 1];
  const b = await chromium.launch().catch(() => chromium.launch({ executablePath: '/opt/pw-browsers/chromium' })), c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true, deviceScaleFactor: 3 }), p = await c.newPage(), errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.goto('file://' + path.join(__dirname, '..', 'dist', 'TechFighter.html')); await p.waitForFunction(() => document.body.classList.contains('ready'));
  await (await c.newCDPSession(p)).send('Emulation.setCPUThrottlingRate', { rate });
  const r = await p.evaluate(async () => {
    Game.go(new FightScene(CHARS.claude, CHARS.deepseek, 'city', { mode: 'versus', demo: true, level: 2, level1: 2, onEnd() {} }));
    const run = ms => new Promise(res => { const g = [], t0 = performance.now(); let last = t0; requestAnimationFrame(function f(n) { g.push(n - last); last = n; if (n - t0 > ms) res(g.slice(2)); else requestAnimationFrame(f); }); });
    const sum = g => { g.sort((a, b) => a - b); return { fps: +(1000 * g.length / g.reduce((a, b) => a + b, 0)).toFixed(1), median: +g[g.length >> 1].toFixed(1), p95: +g[Math.floor(g.length * .95)].toFixed(1) }; };
    const first = sum(await run(7000)), settled = sum(await run(7000)), cv = document.getElementById('game');
    return { first7s: first, next7s: settled, canvas: cv.width + 'x' + cv.height, light: !!Render.lite };
  });
  console.log(`${w}x${h} cpu/${rate}`, JSON.stringify(r), errs.length ? 'ERRORS ' + errs.join(' | ') : ''); await b.close(); process.exit(errs.length ? 1 : 0);
})();
