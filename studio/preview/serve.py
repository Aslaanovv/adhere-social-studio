"""Preview server for the ADHERE studio viewer.

Serves the studio preview UI at / and exposes the deliverable bundle as a
direct download. Download links are same-origin relative URLs so they work
through the platform preview proxy.
"""
import mimetypes
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8080

# alias -> real path (stable, human-friendly download URLs)
DOWNLOADS = {
    "/download/adhere-social-suite.zip": "adhere-complete-social-suite.zip",
    "/download/adhere-tiktok-yuchiie.zip": "tiktok/showcase-01-yuchiie/adhere-tiktok-yuchiie-pack.zip",
}


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _resolve(self, path):
        """Map a URL path to a file inside ROOT, or None."""
        if path in DOWNLOADS:
            path = "/" + DOWNLOADS[path]
        rel = urllib.parse.unquote(path).lstrip("/")
        if not rel:
            rel = "preview/index.html"
        target = os.path.normpath(os.path.join(ROOT, rel))
        if not target.startswith(ROOT):
            return None
        if os.path.isdir(target):
            target = os.path.join(target, "index.html")
        return target if os.path.isfile(target) else None

    def _send(self, code, body, ctype, extra=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        target = self._resolve(path)

        if target is None:
            # SPA-ish fallback so the preview root always renders
            target = os.path.join(ROOT, "preview/index.html")
            if not os.path.isfile(target):
                return self._send(404, "not found", "text/plain")

        ctype = mimetypes.guess_type(target)[0] or "application/octet-stream"
        if target.endswith((".html", ".mjs", ".js", ".css", ".json", ".md")):
            ctype = mimetypes.guess_type(target)[0] or "text/plain"
            ctype += "; charset=utf-8"

        with open(target, "rb") as f:
            data = f.read()

        extra = {}
        is_download = path.startswith("/download/") or target.endswith(".zip")
        if is_download:
            name = os.path.basename(target)
            extra["Content-Disposition"] = f'attachment; filename="{name}"'
        self._send(200, data, ctype, extra)


if __name__ == "__main__":
    print(f"serving {ROOT} on 0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
