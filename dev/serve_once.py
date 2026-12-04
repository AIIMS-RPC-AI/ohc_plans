"""Serve one value from a git-ignored env file to one browser fetch, then exit. Prints nothing.

    python3 -I serve_once.py <env_file> <KEY> <allowed_origin> [port]
"""

import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

env_file, key, origin = sys.argv[1], sys.argv[2], sys.argv[3]
port = int(sys.argv[4]) if len(sys.argv) > 4 else 8765
value = ""
with open(env_file) as f:
    for line in f:
        name, _, rest = line.strip().partition("=")
        if name == key:
            value = rest


class Once(BaseHTTPRequestHandler):
    def do_GET(self):
        ok = self.headers.get("Origin") == origin
        self.send_response(200 if ok else 403)
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if ok:
            self.wfile.write(value.encode())
            self.server.done = True

    def log_message(self, *args):
        pass


server = HTTPServer(("127.0.0.1", port), Once)
server.done = False
server.timeout = 120
for _ in range(5):  # a few tries (e.g. a refused origin), then give up; 2 min each at most
    server.handle_request()
    if server.done:
        break
