#!/usr/bin/env python3
"""Throwaway command server for the prototype: POST /exec runs the body with bash -c. NEVER deploy."""
import os, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# tailscaled must NOT see these (it would proxy through itself); only the commands run here do.
ENV = dict(os.environ, HTTP_PROXY="http://localhost:1055", HTTPS_PROXY="http://localhost:1055", NO_PROXY="127.0.0.1,localhost")

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, extra=None):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._send(200, "ok\n")
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        cmd = self.rfile.read(n).decode()
        t = int(self.headers.get("X-Timeout") or 120)
        try:
            r = subprocess.run(["bash", "-c", cmd], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=t, env=ENV)
            self._send(200, r.stdout, {"X-Exit": str(r.returncode)})
        except subprocess.TimeoutExpired as e:
            self._send(200, (e.stdout or b"") + b"\n[timeout]\n", {"X-Exit": "124"})

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(sys.argv[1]) if len(sys.argv) > 1 else 80), H).serve_forever()
