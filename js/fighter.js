'use strict';
// ---------- Fighter: inputs, state machine and hit rules (the move data lives in moves.js) ----------
POSES.flashkick = [P({ lean: 10, fl: [70, -20], bl: [0, -40], fa: [60, 150], fit: 0 }), P({ lean: -28, head: 8, fl: [96, 96], bl: [-24, -40], fa: [60, 150], ba: [-40, 10], fit: 0 })];
POSES.throwSwing = P({ lean: -24, head: -10, fa: [150, 160], ba: [140, 150], fl: [30, 0], bl: [-34, -20] });
POSES.flurryA = P({ lean: 22, head: -10, fa: [92, 90], ba: [10, 140], fl: [42, 6], bl: [-36, -26] });
POSES.flurryB = P({ lean: 18, head: -8, fa: [20, 150], ba: [92, 92], fl: [40, 6], bl: [-36, -26] });
POSES.flurryC = P({ lean: -10, head: -6, fl: [110, 110], bl: [-10, -6], fa: [40, 120], ba: [-30, 20] });

const ACTIONABLE = { stand: 1, crouch: 1, run: 1 };
const BLOCKABLE = { stand: 1, crouch: 1, block: 1 };
const SCALING = [1, 1, .94, .88, .82, .76, .7, .65, .6, .55, .5]; // damage of the 1st, 2nd, 3rd... hit of a combo
const JUG_MAX = 9;                          // airborne hits before the foe simply falls out
const newStats = () => ({ hits: 0, dmg: 0, maxCombo: 0, specials: 0, supers: 0, pguards: 0, throws: 0, launches: 0, punishes: 0, slips: 0, oc: 0, sig: 0 });

// ---------- how each art spends the frames of a strike ----------
// in: how soon the load is reached. creep: how far it keeps sinking (heavy). whip: frames of the strike itself [light, heavy]. drive: how far it punches through while active.
// hold, mid, end: share of the recovery where the limb stays out, where the follow-through is reached, and where he is back in stance. settle: a last sink of the whole body
const TIMING = {
  other: { in: 1.3, creep: .1, whip: [3, 4], drive: 0, hold: [.06, .16], mid: [.42, .46], end: .9 },
  kungfu: { in: 1.25, creep: .12, whip: [3, 4], drive: 0, hold: [.06, .14], mid: [.46, .48], end: .87 },
  boxing: { in: 1.25, creep: .08, whip: [3, 4], drive: .35, hold: [0, 0], mid: [.14, .3], end: .92 },
  taekwondo: { in: 1.3, creep: .06, whip: [3, 3], drive: 0, hold: [.08, .14], mid: [.4, .44], end: .88 },
  sumo: { in: 1.35, creep: .14, whip: [3, 4], drive: .2, hold: [0, .02], mid: [.3, .36], end: .82, settle: .07 },
  capoeira: { in: 1.25, creep: .08, whip: [3, 4], drive: .1, hold: [.02, .08], mid: [.36, .4], end: .92, riseSpin: 1 },
  plush: { in: 1.35, creep: .1, whip: [3, 3], drive: 0, hold: [.06, .08], mid: [.44, .46], end: .9 },
};
const LEADS = ['yh', 'yc', 'pl', 'pr'];
// floor first, then hips, then chest, and the striking limb last of all
const FIRST = { lean: 1, fl: 1, bl: 1, hl: 1, hr: 1, pl: 1, pr: 1, yh: 1, yw: 1, dx: 1, dy: 1, zf: 1, zb: 1 }, SECOND = { yc: 1, sd: 1, ro: 1, head: 1, lk: 1, rot: 1, tip: 1, sq: 1 };
function chainPose(a, b, k, leg) {
  const l = lerpPose(a, b, sm3(Math.min(1, k * 1.45)) * .5 + Math.min(1, k * 1.45) * .5), m = lerpPose(a, b, Math.min(1, k * 1.2)), o = lerpPose(a, b, Math.pow(k, 1.45)), z = leg === 'fl' ? 'zf' : 'zb';
  for (const q in o) if (q !== leg && !(leg && q === z)) o[q] = FIRST[q] ? l[q] : SECOND[q] || leg && (q === 'fa' || q === 'ba') ? m[q] : o[q]; return o;
}
// a heavy blow carries the trunk past its key. Never a joint: an arm or leg pushed past its key bends the wrong way
function pushOn(a, b, t) { const o = Object.assign({}, b); for (const k of ['lean', 'head', 'dx', 'dy', 'yh', 'yc', 'sd']) o[k] = a[k] + (b[k] - a[k]) * t; return o; }
// for two-key moves: a kick folds back to its chamber before the foot goes down, a fist sinks through the target and starts home
const AFTER = new WeakMap();
function followOf(a, k, base, kick) {
  let f = AFTER.get(k); if (f && f.b === base) return f.p; const p = kick ? lerpPose(k, a, .72) : pushOn(a, lerpPose(k, base, .3), 1);
  if (kick) p.twist = k.twist; else { p.lean = k.lean + (k.lean - a.lean) * .12; p.yc = k.yc + 8 * Math.sign(k.ba[0] - k.fa[0]); } p.rot = k.rot; p.fit = k.fit; AFTER.set(k, { b: base, p }); return p;
}
// Rituals from the style's own header, seq: { win: [[frame, 'pose' or a pose], ...], winLoop: [from, period] }. The loop rocks between the last two keys.
// The second fighter's intro starts when the camera reaches him, 78 frames in
function seqKeys(d, name) { const S = (STYLES[d.style] || {}).seq, q = S && S[name]; if (!q) return null; return q.k || Object.defineProperty(q, 'k', { value: q.map(([f, p]) => [f, typeof p === 'string' ? [].concat(poseOf(d, p))[0] : p]) }).k; }
function seqPose(d, name, t) {
  const ks = seqKeys(d, name); if (!ks || ks.some(k => !k[1])) return null; const S = STYLES[d.style].seq, L = S[name + 'Loop'], n = ks.length; let p, i = 1;
  if (L && t > L[0]) p = lerpPose(ks[n - 1][1], ks[n - 2][1], .5 - .5 * Math.cos((t - L[0]) / L[1] * 2 * Math.PI)); else { while (i < n - 1 && t > ks[i][0]) i++; p = lerpPose(ks[i - 1][1], ks[i][1], Ease.inOut(clamp((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0]), 0, 1))); }
  return p;
}
// where a fighter was struck, while the blow is still sinking in
const RISING = /upper|hop|slam0/, CHOP = /^(slam|astraight|ahkick|headbutt)$/;
function hitShape(f) { const m = f.opp && f.opp.move, a = m && m.anim || '', Q = n => poseOf(f.def, n); return [].concat(RISING.test(a) ? f.def.poses && f.def.poses.hitUp || (f.def.style === 'plush' ? Q('hitHard') : Q('hitUp')) : /sweep|short/.test(a) ? Q('hitLeg') : m && m.box && m.box[1] + m.box[3] * .5 > -118 * f.s ? Q('hitGut') : Q('hitHard'))[0]; }

class Fighter {
  // o: { mods: Gauntlet upgrades (see progress.js), hp: health multiplier }
  constructor(def, side, o = {}) {
    this.def = def; this.side = side; this.wins = 0; this.id = (def.base || def).id; this.kit = KITS[this.id];
    this.mods = o.mods || baseMods(); this.revives = this.mods.revive;
    this.meter = Math.min(100, this.mods.startMeter);
    this.maxHp = Math.round(def.stats.hp * (o.hp || 1));
    this.stats = newStats();
    this.reset(side === 0 ? STAGE_W / 2 - 170 : STAGE_W / 2 + 170);
  }
  reset(x) {
    this.x = x; this.y = GROUND; this.vx = 0; this.vy = 0; this.pushV = 0;
    this.facing = this.side === 0 ? 1 : -1; this.drawFacing = this.facing;
    this.hp = this.maxHp; this.dispHp = this.hp; this.grey = 0;
    this.state = 'intro'; this.t = 0; this.move = null; this.mt = 0;
    this.stun = 0; this.inv = 0; this.hitstop = 0; this.flash = 0; this.shakeT = 0;
    this.combo = 0; this.jug = 0; this.spun = false; this.spinT = 0; this.wallN = 0; this.wallable = false; this.splatted = false; this.bounced = false; this.crumpled = false; this.koed = false;
    this.contact = false; this.hitCount = 0; this.rehit = 0;
    this.dirHist = [{ d: 5, f: 0 }]; this.btnBuf = []; this.lastDir = 5; this.lastP = { lp: -99, hp: -99, lk: -99, hk: -99 };
    this.inp = { dir: 5, press: {}, hold: {} };
    this.crouching = false; this.guarding = false; this.blockLow = false;
    this.jumpDir = 0; this.airAttacked = false; this.alpha = 1; this.throwProt = 0;
    this.grab = null; this.lock = null; this.hitPose = 'hitHigh'; this.throwRot = 0; this.grabbedBy = null; this.techable = false;
    this.proj = 0; this.landRec = 0; this.airMove = false; this.dashDir = 1; this.backDashes = 0;
    this.wakeT = 0; this.pgOpen = -99; this.pgLast = -99; this.slipDir = 1; this.roll = 0; this.chargeN = 0;
    this.oc = false; this.ocT = 0; this.ocUsed = false; this.lastStand = false; this.burnT = 0; this.burnN = 0; this.firstHit = !!this.mods.first; this.lastSuper = false;
    this.heat = 0; this.lastLimb = ''; this.wild = 0; this.ammo = 3; this.ammoT = 0; this.depthT = 0; this.stored = 0;
  }
  get s() { return this.def.scale; }
  get isAir() { return this.y < GROUND - 0.5 || this.state === 'air' || this.state === 'juggle' || (this.state === 'attack' && this.airMove); }
  get low() { return this.state === 'crouch' || (this.state === 'attack' && this.move && this.move.crouch) || (this.state === 'block' && this.blockLow) || (this.state === 'hit' && this.crouching); }
  setState(s) { this.state = s; this.t = 0; }
  dirTo(o) { return o.x >= this.x ? 1 : -1; }

  // ---------- input ----------
  record(inp, frame, frozen) {
    this.inp = inp; const p = inp.press || {};
    if (inp.dir !== this.lastDir) { this.dirHist.push({ d: inp.dir, f: frame }); if (this.dirHist.length > 40) this.dirHist.shift(); this.lastDir = inp.dir; }
    // Perfect Guard: only a fresh press of Guard opens the window, and pressing again too soon does nothing
    if (p.gd) { if (frame - this.pgLast > 20) this.pgOpen = frame; this.pgLast = frame; }
    const push = (b) => this.btnBuf.push({ b, f: frame, dir: inp.dir }), near = b => frame - this.lastP[b] <= 3;
    for (const b of ['lp', 'hp', 'lk', 'hk']) if (p[b]) this.lastP[b] = frame;
    if (p.lp && (inp.guard || near('lk')) || p.lk && !inp.guard && near('lp')) push('throw');
    else if (p.lk && inp.guard) push('sig');
    else if (p.su && inp.guard || p.hp && near('hk') || p.hk && near('hp')) push('oc');
    else for (const b of ['lp', 'hp', 'lk', 'hk', 'sp', 'su']) if (p[b]) push(b);
    // buffered presses don't age while frozen in hitstop / super freeze
    if (this.hitstop > 0 || frozen) for (const e of this.btnBuf) e.f++;
    if (this.btnBuf.length) this.btnBuf = this.btnBuf.filter(e => frame - e.f <= 8);
  }
  motion(pattern, win, frame) {
    let idx = pattern.length - 1;
    for (let i = this.dirHist.length - 1; i >= 0; i--) {
      const e = this.dirHist[i], endF = i < this.dirHist.length - 1 ? this.dirHist[i + 1].f : frame; // when this direction was released
      if (frame - endF > win) break;
      if (pattern[idx].includes(e.d)) { idx--; if (idx < 0) return true; }
    }
    return false;
  }
  detectSpecial(btn, frame) {
    const punch = btn === 'lp' || btn === 'hp', kick = btn === 'lk' || btn === 'hk', cur = this.inp.dir;
    if (punch) {
      if (this.canUse('super') && this.motion([[2], [3], [6], [2], [3], [6, 9]], 34, frame)) return 'super';
      if (this.motion([[6], [2, 1], [3]], 20, frame) && cur !== 6) return 'dp';
      if (this.motion([[2], [3], [6, 9]], 16, frame)) return 'qcf';
      if (this.motion([[6], [2, 1], [3]], 20, frame)) return 'dp';
    }
    if (kick) {
      if (this.canUse('super') && this.motion([[2], [1], [4], [2], [1], [4, 7]], 34, frame)) return 'super';
      if (this.motion([[2], [1], [4, 7]], 16, frame)) return 'qcb';
    }
    return null;
  }

  // ---------- move construction ----------
  normal(name, g) {
    const d = this.def, base = NORMALS[name], n = base ? Object.assign({}, base, STYLE_MOVES[d.style || 'kungfu'][name]) : this.kit.moves[name];
    const m = Object.assign({}, n, { key: name, id: ++g.mid, dmg: Math.round(n.dmg * d.stats.dmg), kind: n.lv === 'throw' ? 'throw' : 'normal' });
    if (n.box) { const kick = /kick|knee|roundhouse|sweep|cshort|hop|stomp/.test(n.anim), sx = d.scale * (kick ? d.reachK || d.legLen || 1 : d.reachP || d.armLen || 1); m.box = [n.box[0] * d.scale, n.box[1] * d.scale, n.box[2] * sx, n.box[3] * d.scale]; }
    return m;
  }
  special(key, heavy, g, ex) {
    const sp = this.def.specials[key], h = heavy || ex ? 1 : 0, sc = this.s, dm = this.def.stats.dmg;
    const base = { key, id: ++g.mid, special: 1, name: sp.name, sp, heavy: h, ex: ex ? 1 : 0, kind: sp.kind, turn: !!sp.turn, lv: 'mid', chip: 0.25, hit: 12, push: 8, hs: 26, bs: 16, cancel: 0 };
    let m;
    switch (sp.kind) {
      case 'proj': m = { anim: sp.pose || 'fireball', su: 13, ac: 2, rc: sp.twin ? 34 : (h ? 31 : 28), box: null }; break;
      case 'rise': m = { anim: 'upper', su: 5, ac: 13, rc: 16, box: [6, -210, 62, 170], dmg: Math.round(sp.dmg[h] * dm / sp.hits[h]), hits: sp.hits[h], rehit: 5, kd: 1, launch: [2.5, -10], landRec: 20, inv: h ? [0, 9] : [0, 6], vy: sp.vy[h], vx: sp.vx[h], aa: 1 }; break;
      case 'spin': m = { anim: 'spinkick', su: 13, ac: sp.dur[h], rc: 17, box: [-10, -160, 94, 60], dmg: Math.round(sp.dmg[h] * dm), hits: sp.hits[h], rehit: Math.floor(sp.dur[h] / sp.hits[h]), vx: sp.vx[h], kdLast: 1, flip: 5, launch: [4, -7], home: 1, bs: 14 }; break;
      case 'flash': m = { anim: 'flashkick', su: 13, ac: sp.dur[h], rc: 21, box: [10, -140, 74, 80], dmg: Math.round(sp.dmg[h] * dm), hits: 1, vx: sp.vx[h], kd: 1, launch: [7, -6], wall: 1, ghost: 1, noPush: 1, bs: 18 }; break;
      case 'dive': m = { anim: 'knee', su: 10, ac: 40, rc: 0, box: [4, -120, 66, 80], dmg: Math.round(sp.dmg[h] * dm), hits: 1, vx: sp.vx[h], vy: sp.vy[h], lv: 'over', landRec: 12, divekick: 1, lc: [6, 50], bs: 20 }; break;
      case 'teleport': m = { anim: 'stance', su: 14, ac: 12, rc: 14, box: null, tele: 1, inv: [8, 28] }; break;
      case 'cmdgrab': m = { anim: 'grab', su: ex ? 8 : 11, ac: 3, rc: 32, box: null, cmdgrab: 1, dmg: Math.round(sp.dmg[h] * dm), range: sp.range[h] + 14, step: 2 }; break;
      case 'beam': m = { anim: 'beamPose', su: 10, ac: 48, rc: 28, box: null, beam: 1, dmg: Math.round(sp.dmg * dm), super: 1, inv: [0, 14] }; break;
      case 'rushsuper': m = { anim: 'rushpunch', su: 9, ac: 26, rc: 34, box: [6, -165, 80, 130], dmg: Math.round(sp.dmg * dm), hits: 1, vx: 13, super: 1, rush: 1, inv: [0, 12], ghost: 1, noPush: 1 }; break;
      case 'rain': m = { anim: 'rainPose', su: 20, ac: 2, rc: 36, box: null, rain: 1, dmg: Math.round(sp.dmg * dm), super: 1, inv: [0, 22] }; break;
      case 'tsunami': m = { anim: 'fireball', su: 18, ac: 2, rc: 34, box: null, tsunami: 1, dmg: Math.round(sp.dmg * dm), super: 1, inv: [0, 20] }; break;
    }
    m = Object.assign(base, m);
    if (m.box) m.box = [m.box[0] * sc, m.box[1] * sc, m.box[2] * sc, m.box[3] * sc];
    if (m.dmg == null) m.dmg = Math.round((sp.dmg || 80) * dm);
    if (ex) { // enhanced: one segment of the bar. Starts faster, shrugs off a hit, and opens a combo
      m.dmg = Math.round(m.dmg * 1.25); if (sp.kind !== 'rise') { m.su = Math.max(6, m.su - 2); m.armor = [1, m.su + 1]; }
      if (sp.kind === 'spin' || sp.kind === 'flash' || sp.kind === 'dive') { m.kd = 1; m.kdLast = 0; m.launch = [2, -12]; m.hits = 1; m.dmg = Math.round(m.dmg * (sp.kind === 'spin' ? 1.9 : 1)); }
    }
    if (m.super) { m.chip = 0.3; m.hs = 30; }
    return m;
  }

  canUse(key) {
    if (key === 'qcf' && (this.proj > 0 || this.id === 'gpt' && this.ammo < 1)) return false;
    if (key === 'super') return this.meter >= this.mods.superCost || this.canLast;
    return true;
  }
  // Last Stand: under a quarter health, one Super is free. Once a round
  get canLast() { return !this.lastStand && this.hp > 0 && this.hp <= this.maxHp * .25; }

  // what the current move may cancel into on contact. 1: a special   3: only a Super
  cancelLevel() {
    if (this.state !== 'attack' || !this.move || !this.contact) return 0;
    const m = this.move;
    if (this.mt > m.su + m.ac + 12 || m.super) return 0;
    return m.special ? 3 : m.cancel || 0;
  }
  // the next hit of a string for this button, if the timing is right (strings also continue on a miss)
  chainNext(btn) {
    const m = this.move; if (this.state !== 'attack' || !m || m.kind !== 'normal' || this.mt < m.su + m.ac || this.mt > m.su + m.ac + 14) return null;
    const c = this.kit.chain[m.key]; return c && c[btn] || null;
  }

  tryAttack(g) {
    const frame = g.frame, inAir = this.state === 'air', m0 = this.move;
    const free = ACTIONABLE[this.state] || (this.state === 'land' && this.t > 1 && !this.landRec) || (this.state === 'dash' && this.dashDir > 0 && this.t >= 6) || (this.state === 'slip' && this.t >= 15);
    const cl = this.cancelLevel(), str = this.state === 'attack' && m0 && this.kit.chain[m0.key];
    const kara = this.state === 'attack' && m0 && m0.kind === 'normal' && !m0.air && this.mt <= 4 && !this.contact;
    if (!free && !inAir && !cl && !str && !kara) return false;
    const req = this.inp.req; if (req) { if (this.doRequest(req, g, free, inAir, cl)) { this.inp.req = null; return true; } return false; }
    if (!this.btnBuf.length) return false;
    const e = this.btnBuf[this.btnBuf.length - 1], btn = e.b, dir = this.inp.dir, go = m => { this.btnBuf = []; return this.startMove(m, g); };
    const down = dir <= 3, fwd = dir % 3 === 0, back = dir % 3 === 1;
    if (inAir) { if (this.airAttacked || !NORMALS['j' + btn.toUpperCase()]) return false; return go(this.normal('j' + btn.toUpperCase(), g)); }
    if (btn === 'throw') { if (!free && !kara) return false; const t = this.normal('throw', g); t.back = back; return go(t); }
    if (btn === 'sig') { if (!free) return false; return go(this.normal('sig', g)); }
    if (btn === 'oc') { if (!free && !kara && !cl) return false; this.btnBuf = []; return this.startOverclock(g); }
    if (kara && !cl) return false;
    const nx = this.chainNext(btn), heavy = btn === 'hp' || btn === 'hk', cur = this.state === 'attack' && m0;
    let key = null, h = heavy, ex = false, easy = btn === 'sp' || btn === 'su';
    if (btn === 'su') { if (this.canUse('super')) key = 'super'; else if (this.meter >= SIM.METER_EX) { key = back ? 'qcb' : fwd ? 'dp' : 'qcf'; ex = true; } }
    else if (btn === 'sp') { key = fwd && !down ? 'dp' : back && !down ? 'qcb' : 'qcf'; h = false; }
    else key = this.detectSpecial(btn, frame);
    if (key && this.canUse(key) && (free || (key === 'super' ? cl >= 1 : cl === 1))) {
      const mv = this.special(key, h, g, ex); if (easy && !ex) mv.dmg = Math.round(mv.dmg * .9);
      return go(mv);
    }
    if (easy) { if (free) this.btnBuf = []; return false; }
    if (nx) return go(this.normal(nx, g));
    // Auto-combo: keep tapping Light Punch and the fighter's own string comes out, ending in a special
    if (this.inp.assist && btn === 'lp' && cur && str) {
      const any = ['lp', 'hp', 'hk', 'lk'].map(b => this.chainNext(b)).find(Boolean);
      if (any) return go(this.normal(any, g));
    }
    if (this.inp.assist && btn === 'lp' && cur && cl === 1 && !str) { const mv = this.special('dp', false, g); mv.dmg = Math.round(mv.dmg * .9); return go(mv); }
    if (!free) return false;
    const B = btn.toUpperCase(), dirKey = (fwd ? 'f' : 'b') + B, name = down ? 'c' + B : (fwd || back) && NORMALS[dirKey] ? dirKey : 's' + B;
    return go(this.normal(name, g));
  }
  // the CPU asks for a move by name; it obeys the same rules as a button press
  doRequest(req, g, free, inAir, cl) {
    if (inAir) return req[0] === 'j' && !this.airAttacked ? this.startMove(this.normal(req, g), g) : false;
    if (req[1] === ':') { const k = this.chainNext(req.slice(2)); return k ? this.startMove(this.normal(k, g), g) : false; }
    if (req === 'oc') return free || cl ? this.startOverclock(g) : false;
    const m = /^(qcf|dp|qcb|super)([HX]?)$/.exec(req);
    if (m) {
      if (!this.canUse(m[1]) || m[2] === 'X' && this.meter < SIM.METER_EX) return false;
      return free || (m[1] === 'super' ? cl >= 1 : cl === 1) ? this.startMove(this.special(m[1], !!m[2], g, m[2] === 'X'), g) : false;
    }
    if (!free) return false;
    if (req === 'throw' || req === 'bthrow') { const t = this.normal('throw', g); t.back = req === 'bthrow'; return this.startMove(t, g); }
    return req === 'sig' || NORMALS[req] && !NORMALS[req].air ? this.startMove(this.normal(req, g), g) : false;
  }
  startMove(mv, g) {
    if (mv.super) {
      if (this.meter >= this.mods.superCost) this.meter -= this.mods.superCost; else if (this.canLast) { this.lastStand = true; mv.last = 1; } else return false;
      g.superFlash(this, mv); this.stats.supers++;
    } else if (mv.ex) { if (this.meter < SIM.METER_EX) return false; this.meter -= SIM.METER_EX; this.stats.specials++; g.exFlash(this, mv); } else if (mv.special) this.stats.specials++;
    if (mv.key === 'qcf' && this.id === 'gpt') this.ammo--;
    if (mv.key === 'sig') this.stats.sig++;
    this.move = mv; this.mt = 0; this.contact = false; this.hitCount = 0; this.rehit = 0; this.chargeN = 0; this.stored = 0; this.state = 'attack'; this.airMove = !!mv.air; if (mv.air) this.airAttacked = true; else this.vx = 0;
    this.t = 0; this.alpha = 1; this.drawFacing = this.facing;
    if (!mv.light && !mv.air) Sound.effort(this.id, mv.special || mv.hit >= 14 ? 2 : 1);
    return true;
  }
  // Overclock: once a round, on demand. Cancels whatever you were doing, heals grey health, powers you up for eight seconds
  startOverclock(g) {
    if (this.ocUsed || this.mods.noOc) return false;
    this.ocUsed = true; this.oc = true; this.ocT = SIM.OC; this.hp = Math.min(this.maxHp, this.hp + this.grey); this.grey = 0; this.stats.oc++;
    this.move = null; this.setState('stand'); this.vx = 0; this.alpha = 1; this.inv = Math.max(this.inv, 4);
    g.hitstop(12); g.overclock(this); return true;
  }
  canThrow(o, range) {
    if (!o || o.inv > 0 || o.isAir || o.low || o.throwProt > 0) return false;
    if (!(o.state === 'stand' || o.state === 'land' || o.state === 'dash' || o.state === 'run' || o.state === 'slip' || (o.state === 'attack' && !o.airMove && !(o.move && o.move.lc && o.mt >= o.move.lc[0] && o.mt <= o.move.lc[1])))) return false;
    return Math.abs(o.x - this.x) < range * Math.max(1, this.s) * (this.id === 'deepseek' && o.depthT > 0 ? 1.3 : 1) * (this.def.bodyW > 1 ? 1.08 : 1);
  }
  startThrow(back, g, cmd) {
    const o = this.opp, m = this.move;
    this.state = 'throwing'; this.t = 0; this.airMove = false;
    this.grab = { t: 0, back: !!back, cmd: !!cmd, dmg: cmd ? cmd.dmg : m ? m.dmg : 130, dur: cmd ? 44 : 36 }; this.move = null;
    o.state = 'thrown'; o.t = 0; o.move = null; o.grabbedBy = this; o.vx = 0; o.pushV = 0; o.techable = !cmd; o.alpha = 1; o.btnBuf = [];
    Sound.play('grab');
    g.addPart({ type: 'ring', x: (this.x + o.x) / 2, y: GROUND - 120, life: 14, col: '#fff', size: 30 });
    return true;
  }

  // ---------- per-frame update ----------
  update(g) {
    const inp = this.inp, press = inp.press || {}, S = this.def.stats, opp = this.opp, dir = inp.dir;
    this.t++;
    if (this.inv > 0) this.inv--;
    if (this.flash > 0) this.flash--;
    if (this.throwProt > 0) this.throwProt--;
    if (this.spinT > 0) this.spinT--;
    if (this.depthT > 0) this.depthT--;
    if (this.ocT > 0 && --this.ocT === 0) this.oc = false;
    if (this.id === 'gpt' && this.ammo < 4 && ++this.ammoT >= (this.state === 'stand' && this.vx === 0 ? 150 : 230)) { this.ammoT = 0; this.ammo++; }
    if (this.burnT > 0 && !this.koed) {
      if (--this.burnT % 15 === 0 && this.hp > 1) { const d = Math.min(this.hp - 1, 5 * this.burnN); this.hp -= d; g.number(this, d, 'burn'); }
      if (this.burnT % 4 === 0) g.addPart({ type: 'flame', x: this.x + rand(-26, 26) * this.s, y: this.y - rand(20, 150) * this.s, vx: rand(-.4, .4), vy: rand(-2.4, -1.2), life: 20, size: rand(8, 15), col: '#FF7A1A' });
    }
    const fwd = dir % 3 === 0, back = dir % 3 === 1, up = dir >= 7, down = dir <= 3, sp = this.mods.speed;
    this.guarding = false;
    switch (this.state) {
      case 'intro': case 'win': case 'lose': case 'timeout': this.vx = 0; break;
      case 'stand': case 'crouch': case 'run': {
        this.combo = 0; this.jug = 0; this.spun = false; this.wallN = 0; this.splatted = false; this.crumpled = false;
        if (this.tryAttack(g)) break;
        const n = this.dirHist.length, a = this.dirHist[n - 1], b = this.dirHist[n - 2], c = this.dirHist[n - 3], fresh = a.f === g.frame;
        // Slip: Guard + up. A quick step out of the line of a straight attack
        if (up && inp.guard && (fresh || press.gd) || inp.req === 'slip') { inp.req = null; this.setState('slip'); this.vx = 0; this.slipDir = -this.slipDir; this.stats.slips++; break; }
        if (up && !inp.guard) { this.jumpDir = fwd ? 1 : back ? -1 : 0; this.setState('prejump'); this.vx = 0; break; }
        // dash: double tap
        const dbl = !down && (fwd || back) && n >= 3 && fresh && b.d === 5 && c.d === a.d && (a.d === 6 || a.d === 4) && a.f - c.f < 14;
        if (dbl || inp.req === 'dash' || inp.req === 'bdash') {
          const d = inp.req ? (inp.req === 'dash' ? 1 : -1) : a.d === 6 ? 1 : -1; inp.req = null;
          if (d > 0 || this.backDashes < 2) {
            this.setState('dash'); this.dashDir = d; this.vx = (d > 0 ? 9 : -8.5 * (this.depthT > 0 ? .5 : 1)) * this.facing;
            if (d < 0) { this.inv = 6; this.backDashes++; }
            g.addPart({ type: 'dust', x: this.x - this.facing * d * 20, y: GROUND - 6, vx: -this.facing * d * 1.5, vy: -.4, life: 22, size: 12 });
            break;
          }
        } else if (this.t > 10) this.backDashes = 0;
        if (this.state === 'run') { if (fwd && !inp.guard) { this.vx = S.walkF * 2.3 * sp * this.facing; break; } this.setState('stand'); }
        if (down) {
          if (this.state !== 'crouch') this.setState('crouch');
          this.vx = 0; this.guarding = !!inp.guard || back && this.threatened(g);
        } else {
          if (this.state !== 'stand') this.setState('stand');
          if (inp.guard) { this.vx = 0; this.guarding = true; }
          else if (fwd) this.vx = S.walkF * sp * this.facing;
          else if (back) { if (this.threatened(g)) { this.vx = 0; this.guarding = true; } else this.vx = -S.walkB * sp * this.facing; } else this.vx = 0;
        }
        break;
      }
      case 'prejump':
        if (this.t >= 4) { this.state = 'air'; this.t = 0; this.airAttacked = false; this.vy = -S.jumpV; this.vx = this.jumpDir * S.jumpX * sp * this.facing; g.addPart({ type: 'dust', x: this.x, y: GROUND - 4, vx: 0, vy: -.3, life: 18, size: 14 }); }
        break;
      case 'air': this.tryAttack(g); break;
      case 'land':
        if (this.landRec > 0) { this.landRec--; this.vx *= 0.7; if (this.landRec <= 0) this.setState('stand'); }
        else { this.vx = 0; if (!this.tryAttack(g) && this.t >= 3) this.setState(down ? 'crouch' : 'stand'); }
        break;
      case 'dash':
        this.vx *= 0.9;
        if (this.dashDir > 0) { // a forward dash cancels into attacks, then into guard; keep holding to run
          if (this.t >= 6 && this.tryAttack(g)) break;
          if (this.t >= 8 && (inp.guard || down)) { this.vx = 0; this.setState('stand'); break; }
          if (this.t >= 13 && fwd) { this.setState('run'); break; }
        }
        if (this.t >= (this.dashDir > 0 ? 16 : 20)) { this.vx = 0; this.setState('stand'); }
        break;
      case 'slip':
        if (this.t >= 15 && this.tryAttack(g)) break;
        if (this.t >= 24 || this.t >= 18 && (inp.guard || back)) this.setState('stand');
        break;
      case 'attack':
        if (this.tryAttack(g)) break;
        this.updateAttack(g); break;
      case 'hit':
        if (--this.stun <= 0) { this.setState(this.crouching && !this.crumpled ? 'crouch' : 'stand'); this.throwProt = 6; this.crumpled = false; }
        break;
      case 'block':
        // Guard cancel: one segment of meter shoves the attacker away
        if ((press.sp || inp.req === 'gcan') && this.meter >= SIM.METER_EX && this.t > 1) { inp.req = null; this.meter -= SIM.METER_EX; this.btnBuf = []; this.startMove(this.normal('gcan', g), g); g.exFlash(this, this.move); break; }
        if (--this.stun <= 0) { this.setState(this.blockLow ? 'crouch' : 'stand'); this.throwProt = 5; }
        break;
      case 'juggle': break; // physics handles landing
      case 'splat':
        this.y = Math.min(GROUND, this.y + this.t * .12);
        if (this.t >= 40 - this.wallN * 5) { this.setState('juggle'); this.vy = 1; this.vx = 0; this.jug = 99; this.bounced = true; }
        break;
      case 'down': { // lie still, or choose how to rise
        this.inv = 2; if (this.koed) break; const q = inp.req === 'wake' ? 'atk' : null;
        if (this.t >= 15 && (inp.guard || up)) { this.roll = 0; this.setState('getup'); }
        else if (this.t >= 15 && back) { this.roll = -1; this.setState('getup'); }
        else if (this.t >= 15 && (q || press.lp || press.hp || press.lk || press.hk)) { inp.req = null; this.btnBuf = []; this.inv = 0; this.y = GROUND; this.startMove(this.normal('wake', g), g); }
        else if (this.t >= 38) { this.roll = 0; this.setState('getup'); }
        break;
      }
      case 'getup':
        this.inv = 2; if (this.roll) this.vx = this.t < 18 ? this.roll * 5.6 * this.facing : 0;
        if (this.t >= (this.roll ? 27 : 20)) { this.setState('stand'); this.vx = 0; this.inv = 0; this.throwProt = 4; }
        break;
      case 'throwing': this.updateThrow(g); break;
      case 'thrown':
        // a throw can be broken for its first 14 frames with any attack button
        if (this.techable && this.t <= 14 && (press.lp || press.hp || press.lk || press.hk || inp.req === 'tech')) {
          inp.req = null; const o = this.grabbedBy;
          if (o) {
            o.state = 'hit'; o.stun = 16; o.t = 0; o.pushV = -8 * o.facing; o.grab = null; o.hitPose = 'hitHigh';
            this.state = 'hit'; this.t = 0; this.stun = 16; this.pushV = 8 * o.facing; this.hitPose = 'block'; this.y = GROUND; this.throwRot = 0; this.grabbedBy = null; this.btnBuf = [];
            g.addPart({ type: 'text', x: (this.x + o.x) / 2, y: GROUND - 210, text: 'THROW BREAK', col: '#7FE3FF', life: 50, size: 26 }); Sound.play('parry');
          }
        }
        break;
      case 'superlock': this.updateLock(g); break;
    }
    this.physics(g);
    if (this.state === 'crouch' || (this.state === 'attack' && this.move && this.move.crouch)) this.crouching = true;
    else if (this.state !== 'hit' && this.state !== 'block') this.crouching = false;
    if (opp && (ACTIONABLE[this.state] || this.state === 'land' || this.state === 'prejump' || this.state === 'slip' || this.state === 'getup') && Math.abs(opp.x - this.x) > 4) this.facing = this.dirTo(opp);
    const mv = this.move;
    if (this.state === 'attack' && mv && mv.flip) { /* spinning moves alternate in updateAttack */ }
    else if (this.state === 'attack' && mv && mv.turn) this.drawFacing = -this.facing;
    else if (this.state === 'superlock' && this.def.turnSuper) this.drawFacing = -this.facing;
    else this.drawFacing = this.facing;
  }

  threatened(g) {
    const o = this.opp, d = Math.abs(o.x - this.x);
    if (o.state === 'attack' && o.move && o.mt <= o.move.su + o.move.ac + 2 && d < 260) return true;
    if (o.state === 'superlock') return true;
    for (const p of g.projs) if (p.owner === o && p.active && Math.abs(p.x - this.x) < 320 && sign(this.x - p.x) === sign(p.vx || o.facing)) return true;
    return false;
  }

  updateAttack(g) {
    const m = this.move; if (!m) { this.setState('stand'); return; }
    const inp = this.inp;
    // Extended Thinking: hold the button at the top of the wind-up. The longer the thought, the better the answer
    if (m.charge && this.mt === m.su - 2 && this.chargeN < m.charge && inp.hold && inp.hold.lk) {
      if (inp.guard && this.chargeN > 10) { this.move = null; this.setState('stand'); return; } // think again
      this.chargeN++; if (this.chargeN === 22 || this.chargeN === 48) { Sound.play('star'); g.addPart({ type: 'ring', x: this.x, y: this.y - 190 * this.s, life: 18, col: this.def.color, size: this.chargeN > 40 ? 100 : 60 }); }
      this.vx = 0; return;
    }
    if (m.charge && this.mt === m.su - 2) { const c = this.chargeN; if (c >= 48) { m.dmg = Math.round(m.dmg * 2.1); m.kd = 1; m.wall = 1; m.launch = [8.5, -6]; m.ob = 5; m.hit = 18; } else if (c >= 22) { m.dmg = Math.round(m.dmg * 1.4); m.kd = 1; m.launch = [2, -12.5]; m.ob = -4; m.hit = 16; } }
    this.mt++;
    const mt = this.mt, su = m.su, ac = m.ac, activeStart = su + 1, activeEnd = su + ac;
    if (m.inv && mt >= m.inv[0] && mt <= m.inv[1]) this.inv = Math.max(this.inv, 1);
    if (this.rehit > 0) this.rehit--;
    if (m.kind === 'normal' || m.kind === 'throw') {
      if (m.step && mt > su * .35 && mt <= activeEnd) this.vx = m.step * this.facing; else if (!m.air) this.vx *= 0.6;
      if (mt === activeStart && m.box) g.addPart(swooshPart(this, m));
      if (m.kind === 'throw' && mt >= activeStart && mt <= activeEnd) { const o = this.opp; if (this.canThrow(o, m.range)) { this.startThrow(m.back, g); return; } }
      if (m.gen) { // Generate: stand still and the memory frees up quickly
        if (mt > su && mt <= activeEnd) { if ((mt - su) % 12 === 0 && this.ammo < 4) { this.ammo++; Sound.play('tick'); g.addPart({ type: 'ring', x: this.x, y: this.y - 120 * this.s, life: 14, col: this.def.color, size: 50 }); } if (mt > su + 6 && (inp.guard || inp.dir !== 5 || this.btnBuf.length)) this.mt = activeEnd + 1; }
      }
      if (m.wild && mt === activeEnd) { this.wild = Math.min(3, this.wild + 1); gainMeter(this, 12); Sound.play('power'); g.addPart({ type: 'text', x: this.x, y: this.y - 235, text: ['', 'SPICY', 'UNHINGED', 'UNFILTERED'][this.wild], col: '#FF4D9D', life: 50, size: 26 + this.wild * 4 }); }
      if (m.flare && mt === activeStart) {
        const h = this.heat; g.addPart({ type: 'pillar', x: this.x, y: GROUND, life: 22, size: (40 + h * 26) * this.s, col: ['#FFB060', '#FFB060', '#4D9BFF', '#FF5AD2'][h], face: this.facing }); Sound.play('rise');
        m.dmg = Math.round(m.dmg * (1 + h * .45)); if (h >= 1) { m.kd = 1; m.launch = [5, -7]; } if (h >= 3) { m.launch = [1.9, -13]; m.ob = -2; } this.heat = 0;
      }
    }
    if (m.kind === 'proj' && mt === activeStart) this.spawnProj(g);
    if (m.kind === 'proj' && (m.sp.twin || this.mods.echo || m.ex) && mt === activeStart + 10) this.spawnProj(g, true);
    if (m.kind === 'proj' && m.sp.twin && (this.mods.echo || m.ex) && mt === activeStart + 20) this.spawnProj(g, true);
    if (m.kind === 'rise') {
      if (mt === su) Sound.play('rise');
      if (mt === activeStart) { g.addPart({ type: 'pillar', x: this.x + this.facing * 26, y: GROUND, life: 20, size: 46 * this.s, col: m.sp.fx || '#fff', face: this.facing }); this.airMove = true; this.vy = m.vy; this.vx = m.vx * this.facing; }
      if (this.airMove && mt % 2 === 0) g.addPart({ type: 'dot', x: this.x + rand(-10, 10), y: this.y - 100 * this.s + rand(-40, 40), vx: 0, vy: 1, life: 18, col: m.sp.fx || '#fff', size: 5 });
      this.drawFacing = this.facing; return; // landing ends it (physics)
    }
    if (m.kind === 'dive') {
      if (mt === activeStart) { this.airMove = true; this.vy = m.vy; this.vx = m.vx * this.facing; Sound.play('dash'); }
      if (mt > activeStart && mt % 2 === 0) g.addPart({ type: 'dot', x: this.x - this.facing * 20, y: this.y - 90, vx: -this.facing, vy: 0, life: 14, col: '#FF3B30', size: 6 });
      return;
    }
    if (m.cmdgrab && m.step && mt <= activeEnd) this.vx = m.step * this.facing;
    if (m.vx && !m.divekick) {
      if (mt > su && mt <= activeEnd && !this.lock) this.vx = m.vx * this.facing; else this.vx *= 0.75;
      if (m.ghost && mt % 3 === 0 && mt <= activeEnd) g.ghost(this);
    }
    if (m.flip) this.drawFacing = (mt > su && mt <= activeEnd) ? ((Math.floor(mt / m.flip) % 2) ? -this.facing : this.facing) : this.facing;
    if (m.tele) {
      if (mt === 2) Sound.play('tele');
      if (mt === activeStart) {
        const o = this.opp, d = this.dirTo(o); this.x = clamp(m.heavy ? o.x + d * 85 : o.x - d * 95, SIM.L, SIM.R);
        for (let i = 0; i < 10; i++) g.addPart({ type: 'spark', x: this.x, y: this.y - rand(20, 180), vx: rand(-5, 5), vy: rand(-3, 3), life: 16, col: this.def.color, size: 3 });
      }
      if (mt === activeEnd) { this.facing = this.dirTo(this.opp); this.drawFacing = this.facing; }
      this.alpha = mt <= su ? 1 - mt / su : mt <= activeEnd ? 0 : Math.min(1, (mt - activeEnd) / 8);
    }
    if (m.cmdgrab && mt >= activeStart && mt <= activeEnd && !this.contact) {
      const o = this.opp, o2 = o.state === 'crouch'; // the command grab reaches crouchers too
      if (this.canThrow(o, m.range) || o2 && o.inv <= 0 && Math.abs(o.x - this.x) < m.range * this.s) { this.contact = true; this.startThrow(false, g, { dmg: m.dmg }); return; }
    }
    if (m.beam && mt === activeStart) {
      Sound.play('beam');
      g.projs.push(new Projectile({ owner: this, beam: true, type: 'beam', x: this.x, y: this.y - 118 * this.s, h: 70, life: ac - 4, dmg: Math.round(m.dmg / 9), hits: 9, interval: 5, chip: 0.3, hs: 14, bs: 12, hit: 3, push: 2, col: m.sp.fx, kdFinal: 1, isSuper: true }));
    }
    if (m.rain && mt === activeStart) {
      const o = this.opp;
      for (let i = 0; i < 10; i++) g.projs.push(new Projectile({ owner: this, type: 'star', x: o.x + g.rng.range(-110, 110) + o.vx * 6, y: -40 - g.rng.range(0, 60), vx: this.facing * 1.5, vy: 11, w: 40, h: 40, delay: i * 5, life: 120, dmg: Math.round(m.dmg / 10), hits: 1, chip: 0.3, hs: 18, bs: 12, hit: 4, push: 3, col: m.sp.fx, isSuper: true, gravity: 0.15 }));
      Sound.play('proj');
    }
    if (m.tsunami && mt === activeStart) {
      g.projs.push(new Projectile({ owner: this, type: 'tsunami', x: this.x + this.facing * 90, y: GROUND - 140, vx: this.facing * 4.6, w: 150, h: 280, life: 300, dmg: Math.round(m.dmg / 6), hits: 6, interval: 7, chip: 0.3, hs: 20, bs: 14, hit: 5, push: 3, col: m.sp.fx, kdFinal: 1, isSuper: true }));
      Sound.play('beam');
    }
    if (mt > activeEnd) this.alpha = m.tele ? this.alpha : 1;
    if (m.air) return; // air normals continue until landing
    if (mt >= su + ac + m.rc) { this.move = null; this.alpha = 1; this.setState(inp.dir <= 3 ? 'crouch' : 'stand'); }
  }

  spawnProj(g, second) {
    const m = this.move, sp = m.sp, h = m.heavy, k = this.id === 'gemini' ? 1 + this.heat * .12 : 1;
    const y = second ? this.y - 60 * this.s : this.y + sp.y * this.s;
    const o = { owner: this, type: sp.proj, x: this.x + this.facing * 62 * this.s, y, vx: sp.speed[h] * this.facing * (m.ex ? 1.2 : 1), w: 46, h: sp.proj === 'whale' ? 70 : 44, dmg: Math.round(sp.dmg * this.def.stats.dmg * (m.ex ? .85 : .74) * k), hits: sp.hits, interval: 7, hs: 24, bs: 15, hit: 10, push: 8, chip: 0.14, col: this.def.color, kdFinal: m.ex ? 1 : 0 };
    if (sp.proj === 'ram') { o.hit = 5; o.hs = 18; o.bs = 11; o.push = 4; }
    g.projs.push(new Projectile(o));
    if (!second) this.proj++;
    Sound.play('proj'); g.addPart({ type: 'flash', x: o.x, y: o.y, life: 10, col: this.def.color, size: 40 });
  }

  updateThrow(g) {
    const gr = this.grab, o = this.opp; if (!gr) { this.setState('stand'); return; }
    this.inv = Math.max(this.inv, 2); gr.t++; const t = gr.t; this.vx = 0;
    if (!gr.cmd) { // hold through the break window, then swing over
      const k = clamp((t - 15) / 16, 0, 1);
      o.x = this.x + this.facing * 48 * (gr.back ? 1 - 2 * k : 1); o.y = GROUND - (gr.back ? 320 * k * (1 - k) : k * 30); o.throwRot = gr.back ? -k * 180 : -k * 60;
      if (t === gr.dur) {
        const away = this.facing * (gr.back ? -1 : 1); if (gr.back) o.x = this.x - this.facing * 60; o.throwRot = 0;
        this.dealDirect(o, gr.dmg, g, { launch: [4.5 * away, -7] }); Sound.fall(o, 1.1, .8); if (gr.back) this.facing = -this.facing;
      }
      if (t >= gr.dur + 14) { this.grab = null; this.setState('stand'); }
    } else { // command slam: lift, then crush
      if (t < 26) { o.x = this.x + this.facing * 30; o.y = GROUND - Math.min(1, t / 14) * 140; o.throwRot = -Math.min(1, t / 14) * 100; }
      else if (t < 32) { const k = (t - 26) / 6; o.x = this.x + this.facing * lerp(30, 70, k); o.y = lerp(GROUND - 140, GROUND, k); o.throwRot = -100 - k * 80; }
      if (t === 32) {
        o.y = GROUND; o.throwRot = 0; this.dealDirect(o, gr.dmg, g, { down: true }); g.shake = 16; Sound.fall(o, 1.1, .9);
        for (let i = 0; i < 12; i++) g.addPart({ type: 'dust', x: o.x + rand(-60, 60), y: GROUND - rand(0, 10), vx: rand(-3, 3), vy: rand(-2, 0), life: 30, size: rand(10, 18), col: '#9EE7FF' });
        g.addPart({ type: 'ring', x: o.x, y: GROUND - 10, life: 20, col: '#9EE7FF', size: 80 });
      }
      if (t >= gr.dur + 10) { this.grab = null; this.setState('stand'); }
    }
  }
  // direct damage used by throws
  dealDirect(o, dmg, g, opt) {
    const fin = Math.round(dmg * damageMul(g, this, o, { special: 1 }).mul);
    o.hp = Math.max(0, o.hp - fin); this.stats.throws++; if (this.id === 'deepseek') o.depthT = 300;
    g.number(o, fin, 'big'); afterDamage(g, this, o, fin); this.lastSuper = false; this.stats.dmg += fin; this.stats.hits++; o.grabbedBy = null; o.wild = 0;
    gainMeter(this, 8); gainMeter(o, 5); { const n = g.parts.length; g.impactFx(o.x, o.y - 90, this.facing, 2, '#FFD02E'); tagFx(g, n, { k: 'hit', dir: this.facing, pw: 2, who: o.id, col: '' }); } g.hitstop(12); Sound.pain(o.id, 2);
    o.jug = 99; o.bounced = false; o.wallable = false; o.t = 0; o.move = null;
    if (o.hp <= 0) { o.state = 'juggle'; o.vy = -8; o.vx = opt.launch ? opt.launch[0] : this.facing * 3; o.koed = true; g.onKO(this, o); }
    else if (opt.down) { o.state = 'down'; o.vx = 0; o.vy = 0; o.y = GROUND; }
    else { o.state = 'juggle'; o.vx = opt.launch[0]; o.vy = opt.launch[1]; }
  }

  updateLock(g) {
    // rush super flurry
    const L = this.lock, o = this.opp;
    if (!L) { this.setState('stand'); return; }
    this.inv = Math.max(this.inv, 2);
    L.t++;
    this.vx = 0; o.vx = 0; o.pushV = 0;
    o.x = clamp(this.x + this.facing * 80 * this.s, SIM.L, SIM.R); this.x = o.x - this.facing * 80 * this.s;
    o.state = 'locked'; o.stun = 2;
    const hitsN = 7;
    if (L.t % 6 === 0 && L.n < hitsN) {
      L.n++;
      const d = Math.round(L.dmg * 0.09);
      this.dealLockHit(o, d, g, false);
      if (!this.lock) return;
    }
    if (L.t === 6 * hitsN + 10) {
      const d = L.dmg - Math.round(L.dmg * 0.09) * hitsN;
      this.dealLockHit(o, d, g, true);
    }
  }
  dealLockHit(o, d, g, final) {
    d = Math.round(d * damageMul(g, this, o, { special: 1, super: 1 }).mul); this.lastSuper = true;
    o.hp = Math.max(0, o.hp - d); this.stats.dmg += d;
    g.number(o, d, final ? 'big' : ''); afterDamage(g, this, o, d);
    o.combo++; this.stats.maxCombo = Math.max(this.stats.maxCombo, o.combo);
    g.comboShow(this, o.combo);
    o.flash = 3; o.hitPose = final ? 'hitHigh' : (o.combo % 2 ? 'hitHigh' : 'hitLow');
    const hx = o.x - this.facing * 10, hy = o.y - rand(90, 150) * o.s;
    const n = g.parts.length; g.impactFx(hx, hy, this.facing, final ? 3 : 1, final ? '#FFD02E' : (this.def.specials.super.fx || '#fff')); tagFx(g, n, { k: final ? 'final' : 'rapid', dir: this.facing, pw: final ? 3 : 1, att: this, who: o.id, col: final ? this.def.color : this.def.specials.super.fx || this.def.color });
    if (final) g.impactFrame(hx, hy, this.def.color);
    Sound.hit(this, o, this.move || this.def.specials.super, final ? 3 : 2, hx, hy);
    g.shake = final ? 18 : 6;
    g.hitstop(final ? 16 : 4);
    if (final || o.hp <= 0) {
      o.state = 'juggle'; o.t = 0; o.vx = this.facing * 7; o.vy = -12; o.jug = 99; o.wallable = true; o.bounced = false;
      this.lock = null; this.move = null; this.state = 'land'; this.landRec = 22; this.t = 0;
      if (o.hp <= 0) { o.koed = true; g.onKO(this, o); }
    }
  }

  physics(g) {
    const S = this.state, airborne = S === 'air' || S === 'juggle' || (S === 'attack' && this.airMove) || (S === 'ko' && this.y < GROUND);
    if (airborne) {
      // every hit in the air makes the next fall faster, so combos always end
      this.vy += S === 'juggle' ? (.5 + .035 * Math.min(this.jug, 10)) * (this.spinT > 0 ? .72 : 1) : GRAV;
      this.x += this.vx; this.y += this.vy;
      if (S === 'juggle' && this.wallable && !this.splatted && (this.x <= SIM.L + 1 || this.x >= SIM.R - 1)) { this.splat(g); return; }
      if (this.y >= GROUND && this.vy > 0) { this.y = GROUND; this.onLand(g); }
    } else if (S !== 'thrown' && S !== 'locked' && S !== 'splat') {
      this.x += this.vx; this.y = Math.min(this.y, GROUND); if (this.y < GROUND && S !== 'throwing') this.y = GROUND;
    }
    if (S !== 'thrown' && S !== 'locked' && S !== 'splat') { this.x += this.pushV; this.pushV *= 0.82; if (Math.abs(this.pushV) < 0.1) this.pushV = 0; }
  }
  splat(g) {
    const d = this.x < STAGE_W / 2 ? -1 : 1; this.x = d < 0 ? SIM.L : SIM.R; this.splatted = true; this.wallable = false; this.setState('splat'); this.vx = this.vy = this.pushV = 0; this.y = Math.min(this.y, GROUND - 26);
    g.shake = Math.max(g.shake, 15); g.hitstop(8); Sound.wall(this); g.wallHit(this, d);
  }
  onLand(g) {
    const S = this.state;
    if (S === 'juggle') {
      if (!this.bounced && this.vy > 5) {
        this.bounced = true; this.vy = -this.vy * 0.3; this.vx *= 0.5; this.y = GROUND - 1; this.jug = 99; this.wallable = false; Sound.fall(this, 1); g.shake = Math.max(g.shake, 7);
        g.addPart({ type: 'shock', x: this.x, y: GROUND + 2, life: 18, size: 90, col: '#fff' });
        for (let i = 0; i < 8; i++) g.addPart({ type: 'dust', x: this.x + rand(-40, 40), y: GROUND - 4, vx: rand(-2, 2), vy: rand(-1.5, 0), life: 26, size: rand(10, 16) });
        return;
      }
      this.vx = 0; this.vy = 0; this.setState(this.koed ? 'ko' : 'down'); this.combo = 0; this.wild = 0; return;
    }
    this.vx = 0; this.vy = 0; if (S === 'ko') return;
    Sound.land(this);
    const m = this.move, rec = S === 'attack' && m ? (m.landRec != null ? m.landRec : m.air ? 3 : 4) : 0;
    this.move = null; this.airMove = false; this.state = 'land'; this.t = 0; this.landRec = rec; this.drawFacing = this.facing;
  }

  // ---------- collision boxes ----------
  toWorld(b) { return this.facing > 0 ? { x: this.x + b[0], y: this.y + b[1], w: b[2], h: b[3] } : { x: this.x - b[0] - b[2], y: this.y + b[1], w: b[2], h: b[3] }; }
  // lv: the height of the attack being tested. A mid reaches down to a croucher; a high passes over
  hurtboxes(lv) {
    const s = this.s, bw = this.def.bodyW || 1, bh = this.def.hurtH || 1, S = this.state, m = this.move;
    if (S === 'down' || S === 'ko' || S === 'getup') return [this.toWorld([-60 * s, -40 * s, 120 * s, 40 * s])];
    const top = this.low ? (lv === 'mid' || lv === 'over' ? 172 : 124) : 192;
    const out = [this.toWorld(this.isAir || S === 'splat' ? [-27 * s * bw, -184 * s, 54 * s * bw, 160 * s] : [-28 * s * bw, -top * s * bh, 58 * s * bw, top * s * bh])];
    if (S === 'attack' && m && m.kind === 'normal' && m.box && this.mt > m.su) { const b = m.box; out.push(this.toWorld([b[0], b[1] + b[3] * .15, b[2] * .8, b[3] * .7])); } // a limb you stick out can be hit
    return out;
  }
  pushbox() { const s = this.s, bw = this.def.bodyW || 1; return { x: this.x - 24 * s * bw, w: 48 * s * bw, y: this.y - (this.isAir ? 150 : 170) * s, h: (this.isAir ? 120 : 170) * s }; }
  hitbox() {
    const m = this.move;
    if (this.state !== 'attack' || !m || !m.box || this.mt <= m.su || this.mt > m.su + m.ac || this.hitCount >= (m.hits || 1) || (this.hitCount > 0 && this.rehit > 0)) return null;
    return this.toWorld(m.box);
  }

  // 0 not blocked, 1 blocked, 2 blocked at the wrong height by assisted Guard (costs some grey health)
  blocks(lv, srcX) {
    if (!BLOCKABLE[this.state] && !(this.state === 'land' && this.t > 0 && !this.landRec)) return 0;
    const dir = this.inp.dir, down = dir <= 3, right = lv === 'low' ? down : lv === 'any' ? true : !down;
    if (this.inp.guard) return right ? 1 : this.inp.assist ? 2 : 0;
    const away = (sign(this.x - srcX) || -this.facing) === this.facing ? 0 : 1; // blocking is holding away from the attacker
    if (dir >= 7 || (away ? dir % 3 !== 1 : dir % 3 !== 0)) return 0;
    return right ? 1 : 0;
  }

  // ---------- pose for rendering ----------
  // What the 3D body should look like right now. Nothing here may change the fighter: it is called a different number of times on every screen.
  // For the renderer (POSE_SMOOTH) the pose also carries the fighter it came from, so that the body can react to hits, freezes and footing
  currentPose(frame) { const p = this.poseNow(frame); return POSE_SMOOTH ? Object.assign({}, p, { src: this }) : p; }
  // the same strike n frames further on, for hips that lead the fist
  poseAhead(n) { return Object.create(this, { mt: { value: this.mt + n } }).attackPose(); }
  get hitFrozen() { return this.state === 'juggle' && this.t === 0 && this.hitstop > 0 && this.y >= GROUND - 2 && !this.bounced && !!this.opp && this.opp.state !== 'throwing'; } // struck off his feet, and the blow is still landing
  poseNow(frame) {
    const S = this.state, d = this.def, t = this.t, Q = n => poseOf(d, n), own = n => d.poses && d.poses[n], W = n => POSE_SMOOTH ? n : Math.round(n * 4) / 4;
    switch (S) {
      case 'intro': return seqPose(d, 'intro', Math.max(0, t - (this.side ? 78 : 0))) || lerpPose(Q('stance'), [].concat(Q('taunt'))[0], W(clamp(Math.sin(t * 0.05) * 0.6 + 0.2, 0, 0.8)));
      case 'stand':
        if (this.guarding) return Q('block');
        if (Math.abs(this.vx) > 0.5) return walkPose(t, sign(this.vx) * this.facing, 1, d);
        return idlePose(t, d); // from its first frame, so he always comes out of a move through his stance
      case 'run': { const w = walkPose(t * 1.7, 1, 2, d), r = Q('run'), k = d.walk && d.walk.suri ? 1.15 : 1.5, o = k > 1.2 ? 8 : 0; return Object.assign({}, w, { lean: r.lean, head: r.head, fl: [w.fl[0] * k + o, w.fl[1] * (k - .1)], bl: [w.bl[0] * k + o, w.bl[1] * (k - .1)], fa: r.fa, ba: r.ba }); }
      case 'slip': { const p = Object.assign({}, Q('slip')); if (p.sd || p.yc) { p.sd *= this.slipDir; p.yc *= this.slipDir; } return lerpPose(t < 4 ? lerpPose(Q('stance'), p, t / 4) : p, Q('stance'), W(Ease.inOut(clamp((t - 14) / 10, 0, 1)))); }
      case 'crouch': return this.guarding ? Q('cblock') : lerpPose(Q('stance'), Q('crouch'), Ease.out(Math.min(1, (t + 1) / 5)));
      case 'prejump': return Q('land');
      case 'air': {
        if (this.jumpDir !== 0) { const air = clamp(t / (2 * this.def.stats.jumpV / GRAV), 0, 1), p = Object.assign({}, Q('tuck')); p.rot = (this.jumpDir > 0 ? 1 : -1) * 360 * Ease.inOut(clamp((air - 0.1) / 0.75, 0, 1)); return p; }
        return lerpPose(Q('jumpUp'), Q('jump'), sm3(clamp((this.vy + 7) / 10, 0, 1)));
      }
      case 'land': { const L = Math.max(4, Math.min(12, this.landRec + t)); return this.landRec > 0 ? lerpPose(Q('land'), Q('stance'), sm3(clamp((t - L * .4) / (L * .6), 0, 1))) : lerpPose(Q('land'), Q('stance'), Math.min(1, W(t / 3))); }
      case 'dash': { // push, skim, catch. Some arts have a second beat
        const f = this.dashDir > 0, A = Q(f ? 'dash' : 'backdash'), B = own(f ? 'dash2' : 'backdash2'), s = Q('stance'); if (t < 4) return lerpPose(s, A, Ease.out(t / 4));
        if (B) return lerpPose(A, B, sm3(clamp((t - 5) / (f ? 7 : 9), 0, 1))); return lerpPose(A, s, .85 * Ease.inOut(clamp((t - (f ? 9 : 11)) / 8, 0, 1)));
      }
      case 'hit': { // snap to the reaction, then sag back toward the stance as the stun runs out
        if (this.crumpled) { const p = sampleKeys([[0, Q('hitGut')], [5, Q('hitGut')], [16, Q('crumple')]], t); if (t > 16) p.lean += 2 * Math.sin((t - 16) * .2); return p; }
        const p = this.crouching ? Q('hitCrouch') : Q(this.hitPose) || Q('hitHigh'); return lerpPose([].concat(p)[0], this.crouching ? Q('crouch') : Q('stance'), W(sm3(clamp(1 - this.stun / 11, 0, 1)) * .85));
      }
      case 'locked': return Q(this.hitPose) || Q('hitHigh');
      case 'block': return this.blockLow ? Q('cblock') : Q('block');
      case 'splat': return Q('splat');
      case 'juggle': {
        if (this.hitFrozen) return hitShape(this);
        if (this.spinT > 0) { const p = Object.assign({}, Q('spun')); p.rot = -70; p.twist = (40 - this.spinT) * 27; return p; }
        if (own('juggle') && !own('airUp')) { const p = Object.assign({}, Q('juggle')); if (p.tip || d.style === 'plush') p.rot = this.bounced ? 0 : -50 * sm3(clamp(t / 10, 0, 1)); return p; }
        if (this.opp && this.opp.state === 'throwing') return this.bounced ? Q('slap') : Q('airFall'); // thrown flat
        return this.bounced ? lerpPose(Q('slap'), Q('airFall'), .35 * sm3(clamp((2 - this.vy) / 5, 0, 1))) : lerpPose(Q('airUp'), Q('airFall'), sm3(clamp((this.vy + 7) / 11, 0, 1)));
      }
      case 'down': case 'ko': {
        const flat = own('down') ? Q('down') : lerpPose(Q('slap'), Q('down'), sm3(clamp(t / 7, 0, 1)));
        if (S !== 'ko' || own('down')) return flat; const k = sm3(clamp((t - 2) / 20, 0, 1)); return Object.assign({}, flat, { lk: -50 * k, ba: [flat.ba[0] + 20 * k, flat.ba[1] + 66 * k], hb: lerp(flat.hb, -.2, k), go: 1 - .5 * k }); // out cold: the head rolls over and the near arm falls across the belly
      }
      case 'getup': {
        const rise = own('getup') || Q('up3');
        if (this.roll) { const p = Object.assign({}, Q('tuck')); p.rot = -90 - 270 * sm3(clamp(t / 19, 0, 1)); return t < 17 ? p : lerpPose(Object.assign({}, rise, { rot: -360 }), Object.assign({}, Q('stance'), { rot: -360 }), sm3(clamp((t - 20) / 7, 0, 1))); }
        if (own('down') && !own('up1')) return lerpPose(lerpPose(Q('down'), rise, Ease.out(clamp(t / 12, 0, 1))), Q('stance'), sm3(clamp((t - 11) / 9, 0, 1)));
        return sampleKeys([[0, Q('down')], [6, Q('up1')], [12, Q('up2')], [16, rise], [20, Q('stance')]], t);
      }
      case 'win': return seqPose(d, 'win', t) || d.winPose || Q('win');
      case 'lose': case 'timeout': return seqPose(d, 'lose', t) || Q('lose');
      case 'throwing': {
        const gr = this.grab; if (!gr) return Q('stance'); const g = gr.t, two = n => [].concat(Q(n)), end = Q('stance');
        if (gr.cmd) return g < 26 ? lerpPose(two('grab')[1] || Q('lift'), Q('lift'), sm3(clamp(g / 13, 0, 1))) : g < 40 ? lerpPose(Q('lift'), two('slam').pop(), Ease.in(clamp((g - 26) / 5, 0, 1))) : lerpPose(two('slam').pop(), end, sm3(clamp((g - 42) / 12, 0, 1)));
        const th = gr.back ? Q('throwSwing') : two('straight')[1]; return g < 15 ? two('grab')[1] : g < gr.dur ? lerpPose(two('grab')[1], th, sm3(clamp((g - 15) / 15, 0, 1))) : lerpPose(th, end, sm3(clamp((g - gr.dur - 2) / 12, 0, 1)));
      }
      case 'thrown': { const p = Object.assign({}, Q('hitHigh')); p.rot = this.throwRot || 0; p.fit = 0; return p; }
      case 'superlock': {
        const lt = this.lock ? this.lock.t : 0, q = seqKeys(d, 'lock'); if (q) return sampleKeys(q, lt);
        const ph = Math.floor(lt / 6) % 3, A = Q(ph === 0 ? 'flurryA' : ph === 1 ? 'flurryB' : 'flurryC'), w = own('flurryW'); return w ? lerpPose(A, w, Math.sin(Math.PI * (lt % 6) / 6)) : A;
      }
      case 'attack': return this.attackPose();
    }
    return idlePose(frame, d);
  }
  // Every strike: load, whip to full reach ON the first active frame, punch through, bring it home, settle. How long each part takes is the art's own (TIMING)
  attackPose() {
    const m = this.move, d = this.def, Q = n => poseOf(d, n); if (!m) return Q('stance');
    let A = Q(m.anim); if (!A || !Array.isArray(A)) A = [Q(m.anim + '0') || Q('stance'), A || Q('stance')];
    const K = A[1], T = TIMING[d.style] || TIMING.other, mt = this.mt, { su, ac, rc } = m, i = m.light ? 0 : 1, base = m.crouch ? Q('crouch') : m.air ? Q('jump') : Q('stance'), from = m.super ? Q('superPose') : A.from ? Q(A.from) : m.key === 'wake' ? Q('down') : base;
    const io = x => sm3(clamp(x, 0, 1)), out = p => { if (!POSE_SMOOTH) return p; if (this.chargeN && mt <= su) p = Object.assign({}, p, { dx: (p.dx || 0) - Math.min(6, this.chargeN * .1) }); return p; };
    if (A.tr) return out(trackPose(A, base, mt, su, ac, rc, from === base ? null : from));
    const end = su + 1 - (K.early || 0), whip = Math.max(1, Math.min(K.whip || T.whip[i], end * .45)), wind = Math.max(1, end - whip), kick = Math.max(K.fl[0], K.bl[0]) >= 66 && !m.crouch, leg = K.fl[0] >= K.bl[0] ? 'fl' : 'bl', sup = leg === 'fl' ? 'bl' : 'fl';
    const C = m.light || m.special || A[2] ? K : pushOn(A[0], K, 1.1), F = A[2] || followOf(A[0], K, base, kick), active = su + ac; let p;
    if (mt < end) {
      if (mt <= wind) { // load: most of the way at once, then a slow creep so it never stands still
        const k = mt / wind; p = lerpPose(from, A[0], m.super ? io(k) : Ease.out(Math.min(1, k * T.in))); if (i && !m.super) p = pushOn(from, p, 1 + T.creep * k);
        if (kick && !m.air) { const a = 7 * Math.sin(Math.PI * clamp(k / .45, 0, 1)); p[sup] = add2(p[sup], a, -a); } // the standing leg sinks before the knee comes up
        for (const q of LEADS) p[q] += (K[q] - A[0][q]) * .45 * io((k - .55) / .45);                                // hips begin the turn while the knee or fist still hangs back
      } else {
        const k = (mt - wind) / whip; p = chainPose(A[0], C, k, kick ? leg : null); for (const q of LEADS) p[q] = lerp(A[0][q], K[q], .45 + .55 * Math.min(1, k * 1.3)); for (const q of ['wl', 'wr']) p[q] = lerp(A[0][q], K[q], k * k * k);
      }
      if (m.drag && mt <= wind) { const w = walkPose(mt * 1.55, 1, 1, d); p = Object.assign({}, p, { fl: w.fl, bl: w.bl, sd: w.sd, ul: w.ul, ur: w.ur }); } // walks into the grab under open arms
    } else if (m.kind === 'spin' && mt <= active && !K.turn) { // one full turn for each hit: the leg is out when it lands, folded while his back is turned
      const c = ((mt - su - 1) % m.rehit) / m.rehit; p = lerpPose(K, A[0], .8 * Math.sin(Math.PI * c)); p.twist = -360 * c;
    } else if (m.kind === 'rise') { p = this.vy > 0 ? lerpPose(K, Q('jump'), io(this.vy / 8)) : Object.assign({}, K); if (T.riseSpin) p.twist -= Math.min(720, 24 * (mt - su)); }
    else if (m.kind === 'dive') p = Object.assign({}, K);
    else if (mt <= active) p = lerpPose(C, F, T.drive * (mt - su - 1) / Math.max(1, ac));
    else if (m.air) p = lerpPose(C, F, T.drive + (A[2] ? 1 - T.drive : .5) * io((mt - active) / 9)); // stays until he lands
    else {
      const k = clamp((mt - active) / Math.max(1, rc), 0, 1), h = T.hold[i], r = Math.max(h + .05, T.mid[i] + (kick && !A[2] ? .06 : 0)), d0 = T.drive * (ac - 1) / Math.max(1, ac);
      if (k < r) p = lerpPose(C, F, d0 + (1 - d0) * Ease.out(clamp((k - h) / (r - h), 0, 1))); else { const s = (k - r) / (T.end - r); p = lerpPose(F, base, s >= 1 && T.settle ? 1 + T.settle * Math.sin(Math.PI * clamp((k - T.end) / (1 - T.end), 0, 1)) : io(s)); }
      if (kick && k > .68 && k < 1) { const a = 7 * Math.sin(Math.PI * (k - .68) / .32); p.fl = add2(p.fl, a, -a); p.bl = add2(p.bl, a, -a); } // both legs take the landing
      if (K.flip) p.rot = lerp(K.rot, K.flip, Ease.out(Math.min(1, k / .72))); // carry the somersault all the way round
      if (K.spinEnd) p.twist = lerp(K.twist, K.spinEnd, io(k / .8));
    }
    const turn = 360 * Math.trunc((K.turn == null ? m.anim === 'roundhouse' && !K.spinEnd ? -360 : 0 : K.turn) / 360), past = (ac + rc * .6) || 1; // whole turns only, or he would face the wrong way from the first frame
    if (turn && !m.air) p.twist += mt < end ? turn * (1 - Math.pow(mt / end, K.turnK || 1.6)) : K.flip ? 0 : -Math.sign(turn) * -25 * Math.sin(Math.PI * clamp((mt - end) / past, 0, 1)); // fastest at contact, then carries a little past
    else if (turn && mt < end) p.twist += turn * (1 - mt / end);
    if (K.spinAt != null && mt < end) p.twist = mt <= su * K.spinAt ? p.twist : lerp(A[0].twist, K.twist, Ease.in(clamp((mt - su * K.spinAt) / Math.max(1, su * (1 - K.spinAt) - 2), 0, 1)));
    if (K.arc) { const [H, lead, n] = K.arc, u = clamp((mt - su + lead) / n, 0, 1); p.dy = (p.dy || 0) - H * 4 * u * (1 - u); } // a real hop
    return out(p);
  }
  armorHit(m) { return (m.armed || 0) >= 1; }
  // white for the first moments of a hit only, not for the whole freeze
  get flashNow() { return this.hitstop > 0 && this.shakeT > 0 ? Math.max(0, 2 - Math.floor((this.shakeT - this.hitstop) / 2)) : this.flash > 2 ? 0 : this.flash; }
  exprNow() {
    const S = this.state;
    if (S === 'ko' || (this.koed)) return 'ko';
    if (S === 'hit' || S === 'juggle' || S === 'down' || S === 'thrown' || S === 'locked' || S === 'splat' || S === 'lose' || S === 'timeout') return 'hurt';
    if (S === 'win') return 'happy';
    if (S === 'block' || this.guarding) return 'strain';
    if (S === 'attack' || S === 'throwing' || S === 'superlock' || S === 'dash' || S === 'run') return 'angry';
    return 'normal';
  }
}

// ---------- damage rules ----------
function gainMeter(f, n) { f.meter = Math.min(100, f.meter + n * f.mods.meter); }
function damageMul(g, att, def, mv) {
  const m = att.mods; let mul = m.dmg * def.mods.taken * (mv.super ? m.sup * m.special : mv.special ? m.special : m.normal * (mv.air ? m.air : 1)), crit = false;
  if (att.oc) mul *= 1.1; if (att.wild) mul *= 1 + att.wild * .05;
  if (m.low && att.hp < att.maxHp / 3) mul *= 1 + m.low;
  if (att.firstHit) { att.firstHit = false; mul *= 3; crit = true; } else if (m.crit && g.rng.chance(m.crit)) { mul *= 2; crit = true; } // Gauntlet upgrades only
  return { mul, crit };
}
// grey health: damage that can be won back by landing hits
function addGrey(f, n) { f.grey = Math.min(f.maxHp - f.hp, f.grey + n); }
// everything that reacts to damage: winning back grey health, life steal, thorns, burning
function afterDamage(g, att, def, dmg, mv) {
  def.grey = Math.min(def.grey, def.maxHp - def.hp);
  if (att.grey > 0 && att.hp > 0) { const h = Math.min(att.grey, dmg * .5); att.grey -= h; att.hp = Math.min(att.maxHp, att.hp + h); }
  if (att.mods.steal && att.hp > 0) att.hp = Math.min(att.maxHp, att.hp + dmg * att.mods.steal);
  if (def.mods.thorns && att.hp > 1) { const d = Math.min(att.hp - 1, Math.round(dmg * def.mods.thorns)); if (d > 0) { att.hp -= d; g.number(att, d, 'burn'); } }
  if (att.mods.burn && mv && mv.special) { def.burnT = 120; def.burnN = att.mods.burn; }
}
// the arc a fist or foot travels between wind-up and contact
function swooshPart(f, m) {
  let A = poseOf(f.def, m.anim); if (!Array.isArray(A)) A = [poseOf(f.def, 'stance'), A];
  const a = limbTips(f.def, A[0]), b = limbTips(f.def, A[1]);
  let i = 0; for (let j = 1; j < 4; j++) if (Math.hypot(b[j].x - a[j].x, b[j].y - a[j].y) + b[j].x * .6 > Math.hypot(b[i].x - a[i].x, b[i].y - a[i].y) + b[i].x * .6) i = j;
  return { type: 'swoosh', f, a: a[i], b: b[i], face: f.facing, x: 0, y: 0, life: m.light ? 9 : 13, w: (m.light ? 11 : 21) * f.s, col: f.def.color };
}

// ---------- combat resolution (called by the fight scene) ----------
const UNHITTABLE = { thrown: 1, ko: 1, down: 1, getup: 1 };
function hittable(def) { return !(def.inv > 0 || UNHITTABLE[def.state] || def.koed || def.state === 'juggle' && def.jug >= JUG_MAX || def.state === 'splat' && def.wallN >= 3); }
function dodges(def, mv) { // posture and footwork beat whole classes of attack
  const m = def.move, a = def.state === 'attack' && m;
  if (def.state === 'slip' && def.t >= 3 && def.t <= 17 && !mv.home) return true;
  if (mv.lv === 'high' && (def.low || a && m.hc && def.mt >= m.hc[0] && def.mt <= m.hc[1])) return true;
  return mv.lv === 'low' && a && m.lc && def.mt >= m.lc[0] && def.mt <= m.lc[1];
}
function resolveCombat(g) {
  const [a, b] = g.fighters, results = [];
  for (const [att, def] of [[a, b], [b, a]]) {
    const hb = att.hitbox(), mv = att.move;
    if (!hb || !hittable(def) || dodges(def, mv)) continue;
    if (def.hurtboxes(mv.lv).some(h => rectsHit(hb, h))) results.push([att, def, hb, mv]);
  }
  for (const [att, def, hb, mv] of results) applyHit(g, att, def, mv, hb, null);
  for (const p of g.projs) {
    if (!p.active || p.rehit > 0) continue;
    const box = p.box();
    if (!p.beam && !p.isSuper) { // projectiles trade hit for hit
      for (const q of g.projs) {
        if (q === p || q.owner === p.owner || !q.active || q.beam) continue;
        if (rectsHit(box, q.box())) { p.hits--; q.hits -= q.isSuper ? 0 : 1; g.addPart({ type: 'burst', x: (p.x + q.x) / 2, y: (p.y + q.y) / 2, life: 14, col: '#fff', size: 50, rot: 0, k: 'hit', dir: 1, pw: 1, proj: 1 }); Sound.play('block'); if (p.hits <= 0) p.dead = true; if (q.hits <= 0) q.dead = true; }
      }
      if (p.dead) continue;
    }
    const def = p.owner.opp, mv = { dmg: p.dmg, hs: p.hs, bs: p.bs, hit: p.hit, push: p.push, chip: p.chip, lv: 'any', special: 1, proj: 1, launch: [3, -8], super: p.isSuper, home: p.isSuper, cancel: 0, kd: 0, last: 0, name: '' };
    if (!hittable(def) && !(p.isSuper && def.state === 'juggle' && def.jug < 90 && !(def.inv > 0) && !def.koed) || dodges(def, mv)) continue;
    if (def.hurtboxes('any').some(h => rectsHit(box, h))) {
      p.hits--; const final = p.hits <= 0; mv.kd = final && p.kdFinal; applyHit(g, p.owner, def, mv, box, p); p.rehit = p.interval;
      if (final) { p.dead = true; if (!p.beam) g.addPart({ type: 'flash', x: p.x, y: p.y, life: 12, col: p.col || '#fff', size: 60 }); }
    }
  }
  for (const p of g.projs) if (p.dead && !p.counted) { p.counted = true; if (!p.beam && p.type !== 'star' && p.type !== 'tsunami' && p.delay <= 0) p.owner.proj = Math.max(0, p.owner.proj - 1); }
  if (g.projs.some(p => p.dead)) g.projs = g.projs.filter(p => !p.dead);
}

function applyHit(g, att, def, mv, hb, proj) {
  const srcX = proj ? proj.x - (proj.vx || 0) * 10 : att.x;
  const hx = clamp(proj ? (proj.beam ? def.x - att.facing * 10 : proj.x) : (att.facing > 0 ? Math.min(hb.x + hb.w, def.x + 10) : Math.max(hb.x, def.x - 10)), def.x - 40, def.x + 40);
  const hy = clamp(hb.y + hb.h / 2, def.y - 190 * def.s, def.y - 20), awayDir = sign(def.x - (proj ? srcX : att.x)) || att.facing;
  if (!proj) { att.contact = true; att.hitCount++; att.rehit = mv.rehit || 99; }
  const left = proj ? 0 : Math.max(0, mv.su + mv.ac + mv.rc - att.mt), exact = !proj && !mv.air && mv.ob != null, D = def.move, special = !!mv.special, strike = !proj;
  const wall = () => { if (!proj && (def.x <= SIM.L + 2 || def.x >= SIM.R - 2)) att.pushV = -awayDir * (mv.push || 6) * 0.9; };
  // Low parry: down-forward just as a low comes in
  const dh = def.dirHist[def.dirHist.length - 1];
  if (strike && mv.lv === 'low' && (def.state === 'stand' || def.state === 'crouch') && (dh.d === 3 && g.frame - dh.f <= 8 && !def.inp.guard || def.inp.req === 'parry')) {
    def.inp.req = null; def.setState('stand'); def.stats.pguards++; gainMeter(def, 8); att.move = null; att.state = 'juggle'; att.t = 0; att.vx = awayDir * -1.6; att.vy = -9.5; att.jug = 3; att.combo = 1; att.bounced = false; att.airMove = false; att.y = GROUND - 1;
    g.hitstop(14, att, def); { const n = g.parts.length; g.parry(def, hx, hy, 'LOW PARRY'); tagFx(g, n, { k: 'parry', dir: awayDir, att }); } return;
  }
  // armour: take the hit, keep coming. Lows and throws go straight through
  const squish = def.state === 'attack' && D && D.squish && !def.stored && def.mt >= D.squish[0] && def.mt <= D.squish[1];
  if (strike && !mv.super && mv.lv !== 'low' && def.state === 'attack' && D && (squish || D.armor && !def.armorHit(D) && def.mt >= D.armor[0] && def.mt <= D.armor[1])) {
    const d = Math.min(def.hp - 1, Math.round(mv.dmg * (squish ? .5 : .8))); def.hp -= d; addGrey(def, Math.round(d * .7)); D.armed = (D.armed || 0) + 1; def.flash = 3; g.number(def, d, '');
    if (squish) { def.stored = mv.dmg; D.dmg += Math.round(mv.dmg * .8); def.mt = D.su - 5; }
    if (def.id === 'deepseek') { att.depthT = 300; }
    g.hitstop(10, att, def); g.addPart({ type: 'ring', x: hx, y: hy, life: 16, col: def.def.color, size: 60 }); g.addPart({ type: 'text', x: def.x, y: def.y - 225, text: squish ? 'SQUISH' : 'ARMOUR', col: def.def.color, life: 36, size: 24 }); Sound.armour(att, def, mv, hx, squish); return;
  }
  const bl = def.state === 'juggle' || def.state === 'locked' || def.state === 'splat' ? 0 : def.blocks(mv.lv, srcX);
  const perfect = bl && !mv.super && (def.inp.guard && g.frame - def.pgOpen <= 4 + def.mods.pgWin || !def.human && def.pgChance > 0 && g.rng.chance(def.pgChance));
  if (bl) {
    def.state = 'block'; def.t = 0; def.blockLow = mv.lv === 'low' || def.inp.dir <= 3 && bl === 1; def.move = null; def.vx = 0; def.crouching = def.blockLow;
    if (perfect) { // no damage, and the defender moves first by enough for a jab
      def.stun = 2; def.pushV = 0; def.stats.pguards++; gainMeter(def, 14); if (def.mods.pgWin) def.hp = Math.min(def.maxHp, def.hp + def.maxHp * .04);
      if (!proj) { if (!att.isAir) mv.rc = Math.max(mv.rc, att.mt + 13 - mv.su - mv.ac); else mv.landRec = 14; att.contact = false; att.pushV = -awayDir * 3; }
      g.hitstop(13, att, def); { const n = g.parts.length; g.parry(def, hx, hy, 'PERFECT GUARD'); tagFx(g, n, { k: 'parry', dir: awayDir, att, proj }); } g.frameData(att, mv, -11, 'blocked'); return;
    }
    const ob = exact ? mv.ob : 0; def.stun = exact ? Math.max(1, left + ob) : mv.bs || 14; def.pushV = awayDir * (mv.push || 6) * 1.1;
    let chip = special ? Math.round(mv.dmg * (mv.chip || 0.25)) : att.oc ? Math.round(mv.dmg * .15) : 0; if (bl === 2) chip += Math.round(mv.dmg * .3);
    if (chip) { const d = mv.super ? Math.min(def.hp, chip) : Math.min(def.hp - 1, chip); if (d > 0) { def.hp -= d; if (!mv.super) addGrey(def, d); } }
    g.hitstop(Math.round((mv.hit || 8) * 0.7), att, def); g.addPart({ type: 'ring', x: hx, y: hy, life: 12, col: bl === 2 || chip ? '#FFB060' : '#8FC8FF', size: 26, k: 'block', dir: awayDir, pw: (mv.hit || 8) >= 12 ? 2 : 1, att, proj });
    Sound.block(att, def, mv, hx, bl === 2); gainMeter(att, 3); gainMeter(def, 2); wall(); g.frameData(att, mv, def.stun - left, 'blocked');
    if (def.hp <= 0) { def.koed = true; def.state = 'juggle'; def.vx = awayDir * 4; def.vy = -8; att.lastSuper = !!mv.super; g.onKO(att, def); }
    return;
  }
  // ---- clean hit
  const wasAir = def.isAir || def.state === 'splat', was = def.state, atk = was === 'attack' && D && def.combo === 0;
  const counter = strike && atk && def.mt <= D.su, punish = atk && !counter && def.mt > D.su + D.ac || was === 'land' && def.landRec > 0 && def.combo === 0;
  def.combo++; att.stats.maxCombo = Math.max(att.stats.maxCombo, def.combo);
  const s0 = SCALING[Math.min(def.combo, 10)], scale = Math.max(mv.super ? .4 : 0, 1 - (1 - s0) * att.mods.falloff / .1), dm = damageMul(g, att, def, mv);
  const dmg = Math.max(1, Math.round((mv.rush ? Math.round(mv.dmg * .1) : mv.dmg) * scale * (counter ? 1.2 : punish ? 1.1 : 1) * dm.mul));
  def.hp = Math.max(0, def.hp - dmg); att.lastSuper = !!mv.super; if (def.combo >= 4 && !mv.super) addGrey(def, Math.round(dmg * .3));
  g.number(def, dmg, dm.crit ? 'crit' : (mv.hit || 8) >= 12 || special ? 'big' : ''); afterDamage(g, att, def, dmg, mv);
  att.stats.dmg += dmg; att.stats.hits++; gainMeter(att, mv.super ? 0 : special ? 5 : 4); gainMeter(def, 3);
  if (att.id === 'gemini' && strike && !special && !mv.flare) { const limb = /kick|knee|sweep|short|roundhouse|hop/.test(mv.anim) ? 'k' : 'p'; if (att.lastLimb !== limb && att.heat < 3) { att.heat++; Sound.play('tick'); } att.lastLimb = limb; }
  if (mv.drag) def.depthT = 300;
  def.flash = 3; def.move = null; def.airMove = false; def.alpha = 1; def.lock = null; def.vx = 0; def.grab = null; def.stored = 0;
  const heavy = (mv.hit || 8) >= 12 || special, big = (mv.hit || 8) >= 15 || mv.super, hit = (mv.hit || 8) + (counter && heavy ? 5 : 0);
  g.hitstop(hit, att, def); def.shakeT = hit;
  const col = special ? (att.def.specials.super.fx || att.def.color) : heavy ? '#FFD34D' : '#FFFFFF';
  { const n = g.parts.length, pw = big ? 3 : heavy ? 2 : 1; g.impactFx(hx, hy, awayDir, pw, col); tagFx(g, n, { k: counter ? 'counter' : punish ? 'punish' : special ? 'special' : 'hit', dir: awayDir, pw, att, who: def.id, proj, col: special ? col : '' }); } Sound.hit(att, def, mv, big ? 3 : heavy ? 2 : 1, hx, hy, counter, punish); if (heavy || def.combo === 1) Sound.pain(def.id, big ? 2 : 1);
  if (counter) { g.addPart({ type: 'text', x: def.x, y: def.y - 225, text: 'COUNTER', col: '#FF5A3C', life: 45, size: 30 }); if (heavy) g.impactFrame(hx, hy, att.def.color); }
  else if (punish) { att.stats.punishes++; g.addPart({ type: 'text', x: def.x, y: def.y - 225, text: 'PUNISH', col: '#FFD02E', life: 45, size: 28 }); }
  g.shake = Math.max(g.shake, big ? 13 : heavy ? 8 : 2.5); g.comboShow(att, def.combo);
  if (mv.rush && def.hp > 0) { // rush super: lock into the cinematic flurry
    att.state = 'superlock'; att.t = 0; att.vx = 0; att.lock = { t: 0, n: 0, dmg: Math.round(mv.dmg * Math.max(.4, scale)) - dmg }; def.state = 'locked'; def.t = 0; def.vx = 0; def.pushV = 0; def.y = GROUND; return;
  }
  if (was === 'splat') { // three hits against the wall, then they slide to the floor
    def.wallN++; def.t = 0; def.hitPose = 'hitHigh';
    if (def.wallN >= 3 || mv.kd || def.hp <= 0) { def.state = 'juggle'; def.vx = -awayDir * .6; def.vy = -3.5; def.jug = 99; def.bounced = true; } else def.state = 'splat';
  } else if (wasAir || def.hp <= 0) {
    def.state = 'juggle'; def.t = 0; def.jug++; def.y = Math.min(def.y, GROUND - 1); def.bounced = false; def.vx = awayDir * (heavy ? 3.2 : 2.3); def.vy = -Math.max(3, 8.2 - .5 * def.jug);
    if (mv.spin && !def.spun) { def.spun = true; def.spinT = 40; def.vy = -9.6; def.vx = awayDir * 3; Sound.play('rise'); } // once per combo
    else if (mv.wall) { def.vx = awayDir * (mv.launch ? mv.launch[0] : 8); def.vy = -6; def.wallable = true; def.jug += 3; } else if (mv.kd && !mv.starter) def.jug += 2;
    if (def.hp <= 0) { def.vy = Math.min(def.vy, -8); def.vx = awayDir * 5; }
  } else if (mv.kd || mv.kdLast && att.hitCount >= (mv.hits || 1) || def.crumpled || counter && mv.ch === 'launch') {
    const L = counter && mv.ch === 'launch' ? [1.9, -12.5] : mv.kd || mv.kdLast ? mv.launch || [3, -7] : [1.6, -8];
    def.state = 'juggle'; def.t = 0; def.y = GROUND - 1; def.bounced = false; def.vx = awayDir * Math.abs(L[0]); def.vy = L[1]; def.wallable = !!mv.wall; def.jug = L[1] < -11 ? 0 : 4; if (L[1] < -11) { att.stats.launches++; def.jug = 0; }
    if (mv.spin) def.spinT = 24;
  } else {
    const ohv = counter && mv.ch === 'crumple' ? 30 : (exact ? mv.oh : 0) + (counter ? 6 : 0) + (mv.key === 'sHP' && att.wild === 3 ? 3 : 0);
    def.state = 'hit'; def.t = 0; def.crumpled = counter && mv.ch === 'crumple'; def.stun = exact ? Math.max(2, left + ohv) : (mv.hs || 15) + (counter ? 4 : 0);
    const H = (def.y - hy) / def.s; def.hitPose = mv.lv === 'low' ? 'hitLeg' : heavy ? (H > 118 ? 'hitHard' : 'hitGut') : H > 118 ? 'hitHigh' : 'hitLow'; def.pushV = awayDir * (mv.push || 6); wall();
  }
  g.frameData(att, mv, def.state === 'hit' ? def.stun - left : null, counter ? 'counter' : punish ? 'punish' : 'hit');
  if (def.hp <= 0) { def.koed = true; g.onKO(att, def); }
}

// fetch a fighter's model and the arena they will be seen in ahead of time
function preloadFighter(def, stage = def.stage) { G3.preload([(def.base || def).id]).catch(() => {}); G3.stage(stage); }
