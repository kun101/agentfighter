// Models, textures and stages arrive as base64 strings in window.A3D (js/data/*.js), so the game also runs from a single offline file.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const D = window.A3D = window.A3D || {};
const waiting = new Map();
export function bytes(s) { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
export const hasData = n => !!D[n];
// loads js/data/<name>.js on demand when it was not bundled
export function data(name) {
  if (D[name]) return Promise.resolve(D[name]);
  if (!waiting.has(name)) waiting.set(name, new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = 'js/data/' + name + '.js'; s.onload = () => D[name] ? ok(D[name]) : no(new Error('empty asset ' + name)); s.onerror = () => { waiting.delete(name); no(new Error('missing asset ' + name)); };
    document.head.appendChild(s);
  }));
  return waiting.get(name);
}
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export async function gltf(name) { const u = bytes(await data(name)); return new Promise((ok, no) => loader.parse(u.buffer, '', ok, no)); }
// [width, height] from the first bytes of a WebP or JPEG, so that no picture is decoded just to learn its size
function sizeOf(u) {
  const le = i => u[i] | u[i + 1] << 8, be = i => u[i] << 8 | u[i + 1];
  if (u[0] === 82 && u[8] === 87) { const t = u[15]; if (t === 88) return [1 + (le(24) | u[26] << 16), 1 + (le(27) | u[29] << 16)]; if (t === 32) return [le(26) & 0x3fff, le(28) & 0x3fff]; const b = le(21) | u[23] << 16 | u[24] << 24; return [1 + (b & 0x3fff), 1 + (b >> 14 & 0x3fff)]; }
  if (u[0] === 255 && u[1] === 216) for (let i = 2; i < u.length - 9; i += 2 + be(i + 2)) { const m = u[i + 1]; if (m >= 0xC0 && m <= 0xCF && m !== 0xC4 && m !== 0xC8 && m !== 0xCC) return [be(i + 7), be(i + 5)]; }
  return null;
}
export async function image(b64, mime = 'image/jpeg', maxW = 0, up = true) {
  const u = bytes(b64), bl = new Blob([u], { type: mime }), z = maxW && sizeOf(u), o = { imageOrientation: up ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
  if (z && z[0] > maxW) Object.assign(o, { resizeWidth: maxW, resizeHeight: Math.round(z[1] * maxW / z[0]), resizeQuality: 'high' });
  if (window.createImageBitmap) { try { return await createImageBitmap(bl, o); } catch (e) { /* fall through */ } }
  const i = new Image(); i.src = URL.createObjectURL(bl); await i.decode(); i.flip = up; return i;
}
// once a picture is on the graphics chip its copy in main memory goes: it is never read again, and after a loss of the chip everything is decoded anew from the strings
function free(t) { const im = t.image; if (im && im.close) { im.close(); t.image = null; } }
// into: an existing texture that gets a new picture, so that every material using it follows
export async function texture(b64, mime, { srgb = false, repeat = false, aniso = 4, mip = true, maxW = 0, up = true } = {}, into = null) {
  const im = await image(b64, mime, maxW, up), t = into || new THREE.Texture(); if (into) t.dispose(); t.image = im;
  t.flipY = !!im.flip; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = aniso; t.onUpdate = free; t.needsUpdate = true; return t;
}
// the renderer, set by index.js. draw is kept because tests replace R.render
export const gpu = { R: null, draw: null };
// pictures go up one per step, so that loading never holds a frame for long
let line = Promise.resolve();
const step = fn => line = line.catch(() => {}).then(() => new Promise((ok, no) => setTimeout(() => { try { ok(fn()); } catch (e) { no(e); } }, 8)));
export const upload = t => step(() => { if (gpu.R && t.image) gpu.R.initTexture(t); return t; });
// a normal map comes as one grey picture, X left and Y right (grey keeps its full sharpness in WebP). The chip itself puts them into a two-channel texture: half the memory, and no slow trip through a canvas. The shaders work out Z
let SP;
function splitNow(im, rt) {
  if (!SP) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, toneMapped: false, uniforms: { t: { value: null }, w: { value: 1 } }, vertexShader: 'in vec3 position; void main(){ gl_Position = vec4(position, 1.); }', fragmentShader: 'precision highp float; uniform highp sampler2D t; uniform int w; out vec4 o; void main(){ ivec2 p = ivec2(gl_FragCoord.xy); o = vec4(texelFetch(t, p, 0).r, texelFetch(t, p + ivec2(w, 0), 0).r, 0., 1.); }' }); const q = new THREE.Mesh(g, m); q.frustumCulled = false; SP = { q, m, sc: new THREE.Scene(), cam: new THREE.Camera() }; SP.sc.add(q); }
  const R = gpu.R, t = new THREE.Texture(im), was = R.getRenderTarget(); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.flipY = false; t.needsUpdate = true;
  rt.setSize(im.width >> 1, im.height); SP.m.uniforms.t.value = t; SP.m.uniforms.w.value = im.width >> 1; R.setRenderTarget(rt); gpu.draw.call(R, SP.sc, SP.cam); R.setRenderTarget(was); SP.m.uniforms.t.value = null; t.dispose(); if (im.close) im.close();
}
export async function normals(b64, mime, maxW = 0, into = null) {
  const im = await image(b64, mime, maxW * 2, false), rt = into || new THREE.WebGLRenderTarget(im.width >> 1, im.height, { format: THREE.RGFormat, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, anisotropy: 4 }); rt.texture.name = 'normals';
  await step(() => splitNow(im, rt)); return rt;
}
// until the real pictures are back after a loss: plain grey, flat
export function blank(t, rt) { const c = () => { const q = document.createElement('canvas'); q.width = 2; q.height = 1; const x = q.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, 2, 1); return q; }; for (const q of t) { q.dispose(); q.image = c(); q.onUpdate = null; q.needsUpdate = true; } if (rt) splitNow(c(), rt); }
