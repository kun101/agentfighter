STATUS 11:05: item 1 (portraits in src3d/index.js) is DONE.

# Requests from `hud` (js/ui.js, css/style.css, js/fonts.js)

## 1. src3d/index.js: chest-up cut-out portraits (sys_ui MUST 2). MOST IMPORTANT, the new HUD is built around it
Replace `snap()` and `FRAME` (everything from `function snap(e) {` up to the line before `G3.debug = `) with the code below.
Tested on a copy of the repo: all six fighters, `angry`, `hurt` and the Remix skin, on white, black and grey: no box, no fringe, flames and quills kept.
`python3 /home/user/work3d/requests/hud_portrait_patch.py /home/user/agentfighter/src3d/index.js` makes exactly this change (then `npm run -s build:3d`).
js/ui.js works with the old square shots too (it tells them apart by their size), so the order does not matter.

```js
function snap(e) {
  const N = 448, BG = [13, 11, 17]; if (!studio) { const sc = new THREE.Scene(), L = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); sc.add(l); return l; };
    studio = { post: new Post(R), rt: new THREE.WebGLRenderTarget(N, N, { depthBuffer: false }), cut: new THREE.WebGLRenderTarget(N, N, { samples: 4 }), sc, cam: new THREE.PerspectiveCamera(20, 1, .1, 30), bg: new THREE.Color('#0d0b11') }; studio.post.size(N, N); studio.post.fin.uniforms.vig.value = 0;
    sc.environment = pm.fromScene(envScene('observatory'), .03).texture; L('#ffe6c4', 4.2, 2.5, 4, 5); studio.rim = L('#fff', 7, -4, 2.5, -4); L('#7fb4ff', 4.5, 5, 2.5, -3); }
  const { sc, post: P, rt, cut } = studio, a = new Actor3D(e.def, { lite: true, shells: 10 }); studio.rim.color.set(e.def.color).lerp(new THREE.Color('#fff'), .4); sc.background = studio.bg; sc.add(a.root); const pose = idlePose(20, e.def);
  for (let i = 0; i < 3; i++) a.update(pose, { dt: 1, speed: 1, face: 1, x: 0, y: 0, z: 0, scale: 1, grounded: true, strike: false, expr: e.expr, blink: false, t: 20, yaw: 58, yawK: 1, look: 40, reset: true });
  a.root.updateMatrixWorld(true); const h = a.bones.head.getWorldPosition(new THREE.Vector3()), f = FRAME[e.id] || [0, -.03, 4.2]; studio.cam.position.set(h.x + f[0] + .25, h.y + f[1] + .02, f[2]); studio.cam.lookAt(h.x + f[0], h.y + f[1], 0); studio.cam.updateMatrixWorld();
  // two pictures: the finished one on a near-black ground, and the bare figure, whose alpha is the cut-out
  const tm = R.toneMapping, cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(), px = new Uint8Array(N * N * 4), al = new Uint8Array(N * N * 4); R.toneMapping = THREE.NoToneMapping; P.render(sc, studio.cam, rt); R.readRenderTargetPixels(rt, 0, 0, N, N, px);
  sc.background = null; R.setClearColor(0, 0); R.setRenderTarget(cut); R.clear(); R.render(sc, studio.cam); R.readRenderTargetPixels(cut, 0, 0, N, N, al); R.setRenderTarget(null); R.setClearColor(cc, ca); R.toneMapping = tm; sc.remove(a.root); a.dispose();
  // light without a body (flames, crystal, glow) counts by its brightness; the ground is taken back out of every edge pixel
  e.c.width = e.c.height = N; const x = e.c.getContext('2d'), im = x.createImageData(N, N), D = im.data; for (let y = 0; y < N; y++) for (let i = 0; i < N; i++) { const s = ((N - 1 - y) * N + i) * 4, d = (y * N + i) * 4, l = (Math.max(px[s], px[s + 1], px[s + 2]) - 26) / 255 * 1.4, k = Math.min(1, Math.max(al[s + 3] / 255, l)); if (k < .02) continue; for (let c = 0; c < 3; c++) D[d + c] = (px[s + c] - BG[c] * (1 - k)) / k; D[d + 3] = k * 255; }
  x.putImageData(im, 0, 0); e.ok = true; if (G3.onPortrait) G3.onPortrait();
}
// chest-up: the head fills under half of the picture and both shoulders are in it
const FRAME = { claude: [-.05, -.06, 2.95], gpt: [.02, -.07, 2.35], gemini: [0, .08, 3.6], grok: [0, -.05, 2.5], deepseek: [0, 0, 3.45], muse: [.04, -.06, 4.3] };
```

## 2. js/fight.js, draw half (sys_ui 6 and 7). Small edits, each one line
- `disp()` no longer outlines. `sw` alone does nothing now; a thin rim needs `stroke: '#0d0b11'` and is capped at 6% of the size. Nothing breaks if you leave the old `sw` / `drop` options in.
- `bigText` is a cached steel sprite now. `text: '#FFD02E'` or `hot: 1` gives the hot-metal face. Sizes: ROUND 84, FIGHT 150, K.O. 190 at `H*.76`; add `hot: 1` to K.O.
- `drawHUD` combo counter: number 58 in `#fff`, HITS 20 beside it, rank word 24 in its colour, total damage 20 in `#ffc247`; every size through `lab(n)` (global in ui.js, 12 px minimum). No `drop`.
- `words_`: outside training skip `p.type === 'num'` when drawing (do not stop creating the parts).
- On-glass sentences (`tr.data` lines, REPLAY, recording): `lab(17)` / `lab(20)` and `font: 'ui'`.

## 3. js/effects.js, `drawPart`
- `num`: `disp(ctx, p.text, 0, 0, p.size, p.col, { align: 'center', stroke: '#0d0b11' })`.
- `text`: `font: 'ui'`, size 22, `#fff`, then a 3-unit line in `p.col` below; slide 14 units and fade instead of `Ease.outBack`.

## 4. js/menus.js
- `VsScene.enter` and the quick gauntlet path: `for (const d of [this.p1, this.p2]) { G3.portrait(d, 'angry'); G3.portrait(d, 'hurt'); }`, so the busts are ready when the bars slide in. (The HUD also asks for them during the intro.)
- `head(id, { k })`: `k` is gone, the option can be deleted from the callers.
- `glass(ctx, pts)` ignores its colour argument now.
- New style hooks: every `.big .row .slab .skip .tabs button .mini button` is a leaning steel plate drawn in `::before`; set `--face` to change the plate, never `background`. `.sel` is the only amber one. `.tile` uses `--k` (height / width) for its shape, not `aspect-ratio`.
- For canvas text on a picture: `hudWord`, `vramp`, `metal`, `grain`, `shade(col, k)` in ui.js are free to use.
