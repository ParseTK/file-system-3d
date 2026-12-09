import argparse
import secrets
import webbrowser
from threading import Lock
from typing import Any

from fs3d.lab.session import GuidedLab
from fs3d.models.catalog import MODEL_FACTORIES
from .commands import CommandSession, build_command_registry, CommandResult
from .server import make_server
from .directory_tree import build_directory_tree


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the FS3D classroom app.")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()
    token = secrets.token_urlsafe(24)
    lock = Lock()
    sessions = {
        model: CommandSession(create(), build_command_registry())
        for model, create in MODEL_FACTORIES.items()
    }

    lab: GuidedLab | None = None

    def directory_payload(
            session: CommandSession, result: CommandResult, model: str
    ) -> dict[str, Any]:
        file_system = session.file_system
        return {
            "model": model,
            "cwd": file_system.format_path(result.cwd),
            "view": file_system.format_path(result.view),
            "output": result.output,
            "error": result.error,
            "entries": [
                {"name": name, "kind": entry.kind, "purpose": entry.purpose}
                for name, entry in result.entries
            ],
            "tree": build_directory_tree(file_system, result.view, result.entries),
        }

    def run_command(line: str, model: str) -> dict[str, Any]:
        with lock:
            session = sessions[model]
            return directory_payload(session, session.execute(line), model)

    def run_lab(action: str, line: str) -> dict[str, Any]:
        nonlocal lab
        with lock:
            if action in {"start", "restart"}:
                lab = GuidedLab()
                line = ""
            if lab is None:
                raise ValueError("Start the guided lab first.")

            result = lab.retry_step() if action == "retry" else lab.execute(line)
            payload = directory_payload(lab.session, result, "ubuntu")
            payload["lab"] = lab.progress()
            return payload

    with make_server(
            options.port,
            token,
            run_command,
            allowed_models=MODEL_FACTORIES,
            run_lab=run_lab,
    ) as server:
        url = f"http://127.0.0.1:{server.server_port}/#{token}"
        print(url, flush=True)
        if not options.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()
