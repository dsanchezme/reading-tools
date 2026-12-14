// Offline support: every file of the app (including the Python runtime) is cached on first visit.
// The Piper engine and voices are large, so the app stores them in their own cache ("piper-files")
// only when the reader chooses a Piper voice; that cache survives app updates. The PDF library
// (a Pyodide package, *.whl) is stored the same way, in "pdf-files", the first time a PDF is added.
// build.py fills in VERSION and ASSETS.
const VERSION = "__VERSION__";
const ASSETS = __ASSETS__;
const CACHE = "reader-" + VERSION;

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("reader-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

// GitHub Pages can't send these headers, so the service worker adds them. They make the page
// "cross-origin isolated", which lets the speech engine use several processor cores.
// Every file the app loads comes from this site, so nothing else is affected.
function isolated(response) {
  if (!response || response.status === 0 || response.type === "opaque") return response;
  const headers = new Headers(response.headers);
  headers.set("Cross-Origin-Opener-Policy", "same-origin");
  headers.set("Cross-Origin-Embedder-Policy", "require-corp");
  headers.set("Cross-Origin-Resource-Policy", "same-origin");
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

async function packageFile(request) {
  const cache = await caches.open("pdf-files");
  const hit = await cache.match(request, { ignoreSearch: true });
  if (hit) return hit;
  const response = await fetch(request);
  if (response.ok) await cache.put(request, response.clone());
  return response;
}

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.endsWith(".whl")) {
    event.respondWith(packageFile(event.request).then(isolated));
    return;
  }
  event.respondWith(
    caches.match(event.request, { ignoreSearch: true })
      .then((hit) => hit || fetch(event.request))
      .then(isolated),
  );
});
