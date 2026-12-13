#!/usr/bin/env python3
"""구성기학 길방위 지도 — 정적 파일 서버.

의존성 없이 표준 라이브러리만 사용합니다. Replit·로컬 어디서든
`python3 server.py` 로 실행하면 현재 폴더의 PWA 파일을 서빙합니다.

    PORT 환경변수를 읽어 0.0.0.0:PORT 에 바인딩합니다. (기본 8080)
"""
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PORT = 8080


class PWAHandler(SimpleHTTPRequestHandler):
    # .webmanifest 를 포함한 확장자별 MIME 타입
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".webmanifest": "application/manifest+json",
        ".manifest": "application/manifest+json",
        ".json": "application/json",
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".html": "text/html",
        ".css": "text/css",
        ".png": "image/png",
        ".svg": "image/svg+xml",
        ".ico": "image/x-icon",
        ".txt": "text/plain",
    }

    def end_headers(self):
        path = self.path.split("?", 1)[0].lower()
        if path.endswith((".html", ".webmanifest", ".js")) or path in ("/", ""):
            # 앱 셸은 항상 최신을 받도록 캐시하지 않음
            self.send_header("Cache-Control", "no-cache, must-revalidate")
        else:
            self.send_header("Cache-Control", "public, max-age=604800")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?", 1)[0] in ("/health", "/healthz"):
            body = b"ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    port = int(os.environ.get("PORT", DEFAULT_PORT))
    handler = partial(PWAHandler, directory=BASE_DIR)
    httpd = ThreadingHTTPServer(("0.0.0.0", port), handler)
    print(f"구성기학 길방위 지도 PWA — http://0.0.0.0:{port}/ (정적 폴더: {BASE_DIR})", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 종료합니다.", flush=True)
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
