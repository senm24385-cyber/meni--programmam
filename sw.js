const CACHE_NAME = "master-cache-v1";
const REMINDER_1 = "WWE-de gyzykly tutluşyklardan, Euronews-däki täzeliklerden habaryňyz barmy?";
const REMINDER_2 = "Arzan bölümde bahalar arzanlaýar.";

self.addEventListener("install", event => {
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(self.clients.claim());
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
