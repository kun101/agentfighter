'use strict';
// ---------- Menus and game modes ----------
const CREDIT = '<svg class="cr" viewBox="0 0 24 24" aria-label="credits"><path d="M12 1.500l9.500 5.300v10.400L12 22.500l-9.500-5.300V6.800z"/><path class="in" d="M12 6.500l5 2.800v5.400l-5 2.800-5-2.800V9.300z"/></svg>';
const BACK = '<button class="backb" data-a="back" aria-label="Back"><svg viewBox="0 0 24 24"><path d="M15.500 3.500L7 12l8.500 8.500" fill="none" stroke="currentColor" stroke-width="4.500" stroke-linejoin="miter"/></svg></button>';
const LOCK = '<svg class="cr" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 10h2V7.500a5 5 0 0 1 10 0V10h2v11H5zM9.600 10h4.800V7.500a2.400 2.400 0 0 0-4.800 0z"/></svg>';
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
  Menu3.actors.push({ def, x: p.x + (o.dx || 0), y: p.y, s, face: o.face || 1, pose: o.pose || idlePose(t, def), expr: o.expr, yaw: o.yaw == null ? 48 : o.yaw });
}
// Close-up framing, metres in each one's guard: top of the head with hood rays, flames or fin; reach behind him and in front; how big the head is; how far it leans forward
const FRAMING = { claude: [2.3, .72, .95, 1.24, .04], gpt: [2.1, .58, .82, .92, .13], gemini: [1.95, .62, .88, .95, .1], grok: [2.02, .80, .95, 1.12, .34], deepseek: [2.42, .84, 1.17, 1.24, .2], muse: [2.3, .7, 1.27, 1.2, .1] };
const framing = d => FRAMING[(d.base || d).id] || FRAMING.gpt;
const taunt = d => [].concat(poseOf(d, 'taunt'))[0];
// room a fighter needs in front of his head and around his hands, glow and wind included, in metres
const REACH = { claude: [.5, .22], gpt: [.32, .22], gemini: [.34, .32], grok: [.34, .4], deepseek: [.95, .5], muse: [.66, .52] }, CLOSE = { gpt: { yaw: 74, look: 14 }, deepseek: { look: 62 } };
// front arm drawn in: two fighters face to face keep their hands on their own side of the picture
const TUCK = { claude: .75, gpt: .6, gemini: .55, grok: .8, muse: .8 };
const tuck = (d, p) => { const q = TUCK[(d.base || d).id] || 0, f = ([a, e]) => { const k = q * clamp((a - 8) / 30, 0, 1); return [a * (1 - .6 * k), lerp(e, 150, k)]; }; return q ? { ...p, fa: f(p.fa), ba: f(p.ba) } : p; };
// the health bars of the coming fight need these faces; asking early means no empty plates
const busts = (...defs) => { for (const d of defs) for (const e of ['angry', 'hurt']) G3.portrait(d, e); };
// One fighter close up, filling the height: the camera looks for his head, so a bow, a squat or a handstand stays in the picture.
// at: where the head goes, from the left and from the top; h: metres of world from the top of the picture to the bottom
function heroShot(s, d, pose, at, h, o = {}) {
  const A = (G3.ok ? G3.debug().actors : [])[0], F = framing(d), T = F[0], hd = s.hd || (s.hd = [0, T * .84]), fresh = s.t < 3 || !s.seen;
  if (A && A.id === (d.base || d).id && A.ready && s.t > 1) { const e = A.bones.head.matrixWorld.elements, k = s.seen ? .07 : 1; s.seen = 1; hd[0] += (e[12] - hd[0]) * k; hd[1] += (Math.max(.5, e[13]) - hd[1]) * k; }
  h *= F[3];
  // the text column stays free of hands, snout and sparks: he moves aside first, then the camera steps back
  if (o.clear) { const id = (d.base || d).id, R = REACH[id] || REACH.gpt, D = h / 2 / Math.tan(13 * D2R), m = o.clear < 0 ? -1 : 1; let r = R[0]; if (A && A.id === id && A.ready && s.t > 1) for (const b of ['handL', 'handR', 'f20L', 'f20R']) { const e = A.bones[b] && A.bones[b].matrixWorld.elements; if (e) r = Math.max(r, (hd[0] - e[12]) * m * D / Math.max(D * .5, D - e[14]) + R[1]); }
    s.rch = s.rch == null || s.t < 4 ? r : s.rch + (r - s.rch) * (r > s.rch ? .14 : .012); const w = h * W / H, c = Math.max(0, o.clear), x = m > 0 ? at[0] : 1 - at[0], a = clamp(c + s.rch / w, x, o.far); h = clamp(s.rch / Math.max(.05, a - c) / W * H, h, h * (m > 0 ? 1.6 : 1.3)); at = [m > 0 ? a : 1 - a, at[1]]; }
  o = { ...CLOSE[(d.base || d).id], ...o }; if (o.expr === 'happy' && /^(claude|gpt)$/.test((d.base || d).id)) o.expr = 'normal'; /* these two smile with closed eyes, so they win with a straight face */ const f = o.face || -1, x = hd[0] + (.5 - at[0]) * h * W / H, y = hd[1] + (at[1] - .5) * h;
  Menu3.custom = { id: s, stage: Menu3.stage, dim: o.dim || .5, actors: [{ def: d, pose, x: 0, z: 0, face: f, yaw: o.yaw || 60, look: o.look == null ? 44 : o.look, expr: o.expr, reset: fresh }], cam: { p: [x + (REDUCED_MOTION ? 0 : Math.sin(s.t * .005) * .13 * h) - f * .15, Math.max(.25, y - .06), h / 2 / Math.tan(13 * D2R)], t: [x, y, 0], fov: 26 } };
}
const short = () => typeof innerHeight !== 'undefined' && innerHeight <= 520 && !Render.portrait; // a phone held sideways
// smoked steel under a column of text, clear again where the picture starts
function smoke(ctx, x, k) { const g = ctx.createLinearGradient(0, 0, x, 0); for (const [q, a] of [[0, .95], [.5, .93], [.68, .86], [.82, .64], [.93, .22], [1, 0]]) g.addColorStop(q, `rgba(17,15,22,${a * k})`); ctx.fillStyle = g; ctx.fillRect(0, 0, x, H); }
class MenuBase {
  constructor() { this.t = 0; }
  update() { this.t++; if (Input.pressed('fullscreen')) toggleFullscreen(); }
  draw(ctx) { posterBg(ctx, { dim: .32 }); }
  // canvas y of an element's top (or lower) edge, so painted panels follow the real layout (upright phones)
  edgeOf(q, side, dflt) { const k = q + side + W + H + (this.step || ''), m = this._m || (this._m = {}); if (m[k] == null || this.t % 30 === 1) { const e = UI.$(q); m[k] = e ? e.getBoundingClientRect()[side] / Render.scale : dflt; } return m[k]; }
  topOf(q, dflt, most = .6) { return clamp(this.edgeOf(q, 'top', dflt), H * .2, H * most); }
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
    posterBg(ctx, { stage: 'core' });
    // the whole roster in the arena, camera pushing in
      const L = P ? [['claude', .1, 1.25, 1], ['gemini', -.66, -.3, 1], ['grok', .84, -.2, -1], ['gpt', .02, -2.9, 1], ['muse', 1.26, -4.1, -1], ['deepseek', -1.3, -4, 1]] : [['claude', -.35, .7, 1], ['grok', .62, .35, -1], ['gpt', -1.65, -.2, 1], ['gemini', 2.72, .05, -1], ['deepseek', -2.75, -1.1, 1], ['muse', 1.82, -1.2, -1]];
      const e = Ease.outCubic(clamp(t / 120, 0, 1)), dr = REDUCED_MOTION ? 0 : Math.sin(t * .005) * .35;
      Menu3.custom = { id: this, stage: 'core', dim: .62, actors: L.map(([id, x, z, f], i) => ({ def: CHARS[id], pose: idlePose(t + i * 17, CHARS[id]), x, z, face: f, yaw: 40, look: 50, expr: 'angry', reset: t < 3 })), cam: P ? { p: [dr, 3.3, 10 - e * 1.1], t: [0, 1.75, 0], fov: 36 } : { p: [dr, .45, (8.5 - e * 1.2) * Math.max(1, 1.74 * H / W)], t: [0, 1.74, 0], fov: 34 } };
      const g = ctx.createLinearGradient(0, 0, 0, H * .45); g.addColorStop(0, 'rgba(6,4,10,.75)'); g.addColorStop(1, 'rgba(6,4,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H * .45);
  }
}

// ============ MAIN MENU ============
class MenuScene extends MenuBase {
  enter() {
    Sound.playMusic('title');
    this.def = myDef(me());
    const L = levelInfo(Progress.xp), d = Progress.daily, isToday = d.day === today(), clr = Object.keys(Progress.cleared).length;
    const first = !Progress.tutorial;
    const G = `<button class="slab hero" data-a="gauntlet" ${first ? '' : 'data-first'}><b>Gauntlet</b><span>Endless fights on one health bar</span>${Progress.gBest ? `<i>Best: fight ${Progress.gBest}</i>` : ''}</button>`;
    UI.mount(this, 'menu', `<header><button class="prof" data-a="feats"><b>${L.lv}</b><span><strong>${esc(L.title)}</strong><i class="bar"><u style="width:${L.have / L.need * 100}%"></u></i></span></button>${wallet()}</header>
      <nav>${first ? '<button class="slab hero learn" data-a="tutorial" data-first><b>Learn to fight</b><span>Ten short lessons, 100 credits</span></button>' : ''}${G}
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
    posterBg(ctx, { def: d });
    const cut = P ? this.topOf('nav', H * .5) - 6 : 0;
    if (P) glass(ctx, [[-20, cut - 2], [W + 20, cut - 22], [W + 20, H + 20], [-20, H + 20]]); else smoke(ctx, 128 * Math.min(H, W * .57) / 100, 1);
    // he stands nearly as tall as the screen, and every nine seconds he shows off for a moment
    const k = Ease.outCubic(clamp(t / 18, 0, 1)), v = t % 540 - 420, q = Ease.inOut(clamp(Math.min(v, 100 - v) / 26, 0, 1)), T = framing(d)[0], room = P ? cut - 12 - 78 - (Render.insT || 0) : H * .92, h = T * H / room, y0 = -(P ? H - cut + 12 : H * .035) / H * h, w = h * W / H, F = framing(d), x0 = -(P ? .5 : clamp(88 * Math.min(H, W * .57) / 100 / W + F[2] * .9 / w, .72, 1 - F[1] / w)) * w; // his front hand stays clear of the buttons
    Menu3.custom = { id: this, stage: Menu3.stage, dim: Menu3.dim, actors: [{ def: d, pose: q > 0 ? lerpPose(idlePose(t, d), taunt(d), q) : idlePose(t, d), x: (1 - k) * .5, z: 0, face: P ? 1 : -1, yaw: 48, look: 52, expr: 'normal', reset: t < 3 }], cam: { plane: [x0, x0 + w, y0, y0 + h, REDUCED_MOTION ? 0 : Math.sin(t * .006) * .16, 1.05, h * 2.35] } };
  }
}

// ============ CHARACTER SELECT ============
class SelectScene extends MenuBase {
  constructor(mode) { super(); this.mode = mode; this.step = 'p1'; this.cur = me(); this.p1 = null; this.stage = null; this.sw = 0; this.mark = 0; this.home = me().stage; this.bg = this.home; this.fade = 0; }
  enter() { Sound.playMusic('select'); Sound.voice('choose'); this.render(); }
  head() { return this.step === 'p2' ? 'Choose an opponent' : this.mode === 'fighters' ? 'Fighters' : 'Choose your fighter'; }
  cta() { return this.step === 'p2' ? `Fight ${nm(this.cur)}` : this.mode === 'fighters' ? `Play as ${nm(this.cur)}` : this.mode === 'versus' || this.mode === 'training' ? `Pick ${nm(this.cur)}` : `Start as ${nm(this.cur)}`; }
  detail() {
    const d = this.cur, b = d.bars, xp = Progress.mastery[d.id] || 0, sp = d.specials;
    const bars = Object.entries({ Power: b.power, Speed: b.speed, Range: b.range, Defense: b.defense }).map(([k, v]) => `<div><span>${k}</span><i>${'<u class="on"></u>'.repeat(v)}${'<u></u>'.repeat(5 - v)}</i></div>`).join('');
    const notes = [Progress.cleared[d.id] ? 'Arcade cleared' : '', Progress.gBy[d.id] ? `Gauntlet best: fight ${Progress.gBy[d.id]}` : '', xp ? `${xp.toLocaleString('en-US')} XP earned` : ''].filter(Boolean).join(', ');
    return `<h2 style="--n:${d.name.length}">${nm(d)}</h2><p class="kind">${kindOf(d)}</p><div class="stats">${bars}</div>${this.mode === 'fighters' ? `<p class="blurb">${esc(d.blurb)}</p><p class="kind">${notes || 'Not played yet'}</p>` : `<p class="kind sup">Super: ${esc(sp.super.name)}</p>`}`;
  }
  worn() { const id = this.cur.id; return skinOwned(id, Progress.equip[id]) ? Progress.equip[id] || 'std' : 'std'; }
  skinLine(s) { return skinOwned(this.cur.id, s.id) ? s.name : s.need ? `${s.name}: ${s.how.toLowerCase()}` : `${s.name}, ${s.cost} credits`; }
  skins() {
    const id = this.cur.id, eq = this.worn();
    return SKINS.map(s => { const own = skinOwned(id, s.id); return `<button data-a="s:${s.id}" class="skin${eq === s.id ? ' eq' : ''}${own ? '' : ' lock'}" aria-label="${this.skinLine(s)}">${head(id, { skin: s.id })}${own ? '' : `<span>${s.need ? LOCK : CREDIT + s.cost}</span>`}</button>`; }).join('') + `<p>${this.skinLine(SKIN[eq])}</p>`;
  }
  render(keep) {
    const tiles = ROSTER.map(c => `<button class="tile${c === this.cur ? ' cur' : ''}" data-a="c:${c.id}" ${c === this.cur ? 'data-first' : ''}>${head(c.id, { skin: this.step === 'p1' ? myDef(c).skin || 'std' : 'std' })}<span>${nm(c)}</span></button>`).join('');
    const extra = this.step === 'p1' ? `<div class="skins">${this.skins()}</div>` : `<div class="rules">${adjRow('stage', 'Stage', this.stage ? STAGES[this.stage].name : 'Home stage')}${this.mode === 'versus' ? adjRow('diff', 'Opponent', this.two ? Settings.assist2 ? 'P2, auto-combo' : 'Player 2' : DIFF_NAMES[Settings.difficulty] + ' CPU') + adjRow('rounds', 'Rounds to win', Settings.rounds) : ''}</div>`;
    UI.mount(this, `select ${this.step} m-${this.mode}`, `<header>${BACK}<h1>${this.head()}</h1>${wallet()}</header><section class="side"><div class="detail">${this.detail()}</div>${extra}</section><div class="tiles">${tiles}</div><button class="big go" data-a="ok">${this.cta()}</button>`, keep);
  }
  setCur(c) {
    if (c === this.cur) return false;
    this.cur = c; this.sw = this.t; this.mark = performance.now();
    UI.$('.detail').innerHTML = this.detail(); UI.$('.go').textContent = this.cta();
    UI.$$('.tile').forEach(e => e.classList.toggle('cur', e.dataset.a === 'c:' + c.id));
    this.stale = this.step === 'p1';
    return true;
  }
  onSelect(a) {
    if (a.startsWith('c:')) this.setCur(CHARS[a.slice(2)]);
    const p = UI.$('.skins p'); if (p) p.textContent = this.skinLine(SKIN[a.startsWith('s:') ? a.slice(2) : this.worn()]);
  }
  update() { super.update(); if (this.stale && this.t - this.sw > 6) { this.stale = false; const e = UI.$('.skins'); if (e) { e.innerHTML = this.skins(); UI.heads(); } }
    // the arena behind them changes only once the cursor rests: the lights go down, the next one is built, the lights come up
    const want = this.step === 'p1' ? this.home : this.stage || this.cur.stage;
    if (want === this.bg) { if (this.fade && G3.loaded([], this.bg)) this.fade = 0; }
    else if (this.t - this.sw === 8) G3.stage(want); else if (this.t - this.sw > 20 && ++this.fade > 10) this.bg = want;
  }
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
      this.render(true);
    } else if (a === 'stage') { const k = [null, ...Object.keys(STAGES)], i = k.indexOf(this.stage); this.stage = k[(i + d + k.length) % k.length]; Sound.play('cursor'); this.render(true); }
    else if (a === 'diff') { const was = this.two, i = ((this.two ? Settings.assist2 ? 5 : 4 : Settings.difficulty) + d + 6) % 6; this.two = i >= 4; if (this.two) Settings.assist2 = i === 5; else Settings.difficulty = i; if (this.two && !was) UI.toast('Two players', TOUCH ? 'Player 2 needs a gamepad or a keyboard.' : 'Player 1: WASD and U I J K. Player 2: arrows and the number pad, or a gamepad.', '#4DE3FF'); saveSettings(); Sound.play('cursor'); this.render(true); }
    else if (a === 'rounds') { Settings.rounds = (Settings.rounds - 1 + d + 3) % 3 + 1; saveSettings(); Sound.play('cursor'); this.render(true); }
  }
  back() { if (this.step === 'p2') { this.step = 'p1'; this.cur = this.p1.base || this.p1; this.sw = this.t; this.render(); } else Game.go(new MenuScene()); }
  choose() {
    Sound.play('confirm'); Sound.voice(this.cur.id);
    if (this.step === 'p1') {
      Progress.last = this.cur.id; saveProgress(); this.p1 = myDef(this.cur); preloadFighter(this.p1);
      if (this.mode === 'fighters') { Game.go(new MenuScene()); return; }
      if (this.mode === 'arcade') { new ArcadeRun(this.p1).next(); return; }
      if (this.mode === 'gauntlet' || this.mode === 'daily') { new GauntletRun(this.p1, this.mode === 'daily').next(); return; }
      this.step = 'p2'; this.cur = choice(ROSTER.filter(c => c !== (this.p1.base || this.p1))); this.sw = this.p2t = this.t; this.render(); return;
    }
    // a mirror match wears another skin so the two are easy to tell apart
    const same = this.cur === (this.p1.base || this.p1), foe = same ? skinDef(this.cur, this.p1.skin === 'remix' ? 'ink' : 'remix') : this.cur;
    const o = { mode: this.mode, two: this.mode === 'versus' && !!this.two, onEnd: null };
    Game.go(this.mode === 'training' ? new FightScene(this.p1, foe, this.stage || foe.stage, o) : new VsScene(this.p1, foe, this.stage || foe.stage, o));
  }
  draw(ctx) {
    const t = this.t, two = this.step === 'p2', P = Render.portrait, k = Ease.outCubic(clamp((t - this.sw) / 10, 0, 1)), d = two ? this.cur : myDef(this.cur), [T, back, front] = framing(d), u = Math.min(H, W * .57) / 100, col = 50 * u / W;
    posterBg(ctx, { stage: this.bg, dim: this.fade ? .04 : .6 });
    if (this.key !== d) { this.key = d; this.fresh = 2; this.from = this.C; }
    // the picture: w by h metres of the line they stand on, from height y0 up, and the place x of the one being chosen
    let w, h, y0, x = 0, x0, one = 0;
    if (P) { const floor = this.topOf('.tiles', H * .7, .8) - 18, room = floor - Math.min(H * .5, this.edgeOf('.detail', 'bottom', H * .25)) - (two ? 14 : 24); w = Math.max(two ? 2.95 : back * .55 + front + .5, (two ? 2.4 : T) * W / room); h = w * H / W; y0 = -(1 - floor / H) * h; x0 = two ? -w / 2 : Math.max(front + .07 - w, -.58 * w); }
    else { const top = Math.max(...(two ? [T, framing(this.p1)[0]] : [T])), m = lerp(top, 2.3, .4); h = m * .655 / (1 - 27 * u / H - .065); if (two) h = Math.max(h, 2.75 / (1 - col) * H / W); w = h * W / H; y0 = top * .6 + m * .4 + .065 * h - h; x0 = -(two ? .5 - col / 2 : .5 + col * .42) * w; }
    if (two) { const gap = P ? .75 : .74; x = gap; one = -gap; }
    const slide = (1 - k) * h / 6, L = [], mv = Ease.inOut(clamp((t - this.p2t) / 24, 0, 1)); let eye = two ? 0 : x;
    if (this.from) { const q = two && t - this.p2t < 24 ? mv : k; [x0, y0, w, h, eye] = [x0, y0, w, h, eye].map((v, i) => lerp(this.from[i], v, q)); } // the camera glides to its new place
    this.C = [x0, y0, w, h, eye];
    if (two) { const q = clamp((t - this.p2t) / 50, 0, 1); L.push({ def: this.p1, pose: lerpPose(tuck(this.p1, idlePose(t, this.p1)), taunt(this.p1), Math.sin(Math.PI * q)), x: lerp(0, one, mv), z: 0, face: 1, yaw: 44, look: 46, expr: 'angry', reset: false }); }
    L.push({ def: d, pose: two ? tuck(d, idlePose(t, d)) : idlePose(t, d), x: x + (two ? slide : -slide), z: 0, face: two ? -1 : 1, yaw: two ? 44 : 50, look: two ? 46 : 58, expr: two ? 'angry' : 'normal', reset: !!this.fresh });
    if (this.fresh) this.fresh--;
    Menu3.custom = { id: this, stage: this.bg, dim: this.fade ? .04 : .6, actors: L, cam: { plane: [x0, x0 + w, y0, y0 + h, eye + (REDUCED_MOTION ? 0 : Math.sin(t * .006) * .12), 1, h * (P ? 1.7 : 2.35)] } };
    // the picture stays open; only the edges that carry text are shaded
    if (P) { const g = ctx.createLinearGradient(0, 0, 0, H * .2); g.addColorStop(0, 'rgba(13,11,17,.8)'); g.addColorStop(1, 'rgba(13,11,17,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H * .2); const y = this.topOf('.tiles', H * .7, .8), f = ctx.createLinearGradient(0, y, 0, y + H * .16); f.addColorStop(0, 'rgba(13,11,17,0)'); f.addColorStop(1, 'rgba(13,11,17,.62)'); ctx.fillStyle = f; ctx.fillRect(0, y, W, H - y); }
    else { const e = col * W * 1.45, g = ctx.createLinearGradient(two ? W : 0, 0, two ? W - e : e, 0); g.addColorStop(0, 'rgba(13,11,17,.84)'); g.addColorStop(.6, 'rgba(13,11,17,.66)'); g.addColorStop(1, 'rgba(13,11,17,0)'); ctx.fillStyle = g; ctx.fillRect(two ? W - e : 0, 0, e, H); const y = H - 29 * u, f = ctx.createLinearGradient(0, y, 0, H); f.addColorStop(0, 'rgba(13,11,17,0)'); f.addColorStop(1, 'rgba(13,11,17,.7)'); ctx.fillStyle = f; ctx.fillRect(0, y, W, H - y);
      const q = ctx.createLinearGradient(0, 0, 0, 24 * u); q.addColorStop(0, 'rgba(13,11,17,.72)'); q.addColorStop(1, 'rgba(13,11,17,0)'); ctx.fillStyle = q; ctx.fillRect(0, 0, W, 24 * u); }
  }
}

// ============ VERSUS CARD ============
// Three shots: his face, the other's face, then both. An upright phone shows the last one as a split picture, each half with its own camera.
const CUT = [44, 88];
class VsScene extends MenuBase {
  constructor(p1, p2, stage, opts) { super(); this.p1 = p1; this.p2 = p2; this.stage = stage; this.opts = opts; }
  enter() { Sound.playMusic(this.p2.music); Sound.play('super'); Sound.voice(this.opts.boss && this.p2.isAGI ? 'agi' : 'versus', .3); preloadFighter(this.p1, this.stage); preloadFighter(this.p2, this.stage); UI.mount(this, 'vs', ''); }
  tap() { this.skip = true; }
  update() {
    super.update(); const t = this.t;
    // the faces for the health bars are shot one by one, hidden in the cuts
    const q = { 3: [this.p1, 'angry'], [CUT[0]]: [this.p2, 'angry'], [CUT[1]]: [this.p1, 'hurt'], 130: [this.p2, 'hurt'] }[t]; if (q) G3.portrait(...q);
    if (t === CUT[0]) Sound.play('dash'); if (t === CUT[1]) Sound.play('stamp');
    if (t === 70 && !this.p2.isAGI) Sound.voice(this.p2.id); if (Input.confirm()) this.skip = true; if (this.ready3() && (t > 170 || (t > 26 && this.skip))) Game.go(new FightScene(this.p1, this.p2, this.stage, this.opts));
  }
  // one fighter close up: side 0 left, 1 right; at: where his head stands in the picture, from the left and from the top; w: metres across
  close(side, at, w, k) {
    const d = side ? this.p2 : this.p1, [T, , , big, lean] = framing(d), f = side ? -1 : 1, h = w * big * (1 - .06 * k) * H / W, x = (side ? 3 : -3) + f * (lean + (.5 - at[0]) * h * W / H), y = T - (.5 - at[1]) * h, dist = h / 2 / Math.tan(13 * D2R);
    return { p: [x + f * .5, y - .12, dist], t: [x, y, 0], fov: 26, roll: f * -.02 };
  }
  draw(ctx) {
    const t = this.t, P = Render.portrait, a = this.p1, b = this.p2, shot = t < CUT[0] ? 0 : t < CUT[1] ? 1 : 2, t0 = shot ? CUT[shot - 1] : 0, k = clamp((t - t0) / (shot > 1 ? 90 : 44), 0, 1), calm = REDUCED_MOTION;
    posterBg(ctx, { stage: this.stage }); if (this.shot !== shot) { this.shot = shot; this.fresh = 2; }
    const pose = (d, i) => shot === i ? lerpPose(idlePose(t + i * 20, d), taunt(d), Math.sin(Math.PI * clamp((t - t0) / 50, 0, 1))) : shot > 1 ? tuck(d, idlePose(t + i * 20, d)) : idlePose(t + i * 20, d), split = P && shot === 2;
    const gap = d => shot < 2 || P ? 3 : framing(d)[4] + .16 + framing(d)[3] * .6 + ((d.base || d).id === 'muse' ? .32 : 0), wide = gap(a) + gap(b), look = { yaw: shot < 2 ? 62 : 55, look: shot < 2 ? 60 : 52, expr: 'angry', z: 0, reset: !!this.fresh }; if (this.fresh) this.fresh--;
    const S = Menu3.custom = { id: this, stage: this.stage, dim: .42, edge: [b.color, a.color], actors: [{ def: a, pose: pose(a, 0), x: -gap(a), face: 1, ...look }, { def: b, pose: pose(b, 1), x: gap(b), face: -1, ...look }] };
    if (split) { S.cam = this.close(0, [.42, .535], 1.16, k); S.half = { ...S, cam: this.close(1, [.42, .16], 1.16, k) }; }
    else if (shot < 2) S.cam = P ? this.close(shot, [.46, .15], 1.2, k) : this.close(shot, [.42, .15], 2.5, k);
    else { // both in one picture, wide enough for the two of them on any screen; it jolts as VS lands
      const T = Math.min(2.55, Math.max(framing(a)[0], framing(b)[0])), h = Math.max(1.5, (wide + .76 * (framing(a)[3] + framing(b)[3])) * H / W) * (1 - .05 * k) * (1 - (calm ? 0 : .03) * Math.max(0, 1 - (t - t0) / 8)); S.cam = { p: [.1 - .2 * k, T + .1 * h - h / 2 - .1, h / 2 / Math.tan(13 * D2R)], t: [0, T + .1 * h - h / 2, 0], fov: 26, roll: -.02 };
    }
    const top = Render.insT || 0, y0 = H * .45, y1 = H * .55;
    if (split && Menu3.cut) { ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, y1); ctx.lineTo(0, y0); ctx.closePath(); ctx.clip(); ctx.drawImage(Menu3.cut, 0, 0, W, H); ctx.restore(); }
    const dusk = (y0, y1, q) => { const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, `rgba(13,11,17,${q})`); g.addColorStop(1, 'rgba(13,11,17,0)'); ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), W, Math.abs(y1 - y0)); }; dusk(0, H * (split ? .2 : .16), split ? .8 : .6); dusk(H, H * .68, .75);
    // names
    const Y = P ? H * .92 - 20 : H - 44, show = s => shot === 2 || shot === s;
    if (show(0)) this.plate(ctx, a, 0, Y, shot === 0 ? t - 4 : 99); if (show(1)) this.plate(ctx, b, 1, split ? top + 128 : Y, shot === 1 ? t - t0 - 4 : P ? t - t0 - 2 : 99);
    // VS on a hairline that runs across the whole picture
    if (shot === 2) {
      const u = t - t0, pop = () => calm ? 1 : lerp(1.5, 1, Ease.outCubic(clamp(u / 7, 0, 1))), cx = W * (P ? .8 : .5), cy = H * (P ? .53 : .47), run = Ease.outCubic(clamp(u / 9, 0, 1)), size = P ? 104 : 96;
      const line = (x0, y0, x1, y1) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, 'rgba(255,240,214,.95)'); g.addColorStop(1, 'rgba(255,240,214,.35)'); ctx.strokeStyle = 'rgba(8,7,11,.55)'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.strokeStyle = g; ctx.lineWidth = 2; ctx.stroke(); };
      // it starts at the letters and runs out to both edges: down the screen, or across an upright phone
      const card = !P && this.opts.card ? 62 : -10; for (const s of [-1, 1]) { const px = (P ? size * .6 : size * .62 * SLANT) * s, py = P ? px * H * .1 / W : -size * .62 * s, x1 = P ? s > 0 ? W : 0 : cx + (cy - (s > 0 ? card : H + 10)) * SLANT, y1 = P ? s > 0 ? H * .55 : H * .45 : s > 0 ? card : H + 10; line(cx + px, cy + py, lerp(cx + px, x1, run), lerp(cy + py, y1, run)); }
      ctx.save(); ctx.translate(cx - size * .04, cy); ctx.scale(pop(), pop()); ctx.globalAlpha = clamp(u / 3, 0, 1); ctx.shadowColor = 'rgba(240,138,28,.4)'; ctx.shadowBlur = 20 * Render.px;
      disp(ctx, 'VS', 0, size * .41, size, vramp(ctx, -size * .86, 0, 0, '#ffffff', .38, '#d6d2dc', .54, '#8d8894', .6, '#b5b0bc', .82, '#eeebf0', .9, '#ffb347', 1, '#f0701c'), { align: 'center' }); ctx.restore();
    }
    if (this.opts.card) disp(ctx, this.opts.card, P ? 24 : W / 2, top + (P ? 46 : 42), 24, '#f2efe9', { align: P ? 'left' : 'center' });
    if (t > 60 && !this.ready3()) disp(ctx, 'Loading', W - 26, P ? H - 26 : 42, 20, '#aaa4b2', { align: 'right' });
    if (!calm && shot < 2 + P) for (const c of [0, ...CUT]) this.wipe(ctx, t - c + 2); else if (!calm) for (const c of CUT) this.wipe(ctx, t - c + 2);
  }
  // a name on smoked steel that fades towards the middle, one line in his colour under it
  plate(ctx, d, side, y, age) {
    const P = Render.portrait, k = REDUCED_MOTION ? 1 : Ease.outCubic(clamp(age / 9, 0, 1)); if (k <= 0) return;
    ctx.font = `400 100px ${FONT}`; const z = Math.min(84, W * (P ? .74 : .42) / ctx.measureText(nm(d).toUpperCase()).width * 100), w = ctx.measureText(nm(d).toUpperCase()).width * z / 100, f = side ? -1 : 1, m = (P ? 24 : 34) + ((side ? Render.insR : Render.insL) || 0), x = side ? W : 0, L = (m + w * 1.3 + 40), up = z * 1.28 + 18;
    ctx.save(); ctx.beginPath(); ctx.rect(side ? W - L * k : 0, 0, L * k, H); ctx.clip();
    ctx.save(); ctx.translate(x, y - z * .4); ctx.scale(1, up * 1.15 / L); const g = ctx.createRadialGradient(0, 0, 0, 0, 0, L); g.addColorStop(0, 'rgba(20,18,25,.85)'); g.addColorStop(.5, 'rgba(20,18,25,.6)'); g.addColorStop(1, 'rgba(20,18,25,0)'); ctx.fillStyle = g; ctx.fillRect(-L, -L, L * 2, L * 2); ctx.restore();
    const e = ctx.createLinearGradient(x + f * m, 0, x + f * (m + w * 1.2), 0), c = d.color; e.addColorStop(0, c); e.addColorStop(.75, c); e.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = e; ctx.fillRect(Math.min(x + f * m, x + f * (m + w * 1.2)), y + 9, w * 1.2, 3);
    disp(ctx, kindOf(d), x + f * (m + 2), y - z * .9 - 8, 20, '#d9d5de', { font: 'ui', skew: 0, align: side ? 'right' : 'left' }); disp(ctx, nm(d).toUpperCase(), x + f * m - (side ? z * .04 : 0), y, z, '#fff', { align: side ? 'right' : 'left' }); ctx.restore();
  }
  // four frames of brushed steel rushing past: that is the cut
  wipe(ctx, i) {
    if (i < 0 || i > 4) return; const r = seededRng(9 + i), s = H * SLANT; ctx.save(); ctx.transform(1, 0, -SLANT, 1, s, 0);
    const a = [.35, .8, .95, .7, .3][i], x = lerp(-W * .5, W * .5, i / 4); ctx.globalAlpha = a; const g = ctx.createLinearGradient(x - W * .7, 0, x + W * .9, 0); g.addColorStop(0, 'rgba(26,23,31,0)'); g.addColorStop(.3, '#1d1a22'); g.addColorStop(.62, '#3b3642'); g.addColorStop(.7, '#1d1a22'); g.addColorStop(1, 'rgba(26,23,31,0)'); ctx.fillStyle = g; ctx.fillRect(-s - 10, 0, W + s * 2 + 20, H);
    for (let n = 0; n < 26; n++) { ctx.fillStyle = `rgba(255,${226 + r() * 20 | 0},${196 + r() * 40 | 0},${.06 + r() * .2})`; ctx.fillRect(x + (r() - .5) * W * 1.4, r() * H, W * (.2 + r() * .5), 1 + r() * 4); } ctx.restore();
  }
  ready3() { return G3.loaded([this.p1, this.p2].map(d => (d.base || d).id), this.stage); }
}

// ---------- shared result pieces ----------
function rewardHtml(pay, feats, most = 2) {
  const L = pay.after, from = pay.ups ? 0 : pay.before.have / pay.before.need * 100, more = feats.length - most;
  return `<div class="reward"><div class="lvl${pay.ups ? ' up' : ''}"><b>${L.lv}</b><i class="bar"><u style="--from:${from}%;--to:${L.have / L.need * 100}%"></u></i></div><em>+${num(pay.xp)} XP</em><em>${CREDIT}+${num(pay.coins + pay.bonus + feats.reduce((n, f) => n + f.pay, 0))}</em></div>${feats.slice(0, most).map(f => `<p class="won"><span>Feat: ${esc(f.name)}</span><b>${CREDIT}${f.pay}</b></p>`).join('')}${more > 0 ? `<p class="won">${more} more ${more > 1 ? 'feats' : 'feat'}</p>` : ''}`;
}
const num = n => `<span data-n="${n}">${n.toLocaleString('en-US')}</span>`;
const says = s => s.replace(/^1 hits$/, '1 hit').replace(/^(\d+)s a round$/, '$1 s a round');
// The winner first, then the card: it slides in after half a second, or at once on any input. Numbers count up as it lands.
const CARD = 33;
class ReportScene extends MenuBase {
  reveal() { if (this.up != null) return false; this.up = Math.min(this.t, CARD); if (this.t < CARD) UI.$$('.card, blockquote').forEach(e => e.classList.add('now')); return true; }
  early(el) { return !!el && this.up == null && this.reveal(); } // the press that brings the card never also picks a button on it
  tap() { this.reveal(); }
  update() {
    super.update(); if (this.up == null && (this.t >= CARD || Input.any() || REDUCED_MOTION)) this.reveal(); if (this.up == null) return;
    const u = this.t - this.up, q = REDUCED_MOTION ? 1 : Ease.outCubic(clamp((u - 8) / 40, 0, 1)); if (u === 21 && this.g) Sound.play('stamp'); if (u === 30 && this.pay) Sound.play('coin');
    if (!this.cnt) this.cnt = UI.$$('.card [data-n]'); if (u < 52) for (const e of this.cnt) e.textContent = Math.round(e.dataset.n * q).toLocaleString('en-US');
  }
  // who: the one in the picture; the card covers the left on a wide screen and the lower part on an upright one
  hero(ctx, d, o = {}) {
    const t = this.t, P = Render.portrait, k = this.up == null ? 0 : REDUCED_MOTION ? 1 : Ease.outCubic(clamp((t - this.up) / 11, 0, 1)), S = (STYLES[d.style] || {}).seq, L = S && S.winLoop ? S.winLoop[0] : 0;
    // the win ritual goes on from where the fight left it; one that ends upside down is no portrait, so that fighter beckons instead
    let pose = idlePose(t, d); const w = o.idle ? null : seqPose(d, 'win', t + L) || d.winPose || [].concat(poseOf(d, 'win'))[0], u = Math.min(H, W * .57) / 100; if (w) pose = Math.abs(w.rot || 0) % 360 > 50 ? lerpPose(pose, taunt(d), .8) : w;
    if (P) { const c = Math.min(H * .56, this.edgeOf('.card', 'top', H * .42)), room = c - 46 - (Render.insT || 0); heroShot(this, d, pose, [.5, (46 + (Render.insT || 0) + room * .46) / H], 1.25 * H / room, { expr: o.expr, face: 1, clear: -1, far: .66 }); if (k) { ctx.globalAlpha = k; glass(ctx, [[-20, c + 14], [W + 20, H + 20]]); ctx.globalAlpha = 1; } }
    else { const c = (short() ? 122 : 79) * u / W; /* right edge of the card */ heroShot(this, d, pose, [short() ? .79 : .71, .36], 1.42, { expr: o.expr, clear: c + .012, far: short() ? .87 : (d.base || d).id === 'deepseek' ? .84 : .8 }); if (k) smoke(ctx, (short() ? 150 : 116) * u * (.8 + .2 * k), k); }
  }
}
function nextSkinHint(def) {
  const b = def.base || def, s = SKINS.find(q => q.cost && !skinOwned(b.id, q.id)); if (!s) return '';
  const left = s.cost - Progress.coins;
  return left > 0 ? `<p class="hint">${left} more credits for ${nm(b)}'s ${s.name} skin</p>` : `<p class="hint">You can afford ${nm(b)}'s ${s.name} skin</p>`;
}

// ============ RESULT ============
class ResultScene extends ReportScene {
  constructor(info) {
    super(); this.info = info; const w = info.result === 'win'; if (info.opts.two) return; // friends play for pride, not credits
    this.g = gradeMatch(info); this.pay = payout((w ? 70 : 30) + Math.round(this.g.total / 8), (w ? 20 : 6) + Math.round(this.g.total / 40), (info.p1.base || info.p1).id); this.feats = checkFeats();
  }
  enter() {
    const i = this.info, r = i.result, arc = i.opts.arcade, who = r === 'lose' ? i.p2 : i.p1; this.who = who; this.cnt = null; if (!this.line) this.line = choice(who.wins);
    Sound.playMusic(r === 'win' ? 'select' : 'title'); if (this.pay && this.pay.ups && this.t < 30) Sound.voice('levelup', 1.6);
    const two = i.opts.two;
    UI.mount(this, 'result', `<div class="card"><header><h1>${r === 'draw' ? 'Draw' : two ? `Player ${r === 'win' ? 1 : 2} wins` : r === 'win' ? 'You win' : 'You lose'}</h1>${two ? '' : `<div class="grade g${this.g.grade}" aria-label="Grade ${this.g.grade}">${this.g.grade}</div>`}</header>
      ${two ? '' : `<table>${this.g.parts.map(p => `<tr><td>${p[0]}</td><td>${says(p[1])}</td><td>${num(p[2])}</td></tr>`).join('')}</table>${rewardHtml(this.pay, this.feats)}${this.feats.length ? '' : nextSkinHint(i.p1)}`}
      <div class="btns${arc ? '' : ' three'}">${arc ? '<button class="big" data-a="next" data-first>Next fight</button>' : '<button class="big" data-a="again" data-first>Rematch</button><button class="row" data-a="change"><span>Change fighters</span></button>'}<button class="row" data-a="watch"><span>Watch replay</span></button><button class="row" data-a="menu"><span>${arc ? 'Leave Arcade' : 'Menu'}</span></button></div></div>${r === 'draw' ? '' : winnerLine(who, this.line)}`);
  }
  act(a, el) {
    if (this.early(el) || this.t < 20) return; Sound.play('confirm'); const i = this.info;
    if (a === 'watch') { const r = Replays.list[0], back = () => { Game.scene = null; this.t = 99; this.up = CARD; this.seen = 0; Game.go(this); }; if (r) Game.go(openReplay(r, { onEnd: back, onQuit: back })); return; }
    if (a === 'next') i.opts.arcade.next(); else if (a === 'again') Game.go(new FightScene(i.p1, i.p2, i.stage, i.opts)); else if (a === 'change') Game.go(new SelectScene('versus')); else Game.go(new MenuScene());
  }
  back() { Game.go(new MenuScene()); }
  draw(ctx) { posterBg(ctx, { stage: this.info.stage }); this.hero(ctx, this.who, { idle: this.info.result === 'draw', expr: this.info.result === 'draw' ? 'normal' : 'happy' }); }
}
const winnerLine = (d, line) => `<blockquote><b>${nm(d)} wins</b>${line ? `<span>${esc(line)}</span>` : ''}</blockquote>`;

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
      preloadFighter(this.order[this.idx]); Game.go(new ResultScene(info));
    } else { payout(30, 6, (this.p1.base || this.p1).id); checkFeats(); Game.go(new ContinueScene(this, info)); }
  }
}
class ContinueScene extends MenuBase {
  constructor(run, info) { super(); this.run = run; this.info = info; this.count = 10; }
  enter() {
    Sound.stopMusic(); Sound.voice('cont');
    const foe = this.info.p2;
    UI.mount(this, 'cont', `<h1>Continue?</h1><p>${nm(foe)}: “${esc(choice(foe.wins))}”</p><div class="count">10</div><div class="btns"><button class="big" data-a="yes" data-first>Try again</button><button class="row" data-a="no"><span>Give up</span></button></div>`);
  }
  update() { super.update(); if (this.t % 66 === 0) { if (--this.count < 0) { this.act('no'); return; } const c = UI.$('.count'); if (c) { c.textContent = this.count; c.classList.toggle('hot', this.count < 4); c.classList.remove('p'); void c.offsetWidth; c.classList.add('p'); } Sound.play('tick'); } }
  act(a) { if (this.t < 15) return; if (a === 'yes') { Sound.play('confirm'); this.run.continues++; this.run.next(); } else { Sound.voice('gameover'); Game.go(new MenuScene()); } }
  back() { this.act('no'); }
  draw(ctx) {
    const d = this.run.p1, P = Render.portrait, u = Math.min(H, W * .57) / 100; posterBg(ctx, { stage: this.info.stage || this.info.p2.stage });
    heroShot(this, d, seqPose(d, 'lose', this.t + 200) || [].concat(poseOf(d, 'lose'))[0], P ? [.5, .3] : [.72, .42], P ? 2.7 : 1.75, { expr: 'hurt', dim: .34, face: P ? 1 : -1, look: 24 }); if (!P) smoke(ctx, 120 * u, 1); else glass(ctx, [[-20, this.topOf('.cont h1', H * .52) - 8], [W + 20, H + 20]]);
  }
}
class EndingScene extends ReportScene {
  constructor(run) { super(); this.run = run; this.pay = run.pay; }
  enter() {
    Sound.playMusic('ending'); Sound.voice('victory');
    const r = this.run, d = r.p1;
    UI.mount(this, 'result ending', `<div class="card"><header><h1>Arcade clear</h1></header><p class="story">${esc(d.ending)}</p><table><tr><td>Fight time</td><td>${clock(r.frames)}</td></tr><tr><td>Continues</td><td>${r.continues}</td></tr></table>${rewardHtml(r.pay, r.feats)}${r.firstClear ? `<p class="won">Solid Gold unlocked for ${nm(d.base || d)}.</p>` : ''}<div class="btns"><button class="big" data-a="credits" data-first>Continue</button></div></div>`);
  }
  act(a, el) { if (!this.early(el) && this.t > 40) { Sound.play('confirm'); Game.go(new CreditsScene()); } }
  draw(ctx) { posterBg(ctx, { stage: 'core' }); const b = this.run.p1; this.hero(ctx, this.def || (this.def = this.run.firstClear ? skinDef(b.base || b, 'gold') : b), { expr: 'happy' }); }
}
class CreditsScene extends MenuBase {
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
    preloadFighter(this.foe);
    const stage = boss ? 'core' : this.foe.stage; if (opts.quick) busts(this.p1, this.foe);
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
// one line drawing per upgrade, 24 x 24
const GLYPH = {
  fist: 'M4 13V9.500a2 2 0 0 1 4 0V8a2 2 0 0 1 4 0v.5a2 2 0 0 1 4 0V10a2 2 0 0 1 4 0v4.500c0 3.500-2.500 6-6 6h-3.500C7 20.500 4 18 4 14.500zM8 9.500V12M12 8.500V12M16 10v2M4.500 14.500H11',
  boot: 'M8 3h6.500v8.500c3 .5 6.500 1.500 6.500 5V20H8zM8 16.500h13M3 7h3M2 11h4M3 15h3', wing: 'M3 5c8 0 14 2.500 18 7.500-3.500 1-6 1-8 .5 1.500 2 1.500 4 .5 7C12 15 8 11.500 3 5zM7.500 9.500c2 1 4 2.500 5.500 3.500',
  shield: 'M12 2.500l8 3v6c0 5-3.200 8.300-8 10-4.800-1.700-8-5-8-10v-6zM8.500 11.500l2.500 2.800 4.500-5', thorn: 'M12 6l5.500 2v4c0 3.500-2.300 5.800-5.500 7-3.200-1.200-5.500-3.500-5.500-7V8zM12 6V1.500M17.500 8.500l4-2.500M6.500 8.500l-4-2.500M17 14l4.500 2M7 14l-4.500 2M12 19v3.500',
  heart: 'M12 20.500C6 16 3 12.800 3 9a4.700 4.700 0 0 1 9-2 4.700 4.700 0 0 1 9 2c0 3.800-3 7-9 11.500zM12 9.500v6M9 12.500h6', drop: 'M12 2.500c4 5 6.500 8 6.500 12a6.500 6.500 0 0 1-13 0c0-4 2.500-7 6.500-12zM9 14.500a3 3 0 0 0 3 3',
  bolt: 'M13.500 2L4.500 13.500h6L9.500 22l10-12h-6.500z', clock: 'M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18zM12 7.500V12l3.500 2.500', flame: 'M12 2c1 4.500 6.500 6.500 6.500 12.500a6.500 6.500 0 0 1-13 0c0-3 1.500-4.500 2.800-6 .2 2 .9 3 2 3.500C10 8 10.500 5 12 2zM12 20c-3-2-2-4.500 0-6.500 2 2 3 4.500 0 6.500z',
  chain: 'M10 14l4-4M8.500 11l-3 3a3.500 3.500 0 0 0 5 5l3-3M15.500 13l3-3a3.500 3.500 0 0 0-5-5l-3 3', snow: 'M12 2v20M3.300 7l17.400 10M20.700 7L3.300 17M9.500 3.500L12 6l2.500-2.500M9.500 20.500L12 18l2.500 2.500M3.500 10.500L7 9.500l-1-3.500M20.500 13.500l-3.500 1 1 3.500M20.500 10.500L17 9.500l1-3.500M3.500 13.500l3.500 1-1 3.500',
  chip: 'M6.500 6.500h11v11h-11zM10 10h4v4h-4zM9 6.500v-4M15 6.500v-4M9 21.500v-4M15 21.500v-4M6.500 9h-4M6.500 15h-4M21.500 9h-4M21.500 15h-4', coin: 'M12 2.500l8.500 4.800v9.400L12 21.500l-8.500-4.800V7.300zM12 7.500l4 2.300v4.400l-4 2.300-4-2.300V9.800z', eye: 'M2 12c2.500-4.500 6-6.500 10-6.500S19.500 7.500 22 12c-2.500 4.500-6 6.500-10 6.500S4.500 16.500 2 12zM12 8.700a3.300 3.300 0 1 1 0 6.600 3.300 3.300 0 0 1 0-6.600z',
  twin: 'M3.500 8.500h10v10h-10zM9 8.500v-5h11.500V15h-7', star: 'M12 2.500l2.900 6.300 6.800.8-5 4.700 1.300 6.800L12 17.700l-6 3.400 1.300-6.800-5-4.700 6.800-.8z', cell: 'M3 7.500h15.500v9H3zM21.500 10.500v3M6 10.500v3', aim: 'M12 4.500a7.500 7.500 0 1 1 0 15 7.500 7.500 0 0 1 0-15zM12 1.500v6M12 16.500v6M1.500 12h6M16.500 12h6', again: 'M4.500 12a7.500 7.500 0 1 1 2.500 5.600M7 22v-4.500h4.500',
};
const PICON = { finetune: 'fist', params: 'chip', quant: 'boot', cooling: 'snow', stream: 'bolt', patch: 'heart', cache: 'clock', air: 'wing', fewshot: 'aim', tools: 'star', distill: 'drop', cot: 'chain', temp: 'eye', gpu: 'flame', rlhf: 'shield', red: 'thorn', jail: 'cell', agents: 'twin', opus: 'star', backup: 'again', cheap: 'coin' };
const perkIcon = id => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${GLYPH[PICON[id]] || GLYPH.star}"/></svg>`;
class PerkScene extends MenuBase {
  constructor(run) { super(); this.run = run; }
  enter() {
    const r = this.run, n = id => r.perks.filter(x => x === id).length; Sound.playMusic('select');
    UI.mount(this, 'perks', `<header><h1>Pick an upgrade</h1><p>Fight ${r.wave} won, <b>+${r.last.pts.toLocaleString('en-US')}</b> points. Score ${r.score.toLocaleString('en-US')}.</p><div class="hp"><i><u style="--from:${(r.hp - r.heal) * 100}%;--to:${r.hp * 100}%"></u></i><span>${Math.round(r.hp * 100)}% health</span></div></header>
      <div class="cards">${r.offer.map((p, i) => `<button class="perk t${p.t}" data-a="${i}" style="--i:${i}" ${i === 1 && !Render.portrait || i === 0 && Render.portrait ? 'data-first' : ''}>${perkIcon(p.id)}<b>${esc(p.name)}</b><span>${esc(p.desc)}</span><em>${PERK_TIER[p.t]}${n(p.id) ? `, level ${n(p.id) + 1}` : ''}</em></button>`).join('')}</div>
      ${r.perks.length ? `<p class="have">You have: ${[...new Set(r.perks)].map(id => esc(PERK[id].name) + (n(id) > 1 ? ' x' + n(id) : '')).join(', ')}</p>` : ''}`);
  }
  act(a) { if (this.t < 24 || this.done) return; this.done = true; const p = this.run.offer[+a]; Sound.play(p.t === 3 ? 'power' : 'star'); this.run.pick(p); }
  back() { UI.toast('Pick one to go on', 'You can end the run from the pause menu.', '#FFD02E'); }
  draw(ctx) { posterBg(ctx, { dim: .32 }); }
}
class RunOverScene extends ReportScene {
  constructor(run, info) { super(); this.run = run; this.info = info; this.pay = run.pay; }
  enter() {
    const r = this.run, n = id => r.perks.filter(x => x === id).length; Sound.playMusic('title'); Sound.voice(r.record ? 'record' : 'gameover');
    const near = !r.record && r.prevBest ? (r.prevBest - r.wave <= 2 ? `So close. Your best is fight ${r.prevBest}.` : `Your best is fight ${r.prevBest}.`) : '';
    UI.mount(this, 'result over', `<div class="card"><header><h1>Fight ${r.wave}</h1>${r.record ? '<div class="grade gS">New best</div>' : ''}</header>${near && this.info.result !== 'quit' ? `<p class="hint">${near}</p>` : ''}
      <table><tr><td>Score</td><td>${num(r.score)}</td></tr><tr><td>Best combo</td><td>${r.best} ${r.best === 1 ? 'hit' : 'hits'}</td></tr><tr><td>Fight time</td><td>${clock(r.frames)}</td></tr></table>
      ${r.perks.length ? `<p class="have">${[...new Set(r.perks)].map(id => esc(PERK[id].name) + (n(id) > 1 ? ' x' + n(id) : '')).join(', ')}</p>` : ''}${rewardHtml(r.pay, r.feats)}${r.shadow ? `<p class="won">Shadow skin unlocked for ${nm(r.p1.base || r.p1)}</p>` : r.feats.length ? '' : nextSkinHint(r.p1)}
      <div class="btns"><button class="big" data-a="again" data-first>Run it back</button><button class="row" data-a="change"><span>Change fighter</span></button><button class="row" data-a="menu"><span>Menu</span></button></div></div>${this.info.result === 'quit' ? '' : winnerLine(this.info.p2, choice(this.info.p2.wins))}`);
  }
  act(a, el) { if (this.early(el) || this.t < 20) return; Sound.play('confirm'); if (a === 'again') new GauntletRun(myDef(this.run.p1.base || this.run.p1), !!this.run.day).next(); else Game.go(a === 'change' ? new SelectScene(this.run.day ? 'daily' : 'gauntlet') : new MenuScene()); }
  back() { Game.go(new MenuScene()); }
  draw(ctx) { posterBg(ctx, { stage: this.info.stage || this.info.p2.stage }); this.hero(ctx, this.info.p2, { expr: 'happy' }); }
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
  rows() {
    const S = Settings, on = v => v ? 'On' : 'Off', vol = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1];
    return [
      ['h', 'Fighting'], ['assist', 'Auto-combo on Punch', on(S.assist), [false, true]], ['difficulty', 'CPU level', DIFF_NAMES[S.difficulty], [0, 1, 2, 3]], ['rounds', 'Rounds to win', S.rounds, [1, 2, 3]], ['timer', 'Round timer', S.timer || 'Off', [60, 99, 0]], ['inputDisplay', 'Show stick inputs', on(S.inputDisplay), [false, true]],
      ['h', 'Sound'], ['sfx', 'Effects', Math.round(S.sfx * 10), vol], ['music', 'Music', Math.round(S.music * 10), vol], ['announcer', 'Announcer', on(S.announcer), [false, true]],
      ['h', 'Screen'], ['gfx', 'Graphics', ['Auto', 'High', 'Light'][S.gfx], [0, 1, 2]], ['shake', 'Screen shake', on(S.shake), [false, true]], ['cine', 'Cinematic camera', S.cine === false ? 'Short' : 'Full', [false, true]], ['flashes', 'Impact flashes', on(S.flashes), [false, true]], ...(document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen ? [['fs', 'Full screen', on(isFullscreen())]] : []),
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
      const v = this.rows().find(r => r[0] === a)[3], at = Settings[a] === undefined ? true : Settings[a], i = v.findIndex(x => x === at || Math.abs(x - at) < .01), n = i + (d || 1);
      Settings[a] = a === 'sfx' || a === 'music' ? v[clamp(n, 0, v.length - 1)] : v[(n + v.length) % v.length];
      saveSettings(); Sound.applyVolume(); Sound.play(a === 'sfx' ? 'heavy' : 'cursor'); if (a === 'padSize' || a === 'padAlpha' || a === 'gfx') { window.TF_layout(); }
    }
    this.render(true);
  }
  back() { this.done(); }
}

// ============ HOW TO PLAY ============
const SIGS = {
  claude: 'Hold the kick to think longer. Two levels of thought: the first launches, the second smashes them into the wall. Guard cancels it.',
  gpt: 'Every throw costs a stick of RAM. Stand still and free up more, quickly.',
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
