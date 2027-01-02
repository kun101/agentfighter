// do the fighters load and can they be drawn? usage: node loadchk.js muse,claude : prints each step with its time
const { chromium } = require('playwright'); const t0 = Date.now(), say = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1), ...a);
(async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 320, height: 180 } }), err = [];
  p.on('pageerror', e => err.push(e.message)); p.on('console', m => (m.type() === 'error' || /\[3D\]/.test(m.text())) && err.push(m.text()));
  await p.addInitScript(() => { const r = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = f => window.__hold ? 0 : r(f); });
  await p.goto('file:///home/user/agentfighter/index.html'); await p.waitForFunction(() => document.body.classList.contains('ready'), null, { timeout: 60000 }); say('game is up'); await p.evaluate(() => { window.__hold = 1; });
  for (const id of process.argv[2].split(',')) { const r = await p.evaluate(async id => { const t = performance.now(); let im = null; while (!im && performance.now() - t < 30000) { im = G3.portrait(CHARS[id], 'normal'); await new Promise(r => setTimeout(r, 200)); } return im ? im.width : 'MISSING'; }, id); say(id, r); }
  say('errors', err.length, err.slice(0, 3)); await b.close(); })().catch(e => { say('FAIL', e.message.slice(0, 200)); process.exit(1); });
