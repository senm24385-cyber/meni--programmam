const CACHE_NAME = "master-offline-v3";
const MAX_CACHE_ENTRIES = 60;
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./shop.html",
  "./videos.json",
  "./channels.json",
  "./products.json",
  "./categories.json"
];

const REMINDER_1 = "WWE-de gyzykly tutluşyklardan, Euronews-däki täzeliklerden habaryňyz barmy?";
const REMINDER_2 = "Arzan bölümde bahalar arzanlaýar.";

// Keş çäginden aşanda iň könesini öçürmek
async function trimCache(cacheName, maxEntries) {
  try {
    const cache = await caches.open(cacheName);
    const keys = await cache.keys();
    if (keys.length <= maxEntries) return;
    const excess = keys.length - maxEntries;
    for (let i = 0; i < excess; i++) {
      await cache.delete(keys[i]);
    }
  } catch (_) {}
}

// Ýat dolanda köne ýazgylary arassalap täzesini goýmak
async function safeCachePut(cacheName, req, res) {
  try {
    const cache = await caches.open(cacheName);
    await cache.put(req, res.clone());
    await trimCache(cacheName, MAX_CACHE_ENTRIES);
  } catch (err) {
    // Eger ýat dolan bolsa, köne keşiň ýarysyny öçürip täzeden synanyş
    await trimCache(cacheName, Math.floor(MAX_CACHE_ENTRIES / 2));
    try {
      const cache = await caches.open(cacheName);
      await cache.put(req, res.clone());
    } catch (_) {}
  }
}

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(CORE_ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  event.respondWith(
    fetch(req)
      .then(async res => {
        if (res && res.status === 200) {
          await safeCachePut(CACHE_NAME, req, res);
        }
        return res;
      })
      .catch(async () => {
        const cached = await caches.match(req, { ignoreSearch: true });
        if (cached) return cached;
        if (req.mode === "navigate") {
          return caches.match("./index.html");
        }
        return new Response("Offline", { status: 503, statusText: "Offline" });
      })
  );
});

self.addEventListener("message", event => {
  const data = event.data || {};
  if (data.type === "SHOW_REMINDER") {
    const slot = data.slot === 2 ? 2 : 1;
    const body = slot === 1 ? REMINDER_1 : REMINDER_2;
    self.registration.showNotification("Master", {
      body,
      tag: "master-daily-slot-" + slot,
      renotify: true
    }).catch(() => {});
  }
});

self.addEventListener("notificationclick", event => {
  event.notification.close();
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(clientList => {
      for (const client of clientList) {
        if ("focus" in client) return client.focus();
      }
      if (self.clients.openWindow) return self.clients.openWindow("./index.html");
    })
  );
});
