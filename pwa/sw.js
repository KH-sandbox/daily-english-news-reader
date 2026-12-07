const CACHE_PREFIX = "daily-english-news-reader";
const CACHE_NAME = CACHE_PREFIX + "-v1";
const APP_SCOPE = self.registration.scope;
const APP_SHELL = [
  APP_SCOPE,
  APP_SCOPE + "index.html",
  APP_SCOPE + "manifest.webmanifest",
  APP_SCOPE + "apple-touch-icon.png",
  APP_SCOPE + "icons/icon-192.png",
  APP_SCOPE + "icons/icon-512.png",
  APP_SCOPE + "editions.json"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(key => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
          .map(key => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (!url.pathname.startsWith(new URL(APP_SCOPE).pathname)) return;

  // Keep news data fresh online and use the last cached edition offline.
  if (url.pathname.endsWith("/editions.json")) {
    event.respondWith(
      fetch(request).then(response => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
        }
        return response;
      }).catch(() => caches.match(request))
    );
    return;
  }

  // Try the network for page navigation, then fall back to the cached reader.
  if (request.mode === "navigate") {
    event.respondWith(fetch(request).catch(() => caches.match(APP_SCOPE + "index.html")));
    return;
  }

  // App assets are cache-first so the installed reader opens quickly.
  event.respondWith(
    caches.match(request).then(cached => {
      if (cached) return cached;
      return fetch(request).then(response => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
        }
        return response;
      });
    })
  );
});
