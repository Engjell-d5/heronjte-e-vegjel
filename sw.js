// Offline cache for TiKodo Aventurat. A new VERSION replaces the old cache on the next online visit.
const VERSION = "heronjte-41ea23a1d0";
const CORE = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png", "./apple-touch-icon.png", "./models/pufi.glb", "./models/roboti.glb", "./models/tigri.glb", "./img/heroes/bard.webp", "./img/heroes/dino.webp", "./img/heroes/elfi.webp", "./img/heroes/golem.webp", "./img/heroes/grifon.webp", "./img/heroes/kalo.webp", "./img/heroes/kobold.webp", "./img/heroes/luan.webp", "./img/heroes/magj.webp", "./img/heroes/mimik.webp", "./img/heroes/ninx.webp", "./img/heroes/pelte.webp", "./img/heroes/prnc.webp", "./img/heroes/pufi.webp", "./img/heroes/robo.webp", "./img/heroes/supr.webp", "./img/heroes/tigr.webp", "./img/heroes/toli.webp", "./img/heroes/xhux.webp", "./img/heroes/zjarrmi.webp", "./img/card-back.webp", "./img/board-dnd.webp", "./img/board-kids.webp", "./img/brand/tikodo-logo.svg", "./img/brand/tikodo-robot.svg"];
const FONT_CSS = "https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Grandstander:wght@800;900&family=Nunito:wght@400;600;700;800&display=swap";
const VIEWER = "https://cdn.jsdelivr.net/npm/@google/model-viewer@3.4.0/dist/model-viewer.min.js";

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(VERSION);
    await cache.addAll(CORE);
    try {
      const res = await fetch(FONT_CSS);
      if (res.ok) {
        const css = await res.clone().text();
        await cache.put(FONT_CSS, res);
        const urls = Array.from(css.matchAll(/url\((https:\/\/fonts\.gstatic\.com[^)]+)\)/g), m => m[1]);
        await Promise.all(urls.map(u => fetch(u).then(r => r.ok ? cache.put(u, r) : null).catch(() => null)));
      }
    } catch (e) { /* fonts fall back to system fonts if this fails */ }
    try {
      const res = await fetch(VIEWER);
      if (res.ok) await cache.put(VIEWER, res);
    } catch (e) { /* the 3D viewer is then cached the first time it opens online */ }
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key !== VERSION) await caches.delete(key);
    await self.clients.claim();
    for (const c of await self.clients.matchAll()) c.postMessage('offline-ready');
  })());
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  event.respondWith((async () => {
    const cache = await caches.open(VERSION);
    if (req.mode === 'navigate') {
      // Online: fresh page (and refresh the cached copy). Offline: the cached page.
      try {
        const fresh = await fetch(req);
        if (fresh.ok) await cache.put('./index.html', fresh.clone());
        return fresh;
      } catch (e) {
        return (await cache.match('./index.html')) || Response.error();
      }
    }
    const hit = await cache.match(req);
    if (hit) return hit;
    try {
      const res = await fetch(req);
      const url = new URL(req.url);
      if (res.ok && (url.origin === self.location.origin || /^(fonts\.(googleapis|gstatic)\.com|cdn\.jsdelivr\.net)$/.test(url.hostname))) {
        await cache.put(req, res.clone());
      }
      return res;
    } catch (e) {
      return Response.error();
    }
  })());
});
