import hmac
import json
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from importlib.resources.abc import Traversable


MAX_BODY_BYTES: int = 8_192
WEB: Traversable = files("fs3d").joinpath("web")
ASSETS: dict[str, tuple[str, str]] = {
    "/": ("index.html", "text/html"),
    "/js/app.js": ("js/app.js", "text/javascript"),
    "/js/api/api.js": ("js/api/api.js", "text/javascript"),
    "/js/types/command-response.js": ("js/types/command-response.js", "text/javascript"),
}

class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, run_command, token, **kwargs) -> None:
        self.run_command = run_command
        self.token = token
        super().__init__(*args, **kwargs)

    def send_body(self, status, body, content_type) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                            "default-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        asset = ASSETS.get(self.path)

        if asset is None:
            self.send_error(404)
            return

        filename, content_type = asset

        try:
            body = WEB.joinpath(*filename.split("/")).read_bytes()
        except FileNotFoundError:
            self.send_error(404, "Asset missing. Build frontend first.")
            return

        self.send_body(200, body, content_type)

    def do_POST(self) -> None:
        if self.path != "/command":
            self.send_error(404)
            return

        token = self.headers.get("X-FS3D-Token", "")
        if not token.isascii() or not hmac.compare_digest(token, self.token):
            self.send_error(403)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValueError("Invalid request size.")
            request = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(request, dict) or not isinstance(request.get("line"), str):
                raise ValueError("Expected JSON Object with line string")
        except ValueError as exception:
            body = json.dumps({"message": str(exception)}).encode("utf-8")
            self.send_body(400, body, "application/json")
            return

        body = json.dumps(self.run_command(request["line"])).encode("utf-8")
        self.send_body(200, body, "application/json")

def make_server(port, token, run_command) -> ThreadingHTTPServer:
    handler = partial(Handler, run_command=run_command, token=token)
    return ThreadingHTTPServer(("127.0.0.1", port), handler)

