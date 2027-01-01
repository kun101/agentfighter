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
export async function image(b64, mime = 'image/jpeg', maxW = 0, up = true) {
  const bl = new Blob([bytes(b64)], { type: mime });
  if (maxW && window.createImageBitmap) { try { const a = await createImageBitmap(bl), w = Math.min(maxW, a.width), h = Math.round(a.height * w / a.width); a.close(); return await createImageBitmap(bl, { imageOrientation: up ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none', resizeWidth: w, resizeHeight: h, resizeQuality: 'high' }); } catch (e) { /* fall through */ } }
  if (window.createImageBitmap) { try { return await createImageBitmap(bl, { imageOrientation: up ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { /* fall through */ } }
  const i = new Image(); i.src = URL.createObjectURL(bl); await i.decode(); i.flip = up; return i;
}
export async function texture(b64, mime, { srgb = false, repeat = false, aniso = 4, mip = true, maxW = 0, up = true } = {}) {
  const im = await image(b64, mime, maxW, up), t = new THREE.Texture(im);
  t.flipY = !!im.flip; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
