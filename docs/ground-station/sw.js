const CACHE="kestrel-ground-v3", ASSETS=["./","./index.html","./model.js","./app.js","./manifest.json","./icon.svg"];
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith("kestrel-ground-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{const url=new URL(e.request.url);if(e.request.method!=="GET"||url.origin!==self.location.origin||url.pathname.includes("/api/"))return;e.respondWith(fetch(e.request).catch(()=>caches.match(e.request).then(r=>r||((e.request.mode==="navigate")?caches.match("./index.html"):Response.error()))))});
