// End-to-end browser test: menus, every mode, the tutorial, saving, and real multi-touch input.
// Usage: node tests/flow.js [path to html]   (needs Playwright with Chromium)
'use strict';
const path = require('path');
const URL_ = 'file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'index.html')) + '?draw=0'; // rules and menus; tests/three.js covers the 3D renderer
let fails = 0; const problems = [];
const ok = (c, m) => { if (c) console.log('  ok   ' + m); else { fails++; console.log('  FAIL ' + m); } };

async function open(browser, o) {
  const cx = await browser.newContext(o), p = await cx.newPage();
  p.on('pageerror', e => problems.push(e.stack.slice(0, 300))); p.on('console', m => { if (m.type() === 'error') problems.push(m.text().slice(0, 300)); });
  await p.goto(URL_); await p.waitForFunction(() => document.body.classList.contains('ready'));
  // T.run(n, fn): advance the game n frames at full speed, calling fn before each one
  await p.evaluate(() => {
    window.T = {
      name: () => Game.scene.constructor.name,
      run(n, fn) { for (let i = 0; i < n; i++) { Input.poll(); UI.update(); if (fn) fn(i); Game.scene.update(); } return T.name(); },
      until(name, max) { for (let i = 0; i < max && T.name() !== name; i++) T.run(1); return T.name(); },
      // finish the current match with a real hit
      finish(side) {
        const s = Game.scene, hit = () => ({ dir: 5, press: {}, hold: {}, req: 'sHP' }), idle = () => ({ dir: 5, press: {}, hold: {} });
        s.cpu.think = side ? hit : idle; s.humanIntent = side ? idle : hit;
        for (let i = 0; i < 4000 && Game.scene === s; i++) T.run(1, () => { if (s.phase !== 'fight') return; const a = s.fighters[side], b = s.fighters[1 - side]; b.hp = Math.min(b.hp, 5); a.oc = b.oc = true; if (Math.abs(a.x - b.x) > 90) a.x = b.x - a.facing * 80; });
        return T.name();
      },
    };
  });
  return p;
}
const name = p => p.evaluate(() => T.name());
const soon = (p, f, a) => p.waitForFunction(f, a, { timeout: 4000 }).then(() => true, () => false);
const waitScene = (p, n) => p.waitForFunction(n => T.name() === n, n, { timeout: 6000 }).then(() => true, () => false);

async function keyboard(browser) {
  console.log('keyboard'); const p = await open(browser, { viewport: { width: 1280, height: 720 } });
  await p.waitForFunction(() => Game.scene.t > 12); await p.keyboard.press('Enter', { delay: 120 });
  ok(await waitScene(p, 'MenuScene'), 'title opens the menu');
  ok(await p.evaluate(() => document.querySelector('.sel').dataset.a) === 'tutorial', 'a new player is offered the tutorial first');
  for (const k of ['ArrowDown', 'ArrowDown', 'ArrowRight']) { await p.keyboard.press(k, { delay: 60 }); await p.waitForTimeout(120); }
  ok(await p.evaluate(() => document.querySelector('.sel').dataset.a) === 'arcade', 'arrow keys move through the menu');
  await p.keyboard.press('Enter', { delay: 40 }); ok(await waitScene(p, 'SelectScene'), 'Arcade opens fighter select');
  await p.keyboard.press('ArrowRight', { delay: 40 }); await p.waitForTimeout(250);
  ok(await p.evaluate(() => Game.scene.cur.id) === 'gpt', 'moving the cursor changes fighter');
  await p.keyboard.press('Enter', { delay: 40 }); ok(await waitScene(p, 'VsScene'), 'confirm starts the ladder');
  await p.waitForTimeout(700); await p.keyboard.press('Enter', { delay: 40 }); ok(await waitScene(p, 'FightScene'), 'fight starts');
  await p.evaluate(() => T.run(260)); ok(await p.evaluate(() => Game.scene.phase) === 'fight', 'round begins');
  const x0 = await p.evaluate(() => Game.scene.fighters[0].x); await p.keyboard.down('d');
  ok(await soon(p, x => Game.scene.fighters[0].x > x + 15, x0), 'D walks forward'); await p.keyboard.up('d');
  await p.keyboard.press('Escape', { delay: 40 }); await p.waitForTimeout(120); ok(await p.evaluate(() => Game.scene.paused), 'Esc pauses');
  await p.keyboard.press('Escape', { delay: 40 }); await p.waitForTimeout(120); ok(!await p.evaluate(() => Game.scene.paused), 'Esc resumes and does not pause again');
  await p.keyboard.press('Escape', { delay: 40 }); await p.waitForTimeout(120); await p.evaluate(() => Game.scene.act('options')); await p.waitForTimeout(80);
  await p.keyboard.press('Escape', { delay: 40 }); await p.waitForTimeout(120); ok(await p.evaluate(() => Game.scene.paused && !Game.scene.view), 'Options returns to the pause menu');
  await p.keyboard.press('Enter', { delay: 40 }); await p.waitForTimeout(120); ok(!await p.evaluate(() => Game.scene.paused), 'Enter on Resume resumes');
  const seen = await p.evaluate(() => {
    const seen = [];
    for (let k = 0; k < 6; k++) { if (T.until('FightScene', 400) !== 'FightScene') { seen.push('stuck in ' + T.name()); break; } seen.push(Game.scene.p2def.name); T.finish(0); if (T.name() === 'ContinueScene') { seen.push('lost'); break; } if (T.name() === 'ResultScene') { T.run(30); Game.scene.act('next'); } }
    return seen;
  });
  ok(new Set(seen).size === 6 && seen[5] === 'A.G.I.', 'six different opponents, A.G.I. last: ' + seen.join(', '));
  ok(await name(p) === 'EndingScene', 'beating A.G.I. shows the ending');
  ok(await p.evaluate(() => Progress.cleared.gpt === true && skinOwned('gpt', 'gold') && Progress.xp > 400 && Progress.coins > 200), 'clear, gold skin, XP and credits are saved');
  await p.reload(); await p.waitForFunction(() => document.body.classList.contains('ready')); ok(await p.evaluate(() => Progress.cleared.gpt === true), 'progress survives a reload');
  await p.context().close();
}
async function modes(browser) {
  console.log('modes'); const p = await open(browser, { viewport: { width: 1280, height: 720 } });
  const g = await p.evaluate(() => {
    const out = [], bad = []; new GauntletRun(CHARS.claude).next();
    for (let w = 1; w <= 11; w++) {
      T.until('FightScene', 400); const s = Game.scene; out.push(s.p2def.name + (s.opts.boss ? '*' : ''));
      const f = s.fighters; if (![f[0].hp, f[1].hp, f[0].x].every(isFinite)) bad.push(w);
      if (T.finish(0) !== 'PerkScene') { bad.push('no perk ' + w + T.name()); break; }
      const hp = Game.scene.run.hp; if (!(hp > 0 && hp <= 1)) bad.push('hp ' + hp); T.run(30); Game.scene.act(String(w % 3));
    }
    T.until('FightScene', 400); const wave = Game.scene.opts.wave; T.finish(1); return { out, bad, wave, end: T.name(), best: Progress.gBest, shadow: skinOwned('claude', 'shadow') };
  });
  ok(!g.bad.length, 'gauntlet: 11 fights with upgrades (' + g.out.join(', ') + ')' + g.bad.join());
  ok(g.end === 'RunOverScene' && g.best === 12 && g.shadow, 'gauntlet: losing ends the run, records fight 12, unlocks Shadow');
  const d = await p.evaluate(() => { const f = () => { const r = new GauntletRun(CHARS.grok, true), o = []; for (let i = 0; i < 12; i++) { o.push(r.foe.name, ...r.offer.map(q => q.id)); r.wave++; r.draw_(); } return o.join(); }; return [f() === f(), new GauntletRun(CHARS.grok).bag.length]; });
  ok(d[0], 'daily run: same fights and upgrades every time that day');
  ok(await p.evaluate(() => { const all = PERKS.flatMap(q => Array(q.max).fill(q.id)), rng = seededRng(5); let have = [], min = 9; for (let w = 1; w < 160; w++) { const o = offerPerks(have, w, rng); min = Math.min(min, o.length); if (!o.length) break; have.push((o.find(q => q.id !== 'patch') || o[0]).id); } return min >= 1 && offerPerks(all.filter(i => i !== 'patch'), 5, rng).length === 1; }), 'gauntlet: there is always an upgrade to pick, however deep the run');
  ok(await p.evaluate(() => { Game.go(new FightScene(CHARS.muse, CHARS.gemini, 'city', { mode: 'versus' })); T.finish(1); return T.name() + Game.scene.info.result; }) === 'ResultScenelose', 'versus: losing shows the result');
  // a saved match opens from the result screen and plays to the same end, without touching the record
  const rp = await p.evaluate(() => { const g = new FightScene(CHARS.gemini, CHARS.grok, 'city', { mode: 'versus', level: 3, rounds: 1, onEnd: null }); Game.go(g); g.humanIntent = () => ({ dir: 5, press: {}, hold: {} }); T.until('ResultScene', 9000); const r0 = Replays.list[0], w = Progress.losses; Game.scene.act('watch'); T.run(25); Game.scene.act('watch'); const on = T.name() === 'FightScene' && !!Game.scene.opts.replay, s = Game.scene, i0 = s.hudHtml; let n = 0; while (Game.scene === s && n++ < 9000) T.run(1); return [r0.result, on, T.name(), s.fighters[1].wins >= s.roundsToWin, Progress.losses === w]; });
  ok(rp[0] === 'lose' && rp[1] && rp[2] === 'ResultScene' && rp[3] && rp[4], 'replay: a finished match can be watched ' + rp.join(' '));
  const two = await p.evaluate(() => { const s = new SelectScene('versus'); Game.go(s); s.act('ok'); for (let i = 0; i < 5 && !s.two; i++) s.act('diff', null, 1); s.act('ok'); T.until('FightScene', 400); const g = Game.scene; T.run(260); return [g.two, g.phase, Input.isSplit]; }); ok(two[0] && two[1] === 'fight' && two[2], 'two players: a friend can be chosen as the opponent ' + two.join(' '));
  const X = () => p.evaluate(() => Game.scene.fighters.map(f => f.x)), c0 = await X(); await p.keyboard.down('a'); await p.keyboard.down('ArrowRight'); ok(await soon(p, c => Game.scene.fighters[0].x < c[0] - 15 && Game.scene.fighters[1].x > c[1] + 15, c0), 'two players: WASD moves one, the arrows move the other'); await p.keyboard.up('a'); await p.keyboard.up('ArrowRight');
  ok(await p.evaluate(() => { const q = Progress.coins, x = Progress.xp; T.finish2 = 1; const s = Game.scene, a = s.fighters[0]; s.humanIntent = f => ({ dir: 5, press: {}, hold: {}, req: f.side ? 'sHP' : '' }); for (let i = 0; i < 4000 && Game.scene === s; i++) T.run(1, () => { if (s.phase !== 'fight') return; const [a, b] = s.fighters; a.hp = Math.min(a.hp, 5); if (Math.abs(a.x - b.x) > 90) a.x = b.x - a.facing * 80; }); return T.name() === 'ResultScene' && document.querySelector('.card h1').textContent === 'Player 2 wins' && Progress.coins === q && Progress.xp === x && !Input.isSplit; }), 'two players: the result names the winner and the keyboard is shared again');
  ok(await p.evaluate(() => { Progress.coins = 0; const s = new FightScene(CHARS.claude, CHARS.grok, 'library', { mode: 'training' }); Game.go(s); const a = s.fighters[0], b = s.fighters[1]; s.tr.rec = []; let i = 0; s.humanIntent = () => { i++; return { dir: 5, press: {}, hold: {}, req: '', assist: false, guard: false, ...(i === 5 || i === 65 ? { press: { hp: true } } : {}) }; }; T.run(320); let saw = false; T.run(400, () => { if (b.state === 'attack') saw = true; }); return s.tr.dummy === 8 && saw; }), 'training: the dummy repeats what you recorded');
  ok(await p.evaluate(() => { const bad = []; for (const c of ROSTER) { const h = new HowToScene(() => {}, c); Game.go(h); const n = document.querySelectorAll('.strs > div').length; if (n < 5 || !document.querySelector('.sig')) bad.push(c.id + n); } return bad.join(); }) === '', 'move lists: every fighter shows a signature and its strings');
  ok(await p.evaluate(() => { const c = Progress.coins = 260; const s = new SelectScene('fighters'); Game.go(s); s.act('s:remix'); const same = Progress.coins === c; s.act('s:remix'); return same && Progress.coins === 10 && myDef(s.cur).skin === 'remix'; }), 'skins: asks once, then buys and equips');
  // every upgrade, alone and stacked, in a real CPU fight
  const e = await p.evaluate(() => { const bad = []; for (const q of PERKS) { const s = new FightScene(CHARS.gemini, CHARS.gpt, 'city', { mode: 'versus', demo: true, headless: true, level: 2, level1: 2, rounds: 1, mods1: applyPerks(Array(Math.min(q.max, 3)).fill(q.id)), onEnd() { s.done = 1; } }); Game.scene = s; for (let i = 0; i < 9000 && !s.done; i++) s.update(); const f = s.fighters[0]; if (!s.done || !isFinite(f.hp + f.x + f.meter)) bad.push(q.id); } return bad; });
  ok(!e.length, 'all upgrades play a full match ' + e.join());
  const t = await p.evaluate(() => {
    Progress.tutorial = false; const s = new TutorialScene(CHARS.claude); Game.go(s); const steps = [];
    for (let i = 0; i < 9000 && Game.scene === s; i++) {
      const [a, b] = s.fighters, k = s.step_; if (steps[steps.length - 1] !== k) steps.push(k);
      s.humanIntent = () => { const press = {}, d = Math.abs(a.x - b.x), out = { dir: 5, press, hold: {}, guard: false, assist: true }; if (s.okT) return out;
        if (k === 0) out.dir = i % 80 < 40 ? 6 : 4; else if (k === 1 || k === 2) { if (d > 80) out.dir = 6; else if (i % 7 === 0) press.lp = true; } else if (k === 3) { if (i % 60 === 0) press.sp = true; } else if (k === 4) out.guard = true; else if (k === 5) { out.guard = b.state === 'attack' && b.mt >= b.move.su - 2; if (out.guard && !a.inp.guard) press.gd = true; }
        else if (k === 6) { if (b.state === 'juggle' && b.vy > 2) { if (i % 7 === 0) press.lp = true; } else if (a.state === 'stand' && b.state === 'stand') { if (d > 70) out.dir = 6; else { out.dir = 2; press.hp = i % 9 === 0; } } else out.dir = a.state === 'crouch' ? 2 : 5; if (a.state === 'crouch' && i % 9 === 0 && b.state === 'stand') press.hp = true; }
        else if (k === 7) { if (d > 75) out.dir = 6; else if (i % 20 === 0) { out.guard = true; press.lp = true; } } else if (k === 8) { if (i % 20 === 0) { out.guard = true; press.su = true; } } else if (i % 30 === 0) press.su = true; return out; };
      T.run(1);
    }
    return [steps.join(''), T.name(), Progress.tutorial];
  });
  ok(t[0] === '0123456789' && t[1] === 'MenuScene' && t[2], 'tutorial: all ten lessons can be finished ' + t.join(' '));
  await p.context().close();
}
async function touch(browser, vw, vh) {
  console.log(`touch ${vw}x${vh}`); const p = await open(browser, { viewport: { width: vw, height: vh }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
  const c = await p.context().newCDPSession(p), pts = new Map();
  const send = (type) => c.send('Input.dispatchTouchEvent', { type, touchPoints: [...pts].map(([id, [x, y]]) => ({ id, x, y })) });
  const down = (id, x, y) => { pts.set(id, [x, y]); return send('touchStart'); }, move = (id, x, y) => { pts.set(id, [x, y]); return send('touchMove'); }, up = id => { pts.delete(id); return send('touchEnd'); };
  await p.waitForTimeout(300); await p.touchscreen.tap(vw / 2, vh / 2); ok(await waitScene(p, 'MenuScene'), 'tap starts');
  const small = await p.evaluate(() => [...document.querySelectorAll('#ui [data-a]')].filter(e => { const r = e.getBoundingClientRect(); return r.height < 43.5 || r.right > innerWidth + 1 || r.left < -1; }).map(e => e.dataset.a)); ok(!small.length, 'menu targets are at least 44px tall and on screen ' + small);
  await p.tap('[data-a=versus]'); ok(await waitScene(p, 'SelectScene'), 'tap opens select');
  await p.tap('[data-a="c:grok"]'); await p.waitForTimeout(250); ok(await p.evaluate(() => Game.scene.cur.id + Game.scene.step) === 'grokp1', 'first tap previews a fighter');
  await p.tap('[data-a=ok]'); await p.waitForTimeout(200); ok(await p.evaluate(() => Game.scene.step) === 'p2', 'button picks the fighter'); await p.tap('[data-a=ok]'); await waitScene(p, 'VsScene'); await p.waitForTimeout(600); await p.touchscreen.tap(vw / 2, vh / 2); ok(await waitScene(p, 'FightScene'), 'tap skips the versus card');
  await p.evaluate(() => { T.run(260); Game.scene.cpu.think = () => ({ dir: 5, press: {} }); }); await p.waitForTimeout(80);
  ok(await p.evaluate(() => Touch.visible && !document.getElementById('pad').hidden), 'on-screen controls appear');
  const F = k => p.evaluate(k => Game.scene.fighters[0][k], k), at = async s => { const b = await p.locator('.pb-' + s).boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; };
  const over = await p.evaluate(() => { const r = [...document.querySelectorAll('.pb'), document.querySelector('.stick')].map(e => { const w = e.style.width, m = /translate\(([-\d.]+)px, ?([-\d.]+)px/.exec(e.style.transform); return { x: +m[1] + parseFloat(w) / 2, y: +m[2] + parseFloat(w) / 2, r: parseFloat(w) / 2, n: e.className }; }); const bad = []; r.forEach((a, i) => { if (a.x - a.r < 0 || a.x + a.r > innerWidth || a.y + a.r > innerHeight) bad.push(a.n + ' off screen'); r.forEach((b, j) => { if (j > i && Math.hypot(a.x - b.x, a.y - b.y) < (a.r + b.r) * .9) bad.push(a.n + '/' + b.n); }); }); return bad; }); ok(!over.length, 'controls do not overlap or leave the screen ' + over);
  const sx = vw * .2, sy = vh * .74, x0 = await F('x'); await down(1, sx, sy); await move(1, sx + 45, sy); ok(await soon(p, x => Game.scene.fighters[0].x > x + 15, x0), 'stick walks');
  await p.evaluate(() => { const s = Game.scene, u = s.update; s.update = function () { u.call(this); if (['attack', 'throwing'].includes(this.fighters[0].state)) window.sawPunch = true; }; });
  await down(2, ...await at('lp')); ok(await soon(p, () => window.sawPunch), 'second finger punches while the first holds the stick'); await up(2);
  await up(1); await p.waitForTimeout(500); await down(3, ...await at('gd')); ok(await soon(p, () => Game.scene.fighters[0].inp.guard), 'Guard button guards'); await up(3); await p.waitForTimeout(80); ok(!await p.evaluate(() => Input.held('gd')), 'Guard releases');
  const y0 = await F('y'); await down(4, sx, sy); await move(4, sx, sy - 50); ok(await soon(p, y => Game.scene.fighters[0].y < y - 5, y0), 'stick up jumps'); await up(4);
  await p.evaluate(() => { T.run(60); Game.scene.fighters[0].meter = 100; }); await p.waitForTimeout(80); await down(5, ...await at('su')); ok(await soon(p, () => Game.scene.fighters[0].stats.supers === 1), 'Super button works when the meter is full'); await up(5);
  await p.tap('.pausebtn'); await p.waitForTimeout(150); ok(await p.evaluate(() => Game.scene.paused && !Touch.visible), 'pause button pauses and hides the controls'); await p.tap('[data-a=resume]'); await p.waitForTimeout(150); ok(await p.evaluate(() => !Game.scene.paused && Touch.visible), 'resume brings them back');
  await p.setViewportSize({ width: vh, height: vw }); await p.waitForTimeout(300); ok(await p.evaluate(() => Render.portrait === (innerWidth < innerHeight * .95)), 'rotating mid-fight re-lays out');
  await p.context().close();
}
(async () => {
  const b = await require('./browser')('chromium');
  for (const r of await Promise.allSettled([keyboard(b), modes(b), touch(b, 390, 844), touch(b, 740, 360)])) if (r.status === 'rejected') { fails++; console.log('  FAIL crashed: ' + r.reason.stack.slice(0, 500)); }
  await b.close(); const u = [...new Set(problems)]; ok(!u.length, 'no page errors ' + u.join('\n'));
  console.log(fails ? `\n${fails} failed` : '\nall passed'); process.exit(fails ? 1 : 0);
})();
