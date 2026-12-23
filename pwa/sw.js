const CACHE_PREFIX = "daily-english-news-reader";
const APP_BUILD_ID = "__APP_BUILD_ID__";
const CACHE_NAME = CACHE_PREFIX + "-v12-" + APP_BUILD_ID;
const APP_SCOPE = self.registration.scope;
const TOPIC_IMAGE_ASSETS = __TOPIC_IMAGE_ASSETS__;
const APP_SHELL = [
  APP_SCOPE,
  APP_SCOPE + "index.html",
  APP_SCOPE + "manifest.webmanifest",
  APP_SCOPE + "apple-touch-icon.png",
  APP_SCOPE + "icons/icon-192.png",
  APP_SCOPE + "icons/icon-512.png",
  APP_SCOPE + "editions.json",
  APP_SCOPE + "topics.json",
  APP_SCOPE + "styles.css",
  APP_SCOPE + "topics.css",
  ...TOPIC_IMAGE_ASSETS.map(path => APP_SCOPE + path)
];

async function fetchAndCache(request) {
  const response = await fetch(request, { cache: "no-store" });
  if (response.ok) {
    const copy = response.clone();
    const cache = await caches.open(CACHE_NAME);
    await cache.put(request, copy);
  }
  return response;
}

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

  // Always request the newest page and news archive first; cached copies are offline fallbacks.
  const isAppNavigation = request.mode === "navigate";
  const isReaderData = url.pathname.endsWith("/editions.json") || url.pathname.endsWith("/topics.json");
  const isAppAsset = url.pathname.endsWith("/manifest.webmanifest") ||
    url.pathname.endsWith("/apple-touch-icon.png") ||
    url.pathname.endsWith("/icon-192.png") ||
    url.pathname.endsWith("/icon-512.png");
  const isImageAsset = url.pathname.includes("/images/");

  // Images are network-first: updated sprites must become visible immediately,
  // while the cache remains an offline fallback.
  if (isAppNavigation || isReaderData || isAppAsset || isImageAsset) {
    event.respondWith(
      fetchAndCache(request).catch(async () => {
        const cached = await caches.match(request);
        if (cached) return cached;
        if (isAppNavigation) {
          const fallback = await caches.match(APP_SCOPE + "index.html");
          if (fallback) return fallback;
        }
        return Response.error();
      })
    );
    return;
  }

  event.respondWith(
    caches.match(request).then(cached => {
      if (cached) return cached;
      return fetchAndCache(request);
    })
  );
});
