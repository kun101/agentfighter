'use strict';
// ---------- Game state & the fight itself ----------
const Game = {
  scene: null,
  go(scene) {
    if (this.scene && this.scene.leave) this.scene.leave();
    this.scene = scene;
    if (typeof UI !== 'undefined') UI.clear();
    if (typeof Touch !== 'undefined') Touch.hide();
    if (typeof window !== 'undefined' && window.TF_layout) window.TF_layout();
    if (scene.enter) scene.enter();
  },
};
const DIFF_NAMES = ['Easy', 'Normal', 'Hard', 'Brutal'];
const DUMMIES = ['Stand', 'Crouch', 'Jump', 'Block all', 'Fight back', 'Block after one hit', 'Rise attacking', 'Throw me', 'Copy my recording'];
const COMBO_RANKS = [[16, 'GODLIKE', '#FF4D9D', 'godlike'], [11, 'UNSTOPPABLE', '#FF5A3C', 'unstoppable'], [7, 'BRUTAL', '#FF8A1E'], [4, 'NICE', '#FFD02E'], [2, '', '#FFFFFF']];

// opts: mode 'arcade' | 'versus' | 'training' | 'gauntlet' | 'demo', level, rounds, label, onEnd(info),
//       mods1/mods2 (upgrades), hp2 (opponent health multiplier), startHp (0..1, health carried in), quick (skip intros)
class FightScene {
  constructor(p1def, p2def, stage, opts) {
    this.fightView = true;
    this.opts = opts; this.mode = opts.mode;
    this.p1def = p1def; this.p2def = p2def;
    this.stage = STAGES[stage] || STAGES.library; this.stageId = stage;
    const rp = opts.replay; this.seed = rp ? rp.seed : opts.seed || 1 + Math.floor(Math.random() * 4e9); this.rng = new RuleRng(this.seed); this.mid = 0; this.tick = 0; this.words = rp ? rp.words : [[], []]; this.timerMax = rp ? rp.timer : opts.timer != null ? opts.timer : Settings.timer || 0;
    this.fighters = [new Fighter(p1def, 0, { mods: opts.mods1 }), new Fighter(p2def, 1, { mods: opts.mods2, hp: opts.hp2 })];
    const [a, b] = this.fighters;
    a.opp = b; b.opp = a; a.human = true; b.human = !!opts.two; this.two = !!opts.two;
    this.level = opts.level != null ? opts.level : Settings.difficulty;
    this.cpu = new CPU(b, this.level, this);
    b.pgChance = this.level >= 3 ? .16 : this.level >= 2 ? .06 : 0;
    if (opts.demo) { a.human = false; this.cpu1 = new CPU(a, opts.level1 != null ? opts.level1 : 2, this); a.pgChance = b.pgChance; }
    this.training = this.mode === 'training';
    this.tr = { dummy: 0, meter: 1, hitbox: 0, data: 1, lastDmg: 0, lastHits: 0, curDmg: 0, curHits: 0 };
    this.round = 1; this.frame = 0; this.t = 0;
    this.projs = []; this.parts = [];
    this.camX = (STAGE_W - W) / 2; this.cx = STAGE_W / 2; this.shake = 0; this.slow = 0; this.freeze = 0; this.freezeBy = null; this.freezeMove = null; this.koInfo = null; this.endInfo = null; this.fd = null;
    this.zoom = 1; this.fx = W / 2; this.flash = 0; this.frameFx = null; this.punch = 0;
    this.paused = false; this.view = null;
    this.combos = [{ n: 0, t: 0, dmg: 0 }, { n: 0, t: 0, dmg: 0 }];
    this.matchFrames = 0; this.hpLeft = 0;
    this.roundsToWin = this.training ? 99 : opts.rounds || Settings.rounds;
    this.startRound(true);
  }
  enter() {
    if (this.opts.headless) return;
    Sound.playMusic(this.p2def.music);
    enqueueWarm(this.p1def); enqueueWarm(this.p2def);
    if (!this.opts.demo) this.hudButtons();
    if (this.two && !this.opts.replay) Input.split(true);
  }
  leave() { Input.split(false); if (typeof Touch !== 'undefined') Touch.hint(null); Sound.intensity(0); }
  hudButtons() {
    const s = this.p1def.specials, tips = [['', s.qcf], ['forward + ', s.dp], ['back + ', s.qcb]].map(([d, m]) => `<span>${d ? d.charAt(0).toUpperCase() + d.slice(1) : ''}Special<b>${esc(m.name)}</b></span>`).join('');
    UI.mount(this, 'fight', `<button class="pausebtn" data-a="pause" aria-label="Pause"><i></i><i></i></button>${this.hudHtml ? this.hudHtml() : `<div class="tips">${tips}</div>`}`);
  }
  startRound(first) {
    const [a, b] = this.fighters;
    a.reset(STAGE_W / 2 - 170); b.reset(STAGE_W / 2 + 170);
    if (this.opts.startHp && first) { a.hp = a.dispHp = Math.max(1, Math.round(a.maxHp * this.opts.startHp)); }
    if (this.training) { a.meter = 100; }
    this.projs = []; this.parts = [];
    this.camX = (STAGE_W - W) / 2; this.cx = STAGE_W / 2; this.fx = W / 2;
    this.timer = this.timerMax; this.timerF = 0;
    this.phase = this.training ? 'fight' : (first && !this.opts.quick ? 'intro' : 'call');
    this.pt = 0; this.koInfo = null; this.slow = 0; this.freeze = 0; this.zoom = 1; this.tookHit = false;
    if (this.phase === 'fight') { a.state = 'stand'; b.state = 'stand'; }
  }

  // --- api used by fighters
  addPart(p) { if (this.parts.length < 260) this.parts.push(p); }
  hitstop(n, a, b) { for (const f of (a ? [a, b] : this.fighters)) if (f) f.hitstop = Math.max(f.hitstop, n); }
  // power 1 light, 2 heavy, 3 finisher
  impactFx(x, y, dir, power, col) {
    this.addPart({ type: 'burst', x, y, life: 7 + power * 3, col, size: 24 + power * 19, rot: rand(0, 3) });
    const base = dir > 0 ? 0 : Math.PI;
    for (let i = 0; i < power; i++) this.addPart({ type: 'cut', x, y, life: 6 + power * 2, col: i % 2 ? col : '#fff', size: 34 + power * 34, w: 3 + power * 1.5, rot: base + rand(-.7, .7) });
    for (let i = 0; i < power * 5; i++) this.addPart({ type: 'spark', x, y, vx: dir * rand(1, 6 + power * 4), vy: rand(-7, 5), grav: .35, life: 12 + power * 4, col: i % 2 ? '#fff' : col, size: 2 + power });
    if (power > 1) this.addPart({ type: 'ring', x, y, life: 13, col: '#fff', size: 34 + power * 16 });
    if (power > 2) for (let i = 0; i < 6; i++) this.addPart({ type: 'dust', x: x + rand(-30, 30), y: GROUND - 4, vx: dir * rand(-1, 5), vy: rand(-2, 0), life: 30, size: rand(12, 22) });
    this.punch = Math.max(this.punch, power * .018);
    if (this.fighters[0].human) buzz([0, 0, 16, 45][power]);
  }
  number(f, n, kind) {
    if (this.opts.headless) return;
    const side = f.side ? 1 : -1, big = kind === 'crit' || kind === 'big';
    this.addPart({ type: 'num', x: f.x + side * rand(24, 54), y: f.y - rand(110, 165) * f.s, vx: side * rand(.5, 1.4), vy: -3.2, grav: .16, life: kind === 'burn' ? 26 : 40, text: String(Math.round(n)), size: kind === 'crit' ? 44 : big ? 31 : kind === 'burn' ? 16 : 22, col: kind === 'crit' ? '#FF4D9D' : kind === 'burn' ? '#FF8A1E' : big ? '#FFD02E' : '#fff' });
  }
  // three frames of flat colour and speed lines on the biggest hits
  impactFrame(x, y, col) { if (Settings.flashes) this.frameFx = { t: 0, x, y, col }; }
  parry(f, x, y, text) {
    Sound.play('parry'); if (text === 'PERFECT GUARD') Sound.voice('pguard');
    this.addPart({ type: 'ring', x, y, life: 20, col: '#4DE3FF', size: 95 }); this.addPart({ type: 'ring', x, y, life: 14, col: '#fff', size: 55 });
    for (let i = 0; i < 4; i++) this.addPart({ type: 'cut', x, y, life: 14, col: i % 2 ? '#4DE3FF' : '#fff', size: 90, w: 5, rot: i * Math.PI / 4 + .3 });
    this.addPart({ type: 'text', x: f.x, y: f.y - 225, text, col: '#4DE3FF', life: 50, size: 28 }); this.punch = .06; buzz(30);
  }
  ghost(f) { if (!this.opts.headless) this.addPart({ type: 'ghost', def: f.def, x: f.x, y: f.y, face: f.drawFacing, pose: f.currentPose(this.frame), ft: this.frame, life: 14 }); }
  exFlash(f) { f.flash = 2; Sound.play('power'); this.addPart({ type: 'ring', x: f.x, y: f.y - 110, life: 18, col: '#4DE3FF', size: 90 }); this.punch = Math.max(this.punch, .03); }
  // somebody hits the edge of the arena hard enough to stick to it
  wallHit(f, d) { const x = f.x + d * 22, y = f.y - 110; this.addPart({ type: 'burst', x, y, life: 16, col: '#fff', size: 90, rot: 0 }); this.addPart({ type: 'shock', x, y: GROUND, life: 24, size: 130, col: '#fff' }); for (let i = 0; i < 16; i++) this.addPart({ type: 'spark', x, y: y + rand(-70, 70), vx: -d * rand(1, 8), vy: rand(-6, 3), grav: .35, life: 26, col: i % 2 ? '#fff' : '#FFD02E', size: 3 }); for (let i = 0; i < 8; i++) this.addPart({ type: 'dust', x, y: y + rand(-60, 90), vx: -d * rand(0, 3), vy: rand(-1, 1), life: 30, size: rand(12, 20) }); this.addPart({ type: 'text', x: f.x - d * 60, y: f.y - 235, text: 'WALL SPLAT', col: '#FFD02E', life: 45, size: 28 }); this.punch = .05; buzz(45); }
  // what training mode prints: how fast the move was and who moves first afterwards
  frameData(att, mv, adv, kind) { if (mv.name) this.fd = { side: att.side, name: mv.name, su: mv.su + 1, lv: mv.lv, adv, kind, t: this.frame }; }
  overclock(f) {
    Sound.play('power'); Sound.voice('overclock');
    this.addPart({ type: 'text', x: f.x, y: f.y - 240, text: 'OVERCLOCK', col: '#FF5A3C', life: 70, size: 34 });
    this.addPart({ type: 'shock', x: f.x, y: GROUND, life: 26, size: 150, col: f.def.color });
    this.addPart({ type: 'ring', x: f.x, y: f.y - 100, life: 24, col: '#FF5A3C', size: 120 });
    f.flash = 3; this.punch = .08; if (f.human) Sound.intensity(1);
  }
  comboShow(att, n) {
    if (n < 2) return;
    const c = this.combos[att.side];
    if (n === 2 || n <= c.n) c.said = 0;
    c.n = n; c.t = 100; c.pop = 8; c.dmg = Math.round(att.opp.dispHp - att.opp.hp);
    const r = COMBO_RANKS.find(q => n >= q[0]); if (r && r[3] && c.said !== r[3]) { c.said = r[3]; Sound.voice(r[3]); }
  }
  superFlash(f, mv) {
    this.freeze = 46; this.freezeBy = f; this.freezeMove = mv;
    Sound.play('super'); Sound.duck(.8);
    this.addPart({ type: 'flash', x: f.x, y: f.y - 110, life: 30, col: f.def.specials.super.fx || '#fff', size: 160 });
    if (f.human) buzz(60);
  }
  onKO(att, def) {
    if (this.training) { def.hp = 1; def.koed = false; return; }
    if (def.revives > 0) {
      def.revives--; def.hp = Math.round(def.maxHp * .4); def.koed = false; def.revived = true; def.oc = true; def.ocT = SIM.OC;
      Sound.play('power'); this.addPart({ type: 'text', x: def.x, y: def.y - 230, text: 'CHECKPOINT RESTORED', col: '#7CF28A', life: 80, size: 30 }); this.addPart({ type: 'ring', x: def.x, y: def.y - 90, life: 26, col: '#7CF28A', size: 140 });
      return;
    }
    if (this.koInfo) { if (this.koInfo.def !== def) this.koInfo.double = true; return; }
    this.koInfo = { att, def, t: 0, double: false, sup: att.lastSuper };
    this.phase = 'ko'; this.pt = 0; this.slow = 84;
    this.impactFrame(def.x, def.y - 100, att.def.color);
    Sound.play('ko'); Sound.duck(1.2); Sound.voice(att.lastSuper ? 'superko' : 'ko', .12);
    this.projs = this.projs.filter(p => p.owner !== def);
    buzz([60, 40, 120]);
  }

  // --- input
  humanIntent(f) {
    const s = Input.fightState(this.two ? f.side : -1);
    let h = (s.right ? 1 : 0) - (s.left ? 1 : 0); // both directions at once cancel out
    const v = (s.up ? 1 : 0) - (s.down ? 1 : 0);
    if (f.facing < 0) h = -h;
    return { dir: 5 + v * 3 + h, press: s.press, hold: s.hold, guard: s.hold.gd, assist: this.two ? f.side === 0 ? Settings.assist : Settings.assist2 : Settings.assist };
  }
  dummyIntent(f) {
    const mode = this.tr.dummy, tr = this.tr;
    const o = f.opp;
    const out = { dir: 5, press: {} };
    if (mode === 1) out.dir = 2;
    else if (mode === 2) { if (f.state === 'stand') out.dir = 8; }
    else if (mode === 3) {
      // block everything
      const m = o.move;
      const low = m && m.lv === 'low';
      const src = o.x;
      const away = sign(f.x - src);
      const back = away === -f.facing;
      out.dir = back ? (low ? 1 : 4) : (low ? 3 : 6);
      for (const p of this.projs) if (p.owner === o && p.active) { const aw = sign(f.x - p.x); out.dir = aw === -f.facing ? 4 : 6; }
      if (f.state === 'hit' || f.state === 'juggle') out.dir = 5;
    } else if (mode === 4) return this.cpu.think(this);
    else if (mode === 5) { this.grd = f.state === 'hit' || f.state === 'juggle' || f.state === 'block' ? 50 : Math.max(0, (this.grd || 0) - 1); if (this.grd && f.state !== 'hit') { out.guard = true; out.dir = o.move && o.move.lv === 'low' ? 2 : 5; } }
    else if (mode === 6) { if (f.state === 'down' && f.t >= 15) out.req = 'wake'; }
    else if (mode === 7) { if (Math.abs(f.x - o.x) > 92) out.dir = 6; else if (this.frame % 50 === 0) out.req = 'throw'; }
    else if (mode === 8 && tr.tape && tr.tape.length) { const i = this.frame % (tr.tape.length + 40); return i < tr.tape.length ? tr.tape[i] : out; }
    return out;
  }

  autoPause() { if (!this.paused && this.phase !== 'end' && !this.opts.demo && !this.opts.headless) this.pause(); }
  pause() { this.paused = true; Sound.play('pause'); Sound.muffle(true); Touch.hide(); this.showPause(); }
  // the menu only listens while paused; during a fight the same keys are punches
  get noNav() { return !this.paused; }
  resume() { this.paused = false; this.resT = this.t; Sound.play('pause'); Sound.muffle(false); this.hudButtons(); }
  showPause(keep) {
    const tr = this.tr, dl = DUMMIES[tr.dummy];
    const adj = (a, l, v) => `<button class="row" data-a="${a}" data-adj><span>${l}</span><b>${v}</b></button>`;
    UI.mount(this, 'pause', `<div class="sheet"><h2>Paused</h2><button class="big" data-a="resume" data-first>Resume</button>
      ${this.training && !this.steps ? adj('dummy', 'Dummy', dl) + adj('meter', 'Super meter', tr.meter ? 'Endless' : 'Normal') + adj('hitbox', 'Hitboxes', tr.hitbox ? 'On' : 'Off') + adj('data', 'Frame data', tr.data ? 'On' : 'Off') + '<button class="row" data-a="rec"><span>Record moves for the dummy</span></button>' + '<button class="row" data-a="reset"><span>Reset positions</span></button>' : ''}
      <button class="row" data-a="moves"><span>Move list</span></button><button class="row" data-a="options"><span>Options</span></button>
      ${this.mode === 'versus' && !this.opts.replay ? '<button class="row" data-a="restart"><span>Restart match</span></button>' : ''}
      <button class="row" data-a="quit"><span>${this.mode === 'gauntlet' ? 'End run' : 'Quit to menu'}</span></button></div>`, keep);
  }
  act(a, el, d) {
    if (this.view) { this.view.act(a, el, d); return; }
    const tr = this.tr;
    if (a === 'pause') { this.pause(); return; }
    Sound.play(a === 'resume' ? 'back' : 'confirm');
    if (a === 'resume') this.resume();
    else if (a === 'dummy') { const n = tr.tape ? 9 : 8; tr.dummy = (tr.dummy + d + n) % n; this.showPause(true); }
    else if (a === 'rec') { tr.rec = []; tr.dummy = 0; this.resume(); }
    else if (a === 'meter' || a === 'hitbox' || a === 'data') { tr[a] ^= 1; this.showPause(true); }
    else if (a === 'reset') { this.startRound(true); this.resume(); }
    else if (a === 'moves' || a === 'options') { const done = () => { this.view = null; this.showPause(); }; this.view = a === 'moves' ? new HowToScene(done, this.p1def) : new OptionsScene(done); this.view.enter(); }
    else if (a === 'restart') { Sound.muffle(false); Game.go(new FightScene(this.p1def, this.p2def, this.stageId, this.opts)); }
    else if (a === 'quit') { Sound.muffle(false); if (this.opts.onQuit) this.opts.onQuit(this); else Game.go(new MenuScene()); }
  }
  back() { if (this.view) { this.view.back(); return; } if (this.paused) this.resume(); }

  update() {
    if (!this.opts.headless && !this.loaded3 && typeof in3d === 'function' && in3d()) { const ids = this.fighters.map(f => (f.def.base || f.def).id); if (!this.wait3) G3.stage(this.stageId); if (!G3.loaded(ids, this.stageId) && (this.wait3 = (this.wait3 || 0) + 1) < 1500) return; this.loaded3 = true; }
    this.t++;
    if (Input.pressed('fullscreen')) toggleFullscreen();
    if (this.opts.demo && !this.opts.headless && (Input.any() || this.phase === 'end' || this.t > 60 * 40)) { Game.go(new TitleScene()); return; }
    if (this.paused) { if (!this.view && Input.pressed('start') && Input.device === 'gamepad' && this.t > this.pauseT + 5) this.resume(); return; }
    if (this.t - (this.resT || -9) < 3) return; // the press that closed the menu is not a punch
    // Esc always pauses; Enter/Start pauses only mid-fight (it skips intros and round-end screens)
    const live = this.phase === 'fight' || this.phase === 'call' || this.phase === 'ko';
    if (!this.opts.demo && this.phase !== 'end' && (Input.pressed('back') || (Input.pressed('start') && live))) { this.pauseT = this.t; this.pause(); return; }
    if (this.training && Input.pressed('hitbox')) this.tr.hitbox ^= 1;
    if (this.training && Input.pressed('reset')) { this.startRound(true); return; }
    if (!this.opts.headless && !this.opts.demo && !this.opts.replay) {
      const want = Input.device === 'touch' || (TOUCH && Input.device === 'keyboard' && !this.hadKey);
      if (Input.device === 'keyboard' && Input.any()) this.hadKey = true;
      if (want) Touch.show(); else Touch.hide();
      Touch.fighting = this.phase === 'fight' || this.phase === 'ko';
      Touch.update(this.fighters[0]);
    }
    if (this.frameFx && ++this.frameFx.t > 6) this.frameFx = null;
    // slow motion on a K.O.: very slow at the moment of impact, easing back to speed
    if (this.slow > 0) { this.slow--; if (this.slow > 56 ? this.slow % 4 : this.slow % 2) { this.camera(); return; } }
    this.step();
  }
  // one input word per player: read from a person, a CPU, the dummy, or a saved match
  gather() {
    const [a, b] = this.fighters, rp = this.opts.replay, out = [];
    if (rp) { const i = this.tick; if (i >= this.words[0].length) { this.endReplay(); return null; } return [this.words[0][i], this.words[1][i]]; }
    for (const f of this.fighters) {
      let it = { dir: 5 };
      if (this.phase === 'fight') {
        if (f.human) { it = this.humanIntent(f); if (this.tr.rec && f === a) this.record(it); }
        else if (this.cpu1 && f === a) it = this.cpu1.think(this);
        else it = this.training ? this.dummyIntent(f) : this.cpu.think(this);
      }
      if (f === a && !this.opts.demo && Input.confirm()) it = Object.assign({}, it, { ok: true });
      out.push(packInput(it, f.facing));
    }
    return out;
  }
  // five seconds of your own play, starting with your first input, for the dummy to repeat
  record(it) {
    const tr = this.tr, r = tr.rec, idle = it.dir === 5 && !Object.values(it.press).some(Boolean);
    if (!r.length && idle) return; r.push({ dir: it.dir, press: Object.assign({}, it.press), hold: Object.assign({}, it.hold), guard: it.guard, assist: it.assist });
    if (r.length >= 300) { tr.tape = r; tr.rec = null; tr.dummy = 8; Sound.play('star'); }
  }
  endReplay() { if (this.opts.onQuit) this.opts.onQuit(this); }
  step() {
    const w = this.gather(); if (!w) return;
    if (!this.opts.replay && !this.training) { this.words[0].push(w[0]); this.words[1].push(w[1]); }
    this.simStep(w);
  }
  // the whole fight advances here, from nothing but its own state and two integers
  simStep(w) {
    this.frame++; this.tick++; this.pt++;
    const [a, b] = this.fighters, ok = !!((w[0] | w[1]) & 1 << 19);
    Render.warmMs = (this.phase === 'intro' || this.phase === 'call' || this.phase === 'roundEnd') ? 11 : 3;
    if (this.phase === 'intro') {
      a.state = 'intro'; b.state = 'intro';
      if (this.pt > 150 || (this.pt > 12 && ok)) { this.phase = 'call'; this.pt = 0; }
    } else if (this.phase === 'call') {
      if (this.pt === 1) {
        a.state = 'stand'; b.state = 'stand'; a.t = b.t = 0; Sound.play('bell'); Sound.intensity(0);
        const last = this.roundsToWin > 1 && this.round >= this.roundsToWin * 2 - 1;
        if (this.opts.boss) Sound.voice('boss'); else if (this.roundsToWin > 1) Sound.voice(last || this.round > 2 ? 'final' : 'round' + this.round);
      }
      const go = this.roundsToWin > 1 || this.opts.boss ? 62 : 26;
      if (this.pt === go) { Sound.voice('fight'); Sound.play('gong'); }
      if (this.pt >= go + 20) { this.phase = 'fight'; this.pt = 0; }
    }
    const fighting = this.phase === 'fight' || this.phase === 'ko', live = this.phase === 'fight';
    const ints = this.fighters.map((f, i) => unpackInput(live ? w[i] : 0, f.facing));
    if (this.freeze > 0) { // super freeze
      this.freeze--; this.fighters.forEach((f, i) => { if (f === this.freezeBy) ints[i].req = null; f.record(ints[i], this.frame, true); });
      this.updateParts(); this.camera(); return;
    }
    this.fighters.forEach((f, i) => f.record(ints[i], this.frame));
    for (const f of this.fighters) { if (f.hitstop > 0) { f.hitstop--; if (f.hitstop === 0) f.shakeT = 0; continue; } f.update(this); }
    for (const p of this.projs) p.update(this);
    this.constrain();
    if (fighting) resolveCombat(this);
    for (const f of this.fighters) {
      if (f.dispHp > f.hp) { if (f.state !== 'hit' && f.state !== 'juggle' && f.state !== 'locked' && f.state !== 'splat') f.dispHp = Math.max(f.hp, f.dispHp - 9); }
      else f.dispHp = f.hp;
    }
    if (this.training) this.trainingTick();
    if (live && !this.training && this.timer > 0 && ++this.timerF >= 60) {
      this.timerF = 0; this.timer--; if (this.timer <= 10 && this.timer > 0) Sound.play('tick'); if (this.timer === 0) this.timeOver();
    }
    if (fighting) this.matchFrames++;
    if (this.phase === 'ko') this.updateKO(); else if (this.phase === 'roundEnd') this.updateRoundEnd(ok);
    this.shake = this.shake < .5 ? 0 : this.shake * .86;
    for (const c of this.combos) { if (c.t > 0) c.t--; if (c.pop > 0) c.pop--; }
    this.updateParts(); this.camera();
  }
  // zoom: closer when the fighters are close, a punch-in on hits, dramatic on supers and the final blow
  camera() { // never read by the rules: on a narrow screen it pulls back until both fighters fit
    const [a, b] = this.fighters, d = Math.abs(a.x - b.x), in3 = typeof in3d === 'function' && in3d(), fit = W / (d + (Render.portrait ? 130 : 170));
    let z = Math.min(fit, in3 ? clamp((W * .86) / (d + 330), 1, Render.portrait ? 1.16 : 1.42) : clamp((W * .7) / (d + 330), 1, 1.2)), cx = (a.x + b.x) / 2, k = .08;
    const tall = Math.max(...this.fighters.map(f => GROUND - f.y + (f.state === 'juggle' ? 165 : 205) * f.s)), up = (GROUND + 34 - 92) / (tall + 34); z = Math.min(z, Math.max(up, .8)); // and up, when somebody is high in the air
    if (this.freeze > 0) { z = 1.45; cx = this.freezeBy.x; k = .22; }
    else if (this.phase === 'ko' && this.koInfo && this.koInfo.t < 60) { z = 1.38; cx = this.koInfo.def.x; k = .12; }
    else if (this.phase === 'intro') { z = 1.25; cx = (this.pt < 75 ? a : b).x; k = .07; }
    else if (this.phase === 'roundEnd' && this.endInfo && this.endInfo.winner) { z = 1.28; cx = this.endInfo.winner.x; k = .05; }
    else if (a.state === 'superlock' || b.state === 'superlock') { z = Math.min(1.32, fit); k = .1; }
    if (REDUCED_MOTION) z = Math.min(1, fit);
    if (z < this.zoom && this.zoom > Math.min(fit, up)) k = Math.max(k, .2); // never lose a fighter off the edge
    this.zoom = clamp(lerp(this.zoom, z, k) + this.punch, .5, 1.6); this.punch *= .5; if (this.punch < .002) this.punch = 0;
    const hw = W / 2 / this.zoom, m = Math.min(hw, STAGE_W / 2), over = 70, c = this.cx = clamp(lerp(this.cx, cx, Math.max(.16, k)), m - over, STAGE_W - m + over);
    if (in3) { this.camX = c - W / 2; this.fx = W / 2; return; }
    // fx is the point that stays put, not the centre. Painted stages end at the walls: there the backdrop stops and only the fighters slide on, so a wide body still fits
    this.camX = clamp(c - W / 2, -over, Math.max(0, STAGE_W - W) + over); const q = 1 - 1 / this.zoom; this.fx = Math.abs(q) < .004 ? W / 2 : clamp((c - this.camX - hw) / q, 0, W);
  }
  updateParts() { let j = 0; for (const p of this.parts) if (updatePart(p)) this.parts[j++] = p; this.parts.length = j; }
  constrain() {
    const [a, b] = this.fighters;
    const lo = SIM.L, hi = SIM.R;
    // body push
    const noPush = f => f.state === 'thrown' || f.state === 'locked' || (f.state === 'attack' && f.move && f.move.noPush && f.mt <= f.move.su + f.move.ac) || f.state === 'down' || f.state === 'ko' || f.state === 'getup' && f.roll;
    if (!noPush(a) && !noPush(b) && !(a.state === 'throwing' || b.state === 'throwing')) {
      const pa = a.pushbox(), pb = b.pushbox();
      if (pa.x < pb.x + pb.w && pa.x + pa.w > pb.x && pa.y < pb.y + pb.h && pa.y + pa.h > pb.y) {
        let dir = sign(b.x - a.x);
        if (Math.abs(b.x - a.x) < 0.5) dir = a.facing;
        const overlap = dir > 0 ? (pa.x + pa.w - pb.x) : (pb.x + pb.w - pa.x);
        let da = -dir * overlap / 2, db = dir * overlap / 2;
        // walls: push other fully
        if (a.x + da < lo || a.x + da > hi) { db += da; da = 0; }
        if (b.x + db < lo || b.x + db > hi) { da += db; db = 0; }
        a.x += da; b.x += db;
      }
    }
    for (const f of this.fighters) {
      if (f.state === 'thrown' || f.state === 'locked') continue;
      f.x = clamp(f.x, lo, hi);
    }
    if (Math.abs(a.x - b.x) > SIM.SEP) { const mid = clamp((a.x + b.x) / 2, lo + SIM.SEP / 2, hi - SIM.SEP / 2), d = sign(b.x - a.x); a.x = mid - d * SIM.SEP / 2; b.x = mid + d * SIM.SEP / 2; }
  }
  timeOver() {
    const [a, b] = this.fighters;
    this.phase = 'roundEnd'; this.pt = 0;
    const ra = a.hp / a.maxHp, rb = b.hp / b.maxHp;
    let winner = null;
    if (Math.abs(ra - rb) > 0.001) winner = ra > rb ? a : b;
    this.endInfo = { winner, time: true, perfect: false };
    Sound.voice('time'); this.awardRound(winner);
  }
  updateKO() {
    const k = this.koInfo; k.t++;
    if ((k.def.state === 'ko' || k.def.state === 'down') && k.t > (this.opts.quick ? 55 : 80)) {
      const winner = k.double ? null : k.att;
      this.phase = 'roundEnd'; this.pt = 0;
      this.endInfo = { winner, time: false, perfect: winner && winner.hp >= winner.maxHp, double: k.double };
      this.awardRound(winner);
    }
  }
  awardRound(winner) {
    const [a, b] = this.fighters;
    if (winner) winner.wins++; else { a.wins++; b.wins++; }
    this.projs = [];
    if (winner === a) {
      this.hpLeft += a.hp / a.maxHp;
      if (!this.opts.demo && !this.two && !this.opts.replay) {
        if (this.endInfo.perfect) bump('perfects');
        if (a.hp <= a.maxHp * .05) bump('clutch');
        if (this.koInfo && this.koInfo.sup) bump('superKO');
      }
    }
  }
  updateRoundEnd(ok) {
    const [a, b] = this.fighters, w = this.endInfo.winner;
    for (const f of this.fighters) {
      const idle = f.state === 'stand' || f.state === 'crouch' || f.state === 'land';
      if (f === w && idle) { f.state = 'win'; f.t = 0; f.vx = 0; } else if (f !== w && this.endInfo.time && idle) f.state = 'timeout';
    }
    if (this.pt === 16) {
      if (w === a) { Sound.play('win'); if (!this.two || this.endInfo.perfect) Sound.voice(this.endInfo.perfect ? 'perfect' : 'youwin'); }
      else if (w === b) { Sound.play(this.two ? 'win' : 'lose'); if (!this.two) Sound.voice('youlose'); } else Sound.voice('draw');
    }
    if (this.pt > (this.opts.quick ? 105 : 150) || (this.pt > 34 && ok)) {
      if (a.wins >= this.roundsToWin || b.wins >= this.roundsToWin || this.round >= this.roundsToWin * 2 + 2) this.endMatch();
      else { this.round++; this.startRound(false); }
    }
  }
  endMatch() {
    const [a, b] = this.fighters, result = a.wins > b.wins ? 'win' : b.wins > a.wins ? 'lose' : 'draw';
    this.phase = 'end';
    if (!this.opts.demo && !this.opts.headless && !this.opts.replay) saveReplay(this, result);
    if (!this.opts.demo && !this.two && !this.opts.replay) {
      if (result === 'win') { Progress.wins++; if (this.p2def.isAGI) bump('agi'); } else if (result === 'lose') Progress.losses++;
      bumpMax('maxCombo', a.stats.maxCombo); bump('pguards', a.stats.pguards); bump('throws', a.stats.throws);
      saveProgress();
    }
    const info = { result, p1: this.p1def, p2: this.p2def, stats: a.stats, frames: this.matchFrames, opts: this.opts, stage: this.stageId, roundsPlayed: this.round, hpLeft: this.hpLeft / Math.max(1, a.wins), hp: a.hp / a.maxHp, revived: a.revived };
    if (this.opts.onEnd) this.opts.onEnd(info); else Game.go(new ResultScene(info));
  }
  trainingTick() {
    const [a, b] = this.fighters;
    if (this.tr.meter) { a.meter = 100; if (a.ocT === 0 && a.state === 'stand') a.ocUsed = false; }
    if (b.combo > 0) { this.tr.curHits = b.combo; this.tr.curDmg = b.maxHp - b.hp; }
    else if (this.tr.curHits > 0) { this.tr.lastHits = this.tr.curHits; this.tr.lastDmg = this.tr.curDmg; this.tr.curHits = 0; }
    for (const f of this.fighters) {
      f.idleT = f.state === 'stand' || f.state === 'crouch' ? (f.idleT || 0) + 1 : 0;
      if (f.idleT > 40 && f.hp < f.maxHp) f.hp = f.dispHp = f.maxHp;
    }
  }

  // --- render
  draw(ctx) {
    const [a, b] = this.fighters, in3 = typeof in3d === 'function' && in3d(), fr = in3 ? null : this.frameFx, ay = GROUND + 34;
    if (in3) this.draw3(ctx); else {
    ctx.save();
    if (this.shake > 0 && Settings.shake) ctx.translate(Math.sin(this.frame * 2.3) * this.shake, Math.cos(this.frame * 3.1) * this.shake * .55);
    // zoom about the floor so feet stay planted
    ctx.translate(this.fx, ay); ctx.scale(this.zoom, this.zoom); ctx.translate(-this.fx, -ay);
    if (this.zoom === 1 || this.shake > 0) { const c = this.stage.floor.near; ctx.fillStyle = c; ctx.fillRect(-30, -30, W + 60, H + 60); }
    if (fr && fr.t < 6) this.drawImpact(ctx, fr);
    else drawStage(ctx, this.stage, clamp(this.camX, 0, Math.max(0, STAGE_W - W)), this.frame);
    ctx.save(); ctx.translate(-this.camX, 0);
    if (this.freeze > 0) { ctx.fillStyle = `rgba(16,10,30,${Math.min(.78, (46 - this.freeze) / 6 * .78)})`; ctx.fillRect(this.camX - 40, -40, W + 80, H + 80); }
    if (!fr) for (const f of this.fighters) this.drawReflection(ctx, f);
    for (const f of this.fighters) if (f.oc && f.hp > 0 && f.alpha > .5) drawAura(ctx, f, this.frame, '#D9281E', '#FFB02E'); else if (f.meter >= f.mods.superCost && f.hp > 0 && f.alpha > .5 && !this.training) drawReady(ctx, f, this.frame);
    // draw order: attacker on top
    const order = (a.state === 'attack' || a.state === 'throwing' || a.state === 'superlock') ? [b, a] : [a, b];
    for (const p of this.parts) if (p.type === 'ghost' || p.type === 'pillar') drawPart(ctx, p);
    for (const f of order) f.draw(ctx, this);
    for (const p of this.projs) p.draw(ctx, this);
    for (const p of this.parts) if (p.type !== 'ghost' && p.type !== 'pillar' && p.type !== 'num' && p.type !== 'text') drawPart(ctx, p);
    this.words_(ctx);
    if (this.tr.hitbox) this.drawBoxes(ctx);
    ctx.restore();
    if (!fr && !Render.lite) drawForeground(ctx, this.stage, clamp(this.camX, 0, Math.max(0, STAGE_W - W)), this.frame);
    ctx.restore();
    }
    if (this.freeze > 0) { if (in3) this.superTitle(ctx); else this.drawCutIn(ctx); }
    this.drawHUD(ctx);
    const V3 = in3 && G3.cine > 0 ? this.view3() : null, sx = x => V3 ? G3.project(x, GROUND, V3)[0] : this.fx + (x - this.camX - this.fx) * this.zoom, sy = y => V3 ? clamp(G3.project(a.x, y, V3)[1], 110, H * .6) : ay + (y - ay) * this.zoom, pt = this.pt;
    if (this.phase === 'intro') {
      if (in3) { if (pt > 8 && pt < 74) this.subtitle(ctx, this.p1def, (pt - 8) / 66); if (pt > 82 && pt < 146) this.subtitle(ctx, this.p2def, (pt - 82) / 64); }
      else if (pt > 8 && pt < 74) drawBubble(ctx, this.p1def.intro, sx(a.x), sy(a.y - 215 * a.s), clamp((pt - 8) / 8, 0, 1) * clamp((74 - pt) / 8, 0, 1));
      else if (pt > 82 && pt < 146) drawBubble(ctx, this.p2def.intro, sx(b.x), sy(b.y - 215 * b.s), clamp((pt - 82) / 8, 0, 1) * clamp((146 - pt) / 8, 0, 1));
    }
    if (this.phase === 'call') {
      const go = this.roundsToWin > 1 || this.opts.boss ? 62 : 26;
      if (pt < go) {
        const last = this.roundsToWin > 1 && this.round >= this.roundsToWin * 2 - 1;
        const s = this.opts.boss ? 'BOSS FIGHT' : this.opts.label || (last ? 'FINAL ROUND' : 'ROUND ' + this.round);
        bigText(ctx, s, pt / go, { size: 120, col: this.opts.boss ? '#FF3B5C' : this.p2def.color });
      } else bigText(ctx, 'FIGHT!', (pt - go) / 20 * .8, { size: 170, col: '#FF4A3D', text: '#FFD02E' });
    }
    if (this.phase === 'ko' && this.koInfo && this.koInfo.t < 80 && this.koInfo.t > 5) bigText(ctx, this.koInfo.sup ? 'SUPER K.O.' : 'K.O.', Math.min(.85, (this.koInfo.t - 5) / 60), { size: in3 ? 150 : 200, y: H * (in3 ? .78 : .4), col: '#FF4A3D' });
    if (this.phase === 'roundEnd' && pt > 12) {
      const e = this.endInfo, w = e.winner;
      const s = e.double ? 'DOUBLE K.O.' : !w ? 'DRAW' : this.two && !e.perfect && !e.time ? `PLAYER ${w.side + 1} WINS` : w === a || this.opts.demo ? (e.perfect ? 'PERFECT' : e.time ? 'TIME UP' : 'YOU WIN') : 'YOU LOSE';
      bigText(ctx, s, Math.min(.84, (pt - 12) / 60), { size: in3 ? 110 : 130, y: H * (in3 ? .8 : .42), col: w ? w.def.color : '#fff', text: w === b && !this.opts.demo && !this.two ? '#B9B2C9' : '#fff' });
    }
    if (this.overlay) this.overlay(ctx);
  }
  view3() { const sh = this.shake > 0 && Settings.shake; return { W, H, GROUND, zoom: this.zoom, fx: this.fx, sx: sh ? Math.sin(this.frame * 2.3) * this.shake : 0, sy: sh ? Math.cos(this.frame * 3.1) * this.shake * .55 : 0 }; }
  // the 3D world lives on its own canvas underneath; this layer only adds what belongs on the glass
  draw3(ctx) {
    const v = this.view3(), ay = GROUND + 34;
    G3.fight(this, v);
    ctx.clearRect(0, 0, W, H);
    if (G3.cine > 0) return;
    ctx.save(); ctx.translate(v.sx, v.sy); ctx.translate(this.fx, ay); ctx.scale(this.zoom, this.zoom); ctx.translate(-this.fx - this.camX, -ay);
    for (const p of this.parts) if (p.type === 'swoosh' || p.type === 'cut') drawPart(ctx, p);
    this.words_(ctx);
    if (this.tr.hitbox) this.drawBoxes(ctx);
    ctx.restore();
  }
  // numbers and callouts stay below the health bars however far the camera moves
  words_(ctx) { const ay = GROUND + 34, top = ay - (ay - 128) / this.zoom; for (const p of this.parts) if (p.type === 'num' || p.type === 'text') { const y = p.y; p.y = Math.max(y, top); drawPart(ctx, p); p.y = y; } }
  drawReflection(ctx, f) {
    const F = this.stage.floor, spr = f._holder && f._holder.prev;
    if (Render.lite || !F.reflect || !spr || f.alpha < .5) return;
    ctx.save(); ctx.globalAlpha = F.reflect; ctx.beginPath(); ctx.rect(this.camX - 40, GROUND, W + 80, H - GROUND + 20); ctx.clip();
    ctx.translate(f.x, GROUND + (GROUND - f.y) * .5); ctx.scale(f.drawFacing, -.5); ctx.drawImage(spr.c, spr.x0, spr.y0, spr.w, spr.h); ctx.restore();
  }
  drawImpact(ctx, fr) {
    const inv = fr.t > 2, x = fr.x - this.camX;
    ctx.fillStyle = inv ? fr.col : '#fff'; ctx.fillRect(-60, -60, W + 120, H + 120);
    ctx.fillStyle = OUT; const r = seededRng(9 + fr.t);
    ctx.beginPath();
    for (let i = 0; i < 46; i++) { const an = r() * Math.PI * 2, w = .008 + r() * .03, d0 = 120 + r() * 130, R = 1500; ctx.moveTo(x + Math.cos(an) * d0, fr.y + Math.sin(an) * d0); ctx.lineTo(x + Math.cos(an - w) * R, fr.y + Math.sin(an - w) * R); ctx.lineTo(x + Math.cos(an + w) * R, fr.y + Math.sin(an + w) * R); }
    ctx.fill();
  }
  drawBoxes(ctx) {
    for (const f of this.fighters) {
      ctx.lineWidth = 2;
      ctx.strokeStyle = f.inv > 0 ? 'rgba(255,255,255,.8)' : 'rgba(80,160,255,.9)'; ctx.fillStyle = 'rgba(80,160,255,.15)';
      for (const h of f.hurtboxes()) { ctx.fillRect(h.x, h.y, h.w, h.h); ctx.strokeRect(h.x, h.y, h.w, h.h); }
      const hb = f.hitbox();
      if (hb) { ctx.strokeStyle = 'rgba(255,40,40,.95)'; ctx.fillStyle = 'rgba(255,40,40,.25)'; ctx.fillRect(hb.x, hb.y, hb.w, hb.h); ctx.strokeRect(hb.x, hb.y, hb.w, hb.h); }
      const pb = f.pushbox(); ctx.strokeStyle = 'rgba(255,255,0,.5)'; ctx.strokeRect(pb.x, pb.y, pb.w, pb.h);
    }
    for (const p of this.projs) { if (!p.active) continue; const b = p.box(); ctx.strokeStyle = 'rgba(255,40,40,.95)'; ctx.strokeRect(b.x, b.y, b.w, b.h); }
  }
  // the camera is already on the fighter, so the super only needs its name
  // what a fighter says on the way in, as a film subtitle so it never covers a face
  subtitle(ctx, def, k) {
    const P = Render.portrait, a = clamp(k * 8, 0, 1) * clamp((1 - k) * 8, 0, 1), y = H * (P ? .74 : .82), g = ctx.createLinearGradient(0, H * .6, 0, H);
    g.addColorStop(0, 'rgba(6,4,10,0)'); g.addColorStop(1, 'rgba(6,4,10,.9)'); ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = g; ctx.fillRect(0, H * .6, W, H * .4);
    disp(ctx, def.name, W / 2, y, P ? 46 : 42, '#fff', { align: 'center', sw: 6 }); ctx.font = `600 ${P ? 25 : 22}px ${FONT_UI}`; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = '#F2ECFF';
    wrapLines(ctx, def.intro, Math.min(W * .88, 640)).forEach((l, i) => ctx.fillText(l, W / 2, y + 32 + i * 28)); ctx.restore();
  }
  superTitle(ctx) {
    const f = this.freezeBy, k = 46 - this.freeze, inn = Ease.outCubic(clamp(k / 10, 0, 1)), out = clamp((k - 38) / 8, 0, 1), left = f.side === 0, name = this.freezeMove ? this.freezeMove.name.toUpperCase() : '', P = Render.portrait;
    ctx.save(); ctx.globalAlpha = inn * (1 - out); const size = Math.min(P ? 64 : 84, W * (P ? .84 : .6) / (name.length * .43)), y = H * .84, c = _lum(f.def.color) < .2 ? '#fff' : f.def.color, x = left ? 34 + (1 - inn) * 200 : W - 34 - (1 - inn) * 200;
    const g = ctx.createLinearGradient(0, H * .62, 0, H); g.addColorStop(0, 'rgba(6,4,10,0)'); g.addColorStop(1, 'rgba(6,4,10,.85)'); ctx.fillStyle = g; ctx.fillRect(0, H * .62, W, H * .38);
    disp(ctx, name, x, y, size, '#fff', { align: left ? 'left' : 'right', sw: 8 }); ctx.fillStyle = c; const w = Math.min(W * .7, name.length * size * .43) * inn; ctx.fillRect(left ? x : x - w, y + 14, w, 5); ctx.restore();
  }
  drawCutIn(ctx) {
    const f = this.freezeBy, k = 46 - this.freeze, inn = Ease.outCubic(clamp(k / 9, 0, 1)), out = clamp((k - 37) / 9, 0, 1), left = f.side === 0, dir = left ? 1 : -1;
    const y = H * .32, h = 170 * inn * (1 - out);
    ctx.save(); ctx.translate(W / 2, y); ctx.transform(1, dir * -.09, 0, 1, 0, 0);
    ctx.fillStyle = OUT; ctx.fillRect(-W, -h / 2 - 9, W * 2, h + 18);
    ctx.beginPath(); ctx.rect(-W, -h / 2, W * 2, h); ctx.clip();
    ctx.fillStyle = f.def.color; ctx.fillRect(-W, -h / 2, W * 2, h);
    ctx.fillStyle = shade(f.def.color, _lum(f.def.color) > .5 ? -.22 : .3); const r = seededRng(5);
    for (let i = 0; i < 26; i++) { const yy = (r() - .5) * 180, L = 100 + r() * 380, xx = ((r() * W * 2 + k * (30 + r() * 40) * dir) % (W * 2) + W * 2) % (W * 2) - W; ctx.fillRect(xx, yy, L, 2 + r() * 7); }
    ctx.save(); ctx.translate(dir * (-W * .27 + (1 - inn) * -300 + k * 1.2), 22); drawHeadArt(ctx, f.def, 92, 'angry', 0, !left); ctx.restore();
    const name = this.freezeMove ? this.freezeMove.name.toUpperCase() : '', size = Math.min(76, W * .5 / (name.length * .43));
    disp(ctx, name, dir * (W * .46 + (1 - inn) * 300 - k * 1.2), size * .38, size, '#fff', { align: left ? 'right' : 'left', drop: 3 });
    ctx.restore();
  }
  drawHUD(ctx) {
    const [a, b] = this.fighters, t = this.t;
    drawHudSide(ctx, a, 0, t, this); drawHudSide(ctx, b, 1, t, this);
    const endless = this.training || !this.timerMax;
    if (this.mode === 'gauntlet') drawTimer(ctx, String(this.opts.wave), false, t);
    else drawTimer(ctx, endless ? '--' : String(this.timer).padStart(2, '0'), !endless && this.timer <= 10, this.timerF);
    this.combos.forEach((c, i) => {
      if (c.t <= 0 || c.n < 2) return;
      const left = i === 0, pad = !Render.portrait && typeof Touch !== 'undefined' && Touch.visible, x = left ? 26 + (Render.insL || 0) : W - 26 - (Render.insR || 0) - (pad ? 150 : 0), al = left ? 'left' : 'right', r = COMBO_RANKS.find(q => c.n >= q[0]);
      const pop = 1 + (c.pop / 8) * .35, y = Render.portrait ? 168 : 178, size = 62 + Math.min(20, c.n);
      ctx.save(); ctx.globalAlpha = Math.min(1, c.t / 14);
      ctx.save(); ctx.translate(x, y); ctx.scale(pop, pop); disp(ctx, String(c.n), 0, 0, size, r[2], { align: al, drop: 3 }); ctx.restore();
      ctx.font = `400 ${size}px ${FONT}`; const nw = ctx.measureText(String(c.n)).width + 14;
      disp(ctx, 'HITS', x + (left ? nw : -nw), y, 27, '#fff', { align: al });
      if (r[1]) disp(ctx, r[1], x, y + 32, 27, r[2], { align: al });
      if (c.t < 85 && c.dmg > 0) disp(ctx, c.dmg + ' damage', x, y + (r[1] ? 56 : 27), 17, '#fff', { align: al, sw: 4 });
      ctx.restore();
    });
    if (this.training && !this.steps) { const tr = this.tr; disp(ctx, `${tr.curHits || tr.lastHits} ${(tr.curHits || tr.lastHits) === 1 ? 'hit' : 'hits'}   ${tr.curHits ? tr.curDmg : tr.lastDmg} damage`, W / 2, 112, 20, '#fff', { align: 'center' });
      if (tr.rec) disp(ctx, tr.rec.length ? `Recording ${((300 - tr.rec.length) / 60).toFixed(1)}` : 'Recording starts with your first input', W / 2, 166, 20, '#FF5A3C', { align: 'center' });
      const d = this.fd; if (tr.data && d && this.frame - d.t < 400) { const L = { high: 'high', mid: 'mid', low: 'low', over: 'overhead', any: 'any height' }[d.lv]; disp(ctx, `${d.name}: hits on frame ${d.su}, ${L}`, W / 2, 138, 17, '#CFE9FF', { align: 'center', sw: 4 }); disp(ctx, d.adv == null ? (d.kind === 'hit' ? 'knocks down' : d.kind + ', knocks down') : `${d.kind}, ${d.side ? 'foe' : 'you'} ${d.adv >= 0 ? '+' : ''}${d.adv}`, W / 2, 160, 17, d.adv == null || d.adv > 0 ? '#7CF28A' : d.adv < -9 ? '#FF7A5A' : '#FFD02E', { align: 'center', sw: 4 }); } }
    if (this.opts.replay) disp(ctx, 'REPLAY', W / 2, 100, 20, (this.t >> 5) % 2 ? '#FF5A3C' : '#fff', { align: 'center' });
    if (Settings.inputDisplay) this.fighters[0].dirHist.slice(-9).forEach((e, i) => { const x = 26 + (Render.insL || 0), y = 130 + i * 22; if (e.d !== 5) drawArrow(ctx, x, y, 8, e.d, '#fff'); else { ctx.fillStyle = '#fff'; circle(ctx, x, y, 2.5); ctx.fill(); } });
  }
}

// ---------- replays ----------
const defKey = d => d.isAGI ? 'agi' : (d.base || d).id + ':' + (d.skin || 'std');
const defFrom = (k, p1) => { if (k === 'agi') return agiDef(p1); const [id, skin] = k.split(':'); return skin === 'std' ? CHARS[id] : skinDef(CHARS[id], skin); };
const Replays = { get list() { return Store.get('replays', []).filter(r => r.v === SIM.VERSION); } };
function packReplay(g, result) {
  const o = g.opts; return { v: SIM.VERSION, at: Date.now(), a: defKey(g.p1def), b: defKey(g.p2def), stage: g.stageId, seed: g.seed, timer: g.timerMax, result, words: g.words.map(packWords),
    o: { mode: o.mode, level: g.level, rounds: g.roundsToWin, two: g.two, boss: !!o.boss, hp2: o.hp2, startHp: o.startHp, quick: !!o.quick, mods1: o.mods1, mods2: o.mods2, label: o.label, wave: o.wave } };
}
function openReplay(r, extra) { const a = defFrom(r.a), b = defFrom(r.b, a); return new FightScene(a, b, r.stage, Object.assign({}, r.o, { replay: { seed: r.seed, timer: r.timer, words: r.words.map(unpackWords) } }, extra)); }
function saveReplay(g, result) { if (g.training) return; Store.set('replays', [packReplay(g, result), ...Replays.list].slice(0, 8)); }

// ---------- Interactive tutorial: a training match with goals, taught with whatever the player is holding ----------
class TutorialScene extends FightScene {
  constructor(p1) {
    super(p1, CHARS[p1.id === 'claude' ? 'grok' : 'claude'], 'library', { mode: 'training' });
    this.tr.meter = 0; this.fighters[0].meter = 0; this.step_ = 0; this.count = 0; this.okT = 0;
    const me = this.fighters[0], foe = this.fighters[1];
    const K = (touch, key, pad) => () => Input.device === 'touch' || (TOUCH && Input.device !== 'gamepad') ? touch : Input.device === 'gamepad' ? pad : key;
    this.steps = [
      { t: 'Move', d: K('Slide the stick left and right', 'Walk with A and D or the arrow keys', 'Walk with the stick'), hint: 'stick', need: 40, on: () => Math.abs(me.vx) > 1 ? 1 : 0 },
      { t: 'Punch', d: K('Get close, then tap Punch', 'Get close, then press U', 'Get close, then press X'), hint: 'lp', need: 3, ev: 'hits' },
      { t: 'Combo', d: K('Keep tapping Punch: it flows into a full combo', 'Tap U, U, then I while the hits land', 'Tap X, X, then Y while the hits land'), hint: 'lp', need: 1, on: () => foe.combo >= 3 ? 1 : 0 },
      { t: 'Special moves', d: K('Tap Special. Hold a direction with it for a different move', 'Press L. Hold a direction with it for a different move', 'Press RB. Hold a direction with it for a different move'), hint: 'sp', need: 2, ev: 'specials' },
      { t: 'Guard', d: K('Hold Guard and block two attacks', 'Hold G, or hold away, and block two attacks', 'Hold LB, or hold away, and block two attacks'), hint: 'gd', need: 2, atk: 1, on: () => me.state === 'block' && me.t === 1 ? 1 : 0 },
      { t: 'Perfect Guard', d: () => 'Press Guard just before the hit lands. You get to hit first', hint: 'gd', need: 1, atk: 1, ev: 'pguards' },
      { t: 'Launcher', d: K('Pull the stick down and tap Heavy, then hit them before they land', 'Hold S and press I, then hit them before they land', 'Hold down and press Y, then hit them before they land'), hint: 'hp', need: 1, on: () => foe.state === 'juggle' && foe.jug >= 1 && !foe.bounced && foe.combo >= 2 ? 1 : 0 },
      { t: 'Throw', d: K('Get close. Press Guard and slide your thumb to Punch', 'Get close, hold G and press U. It beats guarding', 'Get close, hold LB and press X. It beats guarding'), hint: 'gd', need: 1, ev: 'throws' },
      { t: 'Overclock', d: K('Tap Overclock. Once a round: more damage and your grey health back', 'Hold G and press O. Once a round: more damage and your grey health back', 'Hold LB and press RT. Once a round: more damage and your grey health back'), hint: 'oc', need: 1, ev: 'oc', start: () => { me.ocUsed = false; } },
      { t: 'Super', d: K('Your meter is full. Tap Super', 'Your meter is full. Press O', 'Your meter is full. Press RT'), hint: 'su', need: 1, ev: 'supers', start: () => { me.meter = 100; } },
    ];
    this.begin();
  }
  hudHtml() { return '<button class="skip" data-a="skip">Skip tutorial</button>'; }
  act(a, el, d) { if (a === 'skip') this.finish(); else super.act(a, el, d); }
  begin() { const s = this.steps[this.step_]; this.count = 0; this.base = s.ev ? this.fighters[0].stats[s.ev] : 0; this.atkT = 0; if (s.start) s.start(); if (typeof Touch !== 'undefined' && Touch.hint) Touch.hint(s.hint); }
  dummyIntent(f) {
    const s = this.steps[this.step_], out = { dir: 5, press: {} };
    if (!s || !s.atk || this.okT) return out;
    const d = Math.abs(f.x - f.opp.x);
    if (d > 105) out.dir = 6; else if (++this.atkT > 75 && f.state === 'stand') { this.atkT = 0; out.req = 'sHP'; }
    return out;
  }
  step() {
    super.step();
    if (this.okT > 0) { if (--this.okT === 0) { if (++this.step_ >= this.steps.length) this.finish(); else this.begin(); } return; }
    const s = this.steps[this.step_]; if (!s) return;
    if (s.ev === 'supers') this.fighters[0].meter = Math.max(this.fighters[0].meter, 100 * (this.fighters[0].stats.supers === this.base));
    this.count = s.ev ? this.fighters[0].stats[s.ev] - this.base : this.count + s.on();
    if (this.count >= s.need) { this.okT = s.ev === 'supers' ? 150 : 55; Sound.play('star'); if (Touch.hint) Touch.hint(null); }
  }
  finish() { const first = !Progress.tutorial; Progress.tutorial = true; if (first) Progress.coins += 100; saveProgress(); Sound.voice('victory'); if (first) UI.toast('Tutorial done', '100 credits to spend on a skin', '#FFD02E'); Game.go(new MenuScene()); }
  overlay(ctx) {
    const s = this.steps[Math.min(this.step_, this.steps.length - 1)]; if (!s || this.freeze > 0) return;
    const ok = this.okT > 0, w = Math.min(W - 30, 560), x = W / 2 - w / 2, y = 92 + (Render.insT || 0) * .6, d = s.d();
    ctx.fillStyle = OUT; barPath(ctx, x, y, w, 82, 14); ctx.fill();
    ctx.fillStyle = ok ? '#3FCB6B' : '#FFD02E'; ctx.fillRect(x + 12, y + 74, (w - 24) * clamp(ok ? 1 : this.count / s.need, 0, 1), 5);
    disp(ctx, ok ? 'Got it!' : s.t, x + 30, y + 37, 30, ok ? '#7CF28A' : '#FFD02E', { stroke: false });
    ctx.font = `600 20px ${FONT_UI}`; ctx.textAlign = 'left'; ctx.fillStyle = '#fff'; ctx.fillText(d, x + 26, y + 63, w - 50);
    ctx.textAlign = 'right'; ctx.fillStyle = '#B9B2C9'; ctx.fillText(`${Math.min(this.step_ + 1, this.steps.length)} of ${this.steps.length}`, x + w - 20, y + 32);
  }
}

// ---------- fullscreen helpers ----------
function isFullscreen() { try { return !!(document.fullscreenElement || document.webkitFullscreenElement); } catch (e) { return false; } }
function toggleFullscreen() {
  try {
    const e = document.documentElement;
    if (!isFullscreen()) { const p = (e.requestFullscreen || e.webkitRequestFullscreen).call(e); if (p && p.then) p.then(() => { if (screen.orientation && screen.orientation.lock && TOUCH) return screen.orientation.lock('landscape'); }).catch(() => {}); }
    else (document.exitFullscreen || document.webkitExitFullscreen).call(document);
  } catch (e) { /* not available, e.g. iPhone Safari */ }
}
