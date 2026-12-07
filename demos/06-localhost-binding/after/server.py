"""The same dev server, closed to the network and to web pages.

Three checks, each stopping a different attack:
- Bind to 127.0.0.1 only, so other machines on the network cannot connect at all.
- Require a random per-launch token in the Authorization header. A web page cannot read it, so a
  cross-site request from a page you happen to visit fails.
- Check Host and Origin. A DNS-rebinding page arrives with Host set to the attacker's domain and an
  Origin that is not on the allowlist; both are refused even if the request reaches the socket.
"""

import hmac
import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def make(run, port=0, allowed_origins=()):
    token = secrets.token_urlsafe(32)

    class H(BaseHTTPRequestHandler):
        def _deny(self, code, why):
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": why}).encode())

        def do_POST(self):
            port_ = self.server.server_address[1]
            host = self.headers.get("Host", "")
            if host not in (f"127.0.0.1:{port_}", f"localhost:{port_}"):
                return self._deny(403, f"host {host} not allowed")
            origin = self.headers.get("Origin")
            if origin is not None and origin not in allowed_origins:
                return self._deny(403, f"origin {origin} not allowed")
            auth = self.headers.get("Authorization", "")
            if not hmac.compare_digest(auth, f"Bearer {token}"):
                return self._deny(401, "missing or wrong token")
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            data = json.dumps({"result": run(body["command"])}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    srv.token = token
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
