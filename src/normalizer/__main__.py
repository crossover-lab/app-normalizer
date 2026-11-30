import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

from .core import normalize

MAX_BODY = 1_000_000  # reject uploads over ~1 MB


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            return self._send(200, {"status": "ok"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/normalize":
            return self._send(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY:
            return self._send(413, {"error": "body too large"})
        text = self.rfile.read(length).decode("utf-8")
        return self._send(200, normalize(text.splitlines()))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"]:
        HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
        return 0
    path = argv[0] if argv else "-"
    stream = sys.stdin if path == "-" else open(path, newline="")
    with stream:
        result = normalize(stream)
    print(json.dumps(result, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
