'use strict';
// ---------- CPU opponent ----------
// It presses the same buttons you can, sees the fight as late as a person would (react, in frames) and makes mistakes.
// It learns your habits during a match: how often you go low, jump, throw, and how often you just guard.
const AI_LEVELS = [
  { name: 'EASY', react: 34, block: .22, antiAir: .1, punish: .1, aggro: .5, combo: .15, proj: .2, tech: .1, think: 24, idle: .4, mix: .1, adv: 0 },
  { name: 'NORMAL', react: 25, block: .5, antiAir: .35, punish: .4, aggro: .8, combo: .5, proj: .22, tech: .35, think: 13, idle: .12, mix: .3, adv: .25 },
  { name: 'HARD', react: 18, block: .74, antiAir: .7, punish: .78, aggro: 1, combo: .88, proj: .32, tech: .6, think: 7, idle: .03, mix: .5, adv: .7 },
  { name: 'BRUTAL', react: 14, block: .86, antiAir: .9, punish: .95, aggro: 1.15, combo: 1, proj: .32, tech: .75, think: 4, idle: 0, mix: .62, adv: 1 },
];
// routes through a fighter's own strings, worked out once from the move data
const ROUTES = {};
function routes(id) {
  if (ROUTES[id]) return ROUTES[id];
  const k = KITS[id], all = [];
  const walk = (key, path) => { const c = k.chain[key]; if (!c) return; for (const b in c) { const q = path.concat('n:' + b); all.push({ path: q, end: k.moves[c[b]], n: q.length }); walk(c[b], q); } };
  for (const s of ['sLP', 'sLK', 'fLK', 'cLP', 'sHP']) walk(s, [s]);
  const find = (f, from) => all.filter(r => f(r.end) && (!from || from.includes(r.path[0])));
  return ROUTES[id] = { spin: find(m => m.spin), wall: find(m => m.wall), low: find(m => m.lv === 'low'), launch: find(m => m.kd && m.launch[1] < -11), safe: find(m => m.ob >= -7 && !m.kd), all };
}
class CPU {
  constructor(me, level, g) { this.me = me; this.g = g; this.rng = new RuleRng((g.seed ^ (me.side ? 0x9E3779B9 : 0x5BD1E995)) >>> 0); // its own dice: a replay runs without a CPU
    this.setLevel(level); this.mem = []; this.plan = null; this.hold = 5; this.holdT = 0; this.cool = 0; this.hb = null; this.hbT = 0; this.habit = { low: 1, mid: 3, jump: 1, thr: 1, guard: 1, n: 7 }; this.seen = {}; }
  setLevel(level) {
    const i = Math.floor(clamp(level, 0, 3)), f = clamp(level - i, 0, 1), a = AI_LEVELS[i], b = AI_LEVELS[Math.min(3, i + 1)];
    this.L = {}; for (const k in a) this.L[k] = typeof a[k] === 'number' ? lerp(a[k], b[k], f) : a[k]; this.L.react = Math.max(12, Math.round(this.L.react));
  }
  snap(o) {
    const m = o.move; let pr = null;
    for (const p of this.g.projs) { if (p.owner !== o || !p.active) continue; const d = Math.abs(p.x - this.me.x); if ((p.beam || sign(this.me.x - p.x) === p.dir) && (!pr || d < pr.d)) pr = { d, beam: p.beam, sup: p.isSuper }; }
    const atk = o.state === 'attack' && m;
    return { x: o.x, y: o.y, vx: o.vx, vy: o.vy, state: o.state, air: o.isAir, id: m ? m.id : -1, lv: m ? m.lv : '', atk: atk && o.mt <= m.su + m.ac, thr: atk && m.kind === 'throw', rec: atk && !m.air && m.kind !== 'rise' ? Math.max(0, m.su + m.ac + m.rc - o.mt) : o.state === 'land' ? o.landRec : 0, late: atk && o.mt > m.su + m.ac, reach: m && m.box ? m.box[0] + m.box[2] : 130, low: o.low, pr, guard: o.state === 'block' || o.guarding };
  }
  ask(out, req) { out.req = req; return out; }
  go(d, t) { this.hold = d; this.holdT = t; }
  back(low) { return low ? 1 : 4; }
  // start a list of requests; each is repeated until it comes out, and the list stops if the moment passes
  start(list, o = {}) { this.plan = { list: list.slice(), id: this.me.move ? this.me.move.id : -1, t: 0, ...o }; }
  runPlan(out) {
    const p = this.plan, me = this.me, o = me.opp, id = me.move ? me.move.id : -1;
    if (id !== p.id && p.sent) { p.list.shift(); p.sent = false; p.id = id; p.t = 0; if (!p.list.length) { this.plan = null; return false; } }
    p.id = id;
    if (++p.t > 46 || me.state === 'hit' || me.state === 'block' || me.state === 'juggle' || me.state === 'thrown') { this.plan = null; return false; }
    // stop a string that is being blocked before its unsafe ending, most of the time
    if (p.sent === false && o.state === 'block' && !p.commit) { const nx = p.list[0]; if (!this.rng.chance(.35) || !nx.startsWith('n:')) { this.plan = null; return false; } p.commit = true; }
    out.req = p.list[0]; p.sent = true; return true;
  }
  think() {
    const g = this.g, R = this.rng, me = this.me, o = me.opp, L = this.L, A = me.def.ai || {}, H = this.habit, out = { dir: 5, press: {}, hold: {} };
    this.mem.push(this.snap(o)); if (this.mem.length > 40) this.mem.shift();
    const p = this.mem[Math.max(0, this.mem.length - 1 - L.react)], dist = Math.abs(o.x - me.x), RT = routes(me.id);
    if (this.cool > 0) this.cool--; if (this.hbT > 0) { this.hbT--; out.hold[this.hb] = true; }
    if (me.hitstop > 0) { out.dir = me.inp.dir; return out; }
    // note what the opponent likes to do, once per move
    if (p.id !== this.noted && p.atk) { this.noted = p.id; H.n++; if (p.thr) H.thr++; else if (p.lv === 'low') H.low++; else if (p.lv === 'over') H.jump++; else H.mid++; } if (p.guard && g.frame % 20 === 0) { H.guard++; H.n++; }
    const pLow = clamp(H.low / H.n * 1.3, .08, .6), pGuard = clamp(H.guard / H.n, .05, .7);

    if (me.state === 'thrown') { if (me.t === 1) this.tech = R.chance(L.tech * (me.grabbedBy && g.opts ? 1 : 1)); if (this.tech && me.t >= 9) out.req = 'tech'; return out; }
    if (me.state === 'down') { if (me.t === 1) this.rise = R.next(); if (me.t >= 15 && !me.koed) { const r = this.rise; if (r < .16 * L.mix * 2) out.req = 'wake'; else if (r < .4) out.dir = 4; else if (r < .75) { out.guard = true; } } return out; }
    if (me.state === 'getup' || me.state === 'hit' || me.state === 'splat' || me.state === 'juggle') { out.guard = false; out.dir = this.back(R.chance(.001)); this.wakeG = R.chance(L.block + .1); return out; }
    if (me.state === 'block') { // keep the guard up, guess the next height, or spend meter to push them off
      this.was = o.state === 'attack' && o.move ? o.move.id : 0;
      if (me.t === 2) { this.gLow = R.chance(pLow * L.mix * 2); if (me.meter >= 45 && me.hp < me.maxHp * .5 && R.chance(L.adv * .12)) { out.req = 'gcan'; return out; } }
      const low = p.id === (o.move && o.move.id) ? p.lv === 'low' : this.gLow; out.dir = me.opp.x >= me.x === me.facing > 0 ? this.back(low) : low ? 3 : 6; this.holdT = Math.min(this.holdT, 0); this.after = 3 + R.int(0, 6); return out;
    }
    if (this.plan && this.runPlan(out)) { if (out.req === 'sig') { this.hb = 'lk'; this.hbT = this.sigHold || 0; } return out; }
    if (me.state === 'air') { if (!me.airAttacked && me.vy > 0 && dist < 130 && GROUND - me.y < 120 && o.state !== 'down') out.req = R.chance(.5) ? 'jHK' : 'jHP'; return out; }
    if (me.state === 'attack') { if (me.contact && o.state === 'hit' && me.cancelLevel() === 1 && !this.kit2 && R.chance(L.combo * .3)) out.req = R.chance(.5) ? 'qcfH' : me.def.specials.qcb.kind === 'spin' ? 'qcbH' : 'dpH'; return out; }
    if (me.state === 'dash' || me.state === 'run') out.dir = 6;
    if (!(ACTIONABLE[me.state] || me.state === 'land' || me.state === 'dash')) return out;

    // --- combos: the foe is in the air or stuck to the wall
    if (o.state === 'splat' && o.wallN < 3 && dist < 190) { if (this.combo == null) this.combo = R.chance(L.combo); if (dist > 105) { out.dir = 6; return out; } if (this.combo) { this.start(R.chance(.5) && RT.wall.length ? R.pick(RT.wall).path : ['sHP', 'qcfH']); return this.runPlan(out), out; } }
    if (o.state === 'juggle' && !o.bounced && o.jug < JUG_MAX && o.hp > 0) {
      if (this.combo == null) this.combo = R.chance(L.combo);
      if (this.combo) {
        const high = GROUND - o.y, soon = o.vy * 10 + 30; // where they will be when a jab lands
        if (dist > 125) { if (dist > 175 && me.state !== 'dash' && me.state !== 'run') out.req = 'dash'; else out.dir = 6; return out; }
        if (high - soon < 128) {
          const fin = o.spun || o.jug >= 4, sup = fin && me.canUse('super') && R.chance(.5) && me.def.specials.super.kind !== 'rushsuper';
          const list = fin ? (sup ? ['super'] : R.chance(.6) ? ['fHP'] : RT.wall.length ? R.pick(RT.wall).path : ['fHP']) : RT.spin.length && R.chance(.9) ? R.pick(RT.spin).path : ['sLP', 'fHK'];
          this.start(list, { commit: true }); this.runPlan(out);
        }
        return out;
      }
    } else if (o.state !== 'splat') this.combo = null;

    // --- defence
    const jumpIn = p.air && p.state !== 'juggle' && dist < 200 && sign(me.x - o.x) === sign(p.vx || 1);
    if (jumpIn) {
      if (this.aa !== o.t - g.frame) { this.aa = o.t - g.frame; this.doAA = R.chance(L.antiAir); this.blk = R.chance(L.block); }
      if (this.doAA && dist < 160 && GROUND - o.y < 170 && GROUND - o.y > 40 && o.vy > 0) { this.doAA = false; return this.ask(out, R.chance(.55) ? 'cHP' : 'dpH'); }
      if (this.blk) { out.dir = 4; return out; }
    }
    const proj = p.pr && (p.pr.beam || p.pr.d < 270);
    if (p.atk && dist < p.reach + 90 && p.id === (o.move ? o.move.id : -2) || proj) {
      const id = proj ? -5 - Math.floor(g.frame / 60) : p.id;
      if (this.threat !== id) { this.threat = id; this.def_ = R.chance(L.block + (p.pr && p.pr.sup ? .15 : 0)); const r = R.next(); this.how = p.thr ? 'duck' : p.lv === 'low' && r < L.adv * .3 ? 'parry' : !proj && !p.home && r < L.adv * .14 ? 'slip' : proj && r < .18 && p.pr.d > 130 && !p.pr.beam ? 'jump' : proj && r < .2 + L.adv * .45 && !p.pr.sup ? 'slip' : 'block'; }
      if (this.def_) {
        if (this.how === 'duck') { out.dir = 2; return out; } if (this.how === 'parry') { this.how = 'block'; out.req = 'parry'; out.dir = 1; return out; } if (this.how === 'slip') { this.how = 'block'; out.req = 'slip'; if (proj) this.close = 40; return out; } if (this.how === 'jump') { this.how = 'block'; out.dir = 9; return out; }
        out.dir = o.x >= me.x === me.facing > 0 ? this.back(p.lv === 'low') : p.lv === 'low' ? 3 : 6; return out;
      }
    }
    // --- punish: what is fast enough to reach them before they recover?
    // (after blocking something you know at once that it is your turn)
    const own = this.was && o.move && o.move.id === this.was && o.mt > o.move.su + o.move.ac; if (!own) this.was = 0;
    const left = o.state === 'attack' && o.move && (own || p.late && p.id === o.move.id) ? o.move.su + o.move.ac + o.move.rc - o.mt : o.state === 'land' && o.landRec > 8 ? o.landRec : 0;
    if (left >= 10 && dist < 190 && !o.isAir) {
      const pid = own ? this.was : p.id; if (this.pun !== pid) { this.pun = pid; this.doPun = R.chance(L.punish); }
      if (this.doPun) { if (left >= 15 && dist < 130) { this.doPun = false; this.start(['cHP']); } else if (dist < 120) { this.doPun = false; this.start(R.pick(RT.all.filter(r => r.path[0] === 'sLP' && r.end.lv !== 'low')).path); } else if (left >= 18) { this.doPun = false; this.start(['fHP']); } else { out.dir = 6; return out; } this.runPlan(out); return out; }
    }
    if (this.after > 0) { this.after--; if (this.after === 0 && dist < 130 && R.chance(L.aggro * .45)) { this.start(R.pick([['sLP', 'n:lp'], ['sLK'], ['cLP'], ['throw']])); this.runPlan(out); return out; } out.dir = 4; return out; }

    // --- neutral
    // someone who keeps swinging gets guarded first and punished after
    if (p.atk) this.heat_ = 46; else if (this.heat_ > 0) this.heat_--;
    if (this.heat_ > 0 && dist < 185 && o.state !== 'down' && !this.holdT) { if (R.chance(L.block * .95)) { this.hl = R.chance(pLow * .6); this.go(0, R.int(10, 24)); } else { if (dist < 125) { this.start(['sLP', 'n:lp']); this.runPlan(out); return out; } } }
    if (this.close > 0 && --this.close && dist > 180) { this.close = 0; return this.ask(out, 'dash'); } // past a projectile: take the ground it gave you
    if (this.holdT > 0) { this.holdT--; out.dir = this.hold; out.guard = this.hold === 0; if (this.hold === 0) out.dir = this.hl ? 2 : 5; return out; }
    if (this.wait > 0) { this.wait--; return out; } this.wait = Math.round(R.int(0, 6) * L.think / 8);
    if (R.chance(L.idle)) { this.go(R.chance(.6) ? 5 : 4, R.int(12, 36)); return this.go_(out); }
    const aggro = L.aggro * (A.aggro || 1), pj = Math.min(.9, L.proj * (A.proj || 1)), r = R.next(), hurt = me.hp / me.maxHp;
    if (!me.ocUsed && (hurt < .42 || me.grey > 130) && R.chance(L.adv * .25 + .02)) return this.ask(out, 'oc');
    if (p.state === 'down' || p.state === 'getup') { // meet them as they stand, or hang back
      if (dist > 150) { out.dir = 6; return out; } if (R.chance(L.block * .5)) { this.hl = false; this.go(0, R.int(16, 34)); return this.go_(out); } if (me.id === 'grok' && me.wild < 3 && R.chance(.5)) return this.ask(out, 'sig');
      if (o.state === 'getup' && o.t > 8) { const q = R.next(); this.start(q < .35 ? ['throw'] : q < .6 ? [R.chance(.5) ? 'cLK' : 'cHK'] : q < .85 ? ['sHP', 'qcfH'] : ['bHP']); this.runPlan(out); return out; } out.dir = R.chance(.5) ? 5 : 2; return out;
    }
    if (A.keepAway && dist < 210 && R.chance(.16)) { if (R.chance(.3)) { out.dir = 7; return out; } return this.ask(out, 'bdash'); }
    if (dist > 340) {
      if (me.id === 'grok' && me.wild < 3 && r < .1) return this.ask(out, 'sig'); if (me.id === 'gpt' && me.ammo < 2 && r < .5) return this.ask(out, 'sig');
      if (r < pj && me.canUse('qcf') && this.cool <= 0) { this.cool = A.keepAway ? 58 : 84; return this.ask(out, me.meter > 60 && R.chance(.2) ? 'qcfX' : R.chance(.5) ? 'qcfH' : 'qcf'); }
      // nobody wins from across the room: everyone walks in, the zoner just takes its time
      const q = R.next(); if (q < (A.keepAway ? .4 : .8)) { if (R.chance(.15 + L.adv * .4)) return this.ask(out, 'dash'); this.go(6, R.int(14, 34)); } else if (q < .88) { out.dir = 9; return out; } else this.go(R.chance(.3) ? 4 : 5, R.int(6, 16));
      return this.go_(out);
    }
    if (dist > 165) { // just outside jab range: pokes, whiff bait, approaches
      if (r < pj * .35 && me.canUse('qcf') && this.cool <= 0) { this.cool = 50; return this.ask(out, 'qcf'); }
      if (r < .36 * aggro) { const k = R.next(); return this.ask(out, k < .3 ? 'fLK' : k < .5 ? 'fHP' : k < .66 ? 'sHK' : k < .78 ? 'cHK' : k < .88 ? 'fHK' : 'qcb'); }
      if (r < .36 * aggro + .06) { out.dir = 9; return out; }
      if (r < .8) this.go(6, R.int(6, 16)); else if (r < .9) return this.ask(out, 'bdash'); else this.go(R.chance(.5) ? 4 : 5, R.int(6, 16));
      return this.go_(out);
    }
    // --- up close: strings, lows, throws and guard breaks, weighted by how this opponent defends
    const pThrow = (.1 + pGuard * .3 * L.mix * 2) * (A.grab ? 1.5 : 1), pLowA = .1 + pGuard * .22;
    if (r < .62 * aggro) {
      const k = R.next();
      if (k < pThrow) { if (me.def.specials.qcb.kind === 'cmdgrab' && R.chance(.4)) return this.ask(out, R.chance(.5) ? 'qcbH' : 'qcb'); return this.ask(out, R.chance(.3) ? 'bthrow' : 'throw'); }
      if (k < pThrow + pLowA) { this.start(RT.low.length && R.chance(.6) ? R.pick(RT.low).path : [R.chance(.75) ? 'cLK' : 'cHK'], { commit: R.chance(L.mix) }); this.runPlan(out); return out; }
      if (me.canUse('super') && R.chance(.16 + (me.canLast ? .2 : 0))) return this.ask(out, 'super');
      if (me.meter >= 50 && R.chance(.06 * L.adv)) return this.ask(out, me.def.specials.qcb.kind === 'teleport' ? 'dpX' : 'qcbX');
      if (k > .95) { this.sigHold = R.pick([0, 26, 52]); this.start(['sig']); this.runPlan(out); return out; }
      if (k > .87) return this.ask(out, R.chance(.5) ? 'bHP' : 'bHK'); if (k > .82 && R.chance(L.adv)) return this.ask(out, 'cHP');
      const list = R.chance(L.combo) ? R.pick(RT.all).path : [R.pick(['sLP', 'sLK', 'cLP', 'sHP'])]; this.start(list.concat(R.chance(.3) ? ['qcfH'] : [])); this.runPlan(out); return out;
    }
    if (r < .62 * aggro + .22 * (.4 + L.block)) { this.hl = R.chance(pLow); this.go(0, R.int(8, 22)); return this.go_(out); } // hold guard and watch
    if (r < .9) { if (R.chance(.3)) return this.ask(out, 'bdash'); this.go(4, R.int(6, 16)); } else if (r < .94) return this.ask(out, 'slip'); else this.go(5, R.int(3, 9));
    return this.go_(out);
  }
  go_(out) { if (this.holdT > 0) { out.dir = this.hold === 0 ? (this.hl ? 2 : 5) : this.hold; out.guard = this.hold === 0; this.holdT--; } return out; }
}
