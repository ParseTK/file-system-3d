import hmac
import json
import logging
from collections.abc import Callable, Collection
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from typing import Any

LOGGER = logging.getLogger(__name__)

MAX_BODY_BYTES = 8_192
REQUEST_TIMEOUT_SECONDS = 5

WEB = files("fs3d").joinpath("web")
ASSETS: dict[str, tuple[str, str]] = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/js/app.js": ("js/app.js", "text/javascript"),
    "/js/api/api.js": ("js/api/api.js", "text/javascript"),
    "/js/types/command-response.js": (
        "js/types/command-response.js",
        "text/javascript",
    ),
    "/js/graph/layout.js": ("js/graph/layout.js", "text/javascript"),
    "/js/graph/render.js": ("js/graph/render.js", "text/javascript"),
    "/js/graph/interaction.js": ("js/graph/interaction.js", "text/javascript"),
    "/js/ui/details.js": ("js/ui/details.js", "text/javascript"),
    "/js/ui/lab-panel.js": ("js/ui/lab-panel.js", "text/javascript"),
}

RunCommand = Callable[[str, str], dict[str, Any]]
RunLab = Callable[[str, str], dict[str, Any]]

class Handler(BaseHTTPRequestHandler):
    timeout = REQUEST_TIMEOUT_SECONDS

    def __init__(
        self,
        *args,
        run_command: RunCommand,
        token: str,
        allowed_models: frozenset[str],
        run_lab: RunLab | None = None,
        **kwargs,
    ) -> None:
        self.run_command = run_command
        self.token = token
        self.allowed_models = allowed_models
        self.run_lab = run_lab
        super().__init__(*args, **kwargs)

    def _send_body(
        self,
        status: HTTPStatus,
        body: bytes,
        content_type: str,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self._send_body(status, body, "application/json")

    def do_GET(self) -> None:
        path, _, _query = self.path.partition("?")
        asset = ASSETS.get(path)

        if asset is None:
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        filename, content_type = asset
        try:
            body = WEB.joinpath(*filename.split("/")).read_bytes()
        except FileNotFoundError:
            self.send_error(
                HTTPStatus.NOT_FOUND,
                "Asset missing. Build the frontend or reinstall the wheel.",
            )
            return

        self._send_body(HTTPStatus.OK, body, content_type)

    def do_POST(self) -> None:
        path, _, _query = self.path.partition("?")
        if path not in {"/command", "/lab"}:
            self._send_json(HTTPStatus.NOT_FOUND, {"message": "Route not found."})
            return

        token = self.headers.get("X-FS3D-Token", "")
        if not token.isascii() or not hmac.compare_digest(token, self.token):
            self._send_json(HTTPStatus.FORBIDDEN, {"message": "Invalid session token."})
            return

        if self.headers.get_content_type() != "application/json":
            self._send_json(
                HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
                {"message": "Expected application/json."},
            )
            return

        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) != 1:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"message": "Expected one Content-Length header."},
            )
            return

        raw_length = lengths[0].strip()
        if not raw_length.isascii() or not raw_length.isdecimal():
            self._send_json(HTTPStatus.BAD_REQUEST, {"message": "Invalid request size."})
            return

        # Compare the digit count before converting to an integer.
        digits = raw_length.lstrip("0") or "0"
        if len(digits) > len(str(MAX_BODY_BYTES)) or int(digits) > MAX_BODY_BYTES:
            self._send_json(
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                {"message": "Command request is too large."},
            )
            return

        length = int(digits)
        try:
            body = self.rfile.read(length)
        except TimeoutError:
            self._send_json(HTTPStatus.REQUEST_TIMEOUT, {"message": "Request timed out."})
            return

        if len(body) != length:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"message": "Incomplete request body."},
            )
            return

        try:
            request = json.loads(body.decode("utf-8"))
        except (ValueError, RecursionError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"message": "Invalid JSON."})
            return

        if not isinstance(request, dict) or not isinstance(request.get("line"), str):
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"message": "Expected a JSON object with a line string."},
            )
            return

        if path == "/lab":
            self._handle_lab(request)
            return
        model = request.get("model", "ubuntu")
        if not isinstance(model, str) or model not in self.allowed_models:
            self._send_json(HTTPStatus.BAD_REQUEST, {"message": "Unknown OS model."})
            return
        try:
            result = self.run_command(request["line"], model)
        except Exception:
            LOGGER.exception("Failed to run an FS3D command")
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"message": "The server could not run the command."},
            )
            return

        self._send_json(HTTPStatus.OK, result)

    def _handle_lab(self, request: dict[str, Any]) -> None:
        if self.run_lab is None:
            self._send_json(HTTPStatus.NOT_FOUND, {"message": "Route not found."})
            return

        action = request.get("action")
        if not isinstance(action, str) or action not in {"start", "restart", "retry", "run"}:
            self._send_json(HTTPStatus.BAD_REQUEST, {"message": "Invalid lab action."})
            return

        try:
            response = self.run_lab(action, request["line"])
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"message": str(exc)})
            return
        except Exception:
            LOGGER.exception("Failed to run an FS3D lab request")
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"message": "The server could not run the lab request."},
            )
            return

        self._send_json(HTTPStatus.OK, response)

def make_server(
    port: int,
    token: str,
    run_command: RunCommand,
    *,
    allowed_models: Collection[str],
    run_lab: RunLab | None = None,
) -> ThreadingHTTPServer:
    handler = partial(
        Handler,
        run_command=run_command,
        token=token,
        allowed_models=frozenset(allowed_models),
        run_lab=run_lab,
    )
    return ThreadingHTTPServer(("127.0.0.1", port), handler)