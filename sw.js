const C="hoiku-2026.12.23-2";
const FILES=["./","index.html","questions.js","manifest.json","icon-180.png","icon-192.png","icon-512.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES.map(u=>new Request(u,{cache:"reload"})))).catch(()=>{}));self.skipWaiting()});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(x=>x.startsWith("hoiku-")&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET"||!r.url.startsWith(self.location.origin))return;const key=r.url.split("#")[0].split("?")[0];
  e.respondWith(fetch(r,{cache:"no-cache"}).then(s=>{if(s.ok){const p=s.clone();caches.open(C).then(c=>c.put(key,p))}return s}).catch(()=>caches.match(key).then(m=>m||(r.mode==="navigate"?caches.match(new URL("index.html",self.registration.scope).href):undefined))))});
