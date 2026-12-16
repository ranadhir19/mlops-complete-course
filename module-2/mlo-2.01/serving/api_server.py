"""A small local HTTP API for the bundle, standard library only.

Endpoints (the contract from Part A):
  POST /predict  - the contract's request fields in, the forecast and
                   the answering model version out; malformed requests
                   are refused with the offending field named.
  GET  /version  - the loaded bundle's manifest.
  GET  /health   - up / not up, and which bundle is loaded.

What a production framework or hosted endpoint adds (concurrency,
TLS, managed scaling) does not change the contract's meaning.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from serving.predict import ContractError, load_bundle, predict  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent


def make_handler(bundle):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep test output readable
            pass

        def _send(self, status, payload):
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                self._send(200, {"status": "up",
                                 "model_name": bundle["manifest"]["model_name"],
                                 "model_version": bundle["manifest"]["model_version"]})
            elif self.path == "/version":
                self._send(200, bundle["manifest"])
            else:
                self._send(404, {"error": "unknown endpoint", "field": "path"})

        def do_POST(self):
            if self.path != "/predict":
                self._send(404, {"error": "unknown endpoint", "field": "path"})
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                record = json.loads(self.rfile.read(length) or b"{}")
            except (ValueError, json.JSONDecodeError):
                self._send(400, {"error": "request body is not valid JSON",
                                 "field": "body"})
                return
            try:
                self._send(200, predict(bundle, record))
            except ContractError as exc:
                print(f"refused: field={exc.field} reason={exc}")
                self._send(400, {"error": str(exc), "field": exc.field})

    return Handler


def serve(bundle_dir, port):
    bundle = load_bundle(bundle_dir)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(bundle))
    print(f"serving {bundle['manifest']['model_name']} "
          f"{bundle['manifest']['model_version']} on 127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    serve(TOPIC / "bundle", int(sys.argv[1]) if len(sys.argv) > 1 else 8765)
