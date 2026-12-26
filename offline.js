// Keep the latest successful edition. Never cache failed requests or external links.
const name = 'morning-news-latest-v1';
const home = self.registration.scope;
const paths = ['', 'index.html'];
self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(name);
  await cache.addAll(paths.map(path => home + path));
  await self.skipWaiting();
})()));
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || !paths.some(path => home + path === url.origin + url.pathname)) return;
  const key = home + (url.pathname.endsWith('/index.html') ? '' : url.pathname.slice(new URL(home).pathname.length));
  e.respondWith((async () => {
    const cache = await caches.open(name);
    try {
      const res = await fetch(e.request);
      if (!res.ok) return await cache.match(key) || res;
      try { await cache.put(key, res.clone()); } catch {}
      return res;
    } catch {
      return await cache.match(key) || Response.error();
    }
  })());
});
