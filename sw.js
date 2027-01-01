// Offline support for the hosted version: network first, so updates arrive at once, with the last good copy as backup.
'use strict';
const CACHE = 'tech-fighter-v6';
const CORE = ['./', 'index.html', 'css/style.css', 'manifest.webmanifest', 'icons/icon-192.png', ...'util sim skins fonts voice sfxbank audio input progress rig styles styles/kungfu styles/boxing styles/sumo styles/taekwondo styles/capoeira styles/plush characters effects moves fighter ai stages ui touch fight menus three3d main'.split(' ').map(f => `js/${f}.js`)];
// fighters and arenas: fetched in the background after the first visit, so the game still opens quickly but ends up fully offline
const MODELS = 'detail claude gpt gemini grok deepseek muse stage_library stage_paris stage_city stage_plaza stage_core stage_trench stage_observatory stage_launchpad stage_runway'.split(' ').map(f => `js/data/${f}.js`);
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('tech-fighter-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
  caches.open(CACHE).then(async c => { for (const m of MODELS) if (!await c.match(m)) await c.add(m).catch(() => {}); }); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
