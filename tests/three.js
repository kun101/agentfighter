// The 3D renderer in a real browser: loads fighters and an arena, then shoots the key moments of a match.
// Usage: node tests/three.js [path to html] [folder for screenshots] [width] [height] [p1] [p2] [stage]
'use strict';
const path = require('path'), fs = require('fs');
(async () => {
  const [html = path.join(__dirname, '..', 'index.html'), dir = '', w = 960, h = 540, a = 'claude', b = 'grok', stage = 'library'] = process.argv.slice(2), problems = []; let fails = 0;
  const ok = (c, m) => { if (c) console.log('  ok   ' + m); else { fails++; console.log('  FAIL ' + m); } };
  const args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
  const br = await require('./browser')('chromium', { args }), p = await br.newPage({ viewport: { width: +w, height: +h } });
  p.on('pageerror', e => problems.push(e.stack.slice(0, 300))); p.on('console', m => { if (m.type() === 'error' || (m.type() === 'warning' && /\[3D\]|\[stage\]/.test(m.text()))) problems.push(m.text().slice(0, 300)); });
  // frames are driven by hand: a software renderer is far too slow for real time
  await p.addInitScript(() => { const r = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = f => window.__hold ? 0 : r(f); });
  await p.goto('file://' + path.resolve(html)); await p.waitForFunction(() => document.body.classList.contains('ready'));
  ok(await p.evaluate(() => G3.ok), 'WebGL starts');
  await p.evaluate(async ([a, b, stage]) => {
    window.__hold = 1; await Promise.all([G3.preload([a, b]), G3.stage(stage)]);
    const s = window.S = new FightScene(CHARS[a], CHARS[b], stage, { mode: 'versus', rounds: 1 }); Game.go(s); TF_layout();
    const ctx = document.getElementById('game').getContext('2d'), D = G3.debug();
    window.shoot = () => { ctx.setTransform(Render.px, 0, 0, Render.px, 0, 0); s.draw(ctx); };
    // advance n frames; the 3D world follows every frame but is only painted on the last two
    window.go = (n, fn) => { const r = D.post.render, rr = D.R.render; for (let i = 0; i < n; i++) { if (fn) fn(i); s.update(); if (i < n - 2) { D.post.render = () => {}; D.R.render = () => {}; } shoot(); D.post.render = r; D.R.render = rr; } return s.phase; };
    s.cpu.think = s.humanIntent = () => ({ dir: 5, press: {}, hold: {} }); go(2); await G3.debug().stage.p;
  }, [a, b, stage]);
  const lit = () => p.evaluate(() => { shoot(); const g = document.getElementById('gl'), c = document.createElement('canvas'); c.width = 64; c.height = 36; const x = c.getContext('2d'); x.drawImage(g, 0, 0, 64, 36); const d = x.getImageData(0, 0, 64, 36).data; let m = 0, v = 0; for (let i = 0; i < d.length; i += 4) m += d[i] + d[i + 1] + d[i + 2]; m /= 64 * 36 * 3; for (let i = 0; i < d.length; i += 4) v += Math.abs((d[i] + d[i + 1] + d[i + 2]) / 3 - m); return [m, v / (64 * 36)]; });
  const snap = async n => { const [m, v] = await lit(); ok(m > 8 && m < 235 && v > 4, `${n}: picture is lit (mean ${m.toFixed(0)}, spread ${v.toFixed(0)})`); if (dir) { fs.mkdirSync(dir, { recursive: true }); await p.screenshot({ path: path.join(dir, n + '.png') }); } };
  const step = (n, f) => p.evaluate(([n, f]) => go(n, f ? eval(f) : null), [n, f]);
  await step(50); await snap('1-intro');
  await p.evaluate(() => { for (let i = 0; i < 400 && S.phase !== 'fight'; i++) S.update(); }); await step(20); ok(await p.evaluate(() => S.phase) === 'fight', 'round begins');
  await p.evaluate(() => { const [a, b] = S.fighters; a.x = b.x - 120; S.humanIntent = () => ({ dir: 5, press: {}, hold: {}, req: 'sHP' }); let n = 0; while (S.fighters[1].state !== 'hit' && n++ < 90) { S.update(); if (n > 1) { const D = G3.debug(), r = D.post.render, rr = D.R.render; D.post.render = () => {}; D.R.render = () => {}; shoot(); D.post.render = r; D.R.render = rr; } } }); await step(3); await snap('2-hit');
  await p.evaluate(() => { const [a, b] = S.fighters; S.humanIntent = () => ({ dir: 5, press: {}, hold: {} }); go(60); a.meter = 100; a.x = b.x - 150; let n = 0; S.humanIntent = () => ({ dir: 5, press: {}, hold: {}, req: 'super' }); while (!(S.freeze > 0) && n++ < 60) S.update(); S.humanIntent = () => ({ dir: 5, press: {}, hold: {} }); });
  await step(22); ok(await p.evaluate(() => S.freeze > 0), 'super freezes the fight'); await snap('3-super');
  await p.evaluate(() => { S.fighters[1].hp = 1; let n = 0; while (S.phase !== 'ko' && n++ < 400) { if (n > 90) S.humanIntent = () => { S.fighters[0].x = S.fighters[1].x - 100 * S.fighters[0].facing; return { dir: 5, press: {}, hold: {}, req: 'sHP' }; }; S.fighters[1].hp = Math.min(1, S.fighters[1].hp); S.update(); } });
  await step(24); ok(/ko|roundEnd/.test(await p.evaluate(() => S.phase)), 'knockout'); await snap('4-ko');
  await p.evaluate(() => { let n = 0; while (S.phase !== 'roundEnd' && n++ < 400) S.update(); }); await step(75); await snap('5-win');
  // every menu is a lit 3D scene too
  const bad = await p.evaluate(async () => {
    const cv = document.getElementById('game'), ctx = cv.getContext('2d'), info = { mode: 'versus', result: 'win', p1: CHARS.gemini, p2: CHARS.muse, stage: 'city', stats: S.fighters[0].stats, frames: 900, hpLeft: .5, perfects: 0, roundsPlayed: 1 }, out = [], g = document.getElementById('gl'), c = document.createElement('canvas'); c.width = 32; c.height = 18; const x = c.getContext('2d', { willReadFrequently: true });
    const run = { p1: CHARS.grok, firstClear: true, idx: 1, order: [CHARS.gpt, CHARS.muse] };
    for (const [n, f] of Object.entries({ title: () => new TitleScene(), menu: () => new MenuScene(), select: () => new SelectScene('versus'), versus: () => new VsScene(CHARS.gpt, CHARS.deepseek, 'city', {}), replays: () => new ReplaysScene(), feats: () => new FeatsScene(), howto: () => new HowToScene(() => {}, CHARS.muse), options: () => new OptionsScene(() => {}), credits: () => new CreditsScene(), gauntlet: () => { new GauntletRun(CHARS.claude).next(); return null; } })) {
      try {
        const m = f(); if (m) Game.go(m); const M = Game.scene; TF_layout(); await new Promise(r => setTimeout(r, 30));
        for (let i = 0; i < 2; i++) { ctx.setTransform(Render.px, 0, 0, Render.px, 0, 0); M.draw(ctx); menu3d(M); M.t += 40; } x.drawImage(g, 0, 0, 32, 18); const d = x.getImageData(0, 0, 32, 18).data; let v = 0; for (let i = 0; i < d.length; i += 4) v = Math.max(v, d[i] + d[i + 1] + d[i + 2]); if (v < 60) out.push(n + ' is black');
      } catch (e) { out.push(n + ': ' + e.message); }
    }
    Game.go(S); TF_layout(); return out;
  });
  ok(!bad.length, 'every menu is drawn in 3D ' + bad.join(', '));
  // the graphics chip is taken away and given back in the middle of a fight
  const lost = await p.evaluate(async () => {
    const R = G3.debug().R, gl = R.getContext(), x = gl.getExtension('WEBGL_lose_context'), wait = ms => new Promise(r => setTimeout(r, ms));
    x.loseContext(); await wait(300); const was = G3.lost && S.paused !== undefined; x.restoreContext(); await wait(600); return [was, !G3.lost];
  });
  ok(lost[0] && lost[1], 'graphics lost and given back'); await step(6); await snap('6-restored');
  ok(await p.evaluate(() => { const d = document.querySelector('.notice'); return !d; }), 'no warning stays on screen');
  await p.context().close();
  // no WebGL: the page says so instead of starting
  const c2 = await br.newContext({ viewport: { width: 390, height: 844 } }), q = await c2.newPage(); q.on('pageerror', e => problems.push(e.message));
  await q.addInitScript(() => { const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, ...a) { return /webgl/.test(t) ? null : g.call(this, t, ...a); }; });
  await q.goto('file://' + path.resolve(html)); await q.waitForSelector('.notice'); const n = await q.evaluate(() => [document.querySelector('.notice h1').textContent, document.querySelector('.notice button').getBoundingClientRect().height >= 44, document.documentElement.scrollWidth <= innerWidth]);
  ok(n[0] === 'This game needs 3D graphics' && n[1] && n[2], 'without WebGL the page explains what is wrong'); if (dir) await q.screenshot({ path: path.join(dir, '7-no-webgl.png') });
  ok(!problems.length, 'no page errors ' + [...new Set(problems)].join(' | ')); console.log(fails ? `\n${fails} failed` : '\nall passed'); await br.close(); process.exit(fails ? 1 : 0);
})();
