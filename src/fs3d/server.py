from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from importlib.resources.abc import Traversable

MAX_BODY_BYTES: int = 8_192
WEB: Traversable = files("fs3d").joinpath("web")
ASSETS: dict[str, tuple[str, str]] = {
    "/": ("index.html", "text/html"),
    "/js/app.js": ("js/app.js", "text/javascript"),
    "/js/api.js": ("js/api.js", "text/javascript"),
    "/js/types.js": ("js/types.js", "text/javascript"),
}

class Handler(BaseHTTPRequestHandler):
    def __int__(self, *args, run_command, token, **kwargs) -> None:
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