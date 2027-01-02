// Frame pacing of a CPU-vs-CPU fight in the built single file, on a phone-sized screen.
// Usage: node tests/perf.js [width] [height] [cpu slowdown]    e.g. node tests/perf.js 390 844 4
//        node tests/perf.js budget [path to html] [phone,desktop,light]    only the second part: what one frame draws and keeps in memory, which fails when a limit is passed
'use strict';
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');
// Draw calls, thousands of triangles (every pass together) and megabytes on the graphics chip in a fight. Counting works on any machine; times from a software renderer prove nothing about a phone, so they are only printed.
const LIMIT = { phone: { calls: 130, tris: 450, mb: 150 }, desktop: { calls: 160, tris: 900, mb: 420 }, light: { calls: 90, tris: 250, mb: 110 } }, PAIRS = [['gpt', 'gemini', 'paris'], ['muse', 'muse', 'city'], ['claude', 'grok', 'core']];
async function budget(html = path.join(__dirname, '..', 'index.html'), levels = 'phone,desktop,light') {
  let fails = 0; const ok = (c, m) => { console.log((c ? '  ok   ' : '  FAIL ') + m); if (!c) fails++; }, root = path.join(__dirname, '..');
  for (const f of ['claude', 'gpt', 'gemini', 'grok', 'deepseek', 'muse']) { const n = fs.statSync(path.join(root, 'js/data', f + '.js')).size; if (n > 1.5e6) ok(false, `${f}.js is ${(n / 1e6).toFixed(2)} MB, at most 1.5`); }
  const b = await require('./browser')('chromium', { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const level of levels.split(',')) {
    const L = LIMIT[level], c = await b.newContext(level === 'desktop' ? { viewport: { width: 1280, height: 720 } } : { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 3 }), p = await c.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    await p.addInitScript(() => { const r = window.requestAnimationFrame.bind(window), d = window.createImageBitmap, seen = new Map(); window.requestAnimationFrame = f => window.__hold ? 0 : r(f); window.__seen = seen; window.createImageBitmap = function (q, ...a) { seen.set(q.size, (seen.get(q.size) || 0) + 1); return d.call(this, q, ...a); }; });
    await p.goto('file://' + path.resolve(html) + '?perf=1'); await p.waitForFunction(() => document.body.classList.contains('ready'), null, { timeout: 120000 });
    for (const [a, z, st] of PAIRS) {
      const r = await p.evaluate(async ([a, z, st, level]) => {
        window.__hold = 1; const all = ROSTER.map(c => c.id); await G3.preload(all); const seen = window.__seen, step = () => { pictures += seen.size; twice += [...seen.values()].filter(n => n > 1).length; seen.clear(); }; let pictures = 0, twice = 0; step(); Settings.gfx = level === 'light' ? 2 : 0; Render.lite = false; TF_layout(); await Promise.all([G3.preload(all), G3.stage(st)]); step(); const nap = t => new Promise(r => setTimeout(r, t)), D = G3.debug(), R = D.R, ctx = document.getElementById('game').getContext('2d'), pr = D.post.render, pp = D.post.pass, rr = R.render;
        const off = () => { D.post.render = D.post.pass = R.render = () => {}; }, on = () => { D.post.render = pr; D.post.pass = pp; R.render = rr; }, s = new FightScene(CHARS[a], CHARS[z], st, { mode: 'versus', rounds: 1, demo: true, level: 2, level1: 2, seed: 7 }); Game.go(s); TF_layout();
        const draw = () => { ctx.setTransform(Render.px, 0, 0, Render.px, 0, 0); s.draw(ctx); }, go = n => { off(); for (let i = 0; i < n; i++) { s.update(); draw(); } on(); }; for (let i = 0; i < 600 && !G3.loaded([a, z], st); i++) { off(); draw(); on(); await nap(40); } await nap(3200); for (let m = -1; m !== G3.gauge.mb();) { m = G3.gauge.mb(); await nap(1500); } // the portrait studio gives its pictures back after three seconds, and other map sizes need a moment
        for (let i = 0; i < 500 && s.phase !== 'fight'; i++) s.update(); go(10); let calls = 0, tris = 0, programs = 0; // the dearest of a few frames spread over an exchange of blows
        for (let i = 0; i < 6; i++) { s.update(); draw(); if (i > 1) { calls = Math.max(calls, R.info.render.calls); tris = Math.max(tris, R.info.render.triangles); } if (i === 2) programs = R.info.programs.length; go(25); }
        step(); off(); const t0 = performance.now(); for (let i = 0; i < 120; i++) { s.update(); draw(); } const ms = (performance.now() - t0) / 120; on(); await nap(50);
        const kept = D.actors.flatMap(q => q ? q.mats : []).filter(m => ['map', 'aoMap', 'normalMap'].some(k => m[k] && m[k].image && m[k].image.close)).length;
        return { tier: G3.tier, size: G3.w + 'x' + G3.h, calls, tris: Math.round(tris / 1000), mb: Math.round(G3.gauge.mb()), top: G3.gauge.top(), ms: +ms.toFixed(2), programs, more: R.info.programs.length - programs, kept, twice, pictures };
      }, [a, z, st, level]);
      console.log(`${level} ${a} v ${z} in ${st}: ${r.size}, level ${r.tier}, ${r.calls} draws, ${r.tris}k triangles, ${r.mb} MB, ${r.programs} programs, ${r.ms} ms of script a frame (printed only)`);
      ok(r.tier === { light: 0, phone: 1, desktop: 2 }[level], 'graphics level as asked for'); ok(r.calls <= L.calls, `at most ${L.calls} draw calls`); ok(r.tris <= L.tris, `at most ${L.tris}k triangles`); ok(r.mb <= L.mb, `at most ${L.mb} MB of textures and targets` + (r.mb > L.mb ? ' (' + r.top + ')' : '')); ok(!r.twice, `no picture of the ${r.pictures} loaded was unpacked twice in one go`); ok(!r.kept, 'no unpacked copy of a map stays in main memory'); if (r.more) console.log(`  note: ${r.more} programs were built in the middle of the fight`);
    }
    ok(!errs.length, 'no page errors ' + [...new Set(errs)].slice(0, 3).join(' | ')); await c.close();
  }
  await b.close(); return fails;
}
(async () => {
  if (process.argv[2] === 'budget') { const n = await budget(process.argv[3], process.argv[4]); console.log(n ? `\n${n} failed` : '\nall within budget'); process.exit(n ? 1 : 0); }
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
  console.log(`${w}x${h} cpu/${rate}`, JSON.stringify(r), errs.length ? 'ERRORS ' + errs.join(' | ') : ''); await b.close(); const n = await budget(); process.exit(errs.length || n ? 1 : 0);
})();
