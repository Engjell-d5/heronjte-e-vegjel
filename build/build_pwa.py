"""Build the installable, offline copy of TiKodo Aventurat from the artifact page.

Usage: python build_pwa.py <source index.html> <output folder> [--gate=<product slug>]
Writes index.html, sw.js, manifest.webmanifest and PNG icons into the output folder.

--gate is for the copy hosted on the TiKodo platform (app.tikodo.al/aventurat/, see
build_platform.py): the page opens only for an account that has redeemed the box code.
"""
import glob
import hashlib
import io
import json
import math
import os
import sys

from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
GATE = next((a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--gate=")), None)
os.makedirs(OUT, exist_ok=True)

FONT_CSS = ("https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700"
            "&family=Grandstander:wght@800;900&family=Nunito:wght@400;600;700;800&display=swap")
MV_URL = "https://cdn.jsdelivr.net/npm/@google/model-viewer@3.4.0/dist/model-viewer.min.js"
INK, SKY, SUN, BERRY = "#232C5E", "#BFE4F7", "#FFC83D", "#E8456B"

src = io.open(SRC, encoding="utf-8").read()
assert FONT_CSS in src, "font URL in the page changed; update FONT_CSS"
assert MV_URL in src, "model-viewer URL in the page changed; update MV_URL"
head_part, body_part = src.split('<div id="app">', 1)
body_part = '<div id="app">' + body_part
# 3D characters (build/3d exports them to <output>/models). A changed model also changes VERSION.
models = sorted(glob.glob(os.path.join(OUT, "models", "*.glb")))
# Pictures of the heroes and adventure characters (build/art.py makes them), the back of the cards
# and the printable boards. All of them are cached for offline play.
pics = sorted(glob.glob(os.path.join(OUT, "img", "heroes", "*.webp")))
back = os.path.join(OUT, "img", "card-back.webp")
boards = sorted(glob.glob(os.path.join(OUT, "img", "board-*.webp")))
brand = sorted(glob.glob(os.path.join(OUT, "img", "brand", "*.svg")) + glob.glob(os.path.join(OUT, "img", "brand", "*.webp")))
art_files = pics + ([back] if os.path.exists(back) else []) + boards + brand
digest = hashlib.sha1(src.encode("utf-8"))
for m in models + art_files:
    with open(m, "rb") as f:
        digest.update(f.read())
art_map = {os.path.splitext(os.path.basename(p))[0]: "img/heroes/" + os.path.basename(p) for p in pics}
board_map = {os.path.basename(p)[len("board-"):-len(".webp")]: "img/" + os.path.basename(p) for p in boards}
# TiKodo logo files (build/brand.py copies them): tikodo-logo -> logo, tikodo-robot -> robot.
brand_map = {os.path.splitext(os.path.basename(p))[0][len("tikodo-"):]: "img/brand/" + os.path.basename(p) for p in brand}
art_script = "<script>window.HERO_ART = window.HERO_ART || %s;%s window.BOARDS = window.BOARDS || %s; window.TIKODO = window.TIKODO || %s;</script>" % (
    json.dumps(art_map, separators=(",", ":")),
    " window.CARD_BACK = window.CARD_BACK || 'img/card-back.webp';" if os.path.exists(back) else "",
    json.dumps(board_map, separators=(",", ":")),
    json.dumps(brand_map, separators=(",", ":")))

register = """<script>
(function () {
  if (!('serviceWorker' in navigator) || !window.caches) return;
  function announce() { window.__offlineReady = true; window.dispatchEvent(new Event('offline-ready')); }
  function check() {
    return Promise.all([caches.match('./index.html'), caches.match(%s)])
      .then(function (r) { if (r[0] && r[1]) announce(); });
  }
  navigator.serviceWorker.addEventListener('message', function (e) { if (e.data === 'offline-ready') check(); });
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('./sw.js').then(function () { return navigator.serviceWorker.ready; }).then(check).catch(function () {});
  });
})();
</script>""" % json.dumps(FONT_CSS)

# The account check for the platform copy. It runs before anything is drawn: the page stays hidden
# until the API says this account owns the game (box code, PRO or admin). A device that passed once
# opens straight away, also offline; the check still runs when online and can close it again.
# Login is the platform's own: the JWT the app keeps in localStorage (or the tikodo_token cookie).
gate = "" if not GATE else """<style>html.tk-gate body{visibility:hidden}html.tk-gate{background:%(sky)s}
.tk-gate-msg{visibility:visible;position:fixed;inset:0;display:grid;place-items:center;padding:24px;text-align:center;font:600 1.15rem/1.5 system-ui,sans-serif;color:%(ink)s;background:%(sky)s}</style>
<script>
(function () {
  var SLUG = %(slug)s, LOJA = 'aventurat', OK = 'tikodo_gate_' + SLUG, NAME = 'tikodo_gate_name';
  var root = document.documentElement;
  root.classList.add('tk-gate');
  // Tells the game it runs inside TiKodo: it draws a bar back to the app's games page, with the
  // account's name (kept for offline play; filled in from /user/profile below).
  var known = '';
  try { known = localStorage.getItem(NAME) || ''; } catch (e) {}
  window.TIKODO_PLATFORM = { home: '/lojerat', name: known };
  function account(t) {
    fetch(API + '/user/profile', { headers: { Authorization: 'Bearer ' + t } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        var u = d && (d.user || d), n = u && typeof u.name === 'string' ? u.name.trim() : '';
        if (!n || n === window.TIKODO_PLATFORM.name) return;
        window.TIKODO_PLATFORM.name = n;
        try { localStorage.setItem(NAME, n); } catch (e) {}
        window.dispatchEvent(new Event('tikodo-account'));
      })
      .catch(function () {});
  }
  var API = window.TIKODO_API || (/(^|\\.)tikodo\\.al$/.test(location.hostname)
    ? 'https://api.tikodo.al' : location.protocol + '//' + location.hostname + ':3001');
  var activate = '/aktivizo?loja=' + LOJA;
  function open() { root.classList.remove('tk-gate'); }
  function remembered() { try { return localStorage.getItem(OK) === '1'; } catch (e) { return false; } }
  function remember(v) {
    try {
      if (v) { localStorage.setItem(OK, '1'); return; }
      localStorage.removeItem(OK);
      localStorage.removeItem(NAME); // a logout or another account: don't greet them by the old name
    } catch (e) {}
  }
  function token() {
    try { var t = localStorage.getItem('auth_token'); if (t) return t; } catch (e) {}
    var m = document.cookie.match(/(?:^|;\\s*)tikodo_token=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : '';
  }
  function say(text) {
    var show = function () {
      var d = document.createElement('div');
      d.className = 'tk-gate-msg';
      d.textContent = text;
      document.body.appendChild(d);
    };
    document.body ? show() : document.addEventListener('DOMContentLoaded', show);
  }
  var t = token();
  if (!t) { remember(false); location.replace(activate); return; }
  if (remembered()) open();
  fetch(API + '/user/product-access/' + SLUG, { headers: { Authorization: 'Bearer ' + t } })
    .then(function (r) {
      if (r.status === 401) {
        // Expired login. Drop it first (as the app does on a 401), or the app's login page would
        // try it, get another 401 and lose the way back here.
        remember(false);
        try { localStorage.removeItem('auth_token'); } catch (e) {}
        location.replace('/login?redirect=' + encodeURIComponent(activate));
        return;
      }
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json().then(function (d) {
        if (d && d.access) { remember(true); open(); account(t); }
        else { remember(false); location.replace(activate); }
      });
    })
    .catch(function () {
      if (!remembered()) say('Lidhuni me internetin herën e parë që hapni lojën. Pastaj ajo punon edhe pa internet.');
    });
})();
</script>""" % {"slug": json.dumps(GATE), "sky": SKY, "ink": INK}

# The cache name changes whenever the page, a model, a picture or the account check changes.
digest.update(gate.encode("utf-8"))
version = "heronjte-" + digest.hexdigest()[:10]

page = f"""<!doctype html>
<html lang="sq">
<head>
<meta charset="utf-8">
{gate}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="{SKY}">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Aventurat">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}</style>
{art_script}
{head_part.strip()}
</head>
<body>
{body_part.strip()}
{register}
</body>
</html>
"""
io.open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(page)

core = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png",
        "./icon-maskable-512.png", "./apple-touch-icon.png"]
core += ["./models/" + os.path.basename(m) for m in models]
core += ["./" + os.path.relpath(p, OUT).replace(os.sep, "/") for p in art_files]
sw = """// Offline cache for TiKodo Aventurat. A new VERSION replaces the old cache on the next online visit.
const VERSION = %(version)s;
const CORE = %(core)s;
const FONT_CSS = %(font)s;
const VIEWER = %(mv)s;

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(VERSION);
    await cache.addAll(CORE);
    try {
      const res = await fetch(FONT_CSS);
      if (res.ok) {
        const css = await res.clone().text();
        await cache.put(FONT_CSS, res);
        const urls = Array.from(css.matchAll(/url\\((https:\\/\\/fonts\\.gstatic\\.com[^)]+)\\)/g), m => m[1]);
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
      if (res.ok && (url.origin === self.location.origin || /^(fonts\\.(googleapis|gstatic)\\.com|cdn\\.jsdelivr\\.net)$/.test(url.hostname))) {
        await cache.put(req, res.clone());
      }
      return res;
    } catch (e) {
      return Response.error();
    }
  })());
});
""" % {"version": json.dumps(version), "core": json.dumps(core), "font": json.dumps(FONT_CSS), "mv": json.dumps(MV_URL)}
io.open(os.path.join(OUT, "sw.js"), "w", encoding="utf-8", newline="\n").write(sw)

manifest = {
    "name": "TiKodo Aventurat",
    "short_name": "Aventurat",
    "description": "Aventura me zar në shqip për fëmijë, nga TiKodo: prindi tregon, fëmijët hedhin zarin.",
    "lang": "sq",
    "start_url": "./",
    "scope": "./",
    "display": "fullscreen",
    "display_override": ["fullscreen", "standalone"],
    "orientation": "any",
    "background_color": SKY,
    "theme_color": SKY,
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
io.open(os.path.join(OUT, "manifest.webmanifest"), "w", encoding="utf-8", newline="\n").write(
    json.dumps(manifest, ensure_ascii=False, indent=2))


def icon(size, die_frac, rounded_bg):
    """A tilted die showing five, on a sun, on the game's sky blue. Drawn at 4x, then downsampled."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if rounded_bg:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=SKY)
    else:
        d.rectangle([0, 0, s, s], fill=SKY)
    r = s * die_frac * 0.78
    d.ellipse([s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r], fill=SUN, outline=INK, width=max(2, int(s * 0.018)))

    die_px = int(s * die_frac)
    pad = int(die_px * 0.12)
    layer = Image.new("RGBA", (die_px + pad * 2, die_px + pad * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    bw = max(3, int(die_px * 0.055))
    shadow = int(die_px * 0.07)
    box = [pad, pad, pad + die_px, pad + die_px]
    ld.rounded_rectangle([box[0], box[1] + shadow, box[2], box[3] + shadow], radius=int(die_px * 0.2), fill=INK)
    ld.rounded_rectangle(box, radius=int(die_px * 0.2), fill="#FFFFFF", outline=INK, width=bw)
    pr = die_px * 0.085
    for i, (gx, gy) in enumerate([(0.27, 0.27), (0.73, 0.27), (0.5, 0.5), (0.27, 0.73), (0.73, 0.73)]):
        cx, cy = pad + die_px * gx, pad + die_px * gy
        rr = pr * (1.25 if i == 2 else 1)
        ld.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=BERRY if i == 2 else INK)
    layer = layer.rotate(-10, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (int((s - layer.width) / 2), int((s - layer.height) / 2)))
    return img.resize((size, size), Image.LANCZOS)


icon(192, 0.56, True).save(os.path.join(OUT, "icon-192.png"))
icon(512, 0.56, True).save(os.path.join(OUT, "icon-512.png"))
icon(512, 0.46, False).save(os.path.join(OUT, "icon-maskable-512.png"))
icon(180, 0.56, False).convert("RGB").save(os.path.join(OUT, "apple-touch-icon.png"))
print("built", version, "->", OUT, "with", len(models), "3D models and", len(art_files), "pictures",
      "(account check: %s)" % GATE if GATE else "")
