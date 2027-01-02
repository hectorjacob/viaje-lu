// Guarda la página en el teléfono para que funcione en modo avión.
// Al cambiar cualquier archivo, sube el número de versión.
const CACHE = 'lu-v12';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png',
  './fotos/rocas.bin', './fotos/espejo.bin', './fotos/lentes.bin', './fotos/laguna.bin', './fotos/trex.bin'];
const FONTS = 'https://fonts.googleapis.com/css2?family=Young+Serif&family=Figtree:wght@400;500;600;700&display=swap';

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    await c.addAll(SHELL);
    // Fuentes: la hoja de estilos y los archivos que nombra.
    try {
      const css = await fetch(FONTS);
      await c.put(FONTS, css.clone());
      const urls = [...(await css.text()).matchAll(/url\((https:[^)]+)\)/g)].map(m => m[1]);
      await Promise.all(urls.map(u => fetch(u).then(r => c.put(u, r)).catch(() => {})));
    } catch (err) {}
    self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== CACHE && k !== 'lu-wiki-img') await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.hostname === 'ntfy.sh') return; // avisos: siempre a la red

  // La página: primero la red (para recibir cambios), y si no hay señal, la copia guardada.
  if (e.request.mode === 'navigate') {
    e.respondWith((async () => {
      try {
        const ctl = new AbortController();
        const t = setTimeout(() => ctl.abort(), 4000);
        const r = await fetch(e.request, { signal: ctl.signal });
        clearTimeout(t);
        const c = await caches.open(CACHE);
        c.put('./index.html', r.clone());
        return r;
      } catch (err) {
        return (await caches.match('./index.html')) || (await caches.match('./'));
      }
    })());
    return;
  }

  // Datos que cambian: siempre a la red.
  if (url.origin === location.origin && /\/(notas\.json|token\.enc)$/.test(url.pathname)) return;

  // Todo lo demás: la copia guardada, y si no existe, la red (y se guarda).
  e.respondWith((async () => {
    const hit = await caches.match(e.request);
    if (hit) return hit;
    try {
      const r = await fetch(e.request);
      if (r.ok && (url.origin === location.origin || url.hostname.endsWith('gstatic.com') || url.hostname.endsWith('googleapis.com'))) {
        (await caches.open(CACHE)).put(e.request, r.clone());
      }
      return r;
    } catch (err) {
      return new Response('', { status: 504 });
    }
  })());
});
