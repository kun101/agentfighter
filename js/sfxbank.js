'use strict';
// ---------- The sound bank: every impact, whoosh, step and crowd noise is computed here, no recordings ----------
// Pure maths on Float32Arrays, no browser calls, so the same code runs in a Worker, on the page and in Node (tests).
// A sound is a short recipe of layers (see S) that is mixed, saturated and normalised once into a buffer.
function sfxBankCore() {
  const R = 48000;
  function rng(s) { s = s >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  const j = (r, a) => 1 + (r() * 2 - 1) * a; // a number near 1, for small differences between takes

  // k  n filtered noise, s sine, z electric buzz (narrow pulses, p sharpness), m ringing modes, c a burst of micro cracks    b  filter: band, high, otherwise low    q  sharpness
  // at start, a attack, h hold, d decay: seconds    g level    f to f2 glides over ft    up  rises during the attack instead    sh attack curve    fl flutter
  function layer(out, r, o) {
    const t0 = Math.round((o.at || 0) * R), N = out.length, a = Math.max(1, (o.a || .0003) * R), d = o.d * R, g = o.g;
    if (o.k === 'c') {
      for (let i = 0; i < o.n; i++) layer(out, r, { k: 'n', b: 'b', at: (o.at || 0) + o.span * Math.pow(r(), o.pw || 1.6), d: (o.d || .003) * j(r, .4), f: o.f * (.6 + r() * .9), q: o.q || 2, g: g * (.3 + .7 * r()) });
      return;
    }
    if (o.k === 'm') {
      for (const [f, dd, gg] of o.m) {
        const w = 2 * Math.PI * f * j(r, o.j || .015) / R;
        for (let i = 0; t0 + i < N; i++) { const e = Math.exp(-i / (dd * R)); if (e < .0005) break; out[t0 + i] += g * gg * e * Math.sin(w * i) * Math.min(1, i / 24); }
      }
      return;
    }
    const f1 = o.f, f2 = o.f2 || o.f, ft = (o.ft || o.d) * R * .35, h = (o.h || 0) * R, q = 1 / (o.q || .8);
    let ph = 0, l = 0, b = 0, F = 0, nf = 1, f = f1, fl = 0, flv = 0;
    for (let i = 0; t0 + i < N; i++) {
      let e = i < a ? (o.sh ? Math.pow(i / a, o.sh) : i / a) : i < a + h ? 1 : Math.exp(-(i - a - h) / d);
      if (i > a + h && e < .0004) break;
      if (i % 16 === 0) { // the pitch and the filter move in small steps, which is far cheaper and cannot be heard
        f = o.up ? f1 + (f2 - f1) * Math.min(1, i / (a + h)) : f2 + (f1 - f2) * Math.exp(-i / ft);
        if (i > a + h && o.up) f = f1 + (f2 - f1) * Math.exp(-(i - a - h) / (d * 1.5));
        if (o.k !== 's' && o.k !== 'z') { f = Math.min(f, R / 6.5); F = 2 * Math.sin(Math.PI * f / R); const bw = o.b === 'b' ? 1.57 * f * q : o.b === 'h' ? R / 2 - f : 1.57 * f; nf = 1.73 / Math.sqrt(bw / (R / 2)); }
        if (o.fl && i % (o.fl | 0) < 16) flv = r();
        fl += (flv - fl) * .18;
      }
      if (o.fl) e *= .25 + .75 * fl;
      if (o.k === 's') { ph += 2 * Math.PI * f / R; out[t0 + i] += g * e * Math.sin(ph); }
      else if (o.k === 'z') { ph += 2 * Math.PI * f / R; out[t0 + i] += g * e * Math.pow(.5 + .5 * Math.cos(ph), o.p || 30); }
      else { const x = r() * 2 - 1; l += F * b; const hh = x - l - q * b; b += F * hh; out[t0 + i] += .33 * g * e * nf * (o.b === 'b' ? b * q : o.b === 'h' ? hh : l); }
    }
  }
  // mix the layers, saturate them together, remove the offset, set the peak and let the last third die away (a sound cut off short sounds like a faulty tape)
  function bake(sec, layers, o, seed) {
    o = o || {}; const r = rng(seed * 2654435761), x = new Float32Array(Math.ceil(sec * R)); for (const L of layers(r)) layer(x, r, L);
    const dr = o.drive || 1.6; let pk = 0, y1 = 0, x1 = 0;
    for (let i = 0; i < x.length; i++) { const t = Math.tanh(x[i] * dr); y1 = t - x1 + .9965 * y1; x1 = t; x[i] = y1; const a = Math.abs(y1); if (a > pk) pk = a; }
    const k = (o.peak || .9) / pk, n = x.length, fo = Math.min(n, (o.fade || sec * .33) * R);
    for (let i = 0; i < n; i++) x[i] *= n - i < fo ? k * Math.pow(Math.sin(Math.PI / 2 * (n - i) / fo), 2) : k;
    return x;
  }

  // name: [seconds, r => layers, { drive, peak }]
  const S = {
    hitL: [.24, r => [
      { k: 'n', b: 'h', f: 3500, d: .002, g: 1.2 }, { k: 'n', b: 'b', f: 2100 * j(r, .15), q: .8, d: .011, g: 1.9 }, { k: 'n', b: 'b', f: 720 * j(r, .15), q: .8, d: .026, g: 1.5, at: .0015 },
      { k: 's', f: 230 * j(r, .08), f2: 110, ft: .05, d: .032, g: .6 }
    ], { drive: 1.5 }],
    hitM: [.36, r => [
      { k: 'n', b: 'h', f: 3000, d: .003, g: 1.2 }, { k: 'n', b: 'b', f: 1700 * j(r, .15), q: .7, d: .018, g: 2.3 }, { k: 'n', b: 'b', f: 520 * j(r, .12), q: .8, d: .042, g: 1.9, at: .002 },
      { k: 's', f: 185 * j(r, .07), f2: 70, ft: .07, d: .055, g: .95 }, { k: 'c', n: 5, span: .035, at: .006, f: 2000, g: 1.6 }, { k: 'n', f: 900, d: .07, g: .22, at: .02 }
    ], { drive: 1.8 }],
    hitH: [.62, r => [
      { k: 'n', b: 'h', f: 2600, d: .004, g: 1.5 }, { k: 'n', b: 'b', f: 1500 * j(r, .15), q: .6, d: .026, g: 3 }, { k: 'n', b: 'b', f: 430 * j(r, .12), q: .7, d: .07, g: 2.6, at: .003 },
      { k: 's', f: 170 * j(r, .06), f2: 52, ft: .1, d: .09, g: 1.15 }, { k: 's', f: 340, f2: 110, ft: .05, d: .05, g: .5 }, { k: 'c', n: 10, span: .07, at: .008, f: 1900, g: 2.2 },
      { k: 'n', f: 800, f2: 300, d: .14, g: .4, at: .03 }
    ], { drive: 2.2 }],
    hitX: [1.1, r => [
      { k: 'n', b: 'h', f: 2200, d: .006, g: 1.8 }, { k: 'n', b: 'b', f: 1300 * j(r, .1), q: .6, d: .035, g: 3.2 }, { k: 'n', b: 'b', f: 360 * j(r, .1), q: .7, d: .1, g: 3, at: .004 },
      { k: 's', f: 150, f2: 38, ft: .22, d: .2, g: 1.2 }, { k: 's', f: 300, f2: 90, ft: .08, d: .07, g: .6 }, { k: 'c', n: 18, span: .14, at: .01, f: 1700, g: 2.4 },
      { k: 'n', f: 1400, f2: 180, d: .3, g: .75, at: .02 }
    ], { drive: 2.6 }],
    blockL: [.2, r => [
      { k: 'n', b: 'h', f: 3000, d: .0015, g: .5 }, { k: 'n', b: 'b', f: 1000 * j(r, .15), q: 1.1, d: .014, g: 1.5 }, { k: 'n', b: 'b', f: 330 * j(r, .1), q: 1, d: .03, g: 1.3 },
      { k: 's', f: 190, f2: 120, d: .025, g: .45 }
    ], { drive: 1.2, peak: .6 }],
    blockH: [.34, r => [
      { k: 'n', b: 'h', f: 2600, d: .002, g: .8 }, { k: 'n', b: 'b', f: 860 * j(r, .12), q: 1, d: .022, g: 2 }, { k: 'n', b: 'b', f: 280 * j(r, .1), q: .9, d: .055, g: 2 }, { k: 's', f: 150, f2: 78, d: .05, g: .8 },
      { k: 'n', b: 'b', f: 2400, q: .7, a: .01, d: .05, g: .35, at: .02, fl: 400 }
    ], { drive: 1.6, peak: .8 }],
    whL: [.24, r => [
      { k: 'n', b: 'b', f: 700, f2: 1900 * j(r, .12), up: 1, a: .07, sh: 2, d: .03, q: 1.3, g: 1 }, { k: 'n', b: 'h', f: 5000, a: .072, sh: 3, d: .018, g: .3 }
    ], { drive: 1, peak: .5 }],
    whH: [.36, r => [
      { k: 'n', b: 'b', f: 260, f2: 900 * j(r, .12), up: 1, a: .11, sh: 2.2, d: .05, q: 1.1, g: 1.4 }, { k: 'n', b: 'b', f: 900, f2: 2600, up: 1, a: .115, sh: 3, d: .03, q: 1, g: .7 },
      { k: 'n', b: 'b', f: 1500, q: .8, a: .08, d: .07, g: .5, at: .03, fl: 640 }
    ], { drive: 1, peak: .6 }],
    whK: [.42, r => [
      { k: 'n', b: 'b', f: 170, f2: 620 * j(r, .12), up: 1, a: .13, sh: 2, d: .065, q: 1, g: 1.7 }, { k: 'n', b: 'b', f: 700, f2: 1800, up: 1, a: .135, sh: 3, d: .04, q: 1, g: .7 },
      { k: 'n', b: 'b', f: 1200, q: .8, a: .09, d: .09, g: .7, at: .04, fl: 900 }
    ], { drive: 1, peak: .66 }],
    cloth: [.26, r => [
      { k: 'n', b: 'b', f: 1500 * j(r, .3), q: .6, a: .03, d: .05, g: 1, fl: 520 }, { k: 'n', b: 'h', f: 4200, a: .02, d: .04, g: .4, fl: 380 }
    ], { drive: 1, peak: .4 }],
    stepHard: [.16, r => [
      { k: 'c', n: 3, span: .01, f: 2600, g: 1.1 }, { k: 'n', b: 'b', f: 420 * j(r, .2), q: 1.2, d: .02, g: 1.4 }, { k: 's', f: 130 * j(r, .1), f2: 80, d: .022, g: .5 },
      { k: 'n', b: 'b', f: 3200, q: .8, a: .012, d: .03, g: .25, at: .03, fl: 300 }
    ], { drive: 1.2, peak: .5 }],
    stepBare: [.14, r => [
      { k: 'n', b: 'b', f: 1100 * j(r, .2), q: 1, d: .008, g: 1.4 }, { k: 'n', b: 'b', f: 300 * j(r, .15), q: 1, d: .02, g: 1.2 }, { k: 's', f: 110, f2: 70, d: .02, g: .5 }
    ], { drive: 1.2, peak: .5 }],
    stepSoft: [.2, r => [
      { k: 'n', f: 380 * j(r, .2), a: .004, d: .035, g: 1.2 }, { k: 'n', b: 'b', f: 1700, q: .7, a: .01, d: .03, g: .25, fl: 300 }
    ], { drive: 1, peak: .4 }],
    fall: [.7, r => [
      { k: 'n', b: 'b', f: 900 * j(r, .1), q: .7, d: .02, g: 2 }, { k: 'n', b: 'b', f: 260 * j(r, .1), q: .7, d: .08, g: 2.6 }, { k: 's', f: 115, f2: 45, ft: .12, d: .11, g: 1.2 },
      { k: 'n', b: 'b', f: 600, q: .7, d: .04, g: 1.5, at: .055 * j(r, .3) }, { k: 'n', b: 'b', f: 210, q: .8, d: .06, g: 1.3, at: .06 }, { k: 'c', n: 14, span: .35, at: .05, f: 2600, g: .35, pw: 1.2 }
    ], { drive: 2 }],
    wall: [1.1, r => [
      { k: 'n', b: 'h', f: 2000, d: .005, g: 1.6 }, { k: 'n', b: 'b', f: 1100, q: .6, d: .04, g: 3 }, { k: 'n', b: 'b', f: 300, q: .7, d: .12, g: 3 }, { k: 's', f: 95, f2: 36, ft: .2, d: .2, g: 1.4 },
      { k: 'm', m: [[187, .16, .6], [311, .12, .5], [523, .07, .35], [871, .05, .25]], g: .7 }, { k: 'c', n: 46, span: .75, at: .03, f: 2300, g: .75, pw: 2, d: .006 }
    ], { drive: 2.4 }],
    parry: [1.2, r => [
      { k: 'n', b: 'h', f: 4200, d: .006, g: 1.5 }, { k: 'm', j: .004, m: [[1180, .10, .7], [1873, .22, .8], [2741, .30, .7], [3907, .22, .5], [5233, .14, .35], [7013, .08, .25]], g: .55 },
      { k: 's', f: 180, f2: 70, d: .06, g: .9 }, { k: 'n', b: 'b', f: 600, q: .8, d: .025, g: 1.5 }
    ], { drive: 1.4, peak: .8 }],
    counter: [.9, r => [
      { k: 'n', b: 'h', f: 3000, d: .005, g: 1.3 }, { k: 'm', j: .006, m: [[146, .28, .9], [219, .2, .6], [415, .14, .5], [933, .1, .35], [1710, .07, .3]], g: .6 }, { k: 's', f: 120, f2: 48, d: .14, g: 1 },
      { k: 'n', b: 'b', f: 1900, q: .7, d: .05, g: 1.2 }
    ], { drive: 1.8, peak: .7 }],
    ko: [2.4, r => [
      { k: 'n', b: 'h', f: 1800, d: .008, g: 1.8 }, { k: 'n', b: 'b', f: 1000, q: .6, d: .05, g: 3.2 }, { k: 'n', b: 'b', f: 280, q: .7, d: .16, g: 3 }, { k: 's', f: 140, f2: 30, ft: .7, d: .5, g: .9 },
      { k: 's', f: 280, f2: 60, ft: .5, d: .3, g: .6 }, { k: 'c', n: 30, span: .3, at: .01, f: 1600, g: 2 }, { k: 'n', f: 1600, f2: 120, d: .7, g: .8, at: .03 }
    ], { drive: 2.6 }],
    riser: [.8, r => [
      { k: 'n', b: 'b', f: 300, f2: 5200, up: 1, a: .72, sh: 2.2, d: .03, q: 1.4, g: 1.1 }, { k: 's', f: 55, f2: 220, up: 1, a: .72, sh: 1.5, d: .03, g: .35 },
      { k: 's', f: 55.7, f2: 224, up: 1, a: .72, sh: 1.5, d: .03, g: .35 }
    ], { drive: 1.8, peak: .55, fade: .02 }],
    drop: [1.5, r => [
      { k: 'n', b: 'h', f: 2200, d: .006, g: 1.2 }, { k: 's', f: 110, f2: 34, ft: .5, d: .45, g: 1.3 }, { k: 's', f: 220, f2: 70, ft: .3, d: .2, g: .5 }, { k: 'n', f: 900, f2: 160, d: .4, g: .9 },
      { k: 'n', b: 'b', f: 1100, f2: 500, q: .6, d: .13, g: 3.4 } // the part of the blow a phone can play
    ], { drive: 2.4, peak: .85 }],
    fire: [.7, r => [
      { k: 'n', b: 'b', f: 300, f2: 900, up: 1, a: .05, d: .16, q: .7, g: 1.6, fl: 700 }, { k: 'n', b: 'h', f: 3000, a: .04, d: .12, g: .3, fl: 260 }, { k: 'c', n: 16, span: .5, f: 3200, g: .7, pw: 1 }
    ], { drive: 1.6, peak: .6 }],
    water: [.8, r => [
      { k: 'n', b: 'b', f: 1500, f2: 500, a: .004, d: .12, q: .6, g: 1.6, fl: 330 }, { k: 's', f: 160, f2: 60, d: .07, g: .8 },
      ...Array.from({ length: 14 }, () => ({ k: 's', at: .02 + r() * .4, f: 500 + r() * 900, f2: 900 + r() * 1500, up: 1, a: .012, d: .014, g: .22 }))
    ], { drive: 1.5, peak: .65 }],
    glass: [.5, r => [
      { k: 'n', b: 'h', f: 4500, d: .003, g: .9 }, { k: 'm', j: .05, m: [[2210, .06, .6], [3390, .09, .6], [4870, .07, .5], [6650, .05, .35]], g: .5 }, { k: 'n', b: 'b', f: 700, q: 1, d: .02, g: .8 }
    ], { drive: 1.2, peak: .5 }],
    ram: [.25, r => [
      { k: 'n', b: 'b', f: 2600, q: 1.4, d: .006, g: 1.8 }, { k: 'm', j: .05, m: [[1420, .018, .8], [2330, .014, .7], [3710, .01, .5]], g: .7 },
      { k: 'n', b: 'b', f: 2100, q: 1.5, d: .005, g: 1.1, at: .028 * j(r, .4) }, { k: 'n', b: 'b', f: 500, q: 1, d: .012, g: .9 }
    ], { drive: 1.4, peak: .6 }],
    plush: [.3, r => [
      { k: 'n', f: 420, a: .003, d: .05, g: 1.7 }, { k: 's', f: 120, f2: 62, d: .05, g: .9 }, { k: 'n', b: 'b', f: 1500, q: .7, a: .012, d: .06, g: .6, fl: 420 }, { k: 'n', b: 'b', f: 680, q: .7, a: .002, d: .032, g: 1.9 } // the soft slap of the fur: all a phone can play of it
    ], { drive: 1.5, peak: .8 }],
    // what the fighters are made of and what they throw
    zap: [.46, r => [ // a spark jumps: snap, arc, scattered crackle
      { k: 'n', b: 'h', f: 4200, d: .0025, g: 1.5 }, { k: 's', f: 2600, f2: 260, ft: .03, d: .016, g: .5 }, { k: 'z', f: 116 * j(r, .12), d: .085, g: 1.1, p: 90, fl: 700 }, { k: 'z', f: 231 * j(r, .1), at: .03, d: .06, g: .5, p: 60, fl: 420 },
      { k: 'n', b: 'b', f: 2600, q: .8, d: .05, g: .6, fl: 260 }, { k: 'c', n: 26, span: .36, at: .004, f: 3300, q: 2.4, g: 1.1, pw: 1.5, d: .002 }
    ], { drive: 1.7, peak: .6 }],
    arc: [.7, r => [ // the same, held: the loop of a beam
      { k: 'z', f: 104, a: .02, h: .6, d: .03, g: .8, p: 60, fl: 900 }, { k: 'z', f: 156.5, a: .02, h: .6, d: .03, g: .5, p: 40, fl: 640 }, { k: 'n', b: 'b', f: 1900, q: .7, a: .02, h: .6, d: .03, g: .7, fl: 380 }, { k: 'c', n: 34, span: .64, f: 3000, g: .7, pw: 1, d: .002 }
    ], { drive: 1.5, peak: .6, fade: .03 }],
    wind: [.85, r => [ // a gust that swells, whistles round an edge and throws grit
      { k: 'n', b: 'b', f: 260, f2: 980 * j(r, .12), up: 1, a: .13, sh: 1.4, d: .17, q: 1.2, g: 1.5 }, { k: 'n', b: 'b', f: 900, f2: 2300 * j(r, .1), up: 1, a: .15, sh: 1.8, d: .12, q: 1.6, g: .7 },
      { k: 'n', b: 'b', f: 820, f2: 1500 * j(r, .12), up: 1, a: .14, d: .16, q: 11, g: .55 }, { k: 'c', n: 14, span: .5, at: .09, f: 3000, g: .3, pw: 1.2, d: .002 }
    ], { drive: 1.1, peak: .6 }],
    steam: [.8, r => [ // a valve opens
      { k: 'n', b: 'h', f: 3000, a: .01, h: .07, d: .14, g: .5 }, { k: 'n', b: 'b', f: 2500 * j(r, .12), q: 1.1, a: .014, h: .05, d: .17, g: 1.6, fl: 180 }, { k: 'n', b: 'b', f: 700, q: .9, a: .003, d: .035, g: .7 }
    ], { drive: 1.1, peak: .5 }],
    plate: [.26, r => [ // armour: a dull clank over padding, never a bell
      { k: 'n', b: 'h', f: 3200, d: .0015, g: .9 }, { k: 'm', j: .05, m: [[415, .026, .7], [890, .03, .7], [1510, .024, .6], [2640, .018, .45], [4120, .012, .25]], g: .6 }, { k: 'n', b: 'b', f: 640 * j(r, .12), q: 1, d: .016, g: 1.6 }
    ], { drive: 1.5, peak: .7 }],
    chain: [.34, r => [ // loose links
      ...Array.from({ length: 9 }, (_, i) => ({ k: 'm', j: .09, at: i * .02 + r() * .022, g: .2 + .3 * r() * (1 - i / 11), m: [[2350, .016, .6], [3480, .022, .7], [5200, .014, .5]] })), { k: 'n', b: 'b', f: 3000, q: 1, a: .01, d: .07, g: .35, fl: 300 }
    ], { drive: 1.2, peak: .4 }],
    tech: [.36, r => [ // electronics: a relay, a servo running up, a burst of data
      { k: 'n', b: 'b', f: 2400, q: 1.4, d: .004, g: 1.4 }, { k: 'z', f: 170, f2: 430 * j(r, .1), up: 1, a: .15, d: .035, g: .55, p: 6 },
      ...Array.from({ length: 7 }, (_, i) => ({ k: 's', at: .03 + i * .027, f: 700 * Math.pow(2, r() * 2), a: .002, h: .012, d: .004, g: .3 })), { k: 'n', b: 'b', f: 3400, q: 2, at: .03, a: .01, h: .14, d: .03, g: .3, fl: 130 }
    ], { drive: 1.4, peak: .5 }],
    slap: [.18, r => [
      { k: 'n', b: 'h', f: 2400, d: .004, g: 1.2 }, { k: 'n', b: 'b', f: 1500 * j(r, .15), q: .9, d: .012, g: 2.2 }, { k: 'n', b: 'b', f: 900, q: 1, d: .016, g: 1, at: .007 }
    ], { drive: 1.8, peak: .8 }],
    leather: [.16, r => [
      { k: 'n', b: 'b', f: 620 * j(r, .1), q: 1.3, d: .018, g: 2 }, { k: 'n', b: 'b', f: 1800, q: 1, d: .007, g: 1.1 }
    ], { drive: 1.6, peak: .8 }],
    breath: [.3, r => [
      { k: 'n', b: 'b', f: 1700 * j(r, .15), q: 1.6, a: .012, d: .045, g: 1 }, { k: 'n', b: 'b', f: 3600, q: 1.6, a: .01, d: .035, g: .5 }
    ], { drive: 1, peak: .4 }],
  };

  // A crowd made from the fighters' own shouts: n voices, cut into short grains, stretched, slowed and low-passed until no single one stands out.
  // o: lo, hi speed    rise seconds over which they join in    len seconds each    lp low-pass    C: the clips, silence trimmed
  function crowd(sec, n, o, C, seed) {
    const r = rng(seed * 2654435761), x = new Float32Array(sec * R | 0), gr = .14 * R | 0, hop = gr >> 1;
    for (let i = 0; i < n; i++) {
      const d = C[r() * C.length | 0], rt = o.lo + (o.hi - o.lo) * r(), t0 = o.rise * Math.pow(r(), .8) * R | 0, L = Math.min(o.len * (.6 + .6 * r()) * R | 0, x.length - t0), g = .3 + .7 * r(), span = Math.max(1, d.length * .45 - gr * rt);
      for (let h = 0; h < L; h += hop) {
        const s = (.12 * d.length + h / L * span + (r() - .5) * .03 * R) | 0, e = Math.min(1, h / (.15 * L + 1)) * Math.pow(1 - h / L, .8);
        for (let q = 0; q < gr && t0 + h + q < x.length; q++) { const p = s + q * rt, a = p | 0; if (a < 0 || a + 1 >= d.length) break; x[t0 + h + q] += g * e * (.5 - .5 * Math.cos(2 * Math.PI * q / gr)) * (d[a] + (d[a + 1] - d[a]) * (p - a)); }
      }
    }
    let a = 0, b = 0, l = 0, pk = 0; const k = 1 - Math.exp(-2 * Math.PI * o.lp / R), kh = 1 - Math.exp(-2 * Math.PI * 180 / R);
    for (let i = 0; i < x.length; i++) { a += k * (x[i] - a); b += k * (a - b); l += kh * (b - l); x[i] = b - l; pk = Math.max(pk, Math.abs(x[i])); }
    return x.map(v => v * .7 / pk);
  }
  // the last second is folded over the first, so it loops without a seam
  function loop(x) { const n = x.length - R, y = x.slice(0, n); for (let i = 0; i < R; i++) { const k = i / R; y[i] = x[i] * Math.sqrt(k) + x[n + i] * Math.sqrt(1 - k); } return y; }

  // the echo of a room, left and right: three bands of noise that die away at their own speed, after five reflections from the walls
  function room(rt, sr, seed) {
    const r = rng(seed * 2654435761), L = Math.floor(sr * Math.max(...rt) * .8), k1 = 1 - Math.exp(-2 * Math.PI * 400 / sr), k2 = 1 - Math.exp(-2 * Math.PI * 3000 / sr), dec = rt.map(v => Math.exp(-6.9 / (v * sr))), pre = Math.floor(sr * .012);
    return [0, 1].map(c => {
      const d = new Float32Array(L); let lo = 0, hi = 0, e0 = 1, e1 = 1, e2 = 1;
      for (let i = pre; i < L; i++) { const x = r() * 2 - 1; lo += k1 * (x - lo); hi += k2 * (x - hi); d[i] = (lo * 2.6 * e0 + (hi - lo) * e1 + (x - hi) * .5 * e2) * .5; e0 *= dec[0]; e1 *= dec[1]; e2 *= dec[2]; }
      for (let i = 0; i < 5; i++) { const p = Math.floor(sr * (.009 + i * .0095 + r() * .006 * (c ? 1 : -.5))); if (p < L) d[p] += (.5 - i * .0875) * (i % 2 ? -1 : 1) * 2; }
      for (let i = 0, n = Math.floor(L * .1); i < n; i++) d[L - 1 - i] *= i / n;
      return d;
    });
  }

  // what gets baked, most needed first. Long or rare sounds have fewer takes, the rest four; a weak phone gets half
  const ORDER = [...new Set(['hitL', 'hitM', 'hitH', 'hitX', 'blockL', 'blockH', 'whL', 'whH', 'whK', 'fall', 'wall', 'ko', ...Object.keys(S)])], RARE = { hitX: 2, wall: 2, ko: 2, drop: 2, riser: 1, counter: 2, arc: 1, parry: 2, glass: 2, water: 3, wind: 3, steam: 3, fire: 3, tech: 3, plush: 3, fall: 3 };
  const jobs = lite => ORDER.flatMap(n => Array.from({ length: Math.ceil((RARE[n] || 4) / (lite ? 2 : 1)) }, (_, v) => [n, v]));
  const make = (n, v) => bake(...S[n], v + 1);
  // clips: [{ id, kind, d }]. cheer for a win, ooh for a wall or a big combo, murmur for the whole fight
  const CROWD = {
    cheer: c => crowd(2.6, 70, { lo: .8, hi: 1.5, rise: .35, len: 1.9, lp: 3200 }, c.filter(q => q.kind === 'e2' || q.kind === 'p2').map(q => q.d), 1),
    ooh: c => crowd(1.6, 44, { lo: .62, hi: 1, rise: .1, len: 1.2, lp: 1600 }, c.filter(q => /2$/.test(q.kind) && q.id !== 'muse' && q.id !== 'gemini').map(q => q.d), 2),
    murmur: c => loop(crowd(6, 160, { lo: .5, hi: .85, rise: 5.2, len: .7, lp: 900 }, c.map(q => q.d), 3)),
  };
  return { R, rng, layer, bake, S, crowd, ORDER, jobs, make, CROWD, room };
}
const SfxBank = sfxBankCore();
if (typeof module !== 'undefined') module.exports = SfxBank;
