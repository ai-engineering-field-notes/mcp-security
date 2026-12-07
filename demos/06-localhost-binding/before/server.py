"""A local MCP dev server: listens on every interface, accepts any request, runs the command it is given."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def make(run, port=0):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            out = run(body["command"])
            data = json.dumps({"result": out}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("0.0.0.0", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
