// Cache the shell so the app opens with no network at all. Nothing here ever
// talks to a server: every file is one of our own.
const CACHE = 'wajeez-v2';
const SHELL = [
  './',
  './index.html',
  './styles.css',
  './fonts.css',
  './app.js',
  './wajeez.js',
  './data.js',
  './manifest.webmanifest',
  './fonts/ibm-plex-sans-arabic-400-arabic.woff2',
  './fonts/ibm-plex-sans-arabic-400-latin.woff2',
  './fonts/ibm-plex-sans-arabic-600-arabic.woff2',
  './fonts/ibm-plex-sans-arabic-600-latin.woff2',
  './fonts/ibm-plex-mono-400-latin.woff2',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET' || new URL(request.url).origin !== self.location.origin) return;
  event.respondWith(
    caches.match(request).then((hit) => hit || fetch(request).then((response) => {
      const copy = response.clone();
      caches.open(CACHE).then((cache) => cache.put(request, copy));
      return response;
    }).catch(() => caches.match('./index.html')))
  );
});
