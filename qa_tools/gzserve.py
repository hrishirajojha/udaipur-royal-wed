import gzip, os, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
ROOT = sys.argv[1]
class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def do_GET(self):
        path = self.translate_path(self.path.split("?")[0].split("#")[0])
        if os.path.isdir(path): path = os.path.join(path, "index.html")
        if not os.path.exists(path): path = os.path.join(ROOT, "index.html")
        data = open(path, "rb").read()
        ctype = self.guess_type(path)
        gz = "gzip" in self.headers.get("Accept-Encoding", "") and path.endswith((".js", ".css", ".html", ".json", ".svg"))
        if gz: data = gzip.compress(data, 6)
        self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "public, max-age=3600")
        if gz: self.send_header("Content-Encoding", "gzip")
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass
ThreadingHTTPServer(("0.0.0.0", int(sys.argv[2]) if len(sys.argv) > 2 else 3010), H).serve_forever()
