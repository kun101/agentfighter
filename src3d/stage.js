// A stage is a path-traced set split into depth layers. Each layer's picture is projected from the camera it was rendered with onto
// a card at its real distance, so the background keeps film lighting yet shifts with true parallax when the fight camera moves.
import * as THREE from 'three';
import { data, texture, image, bytes } from './assets.js';

const C = h => new THREE.Color(h), ENV = 1;
// Shadow tint, light tint and shadow lift of the picture: warm daylight, night, dry air, sea
const W = [[.94, .98, 1.10], [1.03, 1, .96], [.0045, .0045, .006]], N = [[.95, .98, 1.08], [1.01, 1, .99], [.0045, .0045, .007]], D = [[.97, 1, 1.05], [1.02, 1, .97], [.0035, .004, .005]], S = [[.94, 1, 1.06], [1.03, 1, .95], [.0035, .005, .0065]];
// sky: [top, horizon, ground]; key: [colour, power, x, y, z], always near white so skin keeps its colour; rimL/rimR: edge light on the left and right of every body;
// haze: air in front of far cards; gain/sat: cards, gk/gsat: floor picture; parts = what floats in the air
export const LOOK = {
  library: { sky: ['#20242c', '#8c7f70', '#2a241f'], key: ['#fff6ec', 3.85, -1.6, 4.6, 6.2], rimL: ['#a6bcf0', 6.6], rimR: ['#ffe6cc', 6.4], floor: '#5a4434', gloss: .35, parts: 'dust', pc: '#f0dcb8', accent: '#e0b478', haze: ['#7a776f', .005], gain: 0.88, sat: 0.84, gsat: 0.85, gk: 0.86, grade: W },
  city: { sky: ['#0a0720', '#6a2a9c', '#1b1030'], key: ['#f4efff', 3.5, 1.6, 4.8, 6.0], rimL: ['#35c8ff', 8.0], rimR: ['#ff4fc4', 8.0], floor: '#1a1526', gloss: .85, parts: 'rain', pc: '#9fd8ff', accent: '#ff5fd6', haze: ['#39415e', .009], gain: 0.9, sat: 0.84, gsat: 0.8, gk: 0.84, grade: N },
  observatory: { sky: ['#0b1030', '#5a62c8', '#20233f'], key: ['#f3f2ff', 3.75, -1.6, 4.8, 6.0], rimL: ['#ffcf8a', 6.8], rimR: ['#8fb0ff', 9.2], floor: '#3a3c58', gloss: .6, parts: 'dust', pc: '#cfd6ff', accent: '#a9b6ff', haze: ['#46526f', .006], gain: 0.95, sat: 0.80, gsat: 0.8, gk: 0.88, grade: N },
  launchpad: { sky: ['#6b3a2a', '#f0a26a', '#7a3a22'], key: ['#fff0e0', 3.8, 2.0, 4.6, 5.8], rimL: ['#ffae72', 7.4], rimR: ['#9cc4ff', 6.0], floor: '#8a4a30', gloss: .08, parts: 'dust', pc: '#ffc49a', accent: '#ff9a5a', haze: ['#cfa68c', .009], gain: 0.72, sat: 0.84, gsat: 0.8, gk: 0.85, grade: W },
  plaza: { sky: ['#2a1650', '#ff7a6a', '#4a1f5a'], key: ['#fff0e8', 3.75, -1.6, 4.6, 6.2], rimL: ['#7f9cff', 6.8], rimR: ['#ff7fb4', 7.2], floor: '#5a3a6a', gloss: .55, parts: 'petals', pc: '#ffb0cf', accent: '#ff7fb0', haze: ['#c98fb0', .010], gain: 0.42, sat: 0.74, gsat: 0.74, gk: 0.9, grade: N },
  runway: { sky: ['#3f7fd0', '#dff0ff', '#9fc0e0'], key: ['#fff6e8', 4.05, 2.0, 5.4, 5.4], rimL: ['#ffffff', 4.3], rimR: ['#bfe0ff', 3.6], floor: '#aab6c6', gloss: .3, parts: 'dust', pc: '#ffffff', accent: '#9fd6ff', haze: ['#c6d0d8', .0035], gain: 0.54, sat: 1.1, gsat: 1.1, gk: 0.95, grade: D },
  trench: { sky: ['#02060f', '#0c4a78', '#04121f'], key: ['#f6f8f2', 3.8, -1.4, 5.2, 5.8], rimL: ['#6f95ff', 6.8], rimR: ['#4fdcff', 8.0], floor: '#123244', gloss: .5, parts: 'bubbles', pc: '#bdf0ff', accent: '#45d8ff', haze: ['#34687a', .020], gain: 0.7, sat: 0.68, gsat: 0.8, gk: 0.8, grade: S },
  paris: { sky: ['#3a3560', '#ffb27a', '#5a4a4a'], key: ['#fff0dc', 3.8, 2.0, 4.6, 5.8], rimL: ['#ffb070', 7.6], rimR: ['#9db0ff', 7.0], floor: '#7a6a66', gloss: .45, parts: 'petals', pc: '#dca8a8', accent: '#ffb878', haze: ['#c8a294', .006], gain: 0.66, sat: 0.86, gsat: 0.9, gk: 1.0, grade: W },
  core: { sky: ['#0c0a14', '#8a5e62', '#1a141c'], key: ['#fff0f4', 3.35, 1.4, 4.8, 6.0], rimL: ['#3fd8ff', 8.4], rimR: ['#ff3f74', 8.8], floor: '#1c1a22', gloss: .6, parts: 'embers', pc: '#ffb088', accent: '#ff3b6c', haze: ['#54485a', .0032], gain: 0.62, sat: 0.84, gsat: 0.85, gk: 1.0, grade: N },
};
// the room fighters reflect: the stage's hue at low strength, a soft lamp in front and above, and a narrow strip in each edge colour so metal, glass and leather get clean highlights
export function envScene(k) {
  const L = LOOK[k], s = new THREE.Scene(), g = new THREE.SphereGeometry(20, 32, 24), p = g.attributes.position, col = new Float32Array(p.count * 3), t = new THREE.Color(), lu = c => c.r * .2126 + c.g * .7152 + c.b * .0722;
  const [a, b, c] = L.sky.map((h, i) => { const q = C(h), l = lu(q), m = [.16, .11, .04][i] * ENV / l, f = x => l + (x - l) * .3; return new THREE.Color(f(q.r) * m, f(q.g) * m, f(q.b) * m); });
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 20; if (y > 0) t.copy(b).lerp(a, Math.pow(y, .55)); else t.copy(b).lerp(c, Math.min(1, -y * 3)); col.set([t.r, t.g, t.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const lamp = (h, v, w, hh, x, y, z) => { const c2 = C(h), m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), new THREE.MeshBasicMaterial({ color: c2.multiplyScalar(v), side: THREE.DoubleSide })); m.position.set(x, y, z).setLength(13); m.lookAt(0, 1, 0); s.add(m); };
  lamp('#ffffff', 6, 3.2, 2, L.key[2], L.key[3], L.key[4]); lamp(L.rimL[0], 3, 1, 9, -9, 3, -6); lamp(L.rimR[0], 3, 1, 9, 9, 3, -6); lamp('#ffffff', 1.5, 12, 1.2, 0, 9, 1); return s;
}

// ---------- cards ----------
// A record made by the stage kit (l.kit) may carry: crop (only the used part of the picture is stored), emi (light mask: what really shines),
// live (small rectangles of light that buzz, scroll, breathe), sway (weed, flags), move (the whole card passes by, swings or bobs). See STAGEKIT.md.
const DEC = `vec3 dec(vec3 k){ return k * k * (k * .305306011 + .682171111) + k * .012522878; } float h11(float n){ return fract(sin(n * 78.233) * 43758.5453); }
float h21(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1., 0.)), f.x), mix(h21(i + vec2(0., 1.)), h21(i + vec2(1.)), f.x), f.y); }`;
const VS = `varying vec4 vP; varying vec3 vW; uniform mat4 uProj; uniform vec2 uShake; uniform vec4 uMv; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = vec3(w.x - modelMatrix[3].x, w.yz); vP = uProj * vec4(vW, 1.);
 vec2 q = vW.xy - uMv.zw; float c = cos(uMv.y), s = sin(uMv.y); w.xy += vec2(c * q.x - s * q.y, s * q.x + c * q.y) - q + vec2(uMv.x, 0.) + uShake; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `uniform sampler2D uMap; varying vec4 vP; varying vec3 vW; uniform float uCut, uDim, uSat, uTime, uGain, uBlur, uHot, uCalm, uEx; uniform vec4 uMist, uCrop, uSway; uniform vec2 uPx;
${DEC}
#ifdef EMI
uniform sampler2D uEmi;
#endif
#ifdef LIVE
uniform vec4 uLa[LIVE], uLb[LIVE];
#endif
vec4 S(vec2 p, float lod, out float m){ vec4 c = lod < 0. ? texture2D(uMap, p) : textureLod(uMap, p, lod);
#ifdef EMI
 m = lod < 0. ? texture2D(uEmi, p).r : textureLod(uEmi, p, max(0., lod - 1.)).r;
#elif defined(KIT)
 m = 0.;
#else
 m = smoothstep(.72, 1., max(c.r, max(c.g, c.b)));
#endif
 if (uCut > 0. && (min(p.x, p.y) < 0. || max(p.x, p.y) > 1.)) c.a = 0.; return c; }
float pulse(float m){ float f = 1.;
#ifdef LIVE
 float t = uTime / 60.; for (int i = 0; i < LIVE; i++) { vec4 a = uLa[i], b = uLb[i]; vec2 d = abs(vW.xy - a.xy) / a.zw; float in_ = 1. - smoothstep(.9, 1.02, max(d.x, d.y)), v = 1.; if (in_ <= 0.) continue;
  if (b.x < .5) { float s = t * b.y / 6. + b.z, r = fract(s) * 6., h = h11(floor(s) + b.z) * 5.; r -= h; v = 1. - b.w * (step(0., r) * step(r, .06) + step(.13, r) * step(r, .18)) * (1. - uCalm); }   // neon: two short dips every few seconds
  else if (b.x < 1.5) v = 1.;
  else if (b.x < 2.5) v = 1. + b.w * sin(t * 1.9 * b.y + b.z * 6.3);                                                   // lamp, screen: breathes
  else if (b.x < 3.5) { float s = t * b.y / 13. + b.z * 9., q = smoothstep(0., .03, fract(s)); v = 1. - b.w * mix(step(.6, h11(floor(s) - 1.)), step(.6, h11(floor(s))), q); }   // window: on and off
  else if (b.x < 4.5) v = 1. + b.w * (vn(vec2(t * 5. * b.y, b.z * 9.)) + .5 * vn(vec2(t * 11. * b.y, b.z * 5.)) - .75) * (1. - uCalm * .7);   // flame
  else if (b.x > 5.5) v = 1. + b.w * uEx * (.75 + .25 * sin(t * 6.9 * b.y));                                          // flares up in the big moments
  else v = 1. - b.w * smoothstep(.45, .55, abs(fract(t * b.y / 1.4 + b.z) * 2. - 1.));                                                                // beacon
  f *= mix(1., v, in_ * m); }
#endif
 return f; }
void main(){ vec2 uv = vP.xy / vP.w * .5 + .5, q = vec2(0.);
 if (uSway.x > 0.) uv.x += sin(uTime / 60. * uSway.y + vW.y * 1.7 + vW.x) * uSway.x * smoothstep(uSway.z, uSway.w, vW.y) * uPx.x;
#ifdef LIVE
 for (int i = 0; i < LIVE; i++) { vec4 a = uLa[i], b = uLb[i]; if (b.x < .5 || b.x > 1.5) continue; vec2 d = vW.xy - a.xy; if (abs(d.x) > a.z || abs(d.y) > a.w) continue; float s = uTime / 60. * b.y / 5. + b.z, o = (floor(s) + smoothstep(.0, .1, fract(s))) * b.w; q.y = mod(d.y + a.w - o, 2. * a.w) - a.w - d.y; }   // screen: slides to the next post every 5 s
#endif
 uv += q * uPx; uv.x = 1. - abs(1. - abs(uv.x)); uv = (uv - uCrop.xy) / (uCrop.zw - uCrop.xy); float al = 1., m; vec3 k; vec4 c;
 if (uCut > 0. && (min(uv.x, uv.y) < -.03 || max(uv.x, uv.y) > 1.03)) discard;
 if (uBlur > .4) { // out of focus: light is averaged after the lamps are boosted, so they open into discs. uBlur counts pixels of a 1920 wide picture
  vec2 sz = vec2(textureSize(uMap, 0)), r = uBlur / 1920. / (uCrop.zw - uCrop.xy) * vec2(1., uPx.y / uPx.x); float fw = sz.x / (uCrop.z - uCrop.x), lod = log2(max(1., uBlur * .6 * fw / 1920.)), a = 0., w = 0.; k = vec3(0.);
  for (int i = 0; i < 9; i++) { float f = float(i) * 2.399963, g = sqrt((float(i) + .3) / 8.6); c = S(uv + vec2(cos(f), sin(f)) * g * r, lod, m); float z = uCut > 0. ? c.a + .001 : 1.; k += dec(c.rgb) * (1. + m * uHot) * pulse(m) * z; a += c.a; w += z; }
  k *= uGain / w; if (uCut > 0.) { al = a / 9.; if (al < .02) discard; } }
 else { c = S(uv, -1., m); if (uCut > 0.) { al = clamp((c.a - .5) / max(fwidth(c.a), .002) + .5, 0., 1.); if (al < .04) discard; } k = dec(c.rgb) * uGain * (1. + m * uHot) * pulse(m); }
 k = mix(vec3(dot(k, vec3(.3, .59, .11))), k, uSat); k = mix(k, uMist.rgb * uGain, uMist.a * mix(1., .55, smoothstep(0., 14., vW.y))); gl_FragColor = vec4(k * uDim, al);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
// air between the camera and each card
const mist = (h, y) => { const c = C(h ? h[0] : '#000'); return new THREE.Vector4(c.r, c.g, c.b, h ? 1 - Math.exp(-Math.max(0, y - 4) * h[1]) : 0); };

// ---------- floor of a kit stage ----------
// The ground picture holds only light and large stains; stone, joints and wear come from a scan repeated in real metres, so the floor is as sharp as
// the shoes on it. A plan of the floor says where it is wet: water fills the low places of the scan first. index.js puts this into its floor material.
export const FLOOR_U = { uTile: { value: null }, uTileN: { value: null }, uTileB: { value: null }, uTileBN: { value: null }, uPlan: { value: null }, uTm: { value: new THREE.Vector4(1, 1, 1, 3) }, uTmB: { value: new THREE.Vector4(1, 1, 1, 3) }, uFk: { value: new THREE.Vector4() }, uFj: { value: new THREE.Vector4() }, uKeyD: { value: new THREE.Vector3(0, 1, 0) }, uFt: { value: 0 }, uMark: { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, 0, -1)) } };
export const FLOOR_V = ['attribute vec4 aD; varying vec4 vD;\n', '\nvD = aD;'];
export const FLOOR_P = `varying vec4 vD; uniform sampler2D uTile, uTileN, uTileB, uTileBN, uPlan; uniform vec4 uTm, uTmB, uFk, uFj, uMark[4]; uniform vec3 uKeyD; uniform float uFt;
${DEC}
vec2 rings(vec2 p, float s, float t){ vec2 c = floor(p / s), o = vec2(0.); float a = t / 1.1 + h21(c) * 9., n = floor(a), f = a - n; vec2 q = p / s - c - .5 - (vec2(h21(c + n * 3.1), h21(c - n * 1.7)) - .5) * .5; float d = length(q), w = (d - f * .42) * 26.; if (abs(w) < 4.5) o = q / (d + .001) * sin(w) * exp(-w * w * .25) * (1. - f) * (1. - f); return o; }
`;
// fills: base (lit colour of the floor), W (0 dry .. 1 standing water), fn (slope of the surface, x and depth)
export const FLOOR_F = `
 vec2 P = vec2(vWp.x - uGoff, -vWp.z); vec4 pl4 = texture2D(uPlan, vec2(P.x / 28. + .5, (P.y + 4.) / 16.)); float far_ = max(smoothstep(12.5, 14., abs(P.x)), smoothstep(10.5, 12., P.y)); pl4 = mix(pl4, vec4(uFj.x * .5, 0., pl4.ba), far_);
 vec2 tu = P / uTm.w; vec4 tn = texture2D(uTileN, tu); vec3 tc = dec(texture2D(uTile, tu).rgb); vec3 alb = tc; tc /= uTm.rgb; fn = tn.xy * 2. - 1.; float hh = tn.z;
 tc *= mix(1., clamp(dot(dec(texture2D(uTile, mat2(.8, .6, -.6, .8) * tu * .41 + .37).rgb) / uTm.rgb, vec3(.333)), .5, 1.6), .45);   // a second, larger and turned copy hides the repeat
 #ifdef TILEB
 { vec2 tb = P / uTmB.w; vec4 bn = texture2D(uTileBN, tb); vec3 b = dec(texture2D(uTileB, tb).rgb); float k = smoothstep(.35, .65, pl4.g); tc = mix(tc, b / uTmB.rgb, k); alb = mix(alb, b, k); fn = mix(fn, bn.xy * 2. - 1., k); hh = mix(hh, bn.z, k); }
 #endif
 float on = pl4.b; base *= mix(vec3(1.), min(tc, vec3(3.)), on); fn *= on;
 float pa = vD.a > .001 ? (vD.a < .51 ? smoothstep(.10, .42, hh * .6 + vn(P * 5.) * .35 + vn(P * 23.) * .2) * .92 : 1.) : 0.; if (pa > 0.) { float dg = vD.a < .51 ? 0. : 1.; vec3 lit = min(dot(base, vec3(.333)) / max(dot(uTm.rgb * min(tc, vec3(3.)), vec3(.333)), .004), 40.) * vec3(1.); base = mix(base, vD.rgb * lit, pa); fn *= 1. - dg * .8; }   // paint wears off the high stones, inlays (a over .51) do not
 float film = min(pl4.r, .5) * 2., lev = max(0., pl4.r - .5) * 2., pud = smoothstep(0., .22, lev * 1.25 - hh * .75); if (vD.a > .51) { film = max(film, vD.a * 2. - 1.); }
 W = max(film * mix(.72, 1.12, hh), pud); fn *= 1. - pud * .97; base *= mix(1., uFk.z, max(pud, film * .55) * on);
 base *= max(.25, 1. + (fn.x * uKeyD.x - fn.y * uKeyD.z) * 1.3 * (1. - W * .5));
 #ifdef LIVELY
 if (uFk.w > 0.) base *= 1. - uFk.w * smoothstep(.42, .72, vn(P * .11 + vec2(uFt * .16, uFt * .03)) * .75 + vn(P * .31 + vec2(uFt * .2, 0.)) * .25);   // clouds
 if (uFk.x > 0. && P.y < 7. && pud > .3) { vec2 r = (rings(P, .35, uFt) + rings(P + 7.7, .22, uFt * 1.13)) * uFk.x * pud; fn += r * .28; }
 if (uFk.y > 0. && P.y < 9.) { vec2 q = P * 1.15; float t = uFt * .22; q += vec2(vn(q * 1.3 + t), vn(q * 1.3 - t + 9.)) * .9; float n = 1. - abs(vn(q * 1.6 + vec2(t, -t)) - vn(q * 1.9 - vec2(t * 1.2, t))); base *= 1. + uFk.y * (pow(n, 9.) * 2.6 - .7) * (1. - smoothstep(5., 9., P.y)); }
 for (int i = 0; i < 4; i++) { vec4 k = uMark[i]; if (k.w < 0.) continue; vec2 d = P - k.xy; float r = length(d) / k.z; if (r > 1.) continue; float a = atan(d.y, d.x), v = smoothstep(12., 10., k.w);   // what a hard landing leaves
  if (uFj.y < 1.5) { float n = vn(vec2(a * 1.6 + 7. * k.x, r * 2.)) * 1.2, s = abs(fract((a / 6.2832 + .5) * 9. + n + h11(floor(k.x * 9.)) ) - .5) * r * k.z * .7, w = .006 * (1.2 - r); float c = (1. - smoothstep(w, w * 2.4, s)) * step(h11(floor((a / 6.2832 + .5) * 9. + n)) * .5 + .4, 1.45 - r), g = 1. - smoothstep(.0, .012, abs(r - .42 - .12 * vn(vec2(a * 3., 2.))) * k.z * .6); base *= 1. - v * .78 * max(c, g * step(.45, vn(vec2(a * 4., 7.)))); base *= 1. - v * .25 * (1. - smoothstep(0., .5, r)); }
  else if (uFj.y < 2.5) base *= 1. - v * .22 * smoothstep(1., .2, r) * (.5 + vn(d * 40. * vec2(.15, 1.)));
  else if (k.w < 1.2) { float w = (r - k.w * .8) * 14.; fn += d / (length(d) + .01) * sin(w) * exp(-w * w * .1) * (1.2 - k.w) * .5; } }
 #endif
`;
const grey = async (b64, mime) => { const im = await image(b64, mime, 0, false), c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); return { w: c.width, h: c.height, d: x.getImageData(0, 0, c.width, c.height).data }; };
const packed = (d, w, h, repeat, aniso) => { const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat); t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t; };
// height scan -> slope x, slope y, height, in one picture; row 0 is the bottom row so it lies exactly under the colour scan
function slopes(g, size, relief) { const { w, h, d } = g, o = new Uint8Array(w * h * 4), H = (x, y) => d[(((h - 1 - y + h) % h) * w + (x + w) % w) * 4] / 255, k = relief * w / size / 2; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; o[i] = 127.5 - 127.5 * Math.max(-1, Math.min(1, (H(x + 1, y) - H(x - 1, y)) * k)); o[i + 1] = 127.5 - 127.5 * Math.max(-1, Math.min(1, (H(x, y + 1) - H(x, y - 1)) * k)); o[i + 2] = H(x, y) * 255; o[i + 3] = 255; } return packed(o, w, h, true, 8); }

// ---------- people ----------
// One picture per stage: a row for each person, first the idle frames, then the cheering ones. All of them are one draw call; only four numbers per person change.
const CVS = `attribute vec4 aP, aC, aS; varying vec2 vU; varying vec4 vT; varying float vZ; uniform vec4 uGrid; uniform vec2 uCell, uShake; void main(){ vec3 r = normalize(vec3(viewMatrix[0][0], 0., viewMatrix[2][0])); vec2 q = vec2(position.x * uCell.x, position.y * uCell.y) * aP.w;
 vec4 w = modelMatrix * vec4(aP.xyz + vec3(aS.w, aS.y, 0.), 1.); w.xyz += r * (q.x + aS.z * q.y) + vec3(0., q.y, 0.); w.xy += uShake; vU = vec2((aS.x + .5 + position.x * aC.y * uGrid.z) / uGrid.x, 1. - (aC.x + .5 - (position.y - .5) * uGrid.w) / uGrid.y); vT = vec4(aC.z, aC.w, aP.y, 0.); vZ = w.y; gl_Position = projectionMatrix * viewMatrix * w; }`;
const CFS = `uniform sampler2D uMap; uniform float uDim, uGain, uSat, uLod; uniform vec4 uMist; uniform float uMk; varying vec2 vU; varying vec4 vT; varying float vZ;
${DEC}
void main(){ vec4 c = uLod > .2 ? textureLod(uMap, vU, uLod) : texture2D(uMap, vU); float al = clamp((c.a - .5) / max(fwidth(c.a), mix(.02, .7, step(.2, uLod))) + .5, 0., 1.); if (al < .04) discard; vec3 k = dec(c.rgb) * uGain * vT.x; k = mix(vec3(dot(k, vec3(.3, .59, .11))), k, uSat); k = mix(k, uMist.rgb * uGain, 1. - exp(-max(0., vT.y - 4.) * uMk)); gl_FragColor = vec4(k * uDim, al);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
const IDLE = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1], calm = () => typeof REDUCED_MOTION !== 'undefined' && REDUCED_MOTION, hash = n => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
class Crowd {
  constructor(r, tex, st, lite) {
    this.r = r; const n = r.place.length, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = {}; for (const k of ['aP', 'aC', 'aS']) { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); if (k === 'aS') b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, this.a[k] = b); }
    this.m = new THREE.ShaderMaterial({ uniforms: { uMap: { value: tex }, uGrid: { value: new THREE.Vector4(r.cols, r.rows, 1 - 2 / r.cw, 1 - 2 / r.ch) }, uCell: { value: new THREE.Vector2(r.w, r.h) }, uDim: st.dim, uShake: st.shake, uGain: { value: r.gain * st.look.gain }, uSat: { value: st.look.sat }, uLod: { value: 0 }, uMist: { value: mist(st.look.haze, 10) }, uMk: { value: st.look.haze[1] } }, vertexShader: CVS, fragmentShader: CFS, transparent: true, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(g, this.m); this.mesh.frustumCulled = false; this.g = g; this.ev = null; this.t = 0; this.seat(lite ? r.lite : n);
  }
  // the first N people of the list stand here; drawn far to near so soft edges lie over what is behind them
  seat(n) { this.n = n; const L = this.r.place.slice(0, n).map((p, i) => ({ p, i })).sort((a, b) => b.p[1] - a.p[1]), { aP, aC } = this.a; this.who = L.map(({ p, i }, j) => { const [x, y, z, s, row, flip, tint, roam] = p; aP.setXYZW(j, x, z, -y, s); aC.setXYZW(j, row, flip, tint, y); return { x, row, flip, roam, r: hash(i), q: hash(i + 50), s: hash(i + 90), c: 0 }; }); aP.needsUpdate = aC.needsUpdate = true; this.g.instanceCount = n; }
  cheer(k, x = null, d = 60) { if (!this.ev || this.ev.t > this.ev.d * .6 || k >= this.ev.k) this.ev = { k, x, d, t: 0 }; }
  step(df, hold) {
    const st = this.a.aS, slow = calm(), R = this.r; this.t += df; const e = this.ev; if (e && !hold) { e.t += df; if (e.t > e.d * 1.5) this.ev = null; }
    this.who.forEach((w, j) => { let up = 0; if (e) { const near = e.x == null ? 0 : Math.min(1, Math.abs(e.x - w.x) / 9), age = e.t - w.q * 12 - near * 10; if (w.r < e.k && age > 0 && age < e.d * (.7 + .6 * w.s)) up = 1; } else if (hash(Math.floor(this.t / 300 + w.q * 7) * 3.3 + w.r * 99) < (R.rest == null ? .06 : R.rest)) up = 1;
      if (slow) up = e && e.k > .7 && up; w.up = up; const c = this.t / 60 * (up ? 11 : 6.5) * (.85 + .3 * w.s) + w.q * 40; let f, hop = 0, sh = 0, ox = 0;
      if (w.roam) { const [v, span] = w.roam, q = v * (e ? 2.2 : 1), p = (w.rx == null ? w.rx = w.x : w.rx) + q * df / 60; w.rx = p > span ? p - 2 * span : p < -span ? p + 2 * span : p; ox = w.rx - w.x; f = Math.floor(c * 1.3) % R.cols; hop = Math.sin(this.t * .02 + w.q * 6.3) * .12; }
      else if (up) { f = R.idle + (slow ? 2 : Math.floor(c) % (R.cols - R.idle)); hop = slow || w.s < .5 || R.nohop ? 0 : Math.abs(Math.sin(c * .55)) * .14; } else { f = IDLE[(slow ? 0 : Math.floor(c)) % 10]; sh = slow ? 0 : Math.sin(this.t * .021 + w.q * 6.3) * .009; }
      st.setXYZW(j, f, hop, sh, ox); }); st.needsUpdate = true;
  }
  share() { return this.who.filter(w => w.up).length / Math.max(1, this.who.length); }
  dispose() { this.g.dispose(); this.m.dispose(); }
}

// ---------- end walls ----------
// Real pieces at both ends of the fight, lit in the bake. Whole; cracked and leaning after the first body that hits them; the middle section in pieces after the second.
const WVS = `attribute float aPart; attribute vec4 aW; varying vec2 vU; varying vec3 vL; varying vec4 vS; varying float vK; uniform vec2 uShake; void main(){ vec3 p = position; float part = mod(aPart, 8.); vK = step(7.5, aPart); vL = p; vU = uv; vS = aW;
 if ((part > .5 && part < 1.5 && aW.y > 1.5) || (part > 1.5 && part < 2.5 && aW.y < 1.5) || (part > 2.5 && aW.y < .5)) { gl_Position = vec4(0.); return; } if (aW.y > .5 && part < 1.5) p.x -= p.y * .035 * (1. - smoothstep(.5, 2.2, abs(p.z)));
 p.x -= aW.z * p.y; p.x *= aW.x; vec4 w = modelMatrix * vec4(p + vec3(-aW.x * aW.w, 0., 0.), 1.); gl_Position = projectionMatrix * viewMatrix * w; }`;
const WFS = `uniform sampler2D uMap; uniform float uGain, uDim, uSat, uCrack; varying vec2 vU; varying vec3 vL; varying vec4 vS; varying float vK;
${DEC}
void main(){ vec3 k = dec(texture2D(uMap, vU).rgb) * uGain; if (vK > .5) { vec2 q = vec2(vL.z + vL.y, vL.z - vL.y) / .075; vec2 f = abs(fract(q) - .5), w = fwidth(q); float a = max(smoothstep(.43 - w.x, .43 + w.x, f.x), smoothstep(.43 - w.y, .43 + w.y, f.y)); a = mix(a, .26, smoothstep(.35, .9, max(w.x, w.y))); if (a < mix(.5, h21(floor(gl_FragCoord.xy)), smoothstep(.25, .7, max(w.x, w.y)))) discard; }
 if (vS.y > .5 && vS.y < 1.5 && uCrack > 0.) { vec2 d = vec2(vL.z, vL.y - 1.05); float r = length(d), a = atan(d.y, d.x) / 6.2832 + .5, n = vn(vec2(a * 9., r * 5.)) * 1.1, s = abs(fract(a * 11. + n) - .5) * r * .6, c = 1. - smoothstep(.004, .014, s + r * .006); c = max(c, 1. - smoothstep(.0, .012, abs(r - .3 - .1 * vn(vec2(a * 14., 3.))))); k *= 1. - uCrack * .85 * c * (1. - smoothstep(.5, 1.1, r)); }
 k = mix(vec3(dot(k, vec3(.3, .59, .11))), k, uSat); gl_FragColor = vec4(k * uDim, 1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
const typed = (s, T) => { const b = bytes(s); return new T(b.buffer, 0, b.length / T.BYTES_PER_ELEMENT | 0); };
class Walls {
  constructor(r, tex, st) {
    const g = new THREE.InstancedBufferGeometry(), p = typed(r.p, Int16Array), uv = typed(r.uv, Uint16Array); g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(p, v => v * r.q), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(uv, v => v / 65535), 2)); g.setAttribute('aPart', new THREE.BufferAttribute(Float32Array.from(bytes(r.part)), 1)); g.setIndex(new THREE.BufferAttribute(typed(r.i, Uint16Array), 1));
    // side (1 left, -1 right: mirrored), state, lean, distance from the middle of the stage
    this.w = new THREE.InstancedBufferAttribute(new Float32Array([1, 0, 0, r.x, -1, 0, 0, r.x]), 4); g.setAttribute('aW', this.w); g.instanceCount = 2; this.r = r; this.g = g; this.s = [0, 0]; this.k = [0, 0];
    this.m = new THREE.ShaderMaterial({ uniforms: { uMap: { value: tex }, uGain: { value: r.gain * st.look.gain }, uDim: st.dim, uSat: { value: st.look.sat }, uCrack: { value: r.crack == null ? 1 : r.crack } }, vertexShader: WVS, fragmentShader: WFS, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(g, this.m); this.mesh.frustumCulled = false; this.mesh.renderOrder = -19.5;
    const q = r.shards || { kind: 'stone', cols: ['#8a8890'], n: 24 }, c = new THREE.IcosahedronGeometry(.5, 0), cp = c.attributes.position; this.q = q; for (let i = 0; i < cp.count; i++) { const n = Math.round(cp.getX(i) * 9 + cp.getY(i) * 31 + cp.getZ(i) * 77), f = .65 + hash(n) * .6; cp.setXYZ(i, cp.getX(i) * f, cp.getY(i) * f * (q.kind === 'page' ? .02 : q.kind === 'glass' ? .12 : q.kind === 'wood' ? .28 : .8), cp.getZ(i) * f * (q.kind === 'wood' ? 2.2 : 1)); } c.computeVertexNormals();
    this.sm = new THREE.MeshStandardMaterial({ roughness: q.kind === 'glass' ? .1 : .85, metalness: 0, side: THREE.DoubleSide, envMapIntensity: .6 }); this.sh = new THREE.InstancedMesh(c, this.sm, q.n || 24); this.sh.frustumCulled = false; this.sh.count = 0; this.sh.castShadow = false; this.L = []; const col = new THREE.Color(); for (let i = 0; i < (q.n || 24); i++) this.sh.setColorAt(i, col.set(q.cols[i % q.cols.length]).multiplyScalar(.75 + hash(i) * .5));
  }
  hit(side, y = 1) { // side 0 left, 1 right
    this.k[side] = 1; if (this.s[side] < 2) this.s[side]++; const big = this.s[side] === 2 && !this.broke; if (big) this.broke = 1; const n = this.q.n || 24, d = side ? -1 : 1, x = side ? this.r.x : -this.r.x, from = big || !this.L.length ? 0 : Math.floor(n * .7), R = (i, a, b) => a + (b - a) * hash(i * 7.3 + this.s[side] * 3 + side * 31 + this.L.length);
    for (let i = from; i < n; i++) { if (!big && i > n * .3 && from === 0) break; const z = this.q.size || (this.q.kind === 'page' ? .24 : .13); this.L[i] = { x: x + d * R(i, .1, .3), y: R(i + 9, .4, 1.5) * (y || 1), z: R(i + 20, -.9, .6), vx: d * R(i + 30, .008, big ? .055 : .03), vy: R(i + 40, .0, big ? .07 : .04), vz: R(i + 50, -.02, .03), a: R(i + 60, 0, 6), b: R(i + 70, 0, 6), w: R(i + 80, -.25, .25), s: z * R(i + 90, .4, 1.25) }; }
  }
  reset() { this.s = [0, 0]; this.k = [0, 0]; this.broke = 0; this.L.length = 0; this.sh.count = 0; }
  step(df) {
    for (let i = 0; i < 2; i++) { this.k[i] *= Math.pow(.86, df); this.w.setY(i, this.s[i]); this.w.setZ(i, calm() ? 0 : this.k[i] * .03 * Math.sin(this.k[i] * 30)); } this.w.needsUpdate = true; if (!this.L.length) return; const m = SM, pg = this.q.kind === 'page';
    this.L.forEach((p, i) => { for (let n = 0; n < df; n++) { const low = p.s * (pg ? .05 : .28); if (p.y > low) { p.vy -= pg ? .0016 : .0068; if (pg) { p.vx = p.vx * .96 + Math.sin(p.a * 2) * .0012; p.vy *= .93; p.vz *= .97; } p.a += p.w; p.b += p.w * .6; } p.x += p.vx; p.y += p.vy; p.z += p.vz; if (p.y < low) { p.y = low; if (p.vy < -.02 && !pg) { p.vy *= -.34; p.vx *= .6; p.vz *= .6; p.w *= .5; } else { p.vy = p.vx = p.vz = 0; } if (pg) { p.b = Math.round(p.b / Math.PI) * Math.PI; p.a = p.b; p.vx = p.vz = 0; } } }
      SE.set(pg && p.y < .03 ? 0 : p.a, p.a * 2.3, pg && p.y < .03 ? 0 : p.b); m.compose(SP.set(p.x, p.y, p.z), SQ.setFromEuler(SE), SS.setScalar(p.s)); this.sh.setMatrixAt(i, m); }); this.sh.count = this.L.length; this.sh.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.g.dispose(); this.m.dispose(); this.sh.geometry.dispose(); this.sm.dispose(); this.sh.dispose(); }
}
const SM = new THREE.Matrix4(), SP = new THREE.Vector3(), SQ = new THREE.Quaternion(), SS = new THREE.Vector3(), SE = new THREE.Euler();

// ---------- air: steam, ground mist, light shafts ----------
const AVS = `attribute vec4 aP, aC, aK; varying vec2 vU; varying vec4 vC; varying vec4 vK; void main(){ vU = position.xy; vC = aC; vK = vec4(aK.x, aP.w, aK.zw); vec4 w = modelMatrix * vec4(aP.x + (position.x + aK.y * (position.y - .5)) * aP.w, aP.y + position.y * aK.w, aP.z, 1.); gl_Position = projectionMatrix * viewMatrix * w; }`;
const AFS = `varying vec2 vU; varying vec4 vC, vK; uniform float uTime, uDim, uCine;
${DEC}
void main(){ float t = uTime / 60., a; vec2 u = vec2(vU.x + .5, vU.y); float ex = smoothstep(0., .35, u.x) * smoothstep(1., .65, u.x);
 if (vK.x < .5) { vec2 m = vec2((u.x - .5) * vK.y, u.y * vK.w); float y = clamp(u.y, 0., 1.), w = mix(.16, .5, sqrt(y)), c = (vn(vec2(m.y * 1.1 - t * .6, vK.z)) - .5) * .4 * y; m += (vec2(vn(m * 1.7 + vec2(vK.z, -t * .7)), vn(m * 1.7 + vec2(9., vK.z - t * .7))) - .5) * .35;
  float n = vn(m * vec2(3., 1.7) + vec2(vK.z, -t * .9)) * .6 + vn(m * vec2(7., 4.) + vec2(vK.z, -t * 1.5)) * .4, e = max(0., 1. - abs(u.x - .5 - c) / w); a = e * e * smoothstep(.15, .85, n) * smoothstep(0., .22, y) * (1. - smoothstep(.3, 1., y)) * 1.5; }   // torn, curling, thinner as it rises
 else if (vK.x < 1.5) { float n = vn(vec2(u.x * 9. + t * .12 + vK.z, u.y * 2.5)) * .6 + vn(vec2(u.x * 21. - t * .2, u.y * 5. + vK.z)) * .4; a = ex * smoothstep(0., .1, u.y) * (1. - smoothstep(.15, 1., u.y)) * (.35 + n); }
 else { a = smoothstep(0., .45, u.x) * smoothstep(1., .55, u.x) * smoothstep(0., .25, u.y) * (.75 + .5 * vn(vec2(u.x * 6. + vK.z + t * .05, t * .07))) * (1. - uCine); }
 gl_FragColor = vec4(vC.rgb * uDim, a * vC.a);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
function air(L, st) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const P = [], K = [], Q = [];
  L.slice().sort((a, b) => b[1] - a[1]).forEach(([x, y, z, w, h, kind, shear, al, c], i) => { const k = C(c); P.push(x, z, -y, w); K.push(k.r, k.g, k.b, al); Q.push(kind, shear, i * 3.7, h); }); [['aP', P], ['aC', K], ['aK', Q]].forEach(([n, v]) => g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(v), 4))); g.instanceCount = L.length;
  const m = new THREE.ShaderMaterial({ uniforms: { uTime: st.time, uDim: st.dim, uCine: st.cine }, vertexShader: AVS, fragmentShader: AFS, transparent: true, depthWrite: false, side: THREE.DoubleSide }), o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = -3; st.mats.push(m); return o;
}

export class Stage3D {
  constructor(key, lite) { this.lite = lite; this.key = key; this.look = LOOK[key] || LOOK.library; this.g = new THREE.Group(); this.mats = []; this.cards = []; this.movers = []; this.dim = { value: 1 }; this.time = { value: 0 }; this.cine = { value: 0 }; this.calm = { value: 0 }; this.ex = { value: 0 }; this.exT = 0; this.shake = { value: new THREE.Vector2() }; this.shk = 0; this.ready = false; this.p = this.load().catch(e => { this.failed = true; console.warn('[stage]', key, e.message); }); }
  async load() {
    const lite = this.lite, look = this.look; // phones: a third of the texture memory, hard to tell apart on a small screen
    const d = await data('stage_' + this.key); if (this.dead) return; this.d = d;
    const tx = await Promise.all(d.layers.map(l => texture(l.img, l.mime, { aniso: 1, mip: l.name !== 'ground', maxW: lite ? Math.round(1440 * (l.crop ? l.crop[2] - l.crop[0] : 1)) : 0 }))), em = await Promise.all(d.layers.map(l => l.emi ? texture(l.emi, l.mime, { aniso: 1 }) : null)); this.mats.push(...tx, ...em.filter(Boolean));
    const F = d.floor, W = d.wall, P = d.crowd, [ft, fh, fbt, fbh, fp, wt, pt] = await Promise.all([F && texture(F.tile.img, 'image/webp', { repeat: true, aniso: lite ? 4 : 8 }), F && grey(F.tile.h, 'image/webp'), F && F.tileB && texture(F.tileB.img, 'image/webp', { repeat: true, aniso: lite ? 4 : 8 }), F && F.tileB && grey(F.tileB.h, 'image/webp'), F && grey(F.plan, 'image/webp'), W && texture(W.img, 'image/webp', { aniso: 4, maxW: 0 }), P && texture(P.img, 'image/webp', { aniso: 1, maxW: lite ? 672 : 0 })]);
    for (const t of [ft, fbt, wt, pt]) if (t) this.mats.push(t); if (this.dead) { this.mats.forEach(m => m.dispose()); return; }
    d.layers.forEach((l, i) => {
      if (l.name === 'ground') { this.ground = { map: tx[i], proj: new THREE.Matrix4().fromArray(l.proj), gain: (l.gain || 1) * (look.gain || .55) }; return; }
      const D = l.y + 9.2, c = l.crop || [0, 0, 1, 1], H = (l.hi - l.lo) * D, y0 = 1.42 + l.lo * D, v0 = Math.max(0, c[1] - .01), v1 = Math.min(1, c[3] + .01), o = new THREE.Mesh(new THREE.PlaneGeometry(2 * l.hx * D * 2, /* mirrored past the picture's edge, for the steep cinematic angles */ (v1 - v0) * H)); o.position.set(0, y0 + (v0 + v1) / 2 * H, -l.y); o.userData.y = l.y;
      const L = l.live || [], sw = l.sway || [0, 0, 0, 1], def = {}; if (l.kit) def.KIT = 1; if (em[i]) def.EMI = 1; if (L.length) def.LIVE = L.length;
      const m = new THREE.ShaderMaterial({ defines: def, uniforms: { uMap: { value: tx[i] }, uEmi: { value: em[i] }, uProj: { value: new THREE.Matrix4().fromArray(l.proj) }, uCrop: { value: new THREE.Vector4(...c) }, uPx: { value: new THREE.Vector2(1 / (2 * l.hx * D), 1 / H) }, uSway: { value: new THREE.Vector4(...sw) }, uMv: { value: new THREE.Vector4() }, uShake: l.y < 13 ? this.shake : { value: new THREE.Vector2() }, uCalm: this.calm, uEx: this.ex, uHot: { value: l.hot == null ? 1.1 : l.hot }, uLa: { value: L.map(q => new THREE.Vector4(...q.slice(0, 4))) }, uLb: { value: L.map(q => new THREE.Vector4(...q.slice(4, 8))) },
        uCut: { value: l.cut ? .5 : 0 }, uDim: this.dim, uTime: this.time, uBlur: { value: 0 }, uGain: { value: (l.gain || 1) * (look.gain || .55) }, uSat: { value: look.sat || 1 }, uMist: { value: mist(look.haze, l.y) } }, vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide, fog: false });
      if (l.cut) m.transparent = true; /* blended, far to near, so soft edges stay smooth when out of focus */ o.material = m; o.frustumCulled = false; o.renderOrder = -20 + i * .5; o.userData.soft = l.soft || 0; this.mats.push(m); this.cards.push(o); if (l.move) this.movers.push([o, l.move]); this.g.add(o);
    });
    if (P) { this.crowd = new Crowd(P, pt, this, lite); const near = Math.min(...P.place.map(p => p[1])), nx = this.cards.find(o => o.userData.y < near); this.crowd.mesh.renderOrder = nx ? nx.renderOrder - .25 : -4; this.mats.push(this.crowd); this.g.add(this.crowd.mesh); this.crowd.step(0); }
    if (W) { this.walls = new Walls(W, wt, this); this.mats.push(this.walls); this.walls.mesh.visible = this.walls.sh.visible = false; this.g.add(this.walls.mesh, this.walls.sh); }
    if (d.air && d.air.length) this.g.add(this.air = air(d.air, this));
    if (F) this.floorKit(F, ft, fh, fbt, fbh, fp);
    this.ready = true;
  }
  // geometry and pictures of a split floor; index.js hands them to the floor material
  floorKit(F, ft, fh, fbt, fbh, fp) {
    const n = slopes(fh, F.tile.size, F.tile.relief), nb = fbh && slopes(fbh, F.tileB.size, F.tileB.relief), { w, h, d } = fp, H = h / 3 | 0, o = new Uint8Array(w * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; o[i] = d[i]; o[i + 1] = d[((y + H) * w + x) * 4]; o[i + 2] = d[((y + 2 * H) * w + x) * 4]; o[i + 3] = 255; }
    const plan = packed(o, w, H, false, 4); this.mats.push(n, plan); if (nb) this.mats.push(nb); const dp = F.deco ? typed(F.deco.p, Int16Array) : [], dc = F.deco ? bytes(F.deco.c) : [], di = F.deco ? typed(F.deco.i, Uint16Array) : [], k = dp.length / 2, P = new Float32Array((k + 4) * 3), N = new Float32Array((k + 4) * 3), A = new Float32Array((k + 4) * 4), I = [0, 1, 2, 0, 2, 3], c = new THREE.Color();
    [[-60, 8], [60, 8], [60, -72], [-60, -72]].forEach(([x, z], i) => P.set([x, 0, z], i * 3)); for (let i = 0; i < k + 4; i++) N[i * 3 + 1] = 1; for (let i = 0; i < k; i++) { P.set([dp[i * 2] * .002, .003, -dp[i * 2 + 1] * .002], (i + 4) * 3); c.setRGB(dc[i * 4] / 255, dc[i * 4 + 1] / 255, dc[i * 4 + 2] / 255, THREE.SRGBColorSpace); A.set([c.r, c.g, c.b, dc[i * 4 + 3] / 255], (i + 4) * 4); } for (const i of di) I.push(i + 4);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('aD', new THREE.BufferAttribute(A, 4)); g.setIndex(I); this.mats.push(g); const q = this.look.key, kl = Math.hypot(q[2], q[3], q[4]);
    this.floor = { geo: g, wet: F.wet, b: !!nb, set: u => { u.uTile.value = ft; u.uTileN.value = n; u.uTileB.value = fbt || ft; u.uTileBN.value = nb || n; u.uPlan.value = plan; u.uTm.value.set(...F.tile.mean, F.tile.size); if (fbt) u.uTmB.value.set(...F.tileB.mean, F.tileB.size); u.uFk.value.set(F.rain || 0, F.caustic || 0, F.soak == null ? .5 : F.soak, F.cloud || 0); u.uFj.value.set(F.far || 0, F.mark || 0, 0, 0); u.uKeyD.value.set(q[2] / kl, q[3] / kl, q[4] / kl); this.marks = u.uMark.value; this.marks.forEach(m => m.w = -1); } };
  }
  mark(x, z, s) { if (!this.marks) return; let m = this.marks.find(q => q.w < 0) || this.marks.reduce((a, b) => b.w > a.w ? b : a); m.set(x, z, s, 0); }
  // k: how strong (0 to 1), x: where it happened, in metres from the middle of the stage
  cheer(k, x, d) { this.exT = Math.max(this.exT, k); if (this.crowd) this.crowd.cheer(k, x, d); }
  // reads the fight (never writes to it) and lets the place answer: people, walls, shaking cards. g = null in the menus
  react(g, df, tier = 2, vfx = null) {
    if (!this.ready) return; this.calm.value = calm() || (typeof Settings !== 'undefined' && Settings.flashes === false) ? 1 : 0; const mid = this.g.position.x;
    if (g) { let s = this.s; if (!s || s.g !== g || s.round !== g.round) { s = this.s = { g, round: g.round, was: [], jug: [], hp: [], seen: null, ph: '' }; if (this.walls) this.walls.reset(); if (this.marks) this.marks.forEach(m => m.w = -1); }
      g.fighters.forEach((f, i) => { const x = f.x / 100 - mid, a = s.was[i]; if (f.state === 'splat' && a && a !== 'splat') { const side = x > 0 ? 1 : 0, gr = typeof GROUND === 'undefined' ? 0 : GROUND; if (this.walls) { this.walls.hit(side, 1); if (vfx) { vfx.dust(f.x / 100, tier > 1 ? 8 : 4, 1.3); if (this.walls.q.kind === 'metal' || this.walls.q.sparks) vfx.burst(mid + (side ? 8 : -8), 1.1, '#ffc070', tier > 1 ? 26 : 10, .07, .25); } } void gr; this.shk = 1; this.cheer(.6, x, 70); } else if (a && f.state === 'down' && a === 'juggle' && f.hp > 0) this.mark(x, .1, .55); const hp = s.hp[i]; if (hp != null && hp - f.hp >= 60) this.cheer(.5, x, 44); else if (f.combo >= 3 && f.combo !== s.jug[i]) this.cheer(.4, x, 40); s.was[i] = f.state; s.jug[i] = f.combo; s.hp[i] = f.hp; });
      if (g.freeze > 0 && g.freezeBy && s.fz !== g.freezeBy) this.cheer(.75, g.freezeBy.x / 100 - mid, 80); s.fz = g.freeze > 0 ? g.freezeBy : null; if (g.phase !== s.ph) { if (g.phase === 'ko') { this.cheer(1, null, 180); this.shk = Math.max(this.shk, .5); } else if (g.phase === 'roundEnd') this.cheer(1, null, 150); else if (g.phase === 'intro') this.cheer(.35, null, 90); else if (g.phase === 'fight' && this.crowd) this.crowd.ev = null; s.ph = g.phase; } }
    if (this.crowd) { const want = tier < 1 ? 0 : tier < 2 || this.lite ? Math.min(this.crowd.r.lite, this.crowd.r.place.length) : this.crowd.r.place.length; if (want !== this.crowd.n) this.crowd.seat(want); this.crowd.mesh.visible = want > 0; this.crowd.step(df, false); }
    if (this.walls) { this.walls.mesh.visible = this.walls.sh.visible = !!g; if (g) this.walls.step(df); }
    this.exT *= Math.pow(.975, df); this.ex.value += ((this.calm.value ? this.exT * .25 : this.exT) - this.ex.value) * (1 - Math.pow(.85, df)); this.shk *= Math.pow(.84, df); if (this.shk < .02) this.shk = 0; const t = this.time.value, a = calm() ? 0 : this.shk * .03; this.shake.value.set(Math.sin(t * 2.1) * a * .5, Math.sin(t * 2.7 + 1) * a); if (this.marks) for (const m of this.marks) if (m.w >= 0 && (m.w += df / 60) > 12) m.w = -1; FLOOR_U.uFt.value = t / 60 % 600;
    for (const [o, v] of this.movers) { const u = o.material.uniforms.uMv.value, s = t / 60 * (v.rate || 1) + (v.phase || 0); if (v.mode === 'pass') { const q = (s % v.every + v.every) % v.every / v.dur; o.visible = q < 1; u.set(v.x0 + (v.x1 - v.x0) * q, 0, 0, 0); } else if (v.mode === 'swing') u.set(0, calm() ? 0 : Math.sin(s * 2) * v.deg * Math.PI / 180 * (1 + this.shk * 4), v.piv[0], v.piv[1]); else if (v.mode === 'spin') u.set(0, s * 6.2832, v.piv[0], v.piv[1]); else { const q = calm() ? 0 : 1; u.set(Math.sin(s * 1.3) * v.ax * q, 0, 0, 0); o.position.y = (o.userData.y0 == null ? o.userData.y0 = o.position.y : o.userData.y0); u.y = Math.sin(s) * (v.deg || 0) * Math.PI / 180 * q; u.z = v.piv ? v.piv[0] : 0; u.w = v.piv ? v.piv[1] : 0; } }
  }
  blur(k, near) { this.cine.value = k; if (this.crowd) this.crowd.m.uniforms.uLod.value = k * 2; this.cards.forEach(o => { const u = o.material.uniforms, y = o.userData.y; u.uBlur.value = Math.max(0, near * Math.min(1, Math.max(0, (y - 6) / 60)) * (1 - k) + k * 9 * Math.min(1, Math.max(.3, (y - 3) / 20)) - o.userData.soft); }); } // k: how dramatic the camera is
  dispose() { this.dead = true; this.g.removeFromParent(); for (const m of this.mats) m.dispose(); this.g.traverse(o => o.geometry && o.geometry.dispose()); }
}
