/* ONDES — Service Worker
   Cache le "shell" de l'app pour un lancement hors-ligne.
   Ne met JAMAIS en cache les flux vidéo (segments lourds et dynamiques). */
const VERSION = 'ondes-v4';
const SHELL = [
  '/',
  '/manifest.json',
  '/icon-192.png',
  '/icon-512.png',
  '/icon-maskable-512.png',
  'https://cdnjs.cloudflare.com/ajax/libs/hls.js/1.5.13/hls.min.js'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(VERSION).then((c) => Promise.allSettled(SHELL.map((u) => c.add(u))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  e.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((cl) => {
      for (const c of cl) { if ('focus' in c) return c.focus(); }
      if (self.clients.openWindow) return self.clients.openWindow('/');
    })
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // 1) Flux vidéo : jamais de cache, toujours le réseau.
  if (url.pathname.startsWith('/api/stream') || url.pathname.startsWith('/api/seg')) {
    return; // laisse passer au réseau
  }

  // 2) Données dynamiques (chaînes, EPG, favoris) : réseau d'abord, cache en secours.
  if (url.pathname.startsWith('/api/')) {
    e.respondWith(
      fetch(req).then((r) => {
        const copy = r.clone();
        caches.open(VERSION).then((c) => c.put(req, copy)).catch(() => {});
        return r;
      }).catch(() => caches.match(req))
    );
    return;
  }

  // 3) Navigation : réseau d'abord (pour avoir les MAJ), cache en secours hors-ligne.
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).catch(() => caches.match('/'))
    );
    return;
  }

  // 4) Reste (icônes, hls.js, polices) : cache d'abord, puis réseau.
  e.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).then((r) => {
      const copy = r.clone();
      caches.open(VERSION).then((c) => c.put(req, copy)).catch(() => {});
      return r;
    }).catch(() => hit))
  );
});
