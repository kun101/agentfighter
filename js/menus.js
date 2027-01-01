'use strict';
// ---------- Menus and game modes ----------
const CREDIT = '<svg class="cr" viewBox="0 0 24 24" aria-label="credits"><path d="M12 1.500l9.500 5.300v10.400L12 22.500l-9.500-5.300V6.800z"/><path class="in" d="M12 6.500l5 2.800v5.400l-5 2.800-5-2.800V9.300z"/></svg>';
const BACK = '<button class="backb" data-a="back" aria-label="Back"><svg viewBox="0 0 24 24"><path d="M15.500 3.500L7 12l8.500 8.500" fill="none" stroke="currentColor" stroke-width="4.500" stroke-linejoin="miter"/></svg></button>';
const nice = s => s.charAt(0) + s.slice(1).toLowerCase();
const nm = d => d.isAGI ? 'A.G.I.' : nice(d.name);
const kindOf = d => nice(d.archetype.split('·')[0].trim()) + (d.archetype.includes('·') ? ', ' + d.archetype.split('·')[1].trim().toLowerCase() : '');
const me = () => CHARS[Progress.last] || CHARS.claude;
const wallet = () => `<span class="wallet">${CREDIT}${Progress.coins.toLocaleString('en-US')}</span>`;
const adjRow = (a, l, v, off) => `<button class="row" data-a="${a}" data-adj><span>${l}</span><b${off ? ' class="off"' : ''}>${v}</b></button>`;
const clock = f => { const s = Math.round(f / 60); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };

// where the big fighter stands on a menu screen
const spot = (k = 1) => Render.portrait ? { x: W * .5, y: H * .43, s: H * .39 / 225 * k } : { x: W * .735, y: H * .985, s: 1.95 * k };
function menuActor(ctx, slot, def, t, o = {}) {
  const p = o.at || spot(), s = p.s / Math.max(1, (def.scale || 1) * .98) * (o.k || 1);
  if (in3d()) { Menu3.actors.push({ def, x: p.x + (o.dx || 0), y: p.y, s, face: o.face || 1, pose: o.pose || idlePose(t, def), expr: o.expr, yaw: o.yaw == null ? 48 : o.yaw }); return; }
  ctx.fillStyle = 'rgba(20,16,28,.42)'; ctx.beginPath(); ctx.ellipse(p.x, p.y, 88 * s, 12 * s, 0, 0, 7); ctx.fill();
  drawActor(ctx, slot, def, p.x + (o.dx || 0), p.y, s, o.face || 1, o.pose || idlePose(t, def), { t, groundY: 0, expr: o.expr });
}
class MenuBase {
  constructor() { this.t = 0; }
  update() { this.t++; if (Input.pressed('fullscreen')) toggleFullscreen(); }
  leave() { clearActors(); }
  col() { return me().color; }
  draw(ctx) { posterBg(ctx, this.col(), this.t, { dim: .32 }); }
  // canvas y of an element's top edge, so painted panels follow the real layout (upright phones)
  topOf(q, dflt) {
    const k = q + W + H; if (this._k !== k || this.t % 30 === 1) { const e = UI.$(q); this._k = k; this._top = e ? e.getBoundingClientRect().top / Render.scale : dflt; }
    return clamp(this._top, H * .2, H * .6);
  }
}

// ============ TITLE ============
class TitleScene extends MenuBase {
  enter() {
    Sound.playMusic('title');
    UI.mount(this, 'title', `<h1 class="logo"><span>Tech</span><span>Fighter</span></h1><p class="tag">Battle of the Bots</p><button class="press" data-a="go">${TOUCH ? 'Tap to start' : 'Press any key'}</button>`);
  }
  act() { this.go(); }
  tap() { this.go(); }
  go() { if (this.t < 8) return; Sound.play('confirm'); Sound.voice('title'); Game.go(new MenuScene()); }
  update() {
    super.update();
    if (Input.any() && !Input.pressed('fullscreen') && Game.scene === this) { this.go(); return; }
    if (this.t > 60 * 24) { const a = choice(ROSTER), b = choice(ROSTER.filter(c => c !== a)); Game.go(new FightScene(a, b, b.stage, { mode: 'demo', demo: true, level: 2.4, level1: 2.4, rounds: 1 })); }
  }
  draw(ctx) {
    const t = this.t, P = Render.portrait, k = Ease.outCubic(clamp(t / 34, 0, 1));
    posterBg(ctx, '#E8262B', t, { cx: W / 2, cy: H * (P ? .7 : .8), stage: 'core' });
    if (in3d()) { // the whole roster in the arena, camera pushing in
      const L = P ? [['claude', 0, .5, 1], ['grok', -.78, -.7, 1], ['gemini', .8, -.6, -1], ['gpt', -.75, -2.4, 1], ['muse', .85, -2.4, -1], ['deepseek', .05, -3.4, 1]] : [['claude', -.35, .7, 1], ['grok', .62, .35, -1], ['gpt', -1.65, -.2, 1], ['gemini', 1.72, -.1, -1], ['deepseek', -2.75, -1.1, 1], ['muse', 2.85, -1.1, -1]];
      const e = Ease.outCubic(clamp(t / 120, 0, 1)), dr = REDUCED_MOTION ? 0 : Math.sin(t * .005) * .35;
      Menu3.custom = { id: this, stage: 'core', dim: .62, actors: L.map(([id, x, z, f], i) => ({ def: CHARS[id], pose: idlePose(t + i * 17, CHARS[id]), x, z, face: f, yaw: 40, look: 50, expr: 'angry', reset: t < 3 })), cam: P ? { p: [dr, .75, 8.6 - e * 1.1], t: [0, 1.95, 0], fov: 40 } : { p: [dr, .62, 7.4 - e * 1.2], t: [0, 1.72, 0], fov: 37 } };
      const g = ctx.createLinearGradient(0, 0, 0, H * .45); g.addColorStop(0, 'rgba(6,4,10,.75)'); g.addColorStop(1, 'rgba(6,4,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H * .45); return;
    }
    // [who, x, y, size, facing]: back row first
    const lift = P ? 0 : H * .06, R = P ? [['deepseek', .27, .74, 1.55, 1], ['muse', .75, .735, 1.5, -1], ['gpt', .5, .71, 1.45, 1], ['gemini', .82, .985, 1.75, -1], ['grok', .2, .985, 1.75, 1], ['claude', .5, 1.0, 1.95, 1]]
      : [['deepseek', .13, 1.0, 1.6, 1], ['muse', .87, 1.0, 1.55, -1], ['gpt', .29, 1.02, 1.62, 1], ['gemini', .715, 1.02, 1.66, -1], ['grok', .59, 1.06, 1.8, -1], ['claude', .425, 1.07, 1.88, 1]];
    R.forEach(([id, x, y, s, f], i) => {
      const d = CHARS[id], kk = Ease.outBack(clamp((t - i * 5) / 24, 0, 1)), sz = s * (P ? H / 1080 : Math.min(.86, W / 1050));
      drawActor(ctx, 'ti' + i, d, W * x, H * y + lift + (1 - kk) * 300, sz, f, idlePose(t + i * 17, d), { t: t + i * 9, groundY: 0, expr: i % 2 ? 'angry' : 'normal' });
    });
    ctx.fillStyle = OUT; ctx.save(); ctx.translate(0, H); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -H * (P ? .1 : .13) * k); ctx.lineTo(W, -H * (P ? .075 : .09) * k); ctx.lineTo(W, 0); ctx.fill(); ctx.restore();
  }
}

// ============ MAIN MENU ============
class MenuScene extends MenuBase {
  enter() {
    Sound.playMusic('title');
    this.def = myDef(me());
    const L = levelInfo(Progress.xp), d = Progress.daily, isToday = d.day === today(), clr = Object.keys(Progress.cleared).length;
    const first = !Progress.tutorial;
    const G = `<button class="slab hero" data-a="gauntlet" ${first ? '' : 'data-first'}><b>Gauntlet</b><span>One health bar, endless fights. Pick an upgrade after every win.</span>${Progress.gBest ? `<i>Best: fight ${Progress.gBest}</i>` : ''}</button>`;
    UI.mount(this, 'menu', `<header><button class="prof" data-a="feats"><b>${L.lv}</b><span><strong>${esc(L.title)}</strong><i class="bar"><u style="width:${L.have / L.need * 100}%"></u></i></span></button>${wallet()}</header>
      <nav>${first ? '<button class="slab hero learn" data-a="tutorial" data-first><b>Learn to fight</b><span>Ten short lessons, about two minutes. Pays 100 credits.</span></button>' : ''}${G}
      <button class="slab" data-a="daily"><b>Daily run</b><span>${isToday && d.wave ? `Today: fight ${d.wave}` : 'New fights every day'}</span></button>
      <button class="slab" data-a="arcade"><b>Arcade</b><span>${clr ? `Cleared with ${clr} of 6` : 'Six fights, one final boss'}</span></button>
      <button class="slab" data-a="versus"><b>Versus</b><span>Against the CPU or a friend</span></button>
      <button class="slab" data-a="training"><b>Training</b><span>Practice combos</span></button>
      <div class="mini"><button data-a="fighters">Fighters</button><button data-a="feats">Feats</button><button data-a="replays">Replays</button><button data-a="howto">How to play</button><button data-a="options">Options</button></div></nav>`);
  }
  act(a) {
    Sound.play('confirm');
    if (a === 'tutorial') Game.go(new TutorialScene(myDef(me())));
    else if (a === 'howto') Game.go(new HowToScene(() => Game.go(new MenuScene())));
    else if (a === 'options') Game.go(new OptionsScene(() => Game.go(new MenuScene())));
    else if (a === 'feats') Game.go(new FeatsScene());
    else if (a === 'replays') Game.go(new ReplaysScene());
    else Game.go(new SelectScene(a));
  }
  back() { Game.go(new TitleScene()); }
  draw(ctx) {
    const t = this.t, d = this.def, P = Render.portrait;
    posterBg(ctx, d.color, t, P ? { cx: W / 2, cy: H * .25, def: d } : { def: d });
    ghostWord(ctx, d.name, P ? W / 2 : W * .73, P ? H * .2 : H * .36, P ? W * .92 : W * .46, _lum(d.color) > .55 ? 'rgba(20,16,28,.13)' : 'rgba(255,255,255,.2)');
    const cut = P ? this.topOf('nav', H * .5) - 6 : 0;
    if (P) inkSlab(ctx, [[-20, cut - 2], [W + 20, cut - 22], [W + 20, H + 20], [-20, H + 20]]);
    else inkSlab(ctx, [[-20, -20], [H * .985, -20], [H * .93, H + 20], [-20, H + 20]]);
    const p = spot(), k = Ease.outCubic(clamp(t / 18, 0, 1));
    if (P) { p.y = cut - 8; p.s = Math.min(H * .4, cut - 78 - (Render.insT || 0)) / 245; }
    menuActor(ctx, 'menu', d, t, { at: { x: p.x + (1 - k) * 120, y: p.y, s: p.s }, face: P ? 1 : -1, pose: t % 620 > 520 ? lerpPose(idlePose(t, d), [].concat(poseOf(d, 'taunt'))[0], Math.sin((t % 620 - 520) / 100 * Math.PI)) : undefined });
  }
}

// ============ CHARACTER SELECT ============
class SelectScene extends MenuBase {
  constructor(mode) { super(); this.mode = mode; this.step = 'p1'; this.cur = me(); this.p1 = null; this.stage = null; this.sw = 0; this.mark = 0; }
  enter() { Sound.playMusic('select'); Sound.voice('choose'); this.render(); }
  col() { return this.cur.color; }
  head() { return this.step === 'p2' ? 'Choose an opponent' : this.mode === 'fighters' ? 'Fighters' : 'Choose your fighter'; }
  cta() { return this.step === 'p2' ? `Fight ${nm(this.cur)}` : this.mode === 'fighters' ? `Play as ${nm(this.cur)}` : this.mode === 'versus' || this.mode === 'training' ? `Pick ${nm(this.cur)}` : `Start as ${nm(this.cur)}`; }
  detail() {
    const d = this.cur, b = d.bars, xp = Progress.mastery[d.id] || 0, sp = d.specials;
    const bars = Object.entries({ Power: b.power, Speed: b.speed, Range: b.range, Defense: b.defense }).map(([k, v]) => `<div><span>${k}</span><i>${'<u class="on"></u>'.repeat(v)}${'<u></u>'.repeat(5 - v)}</i></div>`).join('');
    const notes = [Progress.cleared[d.id] ? 'Arcade cleared' : '', Progress.gBy[d.id] ? `Gauntlet best: fight ${Progress.gBy[d.id]}` : '', xp ? `${xp.toLocaleString('en-US')} XP earned` : ''].filter(Boolean).join(', ');
    return `<h2 style="--n:${d.name.length}">${nm(d)}</h2><p class="kind">${kindOf(d)}</p><div class="stats">${bars}</div><p class="blurb">${esc(d.blurb)}</p>${this.mode === 'fighters' ? `<p class="kind">${notes || 'Not played yet'}</p>` : `<p class="kind sup">Super: ${esc(sp.super.name)}</p>`}`;
  }
  skins() {
    const id = this.cur.id, eq = skinOwned(id, Progress.equip[id]) ? Progress.equip[id] || 'std' : 'std';
    return SKINS.map(s => { const own = skinOwned(id, s.id); return `<button data-a="s:${s.id}" class="skin${eq === s.id ? ' eq' : ''}${own ? '' : ' lock'}" aria-label="${s.name}">${head(id, { skin: s.id, k: .36 })}<span>${own ? s.name : s.need ? 'Locked' : CREDIT + s.cost}</span></button>`; }).join('');
  }
  render(keep) {
    const tiles = ROSTER.map(c => `<button class="tile${c === this.cur ? ' cur' : ''}" data-a="c:${c.id}" ${c === this.cur ? 'data-first' : ''} style="--c:${c.color}">${head(c.id, { skin: this.step === 'p1' ? myDef(c).skin || 'std' : 'std', k: .36 })}<span>${nm(c)}</span></button>`).join('');
    const extra = this.step === 'p1' ? `<div class="skins">${this.skins()}</div>` : `<div class="rules">${adjRow('stage', 'Stage', this.stage ? STAGES[this.stage].name : 'Home stage')}${this.mode === 'versus' ? adjRow('diff', 'Opponent', this.two ? Settings.assist2 ? 'P2, auto-combo' : 'Player 2' : DIFF_NAMES[Settings.difficulty] + ' CPU') + adjRow('rounds', 'Rounds to win', Settings.rounds) : ''}</div>`;
    UI.mount(this, 'select ' + this.step, `<header>${BACK}<h1>${this.head()}</h1>${wallet()}</header><section class="detail">${this.detail()}</section><div class="tiles">${tiles}</div>${extra}<button class="big go" data-a="ok">${this.cta()}</button>`, keep);
  }
  setCur(c) {
    if (c === this.cur) return false;
    this.cur = c; this.sw = this.t; this.mark = performance.now(); clearActors();
    UI.$('.detail').innerHTML = this.detail(); UI.$('.go').textContent = this.cta();
    UI.$$('.tile').forEach(e => e.classList.toggle('cur', e.dataset.a === 'c:' + c.id));
    this.stale = this.step === 'p1';
    return true;
  }
  onSelect(a) {
    if (a.startsWith('c:')) this.setCur(CHARS[a.slice(2)]);
  }
  update() { super.update(); if (this.stale && this.t - this.sw > 6) { this.stale = false; if (Game.scene === this) this.render(true); } }
  act(a, el, d) {
    if (a === 'back') { this.back(); return; }
    if (a.startsWith('c:')) {
      const c = CHARS[a.slice(2)], moved = this.setCur(c) || performance.now() - this.mark < 60;
      if (moved || Input.device === 'touch') { Sound.play('cursor'); return; } // first tap looks, the button confirms
      this.choose();
    } else if (a === 'ok') this.choose();
    else if (a.startsWith('s:')) {
      const s = SKIN[a.slice(2)], id = this.cur.id;
      if (skinOwned(id, s.id)) { Progress.equip[id] = s.id; saveProgress(); Sound.play('confirm'); }
      else if (s.need) { Sound.play('back'); UI.toast(s.name, s.how, this.cur.color); return; }
      else if (this.buy !== id + s.id && Progress.coins >= s.cost) { this.buy = id + s.id; Sound.play('cursor'); UI.toast(`Buy ${s.name} for ${nm(this.cur)}?`, `Costs ${s.cost} credits. Select it again to buy.`, '#FFD02E'); return; }
      else if (buySkin(id, s.id)) { Progress.equip[id] = s.id; saveProgress(); Sound.play('coin'); Sound.voice('perfect'); }
      else { Sound.play('back'); UI.toast('Not enough credits', `${s.name} costs ${s.cost}. You earn credits in every mode.`, '#FF5A3C'); return; }
      clearActors(); this.render(true);
    } else if (a === 'stage') { const k = [null, ...Object.keys(STAGES)], i = k.indexOf(this.stage); this.stage = k[(i + d + k.length) % k.length]; Sound.play('cursor'); this.render(true); }
    else if (a === 'diff') { const was = this.two, i = ((this.two ? Settings.assist2 ? 5 : 4 : Settings.difficulty) + d + 6) % 6; this.two = i >= 4; if (this.two) Settings.assist2 = i === 5; else Settings.difficulty = i; if (this.two && !was) UI.toast('Two players', TOUCH ? 'Player 2 needs a gamepad or a keyboard.' : 'Player 1: WASD and U I J K. Player 2: arrows and the number pad, or a gamepad.', '#4DE3FF'); saveSettings(); Sound.play('cursor'); this.render(true); }
    else if (a === 'rounds') { Settings.rounds = (Settings.rounds - 1 + d + 3) % 3 + 1; saveSettings(); Sound.play('cursor'); this.render(true); }
  }
  back() { if (this.step === 'p2') { this.step = 'p1'; this.cur = this.p1.base || this.p1; clearActors(); this.render(); } else Game.go(new MenuScene()); }
  choose() {
    Sound.play('confirm'); Sound.voice(this.cur.id);
    if (this.step === 'p1') {
      Progress.last = this.cur.id; saveProgress(); this.p1 = myDef(this.cur); enqueueWarm(this.p1);
      if (this.mode === 'fighters') { Game.go(new MenuScene()); return; }
      if (this.mode === 'arcade') { new ArcadeRun(this.p1).next(); return; }
      if (this.mode === 'gauntlet' || this.mode === 'daily') { new GauntletRun(this.p1, this.mode === 'daily').next(); return; }
      this.step = 'p2'; this.cur = choice(ROSTER.filter(c => c !== (this.p1.base || this.p1))); this.sw = this.t; clearActors(); this.render(); return;
    }
    // a mirror match wears another skin so the two are easy to tell apart
    const same = this.cur === (this.p1.base || this.p1), foe = same ? skinDef(this.cur, this.p1.skin === 'remix' ? 'ink' : 'remix') : this.cur;
    const o = { mode: this.mode, two: this.mode === 'versus' && !!this.two, onEnd: null };
    Game.go(this.mode === 'training' ? new FightScene(this.p1, foe, this.stage || foe.stage, o) : new VsScene(this.p1, foe, this.stage || foe.stage, o));
  }
  draw(ctx) {
    const t = this.t, d = this.step === 'p1' ? myDef(this.cur) : this.cur, P = Render.portrait, k = Ease.outCubic(clamp((t - this.sw) / 12, 0, 1));
    posterBg(ctx, d.color, t, P ? { cx: W * .66, cy: H * .28, def: d, stage: this.step === 'p2' && this.stage } : { cx: W * .5, def: d, stage: this.step === 'p2' && this.stage });
    const cut = P ? this.topOf('.tiles', H * .5) - 8 : 0;
    if (P) inkSlab(ctx, [[-20, cut], [W + 20, cut - 20], [W + 20, H + 20], [-20, H + 20]]);
    else { inkSlab(ctx, [[-20, -20], [W * .4, -20], [W * .345, H + 20], [-20, H + 20]]); inkSlab(ctx, [[W * .725, -20], [W + 20, -20], [W + 20, H + 20], [W * .67, H + 20]]); }
    const at = P ? { x: W * .72, y: cut - 8, s: Math.min(H * .42, cut - 80 - (Render.insT || 0)) / 250 } : { x: W * .53, y: H * .97, s: Math.min(1.9, W / 500) };
    at.x += (1 - k) * (this.step === 'p1' ? -90 : 90);
    menuActor(ctx, 'sel', d, t, { at, face: this.step === 'p1' ? 1 : -1, expr: this.step === 'p2' ? 'angry' : undefined });
  }
}

// ============ VERSUS CARD ============
class VsScene extends MenuBase {
  constructor(p1, p2, stage, opts) { super(); this.p1 = p1; this.p2 = p2; this.stage = stage; this.opts = opts; }
  enter() { if (in3d()) G3.stage(this.stage); Sound.playMusic(this.p2.music); Sound.play('super'); Sound.voice(this.opts.boss && this.p2.isAGI ? 'agi' : 'versus', .3); enqueueWarm(this.p1); enqueueWarm(this.p2); UI.mount(this, 'vs', ''); }
  tap() { this.skip = true; }
  update() { super.update(); if (this.t === 70 && !this.p2.isAGI) Sound.voice(this.p2.id); if (Input.confirm()) this.skip = true; if (this.ready3() && (this.t > 170 || (this.t > 26 && this.skip))) Game.go(new FightScene(this.p1, this.p2, this.stage, this.opts)); }
  draw(ctx) {
    const t = this.t, P = Render.portrait, k = Ease.outCubic(clamp(t / 16, 0, 1)), a = this.p1, b = this.p2;
    if (in3d()) { this.draw3(ctx, t, P, k, a, b); return; }
    ctx.save(); posterBg(ctx, a.color, t, P ? { cx: W * .3, cy: H * .75 } : { cx: W * .22 }); ctx.restore();
    ctx.save(); ctx.beginPath();
    if (P) { ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H * .44); ctx.lineTo(0, H * .56); } else { ctx.moveTo(W * .57, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H); ctx.lineTo(W * .43, H); }
    ctx.clip(); posterBg(ctx, b.color, t, P ? { cx: W * .7, cy: H * .3 } : { cx: W * .8 }); ctx.restore();
    const sl = (1 - k) * 420, dr = t * .12;
    if (P) {
      ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H * .44); ctx.lineTo(0, H * .56); ctx.clip(); menuActor(ctx, 'v2', b, t, { at: { x: W * .68 + sl - dr, y: H * .6, s: H / 470 }, face: -1, expr: 'angry' }); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.moveTo(0, H * .56); ctx.lineTo(W, H * .44); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.clip(); menuActor(ctx, 'v1', a, t, { at: { x: W * .32 - sl + dr, y: H * 1.04, s: H / 470 }, expr: 'angry' }); ctx.restore();
    } else {
      const s = Math.min(2.5, W / 380);
      ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W * .57, 0); ctx.lineTo(W * .43, H); ctx.lineTo(0, H); ctx.clip(); menuActor(ctx, 'v1', a, t, { at: { x: W * .23 - sl + dr, y: H * 1.12, s }, expr: 'angry' }); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.moveTo(W * .57, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H); ctx.lineTo(W * .43, H); ctx.clip(); menuActor(ctx, 'v2', b, t, { at: { x: W * .77 + sl - dr, y: H * 1.12, s }, face: -1, expr: 'angry' }); ctx.restore();
    }
    ctx.strokeStyle = OUT; ctx.lineWidth = 16; ctx.beginPath(); if (P) { ctx.moveTo(-10, H * .561); ctx.lineTo(W + 10, H * .439); } else { ctx.moveTo(W * .575, -10); ctx.lineTo(W * .425, H + 10); } ctx.stroke();
    const n = (s, x, y, al, max) => { ctx.font = `400 100px ${FONT}`; const z = Math.min(P ? 84 : 92, max / ctx.measureText(s).width * 100); disp(ctx, s, x, y, z, '#fff', { align: al, drop: 4, sw: 13 }); };
    n(b.name, W - 26 + sl * .6, P ? 96 + (Render.insT || 0) : 98, 'right', P ? W * .86 : W * .42); n(a.name, 26 - sl * .6, H - 34, 'left', P ? W * .86 : W * .42);
    const pop = t < 12 ? 0 : 1 + Math.max(0, 1 - (t - 12) / 9) * 1.4;
    if (pop) { ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(pop, pop); ctx.rotate(-.1); ctx.fillStyle = OUT; ctx.beginPath(); for (let i = 0; i < 24; i++) { const r = i % 2 ? 66 : 92, q = i / 24 * Math.PI * 2; ctx.lineTo(Math.cos(q) * r, Math.sin(q) * r); } ctx.fill(); disp(ctx, 'VS', -3, 31, 80, '#FFD02E', { align: 'center', stroke: false }); ctx.restore(); }
    if (this.opts.card) disp(ctx, this.opts.card, P ? 26 : 26, P ? H * .61 + 40 : 52, 32, '#fff', { drop: 2 });
    if (t < 8) { ctx.fillStyle = `rgba(255,255,255,${Settings.flashes ? 1 - t / 8 : 0})`; ctx.fillRect(0, 0, W, H); }
  }
}

VsScene.prototype.draw3 = function (ctx, t, P, k, a, b) {
  posterBg(ctx, b.color, t, { stage: this.stage }); const e = Ease.outCubic(clamp(t / 30, 0, 1)), u = t * .0012, pz = (d, i) => lerpPose(idlePose(t + i * 20, d), [].concat(poseOf(d, 'taunt'))[0], .25 * Math.sin(clamp((t - 30 - i * 40) / 60, 0, 1) * Math.PI));
  Menu3.custom = { id: this, stage: this.stage, dim: .55, actors: [{ def: a, pose: pz(a, 0), x: P ? -.5 - (1 - e) : -1.28 - (1 - e) * 2, z: P ? .25 : 0, face: 1, yaw: 34, look: 34, expr: 'angry', reset: t < 3 }, { def: b, pose: pz(b, 1), x: P ? .5 + (1 - e) : 1.28 + (1 - e) * 2, z: P ? -1.1 : 0, face: -1, yaw: 34, look: 34, expr: 'angry', reset: t < 3 }], cam: P ? { p: [-.25 + u, .9, 6.3 - u * 2], t: [0, 1.28, 0], fov: 38 } : { p: [-.3 + u * 2, .72, 5.3 - u * 2], t: [0, 1.3, 0], fov: 34, roll: -.03 } };
  const shade2 = (y0, y1) => { const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(6,4,10,.85)'); g.addColorStop(1, 'rgba(6,4,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), W, Math.abs(y1 - y0)); }; shade2(0, H * .34); shade2(H, H * .66);
  const sl = (1 - k) * 420, nmx = P ? W * .8 : W * .44, n = (d, x, y, al) => { ctx.font = `400 100px ${FONT}`; const z = Math.min(P ? 78 : 80, nmx / ctx.measureText(d.name).width * 100), c = _lum(d.color) < .2 ? '#fff' : d.color; ctx.fillStyle = c; const w = ctx.measureText(d.name).width * z / 100; ctx.save(); ctx.transform(1, 0, -.16, 1, 0, 0); ctx.restore(); ctx.fillRect(al === 'left' ? x : x - w, y + 12, w * k, 4); disp(ctx, d.name, x, y, z, '#fff', { align: al, sw: 8 }); };
  n(a, 30 - sl, H - 38, 'left'); n(b, W - 30 + sl, P ? 100 + (Render.insT || 0) : 96, 'right');
  const pop = t < 12 ? 0 : 1 + Math.max(0, 1 - (t - 12) / 9) * 1.6; if (pop) { ctx.save(); ctx.translate(W / 2, H * (P ? .8 : .52)); ctx.scale(pop, pop); const g = ctx.createLinearGradient(0, -50, 0, 50); g.addColorStop(0, '#fff3b0'); g.addColorStop(.5, '#ffb81e'); g.addColorStop(1, '#c2410c'); disp(ctx, 'VS', 0, 44, 124, g, { align: 'center', sw: 12 }); ctx.restore(); }
  if (this.opts.card) disp(ctx, this.opts.card, 30, P ? 44 + (Render.insT || 0) : 52, 30, '#fff', { sw: 6 });
  if (t > 60 && !this.ready3()) disp(ctx, 'Loading', W - 30, H - 38, 26, '#fff', { align: 'right', sw: 5 });
  if (t < 8) { ctx.fillStyle = `rgba(255,255,255,${Settings.flashes ? 1 - t / 8 : 0})`; ctx.fillRect(0, 0, W, H); }
};
VsScene.prototype.ready3 = function () { return !in3d() || this.t > 1500 || G3.loaded([this.p1, this.p2].map(d => (d.base || d).id), this.stage); };

// ---------- shared result pieces ----------
function rewardHtml(pay, feats) {
  const L = pay.after, from = pay.ups ? 0 : pay.before.have / pay.before.need * 100;
  return `<div class="reward"><div class="lvl"><b>${L.lv}</b><span><strong>${esc(L.title)}</strong><i class="bar"><u style="--from:${from}%;--to:${L.have / L.need * 100}%"></u></i></span></div><p><em>+${pay.xp} XP</em><em>${CREDIT}+${pay.coins + pay.bonus + feats.reduce((n, f) => n + f.pay, 0)}</em></p>${pay.ups ? `<p class="up">Level up! You are now level ${L.lv}.</p>` : ''}${feats.map(f => `<p class="up">Feat: ${esc(f.name)}. ${esc(f.desc)}.</p>`).join('')}</div>`;
}
function nextSkinHint(def) {
  const b = def.base || def, s = SKINS.find(q => q.cost && !skinOwned(b.id, q.id)); if (!s) return '';
  const left = s.cost - Progress.coins;
  return left > 0 ? `<p class="hint">${left} more credits for ${nm(b)}'s ${s.name} skin</p>` : `<p class="hint">You can afford ${nm(b)}'s ${s.name} skin</p>`;
}

// ============ RESULT ============
class ResultScene extends MenuBase {
  constructor(info) {
    super(); this.info = info; const w = info.result === 'win'; if (info.opts.two) return; // friends play for pride, not credits
    this.g = gradeMatch(info); this.pay = payout((w ? 70 : 30) + Math.round(this.g.total / 8), (w ? 20 : 6) + Math.round(this.g.total / 40), (info.p1.base || info.p1).id); this.feats = checkFeats();
  }
  col() { return (this.info.result === 'lose' ? this.info.p2 : this.info.p1).color; }
  enter() {
    const i = this.info, r = i.result, arc = i.opts.arcade, who = r === 'lose' ? i.p2 : i.p1; this.who = who; this.line = choice(who.wins);
    Sound.playMusic(r === 'win' ? 'select' : 'title'); if (this.pay && this.pay.ups) Sound.voice('levelup', 1.6);
    const two = i.opts.two;
    UI.mount(this, 'result', `<div class="card"><header><h1>${r === 'draw' ? 'Draw' : two ? `Player ${r === 'win' ? 1 : 2} wins` : r === 'win' ? 'You win' : 'You lose'}</h1>${two ? '' : `<div class="grade g${this.g.grade}">${this.g.grade}</div>`}</header>
      ${two ? '' : `<table>${this.g.parts.map(p => `<tr><td>${p[0]}</td><td>${p[1]}</td><td>${p[2]}</td></tr>`).join('')}</table>${rewardHtml(this.pay, this.feats)}${nextSkinHint(i.p1)}`}
      <div class="btns">${arc ? '<button class="big" data-a="next" data-first>Next fight</button>' : '<button class="big" data-a="again" data-first>Rematch</button><button class="row" data-a="change"><span>Change fighters</span></button>'}<button class="row" data-a="watch"><span>Watch replay</span></button><button class="row" data-a="menu"><span>${arc ? 'Leave Arcade' : 'Menu'}</span></button></div></div><blockquote>${esc(this.line)}</blockquote>`);
  }
  update() { super.update(); if (this.info.opts.two) return; if (this.t === 32) Sound.play('stamp'); if (this.t === 60) Sound.play('coin'); }
  act(a) {
    if (this.t < 20) return; Sound.play('confirm'); const i = this.info;
    if (a === 'watch') { const r = Replays.list[0], back = () => { Game.scene = null; this.t = 99; Game.go(this); }; if (r) Game.go(openReplay(r, { onEnd: back, onQuit: back })); return; }
    if (a === 'next') i.opts.arcade.next(); else if (a === 'again') Game.go(new FightScene(i.p1, i.p2, i.stage, i.opts)); else if (a === 'change') Game.go(new SelectScene('versus')); else Game.go(new MenuScene());
  }
  back() { Game.go(new MenuScene()); }
  draw(ctx) { const d = this.who; posterBg(ctx, this.col(), this.t, { cy: Render.portrait ? H * .2 : null, stage: this.info.stage }); menuActor(ctx, 'res', d, this.t, { face: Render.portrait ? 1 : -1, at: Render.portrait ? { x: W * .72, y: H * .35, s: H * .27 / 225 } : { x: W * .77, y: H * .98, s: 1.7 }, pose: lerpPose(idlePose(this.t, d), [].concat(poseOf(d, 'win'))[0], .9), expr: 'happy' }); }
}

// ============ ARCADE ============
class ArcadeRun {
  constructor(p1) {
    this.p1 = p1; this.order = shuffle(ROSTER.filter(c => c !== (p1.base || p1))).concat([agiDef(p1)]);
    this.idx = 0; this.continues = 0; this.frames = 0;
  }
  // climbs through the ladder; the boss fights at full strength for the chosen difficulty
  level() { return clamp(Settings.difficulty - .4 + this.idx * .1 + (this.idx === 5 ? .25 : 0), 0, 3); }
  next() {
    const foe = this.order[this.idx], boss = !!foe.isAGI;
    Game.go(new VsScene(this.p1, foe, foe.stage, { mode: 'arcade', level: this.level(), arcade: this, boss, hp2: boss ? 1.15 : 1, card: boss ? 'Final boss' : `Fight ${this.idx + 1} of 6`, onEnd: i => this.onEnd(i) }));
  }
  onEnd(info) {
    this.frames += info.frames;
    if (info.result === 'win') {
      if (++this.idx >= this.order.length) { const id = (this.p1.base || this.p1).id; this.firstClear = !Progress.cleared[id]; Progress.cleared[id] = true; this.pay = payout(400, 150, id); this.feats = checkFeats(); Game.go(new EndingScene(this)); return; }
      enqueueWarm(this.order[this.idx]); Game.go(new ResultScene(info));
    } else { payout(30, 6, (this.p1.base || this.p1).id); checkFeats(); Game.go(new ContinueScene(this, info)); }
  }
}
class ContinueScene extends MenuBase {
  constructor(run, info) { super(); this.run = run; this.info = info; this.count = 10; }
  col() { return '#3B1420'; }
  enter() {
    Sound.stopMusic(); Sound.voice('cont');
    const foe = this.info.p2;
    UI.mount(this, 'cont', `<h1>Continue?</h1><div class="count">10</div><p>${esc(choice(foe.wins))}</p><div class="btns"><button class="big" data-a="yes" data-first>Try again</button><button class="row" data-a="no"><span>Give up</span></button></div>`);
  }
  update() { super.update(); if (this.t % 66 === 0) { if (--this.count < 0) { this.act('no'); return; } const c = UI.$('.count'); if (c) { c.textContent = this.count; c.classList.remove('p'); void c.offsetWidth; c.classList.add('p'); } Sound.play('tick'); } }
  act(a) { if (this.t < 15) return; if (a === 'yes') { Sound.play('confirm'); this.run.continues++; this.run.next(); } else { Sound.voice('gameover'); Game.go(new MenuScene()); } }
  back() { this.act('no'); }
  draw(ctx) { super.draw(ctx); const d = this.run.p1, P = Render.portrait; menuActor(ctx, 'con', d, this.t, { at: P ? { x: W / 2, y: H * .9, s: 1.5 } : { x: W * .77, y: H * .95, s: 1.7 }, pose: [].concat(poseOf(d, 'lose'))[0], expr: 'hurt' }); }
}
class EndingScene extends MenuBase {
  constructor(run) { super(); this.run = run; }
  col() { return this.run.p1.color; }
  enter() {
    Sound.playMusic('ending'); Sound.voice('victory');
    const r = this.run, d = r.p1;
    UI.mount(this, 'result ending', `<div class="card"><header><h1>Arcade clear</h1></header><p class="story">${esc(d.ending)}</p><table><tr><td>Fight time</td><td>${clock(r.frames)}</td></tr><tr><td>Continues</td><td>${r.continues}</td></tr></table>${rewardHtml(r.pay, r.feats)}${r.firstClear ? `<p class="up">Solid Gold unlocked for ${nm(d.base || d)}.</p>` : ''}<div class="btns"><button class="big" data-a="credits" data-first>Continue</button></div></div>`);
  }
  act() { if (this.t > 40) { Sound.play('confirm'); Game.go(new CreditsScene()); } }
  draw(ctx) { super.draw(ctx); const b = this.run.p1, d = this.run.firstClear ? skinDef(b.base || b, 'gold') : b, P = Render.portrait; menuActor(ctx, 'end', d, this.t, { face: P ? 1 : -1, at: P ? { x: W * .5, y: H * .36, s: H * .32 / 225 } : { x: W * .77, y: H * .98, s: 1.9 }, pose: lerpPose(idlePose(this.t, d), [].concat(poseOf(d, 'win'))[0], .9), expr: 'happy' }); }
}
class CreditsScene extends MenuBase {
  col() { return '#E8262B'; }
  enter() {
    Sound.playMusic('ending');
    UI.mount(this, 'sheetpage', `<div class="sheet wide">${'<header>' + BACK + '<h1>Credits</h1></header>'}<p>Fighters and arenas were modelled in Blender and run live in 3D. Sound effects and music are synthesized while you play. The announcer and the fighters’ voices were made with ElevenLabs. Built with Claude Code.</p><p>Human proportions start from Blender Studio's base meshes. Arena props, skies and surfaces come from Poly Haven and ambientCG. All are public domain (CC0). Rendered with three.js (MIT).</p><p>Typefaces: Anton by Vernon Adams and Barlow Condensed by Jeremy Tribby, both under the SIL Open Font License.</p><p>Tech Fighter is a parody. The fighters are original caricatures inspired by well-known AI assistants. It is not affiliated with, sponsored or endorsed by any company.</p><button class="big" data-a="back" data-first>Back to menu</button></div>`);
  }
  act() { Sound.play('back'); this.back(); }
  back() { Game.go(new MenuScene()); }
}

// ============ GAUNTLET ============
class GauntletRun {
  constructor(p1, daily) {
    this.p1 = p1; this.id = (p1.base || p1).id; this.day = daily ? today() : null;
    this.rng = seededRng(daily ? daySeed(this.day) : 1 + Math.floor(Math.random() * 2e9)); for (let i = 0; i < 5; i++) this.rng();
    this.wave = 1; this.perks = []; this.hp = 1; this.score = 0; this.frames = 0; this.bag = []; this.best = 0; this.revives = 0;
    if (daily) { if (Progress.daily.day !== this.day) { Progress.daily = { day: this.day, best: 0, wave: 0 }; bump('dailies'); saveProgress(); } }
    this.draw_();
  }
  draw_() {
    // opponents come from a shuffled bag so nobody repeats until everyone has fought
    if (!this.bag.length) { this.bag = ROSTER.map(c => c.id); for (let i = 5; i > 0; i--) { const j = Math.floor(this.rng() * (i + 1)); [this.bag[i], this.bag[j]] = [this.bag[j], this.bag[i]]; } }
    const w = this.wave, c = CHARS[this.bag.pop()];
    this.boss = w % 5 === 0;
    this.foe = w % 10 === 0 ? agiDef(this.p1) : this.boss ? skinDef(c, 'shadow') : c.id === this.id ? skinDef(c, (this.p1.skin || 'std') === 'remix' ? 'ink' : 'remix') : c;
    this.offer = offerPerks(this.perks, w, this.rng); // rolled now, so a daily run is identical for every player
  }
  next() {
    // past fight 12 the climb steepens, so stacked upgrades never make a run endless
    const w = this.wave, late = Math.max(0, w - 12) ** 2, m2 = baseMods(), boss = this.boss, m1 = applyPerks(this.perks);
    m2.dmg = .74 + w * .032 + (boss ? .1 : 0) + late * .006; m2.taken = 1; m1.revive = Math.max(0, m1.revive - this.revives);
    const opts = { mode: 'gauntlet', rounds: 1, quick: w > 1 && !boss, boss, wave: w, label: `FIGHT ${w}`, card: boss ? `Fight ${w}: boss` : `Fight ${w}`, level: clamp(.1 + (w - 1) * .15 + (boss ? .3 : 0), 0, 3), hp2: (.56 + w * .045 + late * .01) * (boss ? 1.3 : 1), startHp: this.hp, mods1: m1, mods2: m2, run: this, onEnd: i => this.onEnd(i), onQuit: s => this.over({ result: 'quit', p2: s.p2def }) };
    enqueueWarm(this.foe);
    const stage = boss ? 'core' : this.foe.stage;
    Game.go(w === 1 || boss ? new VsScene(this.p1, this.foe, stage, opts) : new FightScene(this.p1, this.foe, stage, opts));
  }
  onEnd(info) {
    this.frames += info.frames; this.best = Math.max(this.best, info.stats.maxCombo); if (info.revived) this.revives++;
    if (info.result !== 'win') { this.over(info); return; }
    const g = gradeMatch(info); this.last = { g, pts: Math.round(g.total * (1 + this.wave * .12)) };
    this.score += this.last.pts; this.heal = this.boss ? .5 : .24; this.hp = Math.min(1, info.hp + this.heal);
    Game.go(new PerkScene(this));
  }
  pick(p) {
    this.perks.push(p.id); if (p.now === 'heal') this.hp = Math.min(1, this.hp + .4);
    this.wave++; this.draw_(); this.next();
  }
  over(info) {
    const w = this.wave, wasBest = Progress.gBest;
    this.record = w > Progress.gBest || this.score > Progress.gScore;
    Progress.gBest = Math.max(Progress.gBest, w); Progress.gScore = Math.max(Progress.gScore, this.score); const had = (Progress.gBy[this.id] || 0) >= 10;
    Progress.gBy[this.id] = Math.max(Progress.gBy[this.id] || 0, w); this.shadow = !had && w >= 10;
    if (this.day) { Progress.daily.best = Math.max(Progress.daily.best, this.score); Progress.daily.wave = Math.max(Progress.daily.wave, w); }
    this.pay = payout(30 + (w - 1) * 32 + Math.round(this.score / 60), 8 + (w - 1) * 11, this.id); this.feats = checkFeats(); this.prevBest = wasBest;
    Game.go(new RunOverScene(this, info));
  }
}
const perkIcon = t => `<svg viewBox="0 0 40 40" aria-hidden="true">${t === 3 ? '<path d="M20 2l5.500 11.500L38 15l-9 8.700L31 36l-11-6.300L9 36l2-12.300L2 15l12.500-1.500z"/>' : t === 2 ? '<path d="M20 2l16 18-16 18L4 20z"/>' : '<path d="M20 3l15 8.500v17L20 37 5 28.500v-17z"/>'}</svg>`;
class PerkScene extends MenuBase {
  constructor(run) { super(); this.run = run; }
  col() { return this.run.p1.color; }
  enter() {
    const r = this.run, n = id => r.perks.filter(x => x === id).length; Sound.playMusic('select');
    UI.mount(this, 'perks', `<header><h1>Pick an upgrade</h1><p>Fight ${r.wave} won, <b>+${r.last.pts.toLocaleString('en-US')}</b> points. Score ${r.score.toLocaleString('en-US')}.</p><div class="hp"><i><u style="--from:${(r.hp - r.heal) * 100}%;--to:${r.hp * 100}%"></u></i><span>${Math.round(r.hp * 100)}% health</span></div></header>
      <div class="cards">${r.offer.map((p, i) => `<button class="perk t${p.t}" data-a="${i}" style="--i:${i}" ${i === 1 && !Render.portrait || i === 0 && Render.portrait ? 'data-first' : ''}>${perkIcon(p.t)}<b>${esc(p.name)}</b><span>${esc(p.desc)}</span><em>${PERK_TIER[p.t]}${n(p.id) ? `, level ${n(p.id) + 1}` : ''}</em></button>`).join('')}</div>
      ${r.perks.length ? `<p class="have">You have: ${[...new Set(r.perks)].map(id => esc(PERK[id].name) + (n(id) > 1 ? ' x' + n(id) : '')).join(', ')}</p>` : ''}`);
  }
  act(a) { if (this.t < 24 || this.done) return; this.done = true; const p = this.run.offer[+a]; Sound.play(p.t === 3 ? 'power' : 'star'); this.run.pick(p); }
  back() { UI.toast('Pick one to go on', 'You can end the run from the pause menu.', '#FFD02E'); }
  draw(ctx) { posterBg(ctx, this.col(), this.t, { cx: W / 2, cy: H * .5, dim: .32 }); }
}
class RunOverScene extends MenuBase {
  constructor(run, info) { super(); this.run = run; this.info = info; }
  col() { return this.info.p2.color; }
  enter() {
    const r = this.run, n = id => r.perks.filter(x => x === id).length; Sound.playMusic('title'); Sound.voice(r.record ? 'record' : 'gameover');
    const near = !r.record && r.prevBest ? (r.prevBest - r.wave <= 2 ? `So close. Your best is fight ${r.prevBest}.` : `Your best is fight ${r.prevBest}.`) : '';
    UI.mount(this, 'result over', `<div class="card"><header><h1>Fight ${r.wave}</h1>${r.record ? '<div class="grade gS">New best</div>' : ''}</header><p class="hint">${this.info.result === 'quit' ? '' : near}</p>
      <table><tr><td>Score</td><td>${r.score.toLocaleString('en-US')}</td></tr><tr><td>Best combo</td><td>${r.best} hits</td></tr><tr><td>Fight time</td><td>${clock(r.frames)}</td></tr></table>
      ${r.perks.length ? `<p class="have">${[...new Set(r.perks)].map(id => esc(PERK[id].name) + (n(id) > 1 ? ' x' + n(id) : '')).join(', ')}</p>` : ''}${rewardHtml(r.pay, r.feats)}${r.shadow ? `<p class="up">Shadow skin unlocked for ${nm(r.p1.base || r.p1)}.</p>` : nextSkinHint(r.p1)}
      <div class="btns"><button class="big" data-a="again" data-first>Run it back</button><button class="row" data-a="change"><span>Change fighter</span></button><button class="row" data-a="menu"><span>Menu</span></button></div></div>${this.info.result === 'quit' ? '' : `<blockquote>${esc(choice(this.info.p2.wins))}</blockquote>`}`);
  }
  update() { super.update(); if (this.t === 60) Sound.play('coin'); }
  act(a) { if (this.t < 20) return; Sound.play('confirm'); if (a === 'again') new GauntletRun(myDef(this.run.p1.base || this.run.p1), !!this.run.day).next(); else Game.go(a === 'change' ? new SelectScene(this.run.day ? 'daily' : 'gauntlet') : new MenuScene()); }
  back() { Game.go(new MenuScene()); }
  draw(ctx) { super.draw(ctx); const d = this.info.p2, P = Render.portrait; menuActor(ctx, 'ro', d, this.t, { face: P ? 1 : -1, at: P ? { x: W * .72, y: H * .35, s: H * .27 / 225 } : { x: W * .77, y: H * .98, s: 1.75 }, pose: lerpPose(idlePose(this.t, d), [].concat(poseOf(d, 'win'))[0], .9), expr: 'happy' }); }
}

// ============ FEATS ============
class FeatsScene extends MenuBase {
  enter() {
    const L = levelInfo(Progress.xp), done = FEATS.filter(f => Progress.feats[f.id]).length;
    UI.mount(this, 'sheetpage', `<div class="sheet wide"><header>${BACK}<h1>Feats</h1>${wallet()}</header><div class="lvl big"><b>${L.lv}</b><span><strong>${esc(L.title)}</strong><i class="bar"><u style="width:${L.have / L.need * 100}%"></u></i><small>${L.need - L.have} XP to level ${L.lv + 1}${L.next ? `. New title at level ${L.next[0]}: ${esc(L.next[1])}` : ''}</small></span></div><h3>${done} of ${FEATS.length} done</h3><div class="feats">${FEATS.map(f => { const v = Math.min(f.at, f.v()), ok = Progress.feats[f.id]; return `<div class="feat${ok ? ' ok' : ''}"><b>${esc(f.name)}</b><span>${esc(f.desc)}</span><em>${ok ? 'Done' : f.at > 1 ? `${v} of ${f.at}` : ''}</em><em class="pay">${CREDIT}${f.pay}</em>${ok || f.at === 1 ? '' : `<i class="bar"><u style="width:${v / f.at * 100}%"></u></i>`}</div>`; }).join('')}</div></div>`);
  }
  act() { Sound.play('back'); this.back(); }
  back() { Game.go(new MenuScene()); }
}

// ============ REPLAYS ============
class ReplaysScene extends MenuBase {
  col() { return '#5B3BE0'; }
  enter() {
    this.list = Replays.list; const day = t => { const d = new Date(t); return d.toLocaleDateString(undefined, { day: 'numeric', month: 'short' }) + ', ' + d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' }); }, n = k => k === 'agi' ? 'A.G.I.' : nm(CHARS[k.split(':')[0]]);
    UI.mount(this, 'sheetpage', `<div class="sheet wide"><header>${BACK}<h1>Replays</h1></header>${this.list.length ? this.list.map((r, i) => `<button class="row" data-a="r:${i}" ${i ? '' : 'data-first'}><span>${n(r.a)} against ${n(r.b)}</span><b>${r.o.two ? (r.result === 'draw' ? 'Draw' : 'Player ' + (r.result === 'win' ? 1 : 2) + ' won') : { win: 'Won', lose: 'Lost', draw: 'Draw' }[r.result]}, ${day(r.at)}</b></button>`).join('') : '<p>Your last eight matches are kept here. Play one and come back.</p>'}</div>`);
  }
  act(a) { if (a === 'back') { Sound.play('back'); this.back(); return; } Sound.play('confirm'); const back = () => Game.go(new ReplaysScene()); Game.go(openReplay(this.list[+a.slice(2)], { onEnd: back, onQuit: back })); }
  back() { Game.go(new MenuScene()); }
}

// ============ OPTIONS ============
class OptionsScene extends MenuBase {
  constructor(done) { super(); this.done = done; }
  col() { return '#2E6BE6'; }
  rows() {
    const S = Settings, on = v => v ? 'On' : 'Off', vol = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1];
    return [
      ['h', 'Fighting'], ['assist', 'Auto-combo on Punch', on(S.assist), [false, true]], ['difficulty', 'CPU level', DIFF_NAMES[S.difficulty], [0, 1, 2, 3]], ['rounds', 'Rounds to win', S.rounds, [1, 2, 3]], ['timer', 'Round timer', S.timer || 'Off', [60, 99, 0]], ['inputDisplay', 'Show stick inputs', on(S.inputDisplay), [false, true]],
      ['h', 'Sound'], ['sfx', 'Effects', Math.round(S.sfx * 10), vol], ['music', 'Music', Math.round(S.music * 10), vol], ['announcer', 'Announcer', on(S.announcer), [false, true]],
      ['h', 'Screen'], ...(typeof G3 !== 'undefined' && G3.ok ? [['gfx', 'Graphics', ['Auto', 'High', 'Light', '2D'][S.gfx], [0, 1, 2, 3]]] : []), ['shake', 'Screen shake', on(S.shake), [false, true]], ['flashes', 'Impact flashes', on(S.flashes), [false, true]], ...(document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen ? [['fs', 'Full screen', on(isFullscreen())]] : []),
      ...(TOUCH || navigator.maxTouchPoints ? [['h', 'Touch controls'], ['padSize', 'Button size', ['Small', 'Medium', 'Large'][S.padSize], [0, 1, 2]], ['padAlpha', 'Button opacity', Math.round(S.padAlpha * 100) + '%', [.35, .5, .65, .8, 1]], ['haptics', 'Vibration', on(S.haptics), [false, true]]] : []),
    ];
  }
  enter() { this.render(); }
  render(keep) {
    UI.mount(this, 'sheetpage opts', `<div class="sheet wide"><header>${BACK}<h1>Options</h1></header><div class="cols"><section>${this.rows().map((r, i) => r[0] === 'h' ? `${i ? '</section><section>' : ''}<h3>${r[1]}</h3>` : adjRow(r[0], r[1], r[2], r[2] === 'Off')).join('')}</section></div>${Game.scene.fightView ? '' : `<h3>Saved data</h3><button class="row" data-a="reset"><span>${this.sure ? 'Select again to erase your level, credits, skins and records' : 'Erase all progress'}</span></button><button class="row" data-a="credits"><span>Credits</span></button>`}</div>`, keep);
  }
  act(a, el, d) {
    if (a === 'back') { Sound.play('back'); this.back(); return; }
    if (a !== 'reset') this.sure = false;
    if (a === 'credits') { Sound.play('confirm'); Game.go(new CreditsScene()); return; }
    if (a === 'reset') {
      if (!this.sure) { this.sure = true; Sound.play('cursor'); } else { this.sure = false; Object.assign(Progress, { cleared: {}, wins: 0, losses: 0, xp: 0, coins: 0, owned: {}, equip: {}, mastery: {}, feats: {}, counters: {}, gBest: 0, gScore: 0, gBy: {}, daily: { day: '', best: 0, wave: 0 }, tutorial: false }); saveProgress(); Sound.play('back'); UI.toast('Progress erased', 'You are back at level 1.', '#FF5A3C'); }
    } else if (a === 'fs') { toggleFullscreen(); setTimeout(() => { if (UI.$('[data-a=fs]')) this.render(true); }, 400); return; } else {
      const v = this.rows().find(r => r[0] === a)[3], i = v.findIndex(x => x === Settings[a] || Math.abs(x - Settings[a]) < .01), n = i + (d || 1);
      Settings[a] = a === 'sfx' || a === 'music' ? v[clamp(n, 0, v.length - 1)] : v[(n + v.length) % v.length];
      saveSettings(); Sound.applyVolume(); Sound.play(a === 'sfx' ? 'heavy' : 'cursor'); if (a === 'padSize' || a === 'padAlpha' || a === 'gfx') { if (a === 'gfx' && typeof G3 !== 'undefined') G3.off = false; window.TF_layout(); }
    }
    this.render(true);
  }
  back() { this.done(); }
}

// ============ HOW TO PLAY ============
const SIGS = {
  claude: 'Hold the kick to think longer. Two levels of thought: the first launches, the second smashes them into the wall. Guard cancels it.',
  gpt: 'Every projectile costs a token. Stand still and generate more, quickly.',
  gemini: 'Mix punches and kicks to build heat, up to three. Flare spends it all: more heat, more damage, and at three it launches.',
  grok: 'A taunt that makes you hit harder, up to three times. A knockdown sobers you up.',
  deepseek: 'Walk straight through one hit. Whoever you touch is dragged down: short backdashes, and you can grab them from further away.',
  muse: 'Curl up and soak up a hit, then spring back with everything you absorbed.',
};
// a fighter's strings, read from the same data the fight uses
function stringsOf(id) {
  const k = KITS[id], B = TOUCH ? { lp: 'Punch', hp: 'Heavy', lk: 'Kick', hk: 'Big kick' } : { lp: 'LP', hp: 'HP', lk: 'LK', hk: 'HK' }, first = { sLP: B.lp, sHP: B.hp, sLK: B.lk, fLK: '→ ' + B.lk, cLP: '↓ ' + B.lp }, out = [];
  const walk = (key, seq) => { const c = k.chain[key]; if (!c) return; for (const b in c) { const m = k.moves[c[b]], q = seq.concat(B[b]); if (!k.chain[c[b]]) out.push({ seq: q, m }); walk(c[b], q); } };
  for (const s in first) walk(s, [first[s]]); return out;
}
const whatItDoes = m => [{ high: 'High', mid: 'Mid', low: 'Low, guard it crouching', over: 'Overhead' }[m.lv] || 'Any height', m.wall ? 'sends them to the wall' : m.spin ? 'spins them in the air' : m.kd && m.launch[1] < -11 ? 'launches' : m.kd ? 'knocks down' : '', m.ob <= -10 ? 'unsafe if guarded' : ''].filter(Boolean).join(', ');
const KINDS = { proj: 'Projectile', rise: 'Beats jump-ins, can\'t be hit on the way up', spin: 'Advances and hits several times', flash: 'Dashes across the screen', dive: 'Hits crouching blockers', slide: 'Must be blocked low', teleport: 'Vanish and reappear, in front or behind', cmdgrab: 'Grabs through any block', beam: 'Full-screen beam', rushsuper: 'Rushes in for a long string', rain: 'Rains down from above', tsunami: 'A wave that hits many times' };
class HowToScene extends MenuBase {
  constructor(done, def) { super(); this.done = done; this.tab = def ? (def.base || def).id : 'basics'; }
  col() { return CHARS[this.tab] ? CHARS[this.tab].color : '#2E6BE6'; }
  enter() { this.render(); }
  render(keep) {
    const touch = Input.device === 'touch' || (TOUCH && Input.device !== 'gamepad'), pad = Input.device === 'gamepad', b = (t, k, p) => `<kbd>${touch ? t : pad ? p : k}</kbd>`, row = (x, y) => `<div><b>${x}</b><span>${y}</span></div>`;
    let body;
    if (this.tab === 'basics') { const g = b('Guard', 'G', 'LB'), sl = (t, k, p) => touch ? `Press ${g} and slide to ${b(t, k, p)}` : `${g} with ${b(t, k, p)}`; body = `<div class="moves">${[
      ['Strings', `Each fighter has set strings, listed on their page. ${Settings.assist ? `Tapping ${b('Punch', 'U', 'X')} plays one for you.` : 'Turn on Auto-combo in Options to play one by tapping Punch.'}`],
      ['Launch and juggle', `Down with ${b('Heavy', 'I', 'Y')} launches. Hit them in the air, spin them once with forward and ${b('Big kick', 'K', 'B')}, then finish near a wall.`],
      ['Specials', `${b('Special', 'L', 'RB')} on its own, with forward, or with back. ${b('Super', 'O', 'RT')} with a third of the meter does a stronger EX version.`],
      ['Super', `${b('Super', 'O', 'RT')} on a full meter. Last Stand: under a quarter health, one is free each round.`],
      ['Guard', `Hold ${g} or hold away. Lows must be guarded crouching, mids and overheads standing. With Auto-combo on, Guard covers every height but the wrong one costs some health.`],
      ['Perfect Guard', `Press ${g} just before a hit lands. You take nothing and move first.`],
      ['Throw', `${sl('Punch', 'U', 'X')}, close up. Beats guarding. Press any attack right away to break one. Hold back to throw them behind you.`],
      ['Signature move', `${sl(touch ? 'Special' : 'Kick', 'J', 'A')}. Different for every fighter.`],
      ['Overclock', `${touch ? 'Tap ' + b('Overclock') : `${g} with ${b('Super', 'O', 'RT')}`}, once a round. Eight seconds of extra damage, and your grey health comes back.`],
      ['Grey health', 'Damage taken while guarding or through armour. Land hits to win it back.'],
      ['Slip', `${g} with up steps around straight attacks. Spins and roundhouses catch it.`],
      ['Low parry', 'Tap down and forward as a low comes in, then launch them.'],
      ['Counter and Punish', 'Hit someone during their attack for a Counter, or while they recover for a Punish. Both hurt more.'],
      ['Getting up', `Guard or up to rise quickly, back to roll away, any attack to rise swinging.`],
    ].map(([x, y]) => row(x, y)).join('')}</div>`; }
    else if (this.tab === 'controls') body = `<table class="ctl"><tr><th></th><th>Keyboard</th><th>Gamepad</th></tr>${[['Move, jump, crouch', 'WASD or arrows', 'Stick or D-pad'], ['Light punch', 'U or Z', 'X / Square'], ['Heavy punch', 'I or X', 'Y / Triangle'], ['Light kick', 'J or C', 'A / Cross'], ['Heavy kick', 'K or V', 'B / Circle'], ['Special', 'L, B or Shift', 'RB / R1'], ['Super', 'O', 'RT / R2'], ['Guard', 'G or N', 'LB or LT / L1 or L2'], ['Player 2 moves', 'Arrows', 'Second gamepad'], ['Player 2 attacks', 'Number pad 4 5 1 2', 'The same buttons'], ['Player 2 special, guard, super', 'Number pad 6, 3, 0', 'The same buttons'], ['Pause', 'Esc or Enter', 'Start'], ['Full screen', 'F', '']].map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</table><p>On a phone or tablet, put your left thumb anywhere on the left half for the stick. The buttons are on the right. Upright works too.</p>`;
    else {
      const d = CHARS[this.tab], s = d.specials, m = (sp, dirs, btn, easy, cls) => `<div class="${cls || ''}"><b>${esc(sp.name)}</b>${motion(dirs, btn)}<span>${KINDS[sp.kind]}</span><small>Easy: ${easy}</small></div>`, S = b('Special', 'L', 'RB');
      body = `<p>${esc(d.blurb)}</p><div class="moves mv">${m(s.qcf, '236', 'P', S)}${m(s.dp, '623', 'P', 'forward + ' + S)}${m(s.qcb, '214', 'K', 'back + ' + S)}${m(s.super, '236236', 'P', b('Super', 'O', 'RT'), 'sup')}</div><div class="sig"><b>${esc(KITS[d.id].moves.sig.name)}</b><span>${SIGS[d.id]}</span></div><h3>Strings</h3><div class="strs">${stringsOf(d.id).map(q => `<div><b>${q.seq.map(x => `<kbd>${x}</kbd>`).join(' ')}</b><span>${esc(q.m.name)}</span><small>${whatItDoes(q.m)}</small></div>`).join('')}</div><p class="hint">${TOUCH ? '' : 'LP and HP are light and heavy punch, LK and HK the kicks. '}For specials P is either punch and K either kick; the easy version does 10% less damage.</p>`;
    }
    const tabs = [['basics', 'Basics'], ['controls', 'Controls'], ...ROSTER.map(c => [c.id, nm(c)])];
    UI.mount(this, 'sheetpage how', `<div class="sheet wide"><header>${BACK}<h1>How to play</h1></header><div class="tabs">${tabs.map(([k, l]) => `<button data-a="t:${k}" class="${k === this.tab ? 'on' : ''}" ${k === this.tab ? 'data-first' : ''}>${l}</button>`).join('')}</div>${body}</div>`, keep);
    const on = UI.$('.tabs .on'); if (on) on.parentNode.scrollLeft = on.offsetLeft - on.parentNode.clientWidth / 2;
  }
  onSelect(a) { if (Input.device !== 'touch' && a.startsWith('t:') && a.slice(2) !== this.tab && !this.lock) { this.tab = a.slice(2); this.lock = true; this.render(true); this.lock = false; } }
  act(a) { if (a === 'back') { Sound.play('back'); this.back(); } else { this.tab = a.slice(2); Sound.play('cursor'); this.render(true); } }
  back() { this.done(); }
}
