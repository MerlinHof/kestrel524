/* A complete, versioned offline shell, not a cache of device responses. */
const CACHE = "kestrel-ground-v4";
const PREFIX = "kestrel-ground-";
const SCOPE = new URL(self.registration.scope);
const ASSETS = ["./", "./index.html", "./model.js", "./app.js", "./manifest.json", "./icon.svg"]
  .map(path => new URL(path, SCOPE).href);
const PATHS = new Map(ASSETS.map(href => [new URL(href).pathname, href]));

self.addEventListener("install", event => {
  // A failed asset fetch leaves the previous complete installed version intact.
  // Wait for earlier clients to close before activating this version.
  event.waitUntil(caches.open(CACHE).then(cache =>
    cache.addAll(ASSETS.map(href => new Request(href, {cache: "reload"})))
  ));
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(PREFIX) && key !== CACHE)
      .map(key => caches.delete(key))
  )).then(() => self.clients.claim()));
});
self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== SCOPE.origin) return;
  const asset = PATHS.get(url.pathname);
  if (!asset) return; // No telemetry, API, or unrelated pages enter this cache.
  event.respondWith(caches.open(CACHE).then(async cache => {
    const cached = await cache.match(asset);
    return cached || fetch(request);
  }));
});
