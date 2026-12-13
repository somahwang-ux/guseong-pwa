/* 구성기학 길방위 지도 — Service Worker
 * 앱 셸(HTML·manifest·아이콘)만 캐시하고, 지도 타일·주소 검색 등 외부 요청은
 * 그대로 네트워크로 통과시킵니다(캐시하지 않음).
 */
const VERSION = "guseong-pwa-v1";
const SHELL_CACHE = `${VERSION}-shell`;

const SHELL_FILES = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-maskable-512.png"
];

self.addEventListener("install", event => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(SHELL_CACHE);
      // 일부 파일이 없어도 설치는 계속 진행
      await Promise.all(
        SHELL_FILES.map(url => cache.add(new Request(url, { cache: "reload" })).catch(() => null))
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(keys.filter(k => k !== SHELL_CACHE).map(k => caches.delete(k)));
      await self.clients.claim();
    })()
  );
});

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);

  // 외부(지도 타일·Nominatim 등)는 가로채지 않고 네트워크로 통과
  if (url.origin !== self.location.origin) return;

  // 페이지 이동: 네트워크 우선, 오프라인이면 캐시된 앱 셸
  if (req.mode === "navigate") {
    event.respondWith(
      (async () => {
        try {
          const fresh = await fetch(req);
          const cache = await caches.open(SHELL_CACHE);
          cache.put("./index.html", fresh.clone()).catch(() => null);
          return fresh;
        } catch (err) {
          const cache = await caches.open(SHELL_CACHE);
          return (
            (await cache.match("./index.html")) ||
            (await cache.match("./")) ||
            new Response("오프라인 상태입니다. 인터넷 연결 후 다시 열어 주세요.", {
              status: 503,
              headers: { "Content-Type": "text/plain; charset=utf-8" }
            })
          );
        }
      })()
    );
    return;
  }

  // 그 밖의 같은 출처 자원: 캐시 우선 + 백그라운드 갱신
  event.respondWith(
    (async () => {
      const cache = await caches.open(SHELL_CACHE);
      const cached = await cache.match(req, { ignoreSearch: true });
      const network = fetch(req)
        .then(res => {
          if (res && res.ok) cache.put(req, res.clone()).catch(() => null);
          return res;
        })
        .catch(() => null);
      return cached || (await network) || new Response("", { status: 504 });
    })()
  );
});
