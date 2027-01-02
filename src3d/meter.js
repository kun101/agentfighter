// What a frame costs, for ?perf=1 and tests/perf.js: draw calls, triangles and memory on the graphics chip.
const BPP = { 0x8058: 4, 0x8C43: 4, 0x822B: 2, 0x8229: 1, 0x881A: 8, 0x8C3A: 4, 0x8051: 3, 0x8D62: 2, 0x81A5: 2, 0x81A6: 4, 0x88F0: 4, 0x8CAC: 4, 0x8814: 16, 0x822F: 4 }; // bytes per pixel of the formats three.js asks for
const SLOT = { 0x0DE1: 0x8069, 0x8513: 0x8514, 0x806F: 0x806A, 0x8C1A: 0x8C1D }, cube = t => t >= 0x8515 && t <= 0x851A ? 0x8513 : t;
// keeps a list of everything that lives on the chip; wrap before the first picture goes up
function ledger(gl) {
  const live = new Map(), wrap = (n, f) => { const o = gl[n].bind(gl); gl[n] = (...a) => { const r = o(...a); f(a); return r; }; }, tex = t => gl.getParameter(SLOT[t]), rb = () => gl.getParameter(0x8CA7), put = (k, q) => k && live.set(k, q), b = f => BPP[f] || 4;
  wrap('texStorage2D', ([t, l, f, w, h]) => { let n = 0; for (let i = 0; i < l; i++) n += Math.max(1, w >> i) * Math.max(1, h >> i); put(tex(t), { f, w, h, b: n * b(f) * (t === 0x8513 ? 6 : 1) }); });
  wrap('texStorage3D', ([t, , f, w, h, d]) => put(tex(t), { f, w, h, b: w * h * d * b(f) }));
  wrap('texImage2D', a => { if (a.length >= 9 && a[1] === 0) { const t = cube(a[0]); put(tex(t), { f: a[2], w: a[3], h: a[4], rt: 1, b: a[3] * a[4] * b(a[2]) * (t === 0x8513 ? 6 : 1) }); } });
  wrap('generateMipmap', ([t]) => { const q = live.get(tex(t)); if (q && q.rt && !q.mip) { q.mip = 1; q.b *= 4 / 3; } });
  wrap('renderbufferStorageMultisample', ([, s, f, w, h]) => put(rb(), { f, w, h, s, b: w * h * b(f) * Math.max(1, s) })); wrap('renderbufferStorage', ([, f, w, h]) => put(rb(), { f, w, h, s: 1, b: w * h * b(f) }));
  for (const n of ['deleteTexture', 'deleteRenderbuffer']) { const o = gl[n].bind(gl); gl[n] = t => { live.delete(t); o(t); }; }
  return live;
}
const megabytes = live => { let n = 0; for (const q of live.values()) n += q.b; return n / 1e6; };
// the small line on the screen: one picture of it from a real phone says more than every test here
export function meter(G3, R) {
  const gl = R.getContext(), live = ledger(gl), X = gl.getExtension('EXT_disjoint_timer_query_webgl2'), el = document.createElement('div'), buf = [], wait = []; let last = 0, gpu = 0, calls = 0, tris = 0, slow = 0;
  el.id = 'meter'; el.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:99;padding:2px 6px calc(2px + env(safe-area-inset-bottom));font:11px/1.3 monospace;color:#9f9;background:rgba(0,0,0,.7);pointer-events:none;text-align:center'; document.body.appendChild(el); R.info.autoReset = false;
  return { live, mb: () => megabytes(live), top(n = 8) { const m = {}; for (const q of live.values()) { const k = q.w + 'x' + q.h + (q.s ? ' target' : ''), r = m[k] = m[k] || [0, 0]; r[0]++; r[1] += q.b / 1e6; } return Object.entries(m).sort((a, b) => b[1][1] - a[1][1]).slice(0, n).map(([k, r]) => `${r[0]} of ${k}: ${Math.round(r[1])}`).join(', '); }, begin() { R.info.reset(); if (X && wait.length < 4) { const q = gl.createQuery(); gl.beginQuery(X.TIME_ELAPSED_EXT, q); wait.push(q); this.q = 1; } },
    end() {
      if (this.q) { gl.endQuery(X.TIME_ELAPSED_EXT); this.q = 0; } while (wait.length && gl.getQueryParameter(wait[0], gl.QUERY_RESULT_AVAILABLE)) { const q = wait.shift(); if (!gl.getParameter(X.GPU_DISJOINT_EXT)) gpu += (gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6 - gpu) * .1; gl.deleteQuery(q); }
      calls = R.info.render.calls; tris = R.info.render.triangles; const n = performance.now(), d = n - last; last = n; if (d < 2000) { buf.push(d); slow = Math.max(slow, d); } if (buf.length < 120) return;
      const s = buf.slice().sort((a, b) => a - b), f = x => x.toFixed(1); el.textContent = `${f(1000 / s[60])} fps  median ${f(s[60])}  p95 ${f(s[113])}  longest ${f(slow)} ms | ${gpu ? 'gpu ' + f(gpu) + ' ms | ' : ''}level ${G3.tier}  ${G3.w}x${G3.h} | ${calls} draws  ${Math.round(tris / 1000)}k triangles  ${Math.round(megabytes(live))} MB`; buf.length = 0; slow = 0;
    } };
}
