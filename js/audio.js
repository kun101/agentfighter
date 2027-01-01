'use strict';
// ---------- Sound: synthesized effects and music, recorded announcer ----------
const Sound = (() => {
  let ac = null, master, sfxBus, musBus, musDuck, musLP, voiceBus, echo, room, noiseBuf, dist;
  const hasWindow = typeof window !== 'undefined';

  function init() {
    if (!hasWindow) return;
    if (ac) { if (ac.state !== 'running' && !document.hidden) ac.resume().catch(() => {}); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {
      ac = new AC({ latencyHint: 'interactive' });
      const G = v => { const g = ac.createGain(); g.gain.value = v; return g; };
      const comp = ac.createDynamicsCompressor();
      comp.threshold.value = -12; comp.ratio.value = 5; comp.attack.value = .003; comp.release.value = .16;
      master = G(.95); master.connect(comp); comp.connect(ac.destination);
      // a short generated room gives hits and the announcer some space
      room = ac.createConvolver();
      const L = Math.floor(ac.sampleRate * .9), ir = ac.createBuffer(2, L, ac.sampleRate);
      for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < L; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / L, 3.2); }
      room.buffer = ir; const wet = G(.22); room.connect(wet); wet.connect(master);
      sfxBus = G(1); sfxBus.connect(master); const s1 = G(.35); sfxBus.connect(s1); s1.connect(room);
      voiceBus = G(1); const shelf = ac.createBiquadFilter(); shelf.type = 'lowshelf'; shelf.frequency.value = 220; shelf.gain.value = 5;
      voiceBus.connect(shelf); shelf.connect(master); const v1 = G(.9); shelf.connect(v1); v1.connect(room);
      musBus = G(1); musLP = ac.createBiquadFilter(); musLP.type = 'lowpass'; musLP.frequency.value = 18000; musDuck = G(1);
      musBus.connect(musLP); musLP.connect(musDuck); musDuck.connect(master);
      echo = ac.createDelay(1); const fb = G(.34), ew = G(.3); echo.connect(fb); fb.connect(echo); echo.connect(ew); ew.connect(musBus);
      dist = ac.createWaveShaper(); const curve = new Float32Array(257); for (let i = 0; i < 257; i++) curve[i] = Math.tanh((i / 128 - 1) * 3.2); dist.curve = curve;
      const dl = ac.createBiquadFilter(); dl.type = 'lowpass'; dl.frequency.value = 2600; const dg = G(.5); dist.connect(dl); dl.connect(dg); dg.connect(musBus);
      applyVolume();
      const len = ac.sampleRate * 2;
      noiseBuf = ac.createBuffer(1, len, ac.sampleRate);
      const d = noiseBuf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
      if (ac.state !== 'running') ac.resume().catch(() => {});
      if (pendingSong) { const s = pendingSong; pendingSong = null; playMusic(s); }
    } catch (e) { ac = null; }
  }
  function applyVolume() {
    if (!ac) return;
    sfxBus.gain.value = Settings.sfx; voiceBus.gain.value = Settings.sfx * 1.25;
    musBus.gain.value = Settings.music * .95;
  }

  function tone(o) {
    if (!ac) return;
    const t = (o.at || ac.currentTime) + (o.delay || 0), dur = o.dur || .1;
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
    if (o.lp) { const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = o.q || .7; f.frequency.setValueAtTime(o.lp, t); if (o.lp2) f.frequency.exponentialRampToValueAtTime(o.lp2, t + dur); osc.connect(f); node = f; }
    node.connect(g); g.connect(o.bus || sfxBus); if (o.send) g.connect(o.send);
    osc.start(t); osc.stop(t + dur + .03);
  }
  function noise(o) {
    if (!ac) return;
    const t = (o.at || ac.currentTime) + (o.delay || 0), dur = o.dur || .1;
    const src = ac.createBufferSource(); src.buffer = noiseBuf;
    const f = ac.createBiquadFilter(); f.type = o.ft || 'lowpass';
    f.frequency.setValueAtTime(o.f || 2000, t);
    if (o.f2) f.frequency.exponentialRampToValueAtTime(o.f2, t + dur);
    f.Q.value = o.q || 1;
    const g = ac.createGain(), v = Math.max(.0002, o.vol == null ? .3 : o.vol);
    if (o.atk) { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + o.atk); } else g.gain.setValueAtTime(v, t);
    g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    src.connect(f); f.connect(g); g.connect(o.bus || sfxBus);
    src.start(t, Math.random() * .5); src.stop(t + dur + .03);
  }

  // Hits are three layers: a click for the contact, noise for the slap, a falling sine for the weight.
  // Each hit of a combo is pitched a little higher, so long strings audibly climb.
  const up = n => Math.pow(2, Math.min(n || 0, 16) / 24), wob = () => .94 + Math.random() * .12;
  const sfx = {
    light(n) { const k = up(n) * wob(); tone({ type: 'square', f: 1900 * k, f2: 500, dur: .025, vol: .12 }); noise({ dur: .08, vol: .75, f: 4200 * k, f2: 700 }); tone({ type: 'sine', f: 240 * k, f2: 80, dur: .1, vol: .5 }); },
    heavy(n) { const k = up(n) * wob(); tone({ type: 'square', f: 1500 * k, f2: 300, dur: .03, vol: .16 }); noise({ dur: .22, vol: 1, f: 3000 * k, f2: 260 }); tone({ type: 'sine', f: 190 * k, f2: 36, dur: .32, vol: 1 }); noise({ dur: .05, vol: .5, f: 5200, ft: 'bandpass', q: .8 }); },
    special(n) { const k = up(n) * wob(); noise({ dur: .3, vol: 1, f: 5200 * k, f2: 300 }); tone({ type: 'sawtooth', f: 440 * k, f2: 55, dur: .3, vol: .32, lp: 2400 }); tone({ type: 'sine', f: 160, f2: 28, dur: .42, vol: 1 }); },
    block() { tone({ type: 'triangle', f: 900 * wob(), f2: 480, dur: .07, vol: .3 }); noise({ dur: .07, vol: .4, f: 2600, ft: 'bandpass', q: 1.5 }); },
    parry() { tone({ type: 'sine', f: 2093, dur: .5, vol: .22 }); tone({ type: 'sine', f: 3136, dur: .7, vol: .16, delay: .02 }); tone({ type: 'triangle', f: 1046, f2: 2093, dur: .12, vol: .25 }); noise({ dur: .2, vol: .45, f: 7000, ft: 'highpass' }); tone({ type: 'sine', f: 110, f2: 40, dur: .3, vol: .8 }); },
    power() { tone({ type: 'sawtooth', f: 70, f2: 420, dur: .55, vol: .35, lp: 700, lp2: 5000 }); noise({ dur: .6, vol: .5, f: 300, f2: 5000, ft: 'bandpass' }); tone({ type: 'sine', f: 60, f2: 30, dur: .8, vol: .9, delay: .1 }); },
    whiff() { noise({ dur: .12, vol: .26, f: 1700 * wob(), f2: 500, ft: 'bandpass', q: 2, atk: .02 }); },
    whiffH() { noise({ dur: .2, vol: .36, f: 1000 * wob(), f2: 240, ft: 'bandpass', q: 2, atk: .03 }); },
    jump() { noise({ dur: .12, vol: .2, f: 500, f2: 1600, ft: 'bandpass' }); tone({ type: 'sine', f: 200, f2: 420, dur: .1, vol: .12 }); },
    land() { noise({ dur: .09, vol: .4, f: 500 }); tone({ type: 'sine', f: 110, f2: 50, dur: .08, vol: .3 }); },
    dash() { noise({ dur: .18, vol: .38, f: 3000, f2: 600, ft: 'bandpass' }); },
    proj() { tone({ type: 'sawtooth', f: 180, f2: 800, dur: .2, vol: .22, lp: 3000 }); noise({ dur: .3, vol: .45, f: 2800, f2: 700, ft: 'bandpass' }); tone({ type: 'sine', f: 140, f2: 60, dur: .2, vol: .5 }); },
    rise() { tone({ type: 'square', f: 200, f2: 900, dur: .2, vol: .14, lp: 3500 }); noise({ dur: .25, vol: .45, f: 900, f2: 5000, ft: 'bandpass' }); },
    super() { tone({ type: 'sawtooth', f: 98, f2: 784, dur: .7, vol: .3, lp: 900, lp2: 6000 }); tone({ type: 'sawtooth', f: 147, f2: 1176, dur: .7, vol: .2, lp: 900, lp2: 6000 }); noise({ dur: .75, vol: .55, f: 400, f2: 7000, ft: 'bandpass' }); tone({ type: 'sine', f: 90, f2: 26, dur: 1, vol: 1 }); },
    beam() { tone({ type: 'sawtooth', f: 82, dur: .8, vol: .3, lp: 1100, hold: .5 }); tone({ type: 'sawtooth', f: 83.5, dur: .8, vol: .3, lp: 1100, hold: .5 }); noise({ dur: .8, vol: .4, f: 1300, ft: 'bandpass' }); },
    ko() { tone({ type: 'sine', f: 150, f2: 24, dur: 1.6, vol: 1.1 }); noise({ dur: 1.3, vol: .9, f: 2600, f2: 80 }); tone({ type: 'square', f: 1200, f2: 90, dur: .18, vol: .2 }); },
    throw() { noise({ dur: .18, vol: .6, f: 900 }); tone({ type: 'sine', f: 100, f2: 36, dur: .34, vol: .9, delay: .04 }); },
    grab() { tone({ type: 'square', f: 300, f2: 150, dur: .08, vol: .15 }); noise({ dur: .06, vol: .4, f: 1800 }); },
    tele() { tone({ type: 'sine', f: 1400, f2: 200, dur: .2, vol: .16 }); tone({ type: 'sine', f: 200, f2: 1800, dur: .2, vol: .16, delay: .18 }); },
    counter() { tone({ type: 'square', f: 988, dur: .07, vol: .13 }); tone({ type: 'square', f: 1480, dur: .16, vol: .13, delay: .06 }); },
    punish() { tone({ type: 'square', f: 1760, dur: .05, vol: .12 }); tone({ type: 'square', f: 1320, dur: .05, vol: .12, delay: .05 }); tone({ type: 'square', f: 2093, dur: .18, vol: .12, delay: .1 }); },
    gong() { tone({ type: 'sine', f: 98, f2: 62, dur: 1.2, vol: .8 }); noise({ dur: .5, vol: .5, f: 5000, f2: 900, ft: 'bandpass' }); },
    cursor() { tone({ type: 'triangle', f: 880, dur: .045, vol: .16 }); },
    confirm() { tone({ type: 'sine', f: 130, f2: 50, dur: .16, vol: .6 }); noise({ dur: .07, vol: .4, f: 3600, f2: 900 }); tone({ type: 'triangle', f: 784, dur: .14, vol: .2 }); tone({ type: 'triangle', f: 1175, dur: .2, vol: .2, delay: .05 }); },
    back() { tone({ type: 'triangle', f: 520, f2: 260, dur: .12, vol: .25 }); },
    tick() { tone({ type: 'triangle', f: 1200, dur: .05, vol: .3 }); },
    coin() { tone({ type: 'square', f: 1319, dur: .06, vol: .1 }); tone({ type: 'square', f: 1976, dur: .3, vol: .1, delay: .06 }); },
    star() { [1047, 1319, 1568, 2093].forEach((f, i) => tone({ type: 'triangle', f, dur: .22, vol: .2, delay: i * .06 })); },
    stamp() { tone({ type: 'sine', f: 130, f2: 34, dur: .4, vol: 1 }); noise({ dur: .16, vol: .9, f: 2200, f2: 200 }); },
    pause() { tone({ type: 'triangle', f: 700, dur: .06, vol: .2 }); tone({ type: 'triangle', f: 500, dur: .08, vol: .2, delay: .06 }); },
    win() { [[523, 659, 784], [587, 740, 880], [784, 988, 1175]].forEach((c, i) => c.forEach(f => tone({ type: 'sawtooth', f, dur: i === 2 ? 1 : .2, vol: .1, lp: 3200, delay: [0, .16, .32][i] }))); tone({ type: 'sine', f: 98, dur: .8, vol: .5, delay: .32 }); },
    lose() { [[392, 466], [349, 415], [294, 349]].forEach((c, i) => c.forEach(f => tone({ type: 'triangle', f, dur: i === 2 ? 1 : .3, vol: .2, delay: i * .22 }))); },
    bell() { tone({ type: 'sine', f: 1568, dur: 1, vol: .16 }); tone({ type: 'sine', f: 2349, dur: .8, vol: .08 }); noise({ dur: .35, vol: .3, f: 400, f2: 3000, ft: 'bandpass' }); },
  };
  function play(name, n) { if (!ac || ac.state !== 'running') return; const f = sfx[name]; if (f) try { f(n); } catch (e) { /* ignore */ } }

  // ---------- Announcer ----------
  const clips = new Map(); let speaking = null;
  function clip(key) {
    if (!clips.has(key)) clips.set(key, new Promise((ok, no) => {
      const s = atob(VOICE_DATA[key]), b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
      const p = ac.decodeAudioData(b.buffer, ok, no); if (p && p.catch) p.catch(no);
    }).catch(() => null));
    return clips.get(key);
  }
  // short fighter voices. Recorded clips are used when there are any; otherwise nothing is said
  let lastGrunt = 0;
  function grunt(id, kind, k) {
    if (!ac || ac.state !== 'running' || ac.currentTime - lastGrunt < .22 || typeof VOICE_DATA === 'undefined') return;
    const key = id + '_' + kind + (k > 1 ? 2 : 1), at = ac.currentTime; if (!VOICE_DATA[key]) return; lastGrunt = at;
    // plays beside the announcer, never over the top of it, and is dropped if it would come late
    clip(key).then(buf => { if (!buf || ac.currentTime > at + .12) return; const src = ac.createBufferSource(), g = ac.createGain(); src.buffer = buf; src.playbackRate.value = .96 + Math.random() * .08; g.gain.value = speaking ? .3 : .6; src.connect(g); g.connect(sfxBus); src.start(); });
  }
  function voice(key, delay) {
    if (!ac || !Settings.announcer || typeof VOICE_DATA === 'undefined' || !VOICE_DATA[key]) return;
    const at = ac.currentTime + (delay || 0);
    clip(key).then(buf => {
      if (!buf || !ac || ac.currentTime > at + .7) return; // too late to make sense
      const t = Math.max(ac.currentTime, at), src = ac.createBufferSource(), g = ac.createGain();
      if (speaking) { speaking.g.gain.setTargetAtTime(0, t, .03); speaking.src.stop(t + .15); }
      src.buffer = buf; src.connect(g); g.connect(voiceBus); src.start(t);
      speaking = { src, g }; src.onended = () => { if (speaking && speaking.src === src) speaking = null; };
      duck(buf.duration * .8, .55);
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
    step = 0; nextT = ac.currentTime + .08; heat = 0;
    echo.delayTime.value = 60 / song.bpm * .75;
    timer = setInterval(schedule, 30);
  }
  function stopMusic() { if (timer) clearInterval(timer); timer = null; song = null; songName = null; pendingSong = null; }
  function schedule() {
    if (!ac || !song || ac.state !== 'running') return;
    const spb = 60 / song.bpm / 4;
    if (nextT < ac.currentTime - .3) nextT = ac.currentTime + .05; // woke from a long pause
    while (nextT < ac.currentTime + .18) { try { playStep(step, nextT, spb); } catch (e) { /* keep time */ } step++; nextT += spb; }
  }
  const degNote = (s, d) => s.root + s.scale[((d % 7) + 7) % 7] + Math.floor(d / 7) * 12;
  function playStep(i, t, spb) {
    const s = song, st = i % 16, bar = Math.floor(i / 16) % 32, chord = s.prog[bar % s.prog.length], M = musBus;
    const sec = bar < 4 ? 'intro' : bar < 12 ? 'verse' : bar < 20 ? 'chorus' : bar < 24 ? 'break' : 'chorus', hot = sec === 'chorus' || heat, brk = sec === 'break' && !heat;
    const fill = bar % 8 === 7 && st >= 12;
    // drums
    const K = s.calm ? st === 0 || st === 8 : s.four ? st % 4 === 0 : [0, 6, 10].includes(st) || (hot && st === 3);
    if (K && !(brk && st)) { tone({ at: t, type: 'sine', f: 170, f2: 42, dur: .2, vol: .85, bus: M, ft: .1 }); noise({ at: t, dur: .012, vol: .25, f: 3000, bus: M }); }
    if ((st === 4 || st === 12 || fill) && !(brk && !fill)) { noise({ at: t, dur: .17, vol: fill ? .3 : .42, f: 1900, ft: 'bandpass', q: .6, bus: M }); tone({ at: t, type: 'triangle', f: 230, f2: 140, dur: .09, vol: .28, bus: M }); }
    if (!s.calm && (s.four ? st % 4 === 2 : st % 2 === 0)) noise({ at: t, dur: st % 4 === 2 ? .09 : .035, vol: .13, f: 8500, ft: 'highpass', bus: M }); else if (hot) noise({ at: t, dur: .025, vol: .06, f: 9500, ft: 'highpass', bus: M });
    if (st === 0 && bar % 8 === 4 && !s.calm) noise({ at: t, dur: 1.3, vol: .24, f: 6000, ft: 'highpass', bus: M });
    // bass: driving eighths, octave jumps in the chorus
    if (st % 2 === 0 && !(brk && st % 8)) { const n = degNote(s, chord) - 24 + (hot && st % 8 === 6 ? 12 : 0); tone({ at: t, type: 'sawtooth', f: NOTE(n), dur: spb * (brk ? 7 : 1.7), vol: .3, lp: hot ? 1100 : 700, lp2: 160, q: 4, bus: M }); tone({ at: t, type: 'sine', f: NOTE(n), dur: spb * 1.8, vol: .24, bus: M }); }
    // distorted power chords
    if (s.gtr && !brk && [0, 3, 6, 8, 11, 14].includes(st) && (sec !== 'intro' || st < 8)) { const n = degNote(s, chord) - 12; for (const k of [0, 7]) tone({ at: t, type: 'sawtooth', f: NOTE(n + k), dur: spb * (st === 0 || st === 8 ? 2.6 : 1.1), vol: .17, bus: dist }); }
    // plucked arpeggio
    if (st % 2 === 0 || (s.four && hot)) { const n = degNote(s, chord + [0, 4, 7, 9, 7, 4, 2, 4][(st >> 1) % 8]); tone({ at: t, type: 'square', f: NOTE(n), dur: spb * 1.3, vol: brk ? .07 : .045, lp: 2600, lp2: 600, bus: M, send: echo }); }
    // pad under the breakdown and the ending theme
    if (st === 0 && (brk || s.calm)) for (const k of [0, 2, 4]) tone({ at: t, type: 'sawtooth', f: NOTE(degNote(s, chord + k)), dur: spb * 16, vol: .05, atk: .3, lp: 1200, bus: M });
    // lead: two detuned voices
    if (sec !== 'intro' && !(brk && bar % 2)) {
      const mel = sec === 'verse' ? s.a : s.b, d = mel[(bar % 4) * 16 + st];
      if (d != null) { let len = 1; while (len < 5 && mel[(bar % 4) * 16 + st + len] == null) len++; const n = degNote(s, d) + (sec === 'verse' && s.lead !== 'triangle' ? 0 : 12), v = s.lead === 'triangle' ? .2 : .075; for (const dt of [-7, 7]) tone({ at: t, type: s.lead, f: NOTE(n), detune: dt, dur: spb * len * .95 + .05, vol: v * .6, hold: spb * len * .5, lp: hot ? 4500 : 2800, bus: M, send: echo }); }
    }
  }
  function duck(sec, to) {
    if (!ac) return; const g = musDuck.gain, t = ac.currentTime;
    g.cancelScheduledValues(t); g.setTargetAtTime(to == null ? .25 : to, t, .02); g.setTargetAtTime(1, t + (sec || .5), .18);
  }
  function muffle(on) { if (ac) musLP.frequency.setTargetAtTime(on ? 480 : 18000, ac.currentTime, .06); }

  return {
    init, play, playMusic, stopMusic, applyVolume, voice, duck, muffle,
    intensity(k) { heat = k; },
    effort(id, k) { grunt(id, 'e', k); }, pain(id, k) { grunt(id, 'p', k); },
    suspend() { if (ac) ac.suspend().catch(() => {}); },
    resume() { if (ac) ac.resume().catch(() => {}); },
    get ready() { return !!ac && ac.state === 'running'; },
  };
})();
