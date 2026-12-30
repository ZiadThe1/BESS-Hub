// network first, cached copy when offline
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.location.origin)) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open("bess-v14").then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request)));
});
