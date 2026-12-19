// v1.14 offline cache for the installed game. Only runs where the game is hosted as a normal site (GitHub Pages and the like);
// the claude.ai artifact frame refuses service workers, and index.html never registers one there.
// The page itself is fetched from the network first, so a new version shows as soon as there is signal;
// art, sound and three.js come from the cache first and refresh in the background.
const CACHE = 'ironhollow-v1';
const CORE = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-180.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('ironhollow-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const keep = (req, res) => {
  if (res && (res.ok || res.type === 'opaque')) {
    const copy = res.clone();
    caches.open(CACHE).then(c => c.put(req, copy));
  }
  return res;
};

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const same = url.origin === self.location.origin;
  if (!same && url.hostname !== 'cdn.jsdelivr.net') return;
  const page = req.mode === 'navigate' || (same && /\/(index\.html)?$/.test(url.pathname));
  if (page) {
    // network first; strip the query so ?v=... reloads still find the cached page offline
    e.respondWith(fetch(req).then(res => keep(new Request(url.origin + url.pathname), res))
      .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('./index.html'))));
    return;
  }
  // cache first, refresh in the background
  e.respondWith(caches.match(req).then(hit => {
    const net = fetch(req).then(res => keep(req, res)).catch(() => hit);
    return hit || net;
  }));
});
