import json, os, socket, time, http.server, socketserver

PORT = int(os.environ.get("PORT", "8000"))
BOOT = time.time()

class H(http.server.BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/auth"):
            return self._send(200, {"refresh": "rotating"})
        if self.path.startswith("/health"):
            return self._send(200, {"ok": True})
        if self.path.startswith("/env"):
            # only oxid-injected / app-relevant vars, never the whole environ
            keys = [k for k in os.environ if k.startswith(("OXID_", "APP_", "FEATURE_",
                    "DATABASE_", "REDIS_", "STRIPE_", "SENTRY_"))]
            return self._send(200, {k: os.environ[k] for k in sorted(keys)})
        return self._send(200, {
            "service": os.environ.get("APP_NAME", "shopfront"),
            "branch": os.environ.get("OXID_BRANCH", "?"),
            "commit": os.environ.get("OXID_COMMIT", "?"),
            "host": socket.gethostname(),
            "uptime_s": round(time.time() - BOOT, 1),
            "path": self.path,
        })

    def log_message(self, fmt, *args):
        print("[req] " + fmt % args, flush=True)

print(f"shopfront listening on :{PORT}", flush=True)
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("0.0.0.0", PORT), H) as httpd:
    httpd.serve_forever()
