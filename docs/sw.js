// Service worker for the Martin Screener phone app (PWA). Copied to docs/sw.js by publish.py.
// Pages change every run, so: network first (always the latest report when online), cache as fallback (works offline).
// Bump VERSION when this file or the app shell (icons / manifest) changes.
const VERSION = "luk-v1";
const SHELL = ["./", "index.html", "premarket.html", "paper.html", "paper-all.html", "archive.html",
               "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;   // TradingView links etc. go straight to the network
  e.respondWith(
    fetch(req, { cache: "no-store" })
      .then((res) => {
        if (res.ok) {
          const copy = res.clone();
          const key = url.pathname.endsWith("/") || url.search ? new Request(url.origin + url.pathname) : req;
          caches.open(VERSION).then((c) => c.put(key, copy));
        }
        return res;
      })
      .catch(() => caches.match(req, { ignoreSearch: true })
        .then((hit) => hit || caches.match("index.html")))
  );
});
