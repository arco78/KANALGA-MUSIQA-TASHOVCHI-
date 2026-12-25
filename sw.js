/* ARCO Coin Service Worker v52 — Offline Coin / Top / Profil Shell Cache */
const CACHE_NAME = 'arco-coin-v52';
const CORE_ASSETS = [
  './',
  './index.html',
  './arco_emerald.html',
  './download.html',
  './manifest.webmanifest',
  './favicon.ico',
  './pwa-192x192.png',
  './pwa-512x512.png',
  './icon-512x512.png',
  './pwa-maskable-512x512.png',
  './apple-touch-icon.png',
  './assets/emerald_coin.png',
  './assets/emerald_bg.jpg',
  './assets/arco_coin_gold_sm.webp'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(async (cache) => {
      await Promise.allSettled(
        CORE_ASSETS.map((url) =>
          fetch(url, { cache: 'no-cache' })
            .then((res) => {
              if (res && res.ok) return cache.put(url, res);
            })
            .catch(() => {})
        )
      );
    }).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  let url;
  try {
    url = new URL(req.url);
  } catch (e) {
    return;
  }

  // Never intercept Firebase RTDB, Telegram API, or external dynamic writes
  if (
    url.hostname.includes('firebaseio.com') ||
    url.hostname.includes('telegram.org') ||
    url.origin !== self.location.origin
  ) {
    return;
  }

  // Navigation & HTML (incl. iframe arco_emerald.html): network first with offline cache fallback
  if (req.mode === 'navigate' || url.pathname.endsWith('.html') || url.pathname.endsWith('/')) {
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(async () => {
          return (
            (await caches.match(req)) ||
            (await caches.match('./index.html')) ||
            (await caches.match('./arco_emerald.html')) ||
            (await caches.match('./'))
          );
        })
    );
    return;
  }

  // Static local assets: stale-while-revalidate
  event.respondWith(
    caches.match(req).then((cached) => {
      const networkFetch = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || networkFetch;
    })
  );
});
