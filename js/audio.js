'use strict';
// ---------- Sound: effects from the bank (sfxbank.js), synthesized music, recorded announcer and shouts ----------
// Signal path: every sound has its own gain and place left to right, then goes to one of four buses (sfx, voice, music, air).
// Music and air pass two ducks in a row: one for speech, one for big hits. A soft clipper at the very end catches what is left.
const Sound = (() => {
  // N holds everything that belongs to one audio graph, so the same code can also render a mix offline (bounce)
  let ac = null, N = null, skew = 0, offline = false, noiseBuf = null, scene = null;
  const hasWindow = typeof window !== 'undefined', log = [], bank = {};
  const now = () => ac.currentTime + skew, live = () => !!ac && (offline || ac.state === 'running'), dB = v => Math.pow(10, v / 20);

  function graph(c) {
    const n = { act: [], when: {}, take: {}, said: {}, eff: {}, cry: {}, fell: new WeakMap(), vox: { db: 0, end: 0 }, hit: { db: 0, end: 0 }, bed: [], stage: null, cheered: { t: -9, k: 0 }, speak: null };
    const G = (v, to) => { const g = c.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
    const F = (type, f, to, gain, q) => { const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; if (gain != null) b.gain.value = gain; if (q) b.Q.value = q; b.connect(to); return b; };
    const shape = (fn, to, len) => { const s = c.createWaveShaper(), u = new Float32Array(len); for (let i = 0; i < len; i++) u[i] = fn(i / (len - 1) * 2 - 1); s.curve = u; s.connect(to); return s; };
    // clean up to .7, then bends smoothly and can never pass .98
    const clip = shape(v => { const x = v * 2, a = Math.abs(x); return a < .7 ? x : Math.sign(x) * (.7 + .28 * Math.tanh((a - .7) / .28)); }, c.destination, 2049); // no oversampling: its filter rings past the ceiling (measured 1.07)
    const P = (v, to) => { if (!c.createStereoPanner) return G(1, to); const p = c.createStereoPanner(); p.pan.value = v; p.connect(to); return p; };
    n.master = G(.95, G(.5, clip)); n.strips = new Map();
    n.wet = G(.15, n.master); n.rin = G(1);
    n.sfxBus = G(1, n.master); n.sfxSend = G(1, n.rin);
    n.musBus = G(1, n.master); n.hitM = G(1, n.musBus); n.voxM = G(1, n.hitM); n.musLP = F('lowpass', 18000, n.voxM); n.mus = F('peaking', 210, F('highshelf', 900, n.musLP, 8), -5, .6); // less mud, more top: a phone speaker plays nothing under 400 Hz
    n.airBus = G(1, n.master); n.hitA = G(1, n.airBus); n.voxA = G(1, n.hitA); n.hush = G(1, n.voxA); n.air = G(1, n.hush); n.crowdLP = F('lowpass', 18000, n.hush); n.crowd = G(1, n.crowdLP);
    n.voxC = G(1, n.airBus); n.roarLP = F('lowpass', 18000, n.voxC); n.roar = G(1, n.roarLP); // a cheer belongs to the blow, so blows do not push it down
    // the announcer: rumble out, chest and presence up, levelled, with a little distortion for the air his recordings lack and one slap-back
    n.voiceBus = G(1, n.master); n.voiceSend = G(1, n.rin);
    const trim = G(1.08, n.voiceBus), vs = G(.35, n.voiceSend), slap = c.createDelay(.2); trim.connect(vs); slap.delayTime.value = .095; trim.connect(slap); slap.connect(G(.16, n.voiceBus));
    const comp = c.createDynamicsCompressor(); comp.threshold.value = -20; comp.ratio.value = 4; comp.knee.value = 8; comp.attack.value = .004; comp.release.value = .18; comp.connect(trim);
    const pres = F('peaking', 2800, comp, 3, .8); pres.connect(F('bandpass', 3500, shape(x => Math.tanh(4 * x), F('highpass', 6000, G(.12, n.voiceBus)), 257), null, .7));
    n.say = F('highpass', 80, F('lowshelf', 180, pres, 4));
    n.echo = c.createDelay(1); const fb = G(.34, n.echo); n.echo.connect(fb); n.echo.connect(G(.34, P(.5, n.mus)));
    // the music is wide: two guitars, the two voices of the lead and the arpeggio against its echo sit left and right. The middle stays free for the blows
    n.musL = P(-.45, n.mus); n.musR = P(.45, n.mus);
    n.gtr = [-.75, .75].map(v => F('highpass', 110, shape(x => Math.tanh(x * 3.2), F('peaking', 1900, F('lowpass', 4200, G(.34, P(v, n.mus))), 6, .8), 257)));
    return n;
  }
  function init() {
    if (!hasWindow) return;
    if (ac) { if (ac.state !== 'running' && !document.hidden) ac.resume().catch(() => {}); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {
      ac = new AC({ latencyHint: 'interactive' });
      const len = ac.sampleRate * 2; noiseBuf = ac.createBuffer(2, len, ac.sampleRate);
      for (let k = 0; k < 2; k++) { const d = noiseBuf.getChannelData(k); for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1; }
      N = graph(ac); room('menu'); applyVolume();
      if (ac.state !== 'running') ac.resume().catch(() => {});
      if (pendingSong) { const s = pendingSong; pendingSong = null; playMusic(s); }
      fillBank();
    } catch (e) { ac = null; }
  }
  function applyVolume() {
    if (!ac) return; const s = Settings.sfx;
    N.sfxBus.gain.value = N.sfxSend.gain.value = N.airBus.gain.value = N.voiceBus.gain.value = N.voiceSend.gain.value = s;
    N.musBus.gain.value = Settings.music * LEVEL.music;
  }
  const LEVEL = { music: .55, murmur: .05, step: 1.6, wet: 3.3 }; // set from offline renders, see tests

  // ---------- filling the bank ----------
  // A worker computes the sounds once, in about a second, and later the echo of each arena. Until a sound is there, play() uses the simple recipes below.
  let helper = null;
  function store(n, x) { const b = ac.createBuffer(1, x.length, SfxBank.R); b.getChannelData(0).set(x); (bank[n] = bank[n] || []).push(b); }
  function fillBank() {
    if (typeof SfxBank === 'undefined') return;
    const lite = typeof Render !== 'undefined' && !!Render.lite, jobs = SfxBank.jobs(lite); let got = 0, w = null, done = false;
    // no worker here: one sound at a time, and never during a fight
    const slowly = () => { if (w) { w.terminate(); w = helper = null; } const next = () => { if (Game.scene instanceof FightScene) { setTimeout(next, 400); return; } const q = jobs[got]; if (q) { got++; store(q[0], SfxBank.make(q[0], q[1])); setTimeout(next, 30); } else crowdClips().then(c => { const ks = Object.keys(SfxBank.CROWD), one = () => { if (Game.scene instanceof FightScene) { setTimeout(one, 400); return; } const k = ks.shift(); if (k) { store(k, SfxBank.CROWD[k](c)); setTimeout(one, 60); } }; if (c.length) one(); }); }; next(); };
    try {
      const url = URL.createObjectURL(new Blob(['const B = (' + sfxBankCore + ')(); onmessage = e => { const m = e.data; if (m.room) { const c = B.room(m.rt, m.sr, 5); postMessage({ room: m.room, c }, c.map(x => x.buffer)); } else if (m.jobs) { for (const [n, v] of m.jobs) { const x = B.make(n, v); postMessage({ n, x }, [x.buffer]); } postMessage({ end: 1 }); } else { for (const n in B.CROWD) { const x = B.CROWD[n](m.clips); postMessage({ n, x }, [x.buffer]); } postMessage({ end: 2 }); } };'], { type: 'text/javascript' }));
      w = new Worker(url); helper = w; w.onerror = e => { if (e.preventDefault) e.preventDefault(); helper = null; if (w && !done) slowly(); };
      w.onmessage = e => {
        const m = e.data; if (m.n) { store(m.n, m.x); got++; } if (m.room && m.room === N.room) echo(m.room, m.c);
        if (m.end === 1) { URL.revokeObjectURL(url); crowdClips().then(c => { if (!w) return; if (c.length) w.postMessage({ clips: c }); else done = true; }); }
        if (m.end === 2) done = true;
      };
      w.postMessage({ jobs });
    } catch (e) { slowly(); }
  }
  // the fighters' shouts, silence cut off, for the crowd
  function crowdClips() {
    if (typeof VOICE_DATA === 'undefined') return Promise.resolve([]);
    return Promise.all(Object.keys(VOICE_DATA).filter(k => /_[ep][12]$/.test(k)).map(k => clip(k).p.then(b => b && { id: k.slice(0, -3), kind: k.slice(-2), d: resample(b) }))).then(a => a.filter(Boolean));
  }
  function resample(b) {
    const d = b.getChannelData(0), s = Math.round(b.lead * b.sampleRate), k = b.sampleRate / SfxBank.R; if (k === 1) return d.slice(s);
    const o = new Float32Array(Math.floor((d.length - s - 1) / k)); for (let i = 0; i < o.length; i++) { const p = s + i * k, a = p | 0; o[i] = d[a] + (d[a + 1] - d[a]) * (p - a); } return o;
  }

  // ---------- simple recipes: music, menu notes, and hits while the bank is still empty ----------
  // a filter that only moves every 128 samples costs a fraction of one that moves on every sample, and sounds the same
  function sweep(p, a, b, t, dur) { p.value = a; if (!b) return; if (p.automationRate) try { p.automationRate = 'k-rate'; } catch (e) { /* fixed here */ } p.setValueAtTime(a, t); p.exponentialRampToValueAtTime(b, t + dur); }
  function tone(o) {
    if (!ac) return;
    const t = (o.at || now()) + (o.delay || 0), dur = o.dur || .1;
    const osc = ac.createOscillator(), g = ac.createGain();
    osc.type = o.type || 'square';
    osc.frequency.setValueAtTime(o.f || 440, t);
    if (o.f2) osc.frequency.exponentialRampToValueAtTime(Math.max(1, o.f2), t + (o.ft || dur));
    if (o.detune) osc.detune.value = o.detune;
    const v = Math.max(.0002, o.vol == null ? .2 : o.vol);
    g.gain.setValueAtTime(.0001, t);
    g.gain.exponentialRampToValueAtTime(v, t + (o.atk || .004));
    if (o.hold) g.gain.setValueAtTime(v, t + o.hold);
    g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    let node = osc;
    if (o.lp) { const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = o.q || .7; sweep(f.frequency, o.lp, o.lp2, t, dur); osc.connect(f); node = f; }
    node.connect(g); g.connect(o.bus || N.sfxBus); if (o.send) g.connect(o.send);
    osc.start(t); osc.stop(t + dur + .03);
  }
  function noise(o) {
    if (!ac) return;
    const t = (o.at || now()) + (o.delay || 0), dur = o.dur || .1;
    const src = ac.createBufferSource(); src.buffer = noiseBuf;
    const f = ac.createBiquadFilter(); f.type = o.ft || 'lowpass';
    sweep(f.frequency, o.f || 2000, o.f2, t, dur);
    f.Q.value = o.q || 1;
    const g = ac.createGain(), v = Math.max(.0002, o.vol == null ? .3 : o.vol);
    if (o.atk) { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + o.atk); } else g.gain.setValueAtTime(v, t);
    g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    src.connect(f); f.connect(g); g.connect(o.bus || N.sfxBus);
    src.start(t, Math.random() * .5); src.stop(t + dur + .03);
  }
  const thud = (v, f, d) => { noise({ dur: d, vol: v, f: 3600, f2: 400 }); tone({ type: 'sine', f, f2: 45, dur: d * 1.4, vol: v * .8 }); };
  const EARLY = { hitL: v => thud(v, 230, .08), hitM: v => thud(v, 190, .12), hitH: v => thud(v, 170, .2), hitX: v => thud(v, 150, .3), fall: v => thud(v * .6, 110, .14), wall: v => thud(v, 100, .3), blockL: v => noise({ dur: .07, vol: v, f: 1000, ft: 'bandpass' }), blockH: v => noise({ dur: .1, vol: v, f: 700, ft: 'bandpass' }), whH: v => noise({ dur: .2, vol: v, f: 900, f2: 300, ft: 'bandpass', atk: .06 }), ram: v => tone({ type: 'triangle', f: 880, dur: .045, vol: v }) };

  // ---------- one sound from the bank ----------
  // o: rate    x place in the arena, or pan -1..1    at delay    from start inside the sound    lp low-pass    send room    pri 0..3, who gives way when 24 are playing    as: lets one hit use a sound twice
  const wob = a => 1 + (Math.random() * 2 - 1) * (a || .04), panOf = x => scene && x != null ? clamp((x - scene.cx) * scene.zoom / 480, -1, 1) * .45 : 0;
  // filter, place left to right, bus and room send. Sounds at the same spot share them, so a blow makes two nodes per layer, not five
  function strip(src, g, o, send) {
    src.connect(g); const p = Math.round((o.pan != null ? o.pan : panOf(o.x)) * 20) / 20, key = p + '|' + (o.lp || 0) + '|' + send; let n = o.bus ? null : N.strips.get(key);
    if (!n) {
      const end = o.bus || N.sfxBus; if (ac.createStereoPanner) { n = ac.createStereoPanner(); n.pan.value = p; } else n = ac.createGain();
      n.connect(end); if (send) { const s = ac.createGain(); s.gain.value = send; n.connect(s); s.connect(N.sfxSend); }
      if (o.lp) { const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.lp; f.connect(n); n = f; }
      if (!o.bus) { if (N.strips.size > 90) N.strips.clear(); N.strips.set(key, n); }
    }
    g.connect(n);
  }
  const MID = Math.SQRT2; // a panner takes 3 dB off a sound in the centre; give it back
  function shot(name, vol, o = {}) {
    if (!live() || vol <= 0 || Settings.sfx <= 0) return null;
    const t = now() + (o.at || 0), key = name + (o.as || ''), takes = bank[name]; if (Math.abs(t - (N.when[key] == null ? -9 : N.when[key])) < .025) return null; N.when[key] = t;
    if (!takes) { if (EARLY[name] && !o.at) EARLY[name](vol * .6); return null; }
    const pri = o.pri || 0; if (!room4(pri)) return null;
    let k = Math.random() * takes.length | 0; if (k === N.take[name] && takes.length > 1) k = (k + 1 + (Math.random() * (takes.length - 1) | 0)) % takes.length; N.take[name] = k;
    const src = ac.createBufferSource(), g = ac.createGain(), rate = o.rate || 1, v = vol * (ac.createStereoPanner ? MID : 1); src.buffer = takes[k]; src.playbackRate.value = rate; g.gain.value = v;
    if (o.from > .03) { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .006); } // started in the middle: no click
    strip(src, g, o, o.send == null ? .3 : o.send);
    if (o.loop) { src.loop = true; src.loopStart = o.loop[0]; src.loopEnd = o.loop[1]; g.gain.setTargetAtTime(0, t + o.loop[2], .08); src.start(t, 0); src.stop(t + o.loop[2] + .5); } else src.start(t, o.from || 0);
    return keep(src, g, pri, t, name, vol, k, o.from || 0);
  }
  function keep(src, g, pri, t, name, vol, k, from) {
    const h = { src, g, pri, t, name, end: t + (src.loop ? 1.5 : (src.buffer.duration - (from || 0)) / src.playbackRate.value) }, n = N; n.act.push(h); src.onended = () => { const i = n.act.indexOf(h); if (i >= 0) n.act.splice(i, 1); g.disconnect(); };
    log.push({ name, t, vol, take: k, from: from || 0, offline }); if (log.length > 64) log.shift(); return h;
  }
  // 24 at once at most. The oldest of the least important makes room; if everything playing matters more, the new one is dropped
  function room4(pri) {
    if (N.act.length < 24) return true; const t = now(); N.act = N.act.filter(h => h.end > t); if (N.act.length < 24) return true; let w = null; for (const h of N.act) if (!w || h.pri < w.pri || h.pri === w.pri && h.t < w.t) w = h;
    if (w.pri > pri) return false; fade(w, .003); N.act.splice(N.act.indexOf(w), 1); return true;
  }
  function fade(h, tc) { if (!h) return; const t = now(); h.g.gain.setTargetAtTime(0, t, tc); try { h.src.stop(Math.max(t, h.t) + tc * 7); } catch (e) { /* already over */ } }

  // ---------- ducking ----------
  // a deeper duck that is still running is never cut short by a lighter one
  function dip(st, nodes, db, t, sec, tin, tout) {
    const end = t + sec; if (t < st.end && (db > st.db || db === st.db && end <= st.end)) return; st.db = db; st.end = end;
    for (const [n, k] of nodes) { const g = n.gain; g.cancelScheduledValues(t); g.setTargetAtTime(dB(db * k), t, tin); g.setTargetAtTime(1, end, tout); }
  }
  const voxDuck = (db, sec, t) => dip(N.vox, [[N.voxM, 1], [N.voxA, .7], [N.voxC, .35]], db, t || now(), sec, .03, .25);
  const hitDuck = (db, sec) => dip(N.hit, [[N.hitM, 1], [N.hitA, 1]], db, now(), sec, .006, .09);
  function duck(sec, to) { if (ac) voxDuck(to == null ? -7 : 20 * Math.log10(Math.max(.01, to)), sec || .5); }

  // ---------- who sounds how ----------
  // fist, foot, body, head: what strikes and what is struck [sound, level, rate, start inside the sound]    own: one more layer on every blow, power: on heavy blows and specials: the sparks he throws, a moment later, so they ring out of the blow (fifth number: delay)
  // step: shoes, srate and sk their pitch and weight, lp duller    move: cloth, armour and chains when he moves    arm: the wind-up of a big strike    idle: what he does while he only stands there, every few seconds    w: pitch of a falling body
  const WHO = {
    claude: { rate: 1, fist: ['leather', .35, 1.15], foot: ['slap', .35, 1], power: ['fire', .62, 1.2, .04, .04], body: ['cloth', .3, 1], head: ['slap', .24, .9], step: 'stepHard', lp: 1400, move: [['cloth', 1, 1]], arm: ['fire', .2, 1.1], w: 1 }, // leather wraps, embers
    gpt: { rate: 1.02, fist: ['plate', .3, 1.1], foot: ['plate', .3, .9], own: ['blockL', .5, .75], power: ['tech', .75, 1.05, 0, .05], body: ['plate', .24, 1.2], head: ['slap', .26, 1.1], step: 'stepHard', tick: 1.7, move: [['cloth', .8, 1.1], ['plate', .35, 1.8]], arm: ['tech', .22, 1], w: 1 }, // machine arms in armour
    gemini: { rate: 1, fist: ['slap', .35, 1], foot: ['plate', .28, 1.25], own: ['zap', .26, 1.15], power: ['zap', .62, .9, 0, .035], body: ['plate', .2, 1.35], head: ['slap', .28, 1.05], step: 'stepHard', srate: 1.12, sk: .9, lp: 3200, move: [['cloth', 1, 1.1]], arm: ['zap', .17, .9], idle: ['zap', .06, 1.3], w: 1.03 }, // star armour, lightning
    grok: { rate: .97, fist: ['slap', .35, .95], foot: ['leather', .45, .7], own: ['stepHard', .8, .6], power: ['wind', .68, 1.05, .05, .03], body: ['cloth', .36, .85], head: ['plate', .34, 1.7], step: 'stepHard', srate: .84, sk: 1.15, move: [['cloth', 1.3, .8]], arm: ['wind', .2, 1], w: .97 }, // heavy boots, a long coat, a hard helmet, wind
    deepseek: { rate: .84, fist: ['plate', .36, .66], foot: ['slap', .35, .65], own: ['chain', .3, .85], power: ['water', .62, .95, 0, .03], body: ['slap', .45, .6], head: ['slap', .4, .7], step: 'stepBare', srate: .68, sk: 1.8, move: [['chain', .8, .8], ['cloth', .6, .7]], arm: ['steam', .22, .9], idle: ['steam', .1, .8], w: .78 }, // steel gauntlets on chains, a wet hide, steam
    muse: { rate: 1.08, soft: 3200, fist: ['plush', .4, 1], foot: ['plush', .46, .92], body: ['plush', .5, 1], head: ['plush', .6, 1.12], step: 'stepSoft', move: [['cloth', .8, .62]], arm: ['cloth', .2, .6], w: 1 }, // no bones, no edges
  }, who = f => WHO[f.id] || WHO.claude, KICK = /kick|knee|sweep|short|hop|round|stomp/;
  // what fills a super, a rising strike and a projectile: [sound, level, rate, start inside the sound, delay]
  const ELEMENT = { claude: [['fire', .6, 1]], gemini: [['zap', .7, 1]], deepseek: [['water', .7, 1], ['steam', .4, 1, 0, .07]], gpt: [['tech', .6, 1], ['ram', .6, 1], ['ram', .6, 1, 0, .08], ['ram', .6, 1, 0, .16]], grok: [['wind', .8, 1, .04]], muse: [['plush', .7, 1]] };
  const element = (id, k, o) => { (ELEMENT[id] || []).forEach((e, i) => shot(e[0], e[1] * k, Object.assign({ rate: e[2] * wob(), from: e[3], pri: 2 }, o, { as: 'e' + i, at: (o && o.at || 0) + (e[4] || 0) }))); };
  const rustle = (f, v, i) => { for (const [n, k, r] of who(f).move) shot(n, v * k, { rate: r * wob(.08), x: f.x, as: i, lp: f.id === 'muse' ? 2400 : 0 }); };

  // a clean hit. pow 1 light, 2 heavy, 3 finisher
  function hit(att, def, mv, pow, x, y, counter, punish) {
    if (!live()) return; const A = who(att), D = who(def), toy = def.id === 'muse', kick = KICK.test(mv.anim || ''), some = mv.proj && !mv.kd; // one of several hits of a projectile
    const head = y != null && y < def.y - 140 * def.s, low = pow === 2 && mv.lv === 'low', core = some ? ['hitM', mv.hit >= 10 && !mv.super ? .8 : .6] : pow === 3 ? ['hitX', 1] : low ? ['hitM', .95] : pow === 2 ? ['hitH', .9] : (mv.hit || 8) >= 8 ? ['hitM', .7] : ['hitL', .5];
    const rate = A.rate * (low ? .84 : kick ? .9 : 1) * wob() * Math.pow(2, Math.min(def.combo || 0, 8) / 96), L = [], add = (e, k, r, as, o) => e && L.push([e[0], e[1] * k, Object.assign({ rate: e[2] * r, from: e[3], at: e[4], x, pri: 3, as }, o)]), E = (ELEMENT[att.id] || [])[0];
    // the chest and the belly sound duller and deeper than the head
    add([core[0], core[1] * (toy ? .7 : A.soft ? .85 : 1), rate], 1, head ? 1.03 : .95, '', { lp: toy ? 1800 : A.soft && !mv.proj ? A.soft : head ? 0 : 6500 });
    if (mv.super && !some) { add(['drop', .35, 1], 1, 1); add(E, 1.1, wob(), 'e'); } else if (mv.super) { if (att.id === 'gemini') add(E, .55, 1.3 * wob(), 'e'); } // each falling star crackles; a beam and a wave have their own loop
    if (mv.proj && !mv.super) { if (att.id === 'gpt') add(['ram', .8, 1], 1, wob(), 'e'); add(E, att.id === 'gpt' ? .6 : 1, wob(), 'o'); } else if (!mv.proj) add(kick ? A.foot : A.fist, low ? 1.8 : 1.4, rate / A.rate);
    add(head ? D.head : D.body, head ? 1 : 1.5, wob(), 'b');
    if (!mv.proj) add((pow > 1 || mv.special) && A.power || A.own, 1 + .2 * (att.heat || 0), wob(), 'o');
    for (const [n, v, o] of L.slice(0, 4)) shot(n, v, o);
    if (counter) shot('counter', .6, { x, pri: 3 }); else if (punish) shot('counter', .35, { rate: 1.25, x, pri: 3 });
    if (core[0] === 'hitX') hitDuck(-7, .3); else if (core[0] === 'hitH') hitDuck(-4, .15); else if (core[0] === 'hitM') hitDuck(-1.5, .07);
    if (counter && pow > 1) ooh(.8);
  }
  function block(att, def, mv, x, pierce) {
    if (!live()) return; const A = who(att), D = who(def), kick = KICK.test(mv.anim || ''), hv = (mv.hit || 8) >= 12, s = kick ? A.foot : A.fist, toy = def.id === 'muse';
    shot(hv ? 'blockH' : 'blockL', hv ? .7 : .55, { rate: A.rate * (kick ? .9 : 1) * wob(), x, pri: 2, lp: toy ? 1800 : 0 });
    if (!mv.proj) shot(s[0], s[1] * .5, { rate: s[2] * wob(), x, pri: 2 }); else if (att.id === 'gpt' && !mv.super) shot('ram', .5, { rate: wob(), x, pri: 2 });
    if (toy) shot('plush', .4, { rate: wob(), x, pri: 2, as: 'b' }); else if (hv) shot(D.body[0], D.body[1] * .7, { rate: D.body[2] * wob(), x, pri: 2, as: 'b' }); if (pierce) shot('hitM', .4, { x, pri: 2 });
  }
  function armour(att, def, mv, x, squish) {
    if (!live()) return;
    if (squish) shot('plush', 1, { rate: .7, x, pri: 3 }); else shot('blockH', .8, { rate: .8, x, pri: 3 });
    shot('hitM', .5, { rate: who(att).rate * wob(), x, pri: 3, lp: squish ? 1800 : 0 }); hitDuck(-1.5, .07);
  }
  // a body hits the floor. blow: with the impact of a throw on top
  function fall(f, k, blow) {
    if (!live()) return; const D = who(f), x = f.x; N.fell.set(f, now());
    if (blow) { shot('hitH', blow, { rate: D.w, x, pri: 3 }); hitDuck(-4, .15); }
    if (f.id === 'muse') shot('plush', .9 * k, { rate: .9 * wob(), x, pri: 3, send: .4 }); shot('fall', (f.id === 'muse' ? .25 : .75) * k, { rate: D.w * wob(), x, pri: 3, send: .4 });
    rustle(f, .25);
  }
  function wall(f) { if (!live()) return; const x = f.x, toy = f.id === 'muse'; shot('wall', .95, { rate: wob(), x, pri: 3, send: .45 }); shot('hitH', toy ? .4 : .6, { rate: who(f).w * wob(), x, pri: 3, lp: toy ? 1800 : 0 }); if (toy) shot('plush', .8, { x, pri: 3 }); hitDuck(-7, .3); ooh(1); }
  function land(f) { if (!live()) return; tread(f, .3); tread(f, .3, .018); rustle(f, .15); if (f.id === 'deepseek') shot('fall', .25, { rate: .78 * wob(), x: f.x, pri: 1 }); }
  function tread(f, v, at) {
    const D = who(f), st = scene && scene.stageId, k = v * LEVEL.step * (D.sk || 1) * (st === 'runway' ? 1.1 : 1);
    shot(D.step, k, { rate: (D.srate || 1) * wob(.07), x: f.x, lp: D.lp, send: .15, at, as: at ? '2' : f.side });
    if (D.tick) shot('plate', k * .22, { rate: D.tick * wob(.06), x: f.x, send: .15, at, as: at ? 't2' : 't' + f.side }); // metal heel
    if (st === 'launchpad' || st === 'trench' || st === 'core') shot('glass', .05 * k / .1 * .5, { rate: .3 * wob(.07), x: f.x, send: .3, at, as: at ? 's2' : 's' + f.side }); // metal floor rings
  }

  // ---------- watching the fight ----------
  // Called once per simulated frame. It only reads the fight; what it remembers is kept here, never on a fighter.
  const seen = new WeakMap(), PEAK = { whL: .071, whH: .112, whK: .135 }, want = {}, BURST = /rise|spin|flash|dive|rushsuper/; // PEAK: where each whoosh is loudest
  const passed = (a, b, x) => b >= a ? a < x && b >= x : a < x || b >= x;
  // when the feet of each kind of walk in rig.js come down: cycle length in frames, then the two moments as a share of it
  function plants(def, run, back) {
    const W = def.walk || {}, n = walkCycle(def), S = def.stats, mode = W.mode || (W.suri ? 'suri' : W.waddle ? 'waddle' : W.arm ? 'arm' : W.step ? 'step' : ''), b = back ? .04 : 0;
    if (run) return [mode ? Math.max(8, Math.round(Math.PI * 10 / (W.rate || 1) / 2) * 2) : n, .23, .73];
    if (mode === 'box') { const s = W.swing || .4; return [n, s, (s + (W.lag || .46)) % 1]; } if (mode === 'arm') return [back ? n * S.walkF / S.walkB : n, .23 + b, .73 + b];
    return mode ? [n, .999, .5] : [n, .23 + b, .73 + b];
  }
  function watch(g) {
    if (!live() || Game.scene !== g) return; scene = g; if (N.stage !== g.stageId) arena(g);
    let m = seen.get(g); if (!m || m.round !== g.round) { m = { round: g.round, f: [{}, {}], ko: !!g.koInfo, phase: g.phase, freeze: g.freeze, heat: m ? m.heat : .1, n: 0, drip: now() + 4, idle: [now() + 2, now() + 4] }; seen.set(g, m); }
    const still = g.slow > 56, t = now(), lat = offline ? 0 : Math.min(.05, ac.outputLatency || ac.baseLatency || 0);
    for (let i = 0; i < 2; i++) {
      const f = g.fighters[i], q = m.f[i], S = f.state, mv = S === 'attack' ? f.move : null, x = f.x, came = S !== q.S || f.t < q.t && (S === 'dash' || S === 'slip'), busy = f.hitstop > 0 || g.freeze > 0;
      // the whoosh stops dead on contact, rings out on a miss and dies away when the swing is broken off
      const w = q.wh; if (w) { if (mv && mv.id === w.id && !f.hitCount) w.mt = f.mt; else { if (f.hitCount && (!mv || mv.id === w.id)) fade(w.h, .012); else if (w.mt <= w.su) fade(w.h, .03); q.wh = null; } }
      if (mv) {
        if (mv.id !== q.id || f.mt < q.mt) { const fresh = mv.id !== q.id; q.id = mv.id; q.wd = false; if (fresh) { q.cl = q.pl = q.vo = false; q.say = want[f.id] ? want[f.id] : 0; want[f.id] = 0; if (!mv.super && Math.random() > .6) q.say = 0; } }
        const left = mv.su + 1 - f.mt, soon = left / 60, grab = mv.kind === 'throw' || mv.cmdgrab, held = mv.charge && f.mt <= mv.su - 2;
        if (!q.wd && (mv.box || grab) && !busy && !held) { // start early enough that the swing is loudest on the first frame that can hit
          const hv = (mv.hit || 8) >= 12 && !grab, n = !hv ? 'whL' : KICK.test(mv.anim) ? 'whK' : 'whH', r = mv.kind === 'rise' ? 1.2 : 1, p = PEAK[n] / r;
          if (soon <= p + lat) { q.wd = true; const h = left > -2 ? shot(n, { whL: .22, whH: .3, whK: .34 }[n], { rate: r, x, pri: 1, send: .1, from: Math.max(0, (p + lat - soon) * r), as: i }) : null; if (h) q.wh = { h, id: mv.id, su: mv.su, mt: f.mt }; }
        }
        if (mv.kind === 'spin' && !busy && f.mt > mv.su + 4 && f.mt < mv.su + mv.ac - 3 && (f.mt - mv.su) % 10 === 5) shot('whH', .2, { rate: wob(.08), x, pri: 1, send: .1, from: .05, as: i });
        if (BURST.test(mv.kind) && f.mt === mv.su + 1 && !busy) element(f.id, mv.kind === 'rise' ? .6 : .45, { x });
        if (!q.cl && f.mt >= 2 && (mv.key === 'bHP' || mv.key === 'sig' || mv.super)) { q.cl = true; const a = who(f).arm; shot(a[0], a[1], { rate: a[2] * wob(), x, as: 'a' + i }); }
        if (!q.pl && !mv.light && !mv.air && mv.box && f.mt >= Math.round(mv.su * .6)) { q.pl = true; tread(f, .24); } // the foot that carries the blow
        if (!q.vo && (mv.super && q.say || !busy && !held && soon <= (q.say ? .07 : .034) + lat)) { q.vo = true; if (q.say) grunt(f.id, 'e', q.say, f); else if (left > -2) shot('breath', .16, { rate: f.id === 'deepseek' ? .75 : wob(.1), x, as: i }); }
      }
      q.mt = mv ? f.mt : 0;
      if (!still) {
        if (came && q.S) {
          if (S === 'air' && q.S === 'prejump') { rustle(f, .18, i); shot('whL', .15, { rate: .7, x, pri: 1, send: .1, as: i }); }
          else if (S === 'dash' || S === 'slip' || S === 'run') { rustle(f, .2, i); shot('whH', .18, { rate: .8 * wob(), x, pri: 1, send: .1, as: i }); tread(f, .2); }
          else if (S === 'getup') rustle(f, .2, i);
        }
        const run = S === 'run', walk = run || S === 'stand' && Math.abs(f.vx) > .5;
        if (walk && !busy && (g.phase === 'fight' || g.phase === 'ko')) { const [c, p0, p1] = plants(f.def, run, f.vx * f.facing < 0), ph = f.t * (run ? 1.7 : 1) % c / c; if (q.ph != null && !came && (passed(q.ph, ph, p0) || passed(q.ph, ph, p1))) tread(f, run ? .16 : .1); q.ph = ph; } else if (!walk) q.ph = null;
      }
      if (came && q.S && (S === 'down' || S === 'ko') && t - (N.fell.get(f) || -9) > .1) { shot('fall', .28, { rate: 1.15 * who(f).w, x, pri: 2, send: .4 }); if (!still) rustle(f, .2, i); } // comes to rest
      if (S === 'hit' && f.crumpled && f.t >= 14 && q.t < 14) shot('fall', .35, { rate: 1.3 * who(f).w, x, pri: 2 }); // knees
      if (f.combo >= 3 && !(q.combo >= 3)) q.hp0 = f.hp; if (f.combo > 0 && !q.combo) q.hp1 = q.hp; if (!f.combo && q.combo >= 3 && q.hp1 - f.hp > f.maxHp * .25) ooh(1);
      q.S = S; q.t = f.t; q.combo = f.combo; q.hp = f.hp;
    }
    if (g.freeze > 0 && m.freeze <= 0) cheer(.6, .72);
    if (g.koInfo && !m.ko) cheer(1, .35); else if (g.phase === 'roundEnd' && m.phase !== 'roundEnd' && g.endInfo && g.endInfo.winner) cheer(g.koInfo ? .9 : 1, .1);
    m.freeze = g.freeze; m.ko = !!g.koInfo; m.phase = g.phase;
    if (++m.n % 8 === 0) { // the murmur follows the fight
      const [a, b] = g.fighters, k = clamp(.1 + .1 * Math.max(a.combo, b.combo) + (Math.min(a.hp / a.maxHp, b.hp / b.maxHp) < .25 ? .35 : 0) + (g.freeze > 0 ? .3 : 0), 0, 1); m.heat += (k - m.heat) * (k > m.heat ? .2 : .04);
      if (!N.murmur && bank.murmur) murmur(); if (N.murmur) N.murmur.gain.setTargetAtTime(g.koInfo && g.koInfo.t < 21 ? 0 : LEVEL.murmur * (1 + 2.2 * m.heat), t, g.koInfo ? .02 : .25);
      g.fighters.forEach((f, i) => { const d = who(f).idle; if (d && t > m.idle[i] && f.state === 'stand' && !still) { m.idle[i] = t + 3.5 + Math.random() * 4; shot(d[0], d[1], { rate: d[2] * wob(.1), x: f.x, as: 'i' + i }); } });
      if (g.stageId === 'trench' && t > m.drip) { m.drip = t + 4 + Math.random() * 5; shot('water', .05, { rate: .5, pan: Math.random() * 1.4 - .7, send: .9 }); }
    }
  }

  // ---------- the arena: its room, its air and its crowd ----------
  // rt: seconds until low, middle and high sound has died away    wet: room level    air: noise [frequency, Q, level, wobble Hz, depth]    hum: [Hz, level]    crowd 0..1
  const ROOMS = {
    menu: { rt: [.9, .8, .5], wet: .14 },
    library: { rt: [1.5, 1.2, .6], wet: .2, air: [220, .5, .010], crowd: .35 }, city: { rt: [.7, .6, .4], wet: .14, air: [300, .5, .02], hum: [[110, .006]], crowd: .9 },
    observatory: { rt: [2.2, 1.7, .8], wet: .2, air: [500, .8, .01, .07, .5], crowd: .5 }, launchpad: { rt: [.5, .4, .25], wet: .08, air: [420, .5, .03, .13, .6], crowd: .5 }, runway: { rt: [.5, .4, .25], wet: .08, air: [420, .5, .03, .13, .6], crowd: .7 },
    plaza: { rt: [1, .8, .5], wet: .15, air: [350, .5, .012], crowd: 1 }, trench: { rt: [2.4, 1.3, .3], wet: .26, air: [130, .8, .04, .09, .5], crowd: .25, lp: 600 },
    paris: { rt: [.6, .5, .35], wet: .11, air: [900, .4, .008], crowd: .8 }, core: { rt: [2.8, 1.8, .9], wet: .24, air: [70, 2, .04], hum: [[55, .01], [55.4, .01]], crowd: 0 },
  };
  // the echo of a room is worked out in the helper, so a fight does not start with a stutter
  function room(id) {
    if (typeof SfxBank === 'undefined') return; const P = ROOMS[id] || ROOMS.menu, sr = ac.sampleRate, most = typeof Render !== 'undefined' && Render.lite ? 1 : typeof TOUCH !== 'undefined' && TOUCH ? 1.5 : 9, rt = P.rt.map(v => Math.min(v, most)); N.room = id;
    if (helper && !offline) helper.postMessage({ room: id, rt, sr }); else echo(id, SfxBank.room(rt, sr, 5));
  }
  function echo(id, c) {
    const ir = ac.createBuffer(2, c[0].length, ac.sampleRate), v = ac.createConvolver(); c.forEach((d, k) => ir.getChannelData(k).set(d)); v.buffer = ir; if (N.conv) { N.rin.disconnect(); N.conv.disconnect(); }
    N.conv = v; N.rin.connect(v); v.connect(N.wet); N.wet.gain.value = (ROOMS[id] || ROOMS.menu).wet * LEVEL.wet;
  }
  const seats = P => { N.crowd.gain.value = N.roar.gain.value = P.crowd || 0; N.crowdLP.frequency.value = N.roarLP.frequency.value = P.lp || 18000; };
  function arena(g) {
    if (!ac) return; scene = g; for (const f of g.fighters) for (const k of ['e1', 'e2', 'p1', 'p2']) if (hasClip(f.id + '_' + k)) clip(f.id + '_' + k); // ready before the first blow
    if (N.stage === g.stageId) return; quiet(); N.stage = g.stageId; room(g.stageId);
    const P = ROOMS[g.stageId] || ROOMS.menu, t = now(), on = (src, v) => { const e = ac.createGain(); e.gain.value = 0; e.gain.setTargetAtTime(v, t, .5); src.connect(e); e.connect(N.air); src.start(t); N.bed.push([src, e]); return e; };
    seats(P);
    if (P.air) {
      const [f, q, v, hz, depth] = P.air, src = ac.createBufferSource(), b = ac.createBiquadFilter(); src.buffer = noiseBuf; src.loop = true; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; src.connect(b);
      const e = ac.createGain(), lv = v * .6 / (.577 * Math.sqrt(Math.min(1, 1.57 * f / q / (ac.sampleRate / 2)))); e.gain.value = 0; e.gain.setTargetAtTime(lv, t, .5); b.connect(e); src.start(t); N.bed.push([src, e]);
      if (hz) { const s = ac.createGain(), o = ac.createOscillator(), d = ac.createGain(); s.gain.value = 1 - depth / 2; o.frequency.value = hz; d.gain.value = depth / 2; o.connect(d); d.connect(s.gain); e.connect(s); s.connect(N.air); o.start(t); N.bed.push([o, d]); } else e.connect(N.air);
    }
    for (const [f, v] of P.hum || []) { const o = ac.createOscillator(); o.frequency.value = f; on(o, v); }
    if (bank.murmur) murmur();
  }
  function murmur() { // the same loop from two places, half a turn apart: a crowd all round for the price of one
    const e = ac.createGain(), at = Math.random() * 2; e.gain.value = 0; e.connect(N.crowd); N.murmur = e;
    for (const p of [-.8, .8]) { const src = ac.createBufferSource(); src.buffer = bank.murmur[0]; src.loop = true; if (ac.createStereoPanner) { const q = ac.createStereoPanner(); q.pan.value = p; src.connect(q); q.connect(e); } else src.connect(e); src.start(now(), p < 0 ? at : at + 2.5); N.bed.push([src, e]); }
  }
  function quiet() { const t = now(); for (const [s, e] of N.bed) { e.gain.setTargetAtTime(0, t, .12); s.stop(t + .8); } N.bed = []; N.murmur = null; N.stage = null; }
  function leave() { if (!ac) return; quiet(); scene = null; }
  // two copies a moment apart, left and right: wide without a stereo recording
  function crowd(name, k, at, again) {
    if (!live() || !bank[name] || !scene || !(ROOMS[scene.stageId] || {}).crowd) return; const t = now(), c = N.cheered; if (!again && t - c.t < 1.6 && k <= c.k) return; N.cheered = { t, k };
    const r = wob() * (again || 1); for (const [d, v, p] of [[0, 1, -.7], [.023, .94, .7]]) { if (!room4(3)) return; const src = ac.createBufferSource(), g = ac.createGain(); src.buffer = bank[name][0]; src.playbackRate.value = v * r; g.gain.value = k * CROWD_LEVEL[name]; strip(src, g, { pan: p, bus: N.roar }, 0); src.start(t + at + d); keep(src, g, 3, t + at + d, name, k, 0); }
  }
  const CROWD_LEVEL = { cheer: .8, ooh: .6 }, cheer = (k, at) => { crowd('cheer', k, at); if (k >= 1) crowd('cheer', .8, at + 1.1, .92); }, ooh = k => crowd('ooh', k, .09);

  // ---------- single events: menus, supers, the K.O. ----------
  const last = () => scene && scene.projs && scene.projs[scene.projs.length - 1];
  const sfx = {
    light() { shot('hitL', .5, { pri: 2 }); }, heavy() { shot('hitH', .7, { pri: 2 }); }, special() { shot('hitX', .8, { pri: 3 }); },
    block() { shot('blockH', .7, { pri: 2 }); }, parry() { shot('parry', .6, { pri: 3, send: .4 }); hitDuck(-4, .2); },
    power() { shot('riser', .4, { from: .45, rate: 1.3, pri: 2 }); shot('drop', .4, { at: .21, pri: 3 }); },
    dash() { shot('cloth', .2); shot('whH', .18, { rate: .8 * wob(), pri: 1, send: .1 }); },
    rise() { shot('whK', .34, { rate: 1.2, from: .117, pri: 1, send: .1, as: 'r' }); },
    proj() { // whatever has just left the hand
      const p = last(), ty = p && p.type, x = p ? p.x : null; shot('whH', .26, { rate: 1.1 * wob(), from: .06, x, pri: 1, as: 'p' });
      if (ty === 'ram') shot('ram', .7, { rate: 1.15 * wob(), x, pri: 2 }); else if (ty === 'whale') { shot('water', .6, { rate: .8, x, pri: 2 }); shot('drop', .2, { rate: 1.5, x, pri: 2 }); shot('steam', .3, { x, pri: 2 }); } else if (ty === 'puff') shot('plush', .5, { rate: 1.2, x, pri: 2 });
      else if (ty === 'saturn') shot('wind', .65, { rate: 1.1 * wob(), from: .04, x, pri: 2 }); else if (ty === 'twin' || ty === 'star') { shot('zap', .75, { rate: (ty === 'star' ? .8 : 1.1) * wob(), x, pri: 2 }); if (ty === 'star') shot('glass', .25, { rate: .8, x, pri: 2, as: 'p' }); } else shot('fire', .55, { rate: 1.1 * wob(), x, pri: 2 });
    },
    super() { // a flash of steel, the riser fills the freeze, the drop lands as time starts again
      shot('counter', .45, { rate: 1.5, pri: 3, send: .4, as: 's' }); shot('glass', .5, { rate: .7, pri: 3, send: .4, as: 's' }); shot('riser', .6, { pri: 3 }); shot('drop', .8, { at: .72, pri: 3, send: .4 }); hitDuck(-14, .77); const f = scene && scene.freeze > 0 && scene.freezeBy; if (f) element(f.id, 1, { x: f.x, at: .1 });
    },
    beam() {
      const p = last(), wet = p && p.type === 'tsunami'; shot(wet ? 'water' : 'arc', .6, { rate: wet ? .5 : 1, loop: wet ? [.04, .3, .8] : [.06, .56, .8], pri: 3, send: .4, as: 'beam' }); if (wet) shot('steam', .4, { rate: .8, pri: 3 }); shot('drop', .4, { rate: 1.3, pri: 3 });
      for (const f of [82, 83.5]) tone({ type: 'sawtooth', f, dur: .8, vol: .1, lp: 1100, hold: .5 });
    },
    ko(sup) { // the blow alone, the music shut behind a door, then the crowd
      if (sup) shot('drop', 1, { pri: 3, send: .4 }); shot('hitX', .8, { pri: 3 }); shot('ko', .85, { pri: 3, send: .4 }); shot('fall', .2, { rate: .6, pri: 3, as: 'ko' }); hitDuck(-14, .9);
      const K = scene && scene.koInfo, d = K && K.def; if (d) { fade(N.cry[d.side], .02); N.said[d.id + 'p' + d.side] = -9; grunt(d.id, 'p', 2, d, .09, .88); } // the last cry, slowed like the picture
      const f = N.musLP.frequency, t = now(); f.cancelScheduledValues(t); f.setTargetAtTime(260, t, .015); f.setTargetAtTime(18000, t + 1.4, .35);
    },
    grab() { shot('slap', .3, { rate: .9, pri: 2 }); shot('cloth', .35, { pri: 1 }); },
    tele() { shot('whK', .3, { rate: 1.5, pri: 1 }); shot('whL', .2, { rate: .8, at: .2, pri: 1 }); shot('tech', .5, { pri: 2, send: .4 }); shot('tech', .3, { rate: 1.3, at: .24, pri: 2, send: .4, as: '2' }); },
    gong() { shot('drop', .5, { pri: 3, send: .4 }); shot('counter', .5, { rate: .6, pri: 3, send: .4 }); },
    cursor() { shot('ram', .28, { rate: 1.4, send: .1 }); }, confirm() { shot('blockH', .28, { pri: 2 }); shot('glass', .2); }, back() { shot('blockL', .25, { rate: .8 }); shot('cloth', .12); }, pause() { shot('blockL', .3); shot('ram', .1); },
    tick() { tone({ type: 'triangle', f: 1200, dur: .05, vol: .24 }); },
    coin() { shot('ram', .3, { rate: 1.5 }); shot('glass', .3, { rate: 1.25, at: .05 }); shot('glass', .22, { rate: 1.6, at: .12, as: '2' }); },
    star() { [1047, 1319, 1568, 2093].forEach((f, i) => tone({ type: 'triangle', f, dur: .22, vol: .2, delay: i * .06 })); },
    stamp() { shot('hitH', .6, { pri: 3 }); },
    win() { [[523, 659, 784], [587, 740, 880], [784, 988, 1175]].forEach((c, i) => c.forEach(f => tone({ type: 'sawtooth', f, dur: i === 2 ? 1 : .2, vol: .1, lp: 3600, delay: [0, .16, .32][i] }))); shot('drop', .2, { at: .32, pri: 2 }); },
    lose() { [[392, 466], [349, 415], [294, 349]].forEach((c, i) => c.forEach(f => tone({ type: 'triangle', f, dur: i === 2 ? 1 : .3, vol: .14, delay: i * .22 }))); },
    bell() { shot('parry', .22, { rate: .5, send: .5 }); },
  };
  function play(name, n) { if (!live()) return; const f = sfx[name]; if (f) try { f(n); } catch (e) { /* ignore */ } }

  // ---------- Announcer and shouts ----------
  // Every clip starts with a little silence and has its own level: both are measured once, when it is decoded
  const clips = new Map(), hasClip = k => typeof VOICE_DATA !== 'undefined' && !!VOICE_DATA[k]; let decoder = null;
  function clip(key) {
    let e = clips.get(key); if (e) return e; e = { b: null, p: null }; clips.set(key, e);
    if (!decoder) { try { decoder = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 48000); } catch (x) { decoder = ac; } }
    e.p = new Promise((ok, no) => {
      const s = atob(VOICE_DATA[key]), b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
      const p = decoder.decodeAudioData(b.buffer, ok, no); if (p && p.catch) p.catch(no);
    }).then(b => { measure(b); e.b = b; return b; }).catch(() => null);
    return e;
  }
  function measure(b) {
    const d = b.getChannelData(0), n = d.length, w = Math.floor(b.sampleRate * .05); let pk = 0, s = 0, best = 0, i = 0;
    for (let k = 0; k < n; k++) { pk = Math.max(pk, Math.abs(d[k])); s += d[k] * d[k]; if (k >= w) s -= d[k - w] * d[k - w]; if (s > best) best = s; }
    while (i < n && Math.abs(d[i]) < pk * .1) i++;
    b.lead = Math.max(0, i / b.sampleRate - .004); b.norm = Math.min(3, dB(-11) / Math.sqrt(best / w || 1)); // loudest 50 ms at -11 dB
  }
  const SAY = { round1: .6, round2: .82, youwin: .64, muse: .85, draw: .9, gameover: .9, cont: .9 }; // deep clips that come out too loud after the announcer's filters
  const withClip = (key, fn) => { const e = clip(key); if (e.b) fn(e.b); else e.p.then(b => { if (b && ac) fn(b); }); };
  // a shout on the strike, a cry on the hit. Pain always wins over the same fighter's own effort
  function grunt(id, kind, k, f, delay, slow) {
    if (!live()) return; const w = f || scene && scene.fighters.find(q => q.id === id && q.hitstop > 0 && q.state !== 'attack'), side = w ? w.side : '', key = id + '_' + kind + (k > 1 ? 2 : 1), at = now() + (delay || 0), me = id + kind + side; if (!hasClip(key) || at - (N.said[me] == null ? -9 : N.said[me]) < (kind === 'p' ? .25 : .3)) return; N.said[me] = at;
    withClip(key, b => {
      const t = offline ? at : Math.max(at, now()); if (t > at + .12) return; // too late to belong to the blow
      if (kind === 'p') { fade(N.eff[id + side], .02); N.eff[id + side] = null; } if (!room4(2)) return;
      const src = ac.createBufferSource(), g = ac.createGain(), s = N.speak, talk = s && t > s.from - .05 && t < s.end; src.buffer = b; src.playbackRate.value = (id === 'deepseek' ? .92 : 1) * (slow || 1) * wob(.07); g.gain.value = (talk ? .25 : .5) * b.norm * (ac.createStereoPanner ? MID : 1);
      strip(src, g, { x: w ? w.x : null }, .25); src.start(t, b.lead); const h = keep(src, g, 2, t, key, .5, 0, b.lead); if (kind === 'e') N.eff[id + side] = h; else N.cry[side] = h;
    });
  }
  function voice(key, delay) {
    if (!ac || !Settings.announcer || !hasClip(key)) return;
    const at = now() + (delay || 0), rate = .95;
    withClip(key, b => {
      if (!offline && ac.currentTime > at + .7) return; // too late to make sense
      const t = offline ? at : Math.max(ac.currentTime, at), src = ac.createBufferSource(), g = ac.createGain(), s = N.speak, len = (b.duration - b.lead) / rate;
      if (s && s.key === key && t < s.from + 2.5) return; // two perfect guards in a row are praised once
      if (s && s.end > t) { s.g.gain.setTargetAtTime(0, t, .03); try { s.src.stop(t + .15); } catch (e) { /* already over */ } }
      src.buffer = b; src.playbackRate.value = rate; g.gain.value = b.norm * (SAY[key] || 1); src.connect(g); g.connect(N.say); src.start(t, b.lead);
      N.speak = { key, src, g, from: t, end: t + len }; log.push({ name: key, t, vol: 1, take: 0, from: b.lead }); if (log.length > 64) log.shift();
      voxDuck(-7, len * .9, t);
    });
  }

  // ---------- Music ----------
  // Every theme is arranged into 32 bars (intro groove, verse, chorus, breakdown, build) from a scale, a chord
  // loop and a two-phrase melody that leans on chord tones, so it moves instead of looping a riff.
  const NOTE = n => 440 * Math.pow(2, (n - 69) / 12);
  const MINOR = [0, 2, 3, 5, 7, 8, 10], DORIAN = [0, 2, 3, 5, 7, 9, 10], PHRYG = [0, 1, 3, 5, 7, 8, 10], MAJOR = [0, 2, 4, 5, 7, 9, 11];
  const RHY = [[1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0], [1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0], [1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0], [0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0]];
  function phrase(r, prog) {
    const out = []; let d = 4;
    for (let bar = 0; bar < 4; bar++) {
      const ry = bar === 2 ? RHY[Math.floor(r() * 4)] : RHY[(Math.floor(r() * 2) + bar) % 4];
      for (let i = 0; i < 16; i++) {
        if (!ry[i] || (bar === 3 && i > 9)) { out.push(null); continue; }
        d += [-2, -1, -1, 1, 1, 2, 3][Math.floor(r() * 7)];
        if (i % 8 === 0) { const c = [0, 2, 4, 7, 9].map(k => prog[bar % prog.length] + k); d = c.reduce((a, b) => Math.abs(b - d) < Math.abs(a - d) ? b : a); }
        d = clamp(d, 0, 12); out.push(d);
      }
    }
    return out;
  }
  function makeSong(seed, o) {
    const r = seededRng(seed), prog = o.prog || [0, 5, 2, 6], a = phrase(r, prog), b = phrase(r, prog);
    return Object.assign({ bpm: 140, root: 57, scale: MINOR, prog, a, b, lead: 'sawtooth', gtr: 1, four: 0, swing: 0, calm: 0 }, o);
  }
  const SONGS = {
    title: makeSong(7, { bpm: 126, root: 50, prog: [0, 5, 3, 4], gtr: 1 }),
    select: makeSong(21, { bpm: 122, root: 53, scale: DORIAN, prog: [0, 3, 0, 4], lead: 'square', gtr: 0, four: 1 }),
    claude: makeSong(101, { bpm: 136, root: 52, prog: [0, 5, 2, 6], scale: DORIAN, lead: 'triangle' }),
    gpt: makeSong(202, { bpm: 146, root: 55, prog: [0, 6, 5, 6], lead: 'square', gtr: 0, four: 1 }),
    gemini: makeSong(303, { bpm: 152, root: 57, prog: [0, 2, 5, 4], scale: DORIAN, lead: 'square', gtr: 0, four: 1 }),
    grok: makeSong(404, { bpm: 164, root: 52, prog: [0, 1, 0, 6], scale: PHRYG }),
    muse: makeSong(505, { bpm: 128, root: 56, prog: [0, 5, 3, 6], lead: 'triangle', gtr: 0, four: 1, scale: MAJOR }),
    deepseek: makeSong(707, { bpm: 122, root: 45, prog: [0, 5, 6, 4], lead: 'triangle' }),
    agi: makeSong(909, { bpm: 174, root: 49, prog: [0, 1, 6, 1], scale: PHRYG }),
    ending: makeSong(1001, { bpm: 104, root: 55, prog: [0, 4, 5, 3], scale: MAJOR, lead: 'triangle', gtr: 0, calm: 1 }),
  };
  let song = null, songName = null, step = 0, nextT = 0, timer = null, pendingSong = null, heat = 0;

  function playMusic(name) {
    if (songName === name && timer) return;
    stopMusic();
    if (!ac) { pendingSong = name; return; }
    song = SONGS[name]; songName = name;
    if (!song) return;
    step = 0; nextT = now() + .08; heat = 0;
    N.echo.delayTime.value = 60 / song.bpm * .75;
    timer = setInterval(schedule, 30);
  }
  function stopMusic() { if (timer) clearInterval(timer); timer = null; song = null; songName = null; pendingSong = null; }
  function schedule() {
    if (!ac || !song || ac.state !== 'running') return;
    const spb = 60 / song.bpm / 4;
    while (nextT < ac.currentTime) { step++; nextT += spb; } // the game stood still: leave out what was missed, so it does not come all at once
    while (nextT < ac.currentTime + .18) { if (Settings.music > 0) try { playStep(step, nextT, spb); } catch (e) { /* keep time */ } step++; nextT += spb; }
  }
  const degNote = (s, d) => s.root + s.scale[((d % 7) + 7) % 7] + Math.floor(d / 7) * 12;
  function playStep(i, t, spb) {
    const s = song, st = i % 16, bar = Math.floor(i / 16) % 32, chord = s.prog[bar % s.prog.length], M = N.mus, echo = N.echo;
    const sec = bar < 4 ? 'intro' : bar < 12 ? 'verse' : bar < 20 ? 'chorus' : bar < 24 ? 'break' : 'chorus', hot = sec === 'chorus' || heat, brk = sec === 'break' && !heat;
    const fill = bar % 8 === 7 && st >= 12;
    // drums
    const K = s.calm ? st === 0 || st === 8 : s.four ? st % 4 === 0 : [0, 6, 10].includes(st) || (hot && st === 3);
    if (K && !(brk && st)) { tone({ at: t, type: 'sine', f: 170, f2: 46, dur: .18, vol: .72, bus: M, ft: .1 }); noise({ at: t, dur: .014, vol: .4, f: 4200, bus: M }); }
    if ((st === 4 || st === 12 || fill) && !(brk && !fill)) { noise({ at: t, dur: .17, vol: fill ? .42 : .6, f: 2300, ft: 'bandpass', q: .6, bus: M }); tone({ at: t, type: 'triangle', f: 230, f2: 140, dur: .09, vol: .28, bus: M }); }
    if (!s.calm && (s.four ? st % 4 === 2 : st % 2 === 0)) noise({ at: t, dur: st % 4 === 2 ? .09 : .035, vol: .14, f: 8000, ft: 'highpass', bus: M }); else if (hot) noise({ at: t, dur: .025, vol: .075, f: 9000, ft: 'highpass', bus: M });
    if (st === 0 && bar % 8 === 4 && !s.calm) noise({ at: t, dur: 1.3, vol: .22, f: 5500, ft: 'highpass', bus: M });
    // bass: driving eighths, octave jumps in the chorus
    if (st % 2 === 0 && !(brk && st % 8)) { const n = degNote(s, chord) - 24 + (hot && st % 8 === 6 ? 12 : 0); tone({ at: t, type: 'sawtooth', f: NOTE(n), dur: spb * (brk ? 7 : 1.7), vol: .24, lp: hot ? 2000 : 1400, lp2: 220, q: 3, bus: M }); tone({ at: t, type: 'sine', f: NOTE(n), dur: spb * 1.8, vol: .2, bus: M }); }
    // distorted power chords
    if (s.gtr && !brk && [0, 3, 6, 8, 11, 14].includes(st) && (sec !== 'intro' || st < 8)) { const n = degNote(s, chord) - 12; for (const k of [0, 7]) N.gtr.forEach((bus, q) => tone({ at: t, type: 'sawtooth', f: NOTE(n + k), detune: q * 14 - 7, dur: spb * (st === 0 || st === 8 ? 2.6 : 1.1), vol: .17, bus })); }
    // plucked arpeggio
    if (st % 2 === 0 || (s.four && hot)) { const n = degNote(s, chord + [0, 4, 7, 9, 7, 4, 2, 4][(st >> 1) % 8]); tone({ at: t, type: 'square', f: NOTE(n), dur: spb * 1.3, vol: brk ? .12 : .09, lp: 4200, lp2: 900, bus: N.musL, send: echo }); }
    // pad under the breakdown and the ending theme
    if (st === 0 && (brk || s.calm)) for (const k of [0, 2, 4]) tone({ at: t, type: 'sawtooth', f: NOTE(degNote(s, chord + k)), dur: spb * 16, vol: .07, atk: .3, lp: 2200, bus: k === 2 ? M : k ? N.musR : N.musL });
    // lead: two detuned voices
    if (sec !== 'intro' && !(brk && bar % 2)) {
      const mel = sec === 'verse' ? s.a : s.b, d = mel[(bar % 4) * 16 + st];
      if (d != null) { let len = 1; while (len < 5 && mel[(bar % 4) * 16 + st + len] == null) len++; const n = degNote(s, d) + (sec === 'verse' && s.lead !== 'triangle' ? 0 : 12), v = s.lead === 'triangle' ? .24 : .12, o = { at: t, f: NOTE(n), dur: spb * len * .95 + .05, hold: spb * len * .5, lp: hot ? 6000 : 4200, send: echo }; for (const dt of [-7, 7]) tone(Object.assign({}, o, { type: s.lead, detune: dt, vol: v * .6, bus: dt < 0 ? N.musL : N.musR })); if (s.lead === 'triangle') tone(Object.assign({}, o, { type: 'sawtooth', vol: .05, bus: M })); }
    }
  }
  function muffle(on) { if (!ac) return; const t = now(), f = N.musLP.frequency; f.cancelScheduledValues(t); f.setTargetAtTime(on ? 480 : 18000, t, .06); N.hush.gain.setTargetAtTime(on ? 0 : 1, t, .06); N.roar.gain.setTargetAtTime(on ? 0 : scene && (ROOMS[scene.stageId] || {}).crowd || 0, t, .06); }

  // For the tests: renders events [seconds, method, ...arguments] through the same graph, faster than real time
  async function bounce(events, sec, stage) {
    const all = events.some(e => e[1] === 'fight') ? Object.keys(VOICE_DATA) : []; for (const a of all.concat(...events)) if (typeof a === 'string' && hasClip(a)) await clip(a).p;
    const was = [ac, N, skew, offline, scene, song, songName, step, nextT, heat], out = new OfflineAudioContext(2, Math.ceil(sec * 48000), 48000);
    try {
      ac = out; offline = true; skew = 0; N = graph(out); applyVolume(); room(stage || 'menu'); scene = { stageId: stage || 'plaza', cx: 800, zoom: 1, projs: [], fighters: [] }; seats(ROOMS[scene.stageId]);
      for (const e of events.slice().sort((a, b) => a[0] - b[0])) { skew = e[0]; const [, fn, ...a] = e; if (fn === 'music') { song = SONGS[a[0]]; const spb = 60 / song.bpm / 4; N.echo.delayTime.value = spb * 3; for (let i = a[1] || 0, t = e[0] + .01; t < sec; i++, t += spb) playStep(i, t, spb); } else if (fn === 'arena') { N.stage = null; arena(Object.assign(scene, a[0])); if (N.murmur) N.murmur.gain.value = LEVEL.murmur; } else if (fn === 'fight') { const g = a[0], sc = Game.scene; Game.scene = g; for (let i = 0; i < a[1] && Game.scene === g; i++) { skew = e[0] + i / 60; if (a[2]) a[2](i); g.update(); } Game.scene = sc; } else if (fn === 'grunt') grunt(...a); else if (fn === 'shot') shot(...a); else if (fn === 'cheer') cheer(...a); else if (fn === 'ooh') ooh(...a); else api[fn](...a); }
    } finally { [ac, N, skew, offline, scene, song, songName, step, nextT, heat] = was; }
    return out.startRendering();
  }
  // a fault in the sound must never stop the fight: the rules call these in the middle of a blow
  let told = false; const safe = fn => (...a) => { try { return fn(...a); } catch (e) { if (offline) throw e; if (!told) { told = true; console.error('[sound]', e); } } };
  const api = {
    init, play, playMusic, stopMusic, applyVolume, bounce, log, voice: safe(voice), duck: safe(duck), muffle: safe(muffle), watch: safe(watch), hit: safe(hit), block: safe(block), armour: safe(armour), fall: safe(fall), wall: safe(wall), land: safe(land), leave: safe(leave),
    enter: safe(g => { if (ac) arena(g); }),
    intensity(k) { heat = k; },
    effort(id, k) { if (live()) want[id] = k; }, // voiced by watch() just before the strike
    pain: safe((id, k) => { // in a long combo every other blow only knocks the air out: the same cry five times in a row sounds like a machine
      const w = live() && k < 2 && scene && scene.fighters.find(q => q.id === id && q.hitstop > 0 && q.state !== 'attack'); if (w && w.combo > 1 && Math.random() < .5) shot('breath', .4, { rate: (id === 'deepseek' ? .6 : .85) * wob(.1), x: w.x, pri: 1, as: 'p' }); else grunt(id, 'p', k);
    }),
    suspend() { if (ac) ac.suspend().catch(() => {}); },
    resume() { if (ac) ac.resume().catch(() => {}); },
    get ready() { return !!ac && ac.state === 'running'; },
    get stats() { return { playing: N ? N.act.length : 0, bank: Object.fromEntries(Object.entries(bank).map(([k, v]) => [k, v.length])), clips: [...clips].filter(c => c[1].b).map(([k, e]) => ({ k, lead: e.b.lead, norm: e.b.norm })), time: ac ? ac.currentTime : 0, latency: ac ? ac.outputLatency || ac.baseLatency || 0 : 0 }; },
  };
  return api;
})();
