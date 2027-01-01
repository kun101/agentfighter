'use strict';
// ---------- Boot, responsive layout & main loop ----------
(function () {
  const canvas = document.getElementById('game'), deck = document.getElementById('deck'), probe = document.getElementById('safe');
  const gl = document.getElementById('gl'), in3 = typeof G3 !== 'undefined' && G3.init(gl, TOUCH); if (!in3) gl.remove();
  const ctx = canvas.getContext('2d', { alpha: in3 });
  let rs = 1, qualityCap = TOUCH ? 1.75 : 2;
  const css = (e, k, v) => { if (e.style[k] !== v) e.style[k] = v; };

  // Menus use the whole window at any shape. Fights keep a 540-unit-tall view and take as much width as the
  // screen offers; on an upright phone the fight sits on top and the space below becomes the control deck.
  function layout() {
    const vw = window.innerWidth, vh = window.innerHeight, cs = getComputedStyle(probe);
    const v = { vw, vh, portrait: vw < vh * .95, st: parseFloat(cs.paddingTop) || 0, sr: parseFloat(cs.paddingRight) || 0, sb: parseFloat(cs.paddingBottom) || 0, sl: parseFloat(cs.paddingLeft) || 0 };
    const fight = !!(Game.scene && Game.scene.fightView);
    let cw = vw, ch = vh, x = 0, y = 0, scale;
    if (fight && v.portrait) {
      W = 660; H = 540; scale = vw / W; ch = Math.round(H * scale);
      const room = vh - v.st - ch, want = Input.device === 'touch' || TOUCH ? Math.max(300, vh * .4) : 0;
      y = Math.round(v.st + Math.max(0, Math.min(room * .09, room - want)));
    } else if (fight) {
      const a = clamp(vw / vh, 1.3, 2.32);
      W = Math.round(540 * a); H = 540; scale = Math.min(vw / W, vh / H);
      cw = Math.round(W * scale); ch = Math.round(H * scale); x = Math.round((vw - cw) / 2); y = Math.round((vh - ch) / 2);
    } else if (v.portrait) { W = 540; H = Math.round(540 * vh / vw); scale = vw / W; } else { H = 540; W = Math.round(540 * vw / vh); scale = vh / H; }
    v.gameBottom = y + ch;
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    rs = clamp(scale * dpr, 0.5, qualityCap);
    if (!fight) rs = Math.min(rs, Math.sqrt(3.2e6 / (W * H)));
    const pw = Math.round(W * rs), ph = Math.round(H * rs);
    if (canvas.width !== pw || canvas.height !== ph) { canvas.width = pw; canvas.height = ph; }
    css(canvas, 'width', cw + 'px'); css(canvas, 'height', ch + 'px');
    css(canvas, 'transform', `translate(${x}px,${y}px)`);
    if (in3) { const hi = Settings.gfx === 1, lo = Settings.gfx === 2 || (!hi && Render.lite); gl.hidden = !in3d(); G3.setTier(lo ? 0 : TOUCH && !hi ? 1 : 2); const q = Math.min(1, Math.sqrt((lo ? 5e5 : TOUCH && !hi ? 1.1e6 : 2.4e6) / (pw * ph))); css(gl, 'width', cw + 'px'); css(gl, 'height', ch + 'px'); css(gl, 'transform', `translate(${x}px,${y}px)`); G3.size(pw * q, ph * q); }
    Render.px = rs; Render.rs = clamp(Math.ceil(rs * 2) / 2, 1, TOUCH ? 1.5 : 2);
    Render.insL = Math.max(0, v.sl - x) / scale; Render.insR = Math.max(0, v.sr - x) / scale; Render.insT = Math.max(0, v.st - y) / scale;
    Render.portrait = v.portrait; Render.scale = scale;
    document.body.classList.toggle('portrait', v.portrait);
    document.body.style.setProperty('--game-top', y + 'px'); document.body.style.setProperty('--game-bottom', v.gameBottom + 'px');
    deck.hidden = !(fight && v.portrait);
    Touch.layout(v);
  }
  let queued = false;
  window.TF_layout = layout;
  const relayout = () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; layout(); }); } };
  window.addEventListener('resize', relayout);
  window.addEventListener('orientationchange', () => setTimeout(relayout, 250));
  if (window.visualViewport) window.visualViewport.addEventListener('resize', relayout);

  // Adaptive quality, judged on the MEDIAN frame time so one-off spikes never count. Each step down is checked:
  // if it did not make frames faster (iPhone Low Power Mode caps every page at 30 fps) it is undone for good.
  const perf = { buf: [], ms: 0, was: 0, undo: null, locked: false };
  function trackPerf(dt) {
    if (perf.locked) return;
    perf.buf.push(dt); perf.ms += dt;
    if (perf.buf.length < 90 && (perf.ms < 1500 || perf.buf.length < 8)) return;
    const med = perf.buf.sort((a, b) => a - b)[perf.buf.length >> 1];
    perf.buf = []; perf.ms = 0;
    if (perf.undo && med > perf.was * .93) { qualityCap = perf.undo.cap; Render.lite = perf.undo.lite; perf.locked = true; layout(); return; }
    perf.undo = null;
    if (med < 18.5 || (Render.lite && qualityCap <= .75)) return;
    perf.undo = { cap: qualityCap, lite: !!Render.lite }; perf.was = med;
    if (med > 24) Render.lite = true;
    qualityCap = Math.max(.75, Math.min(qualityCap, rs) * (med > 30 ? .65 : .82)); layout();
  }

  // No usable graphics chip: below about 15 fps for some seconds, even on the light setting, the hand-drawn version takes over.
  const slow = { n: 0, ms: 0 };
  function tooSlow(dt) {
    if (!in3 || !in3d() || Settings.gfx === 1 || dt > 8000) return;
    slow.n++; slow.ms += dt; if (slow.ms < 3000) return;
    const avg = slow.ms / slow.n; slow.n = slow.ms = 0;
    if (avg < 66 || Game.scene.t < 30) return;
    if (!Render.lite) { Render.lite = true; layout(); return; }
    G3.off = true; layout(); UI.toast('Switched to 2D graphics', 'This device was too slow for 3D. You can change it in Options.', '#FFD02E');
  }

  const seen = new Set();
  function report(e) {
    const k = String(e && e.stack || e);
    if (seen.has(k)) return;
    seen.add(k); console.error('[TechFighter]', e);
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { if (Game.scene instanceof FightScene) Game.scene.autoPause(); Sound.suspend(); } else Sound.resume();
  });

  const STEP = 1000 / 60;
  let last = performance.now(), acc = 0;
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = now - last;
    acc += Math.min(100, dt); last = now;
    if (!document.hidden && Game.scene instanceof FightScene && !Game.scene.paused) { if (dt < 500) trackPerf(dt); tooSlow(dt); }
    let steps = 0;
    while (acc >= STEP - .5 && steps < 4) {
      try { Input.poll(); UI.update(); Game.scene.update(); } catch (e) { report(e); }
      acc = Math.max(0, acc - STEP); steps++;
    }
    if (steps === 4) acc = 0;
    if (!steps) return; // 90-144 Hz screens: nothing changed, so skip the redraw and save battery
    try {
      // on-demand sprite baking gets ~6ms per frame on average (2 bakes on fast machines, fewer on slow ones)
      Render.frameNo = (Render.frameNo || 0) + 1;
      Render.bakeBudget = Render.bakeAvg <= 3 ? 2 : (Render.frameNo % Math.ceil(Render.bakeAvg / 6) === 0 ? 1 : 0);
      Render.warmMs = 6;
      ctx.setTransform(rs, 0, 0, rs, 0, 0);
      ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = true;
      const shoot = in3 && in3d() && !Game.scene.fightView; window.POSE_SMOOTH = shoot;
      Game.scene.draw(ctx); window.POSE_SMOOTH = false;
      if (shoot && Game.scene.t != null) menu3d(Game.scene);
      // background sprite baking: each frame earns warmMs of credit and a bake spends its measured cost, so
      // slow machines simply bake less often instead of dropping frames
      if (Render.warmQ.length) {
        Render.warmCredit = Math.min(Render.warmCredit + Render.warmMs, Math.max(Render.warmMs * 3, Render.bakeAvg));
        while (Render.warmQ.length && Render.warmCredit >= Render.bakeAvg) {
          const t0 = performance.now();
          Render.warmQ.shift()();
          const cost = performance.now() - t0;
          Render.bakeAvg = Render.bakeAvg * 0.9 + cost * 0.1;
          Render.warmCredit -= cost;
        }
      } else Render.warmCredit = 0;
    } catch (e) { report(e); if (ctx.reset) ctx.reset(); }
  }
  window.TechFighter = { Game, Settings, Progress, Input, Sound };
  if (in3) { G3.stage('core'); G3.preload(ROSTER.map(c => c.id)); }
  FontsReady.then(() => { Game.go(new TitleScene()); document.body.classList.add('ready'); requestAnimationFrame(frame); });

  // installed as an app (Add to Home Screen) it works offline
  if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol) && document.querySelector('link[rel=manifest]')) navigator.serviceWorker.register('sw.js').catch(() => {});
})();
