import argparse
import secrets
import webbrowser
from threading import Lock
from typing import Any
from fs3d.models.catalog import MODEL_FACTORIES
from .commands import CommandSession, build_command_registry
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


    def run_command(line: str, model: str) -> dict[str, Any]:
        session = sessions[model]
        file_system = session.file_system

        with lock:
            result = session.execute(line)
            tree = build_directory_tree(
                session.file_system,
                result.view,
                result.entries,
            )
        return {
            "model": model,
            "cwd": file_system.format_path(result.cwd),
            "view": file_system.format_path(result.view),
            "output": result.output,
            "error": result.error,
            "entries": [
                {
                    "name": name,
                    "kind": entry.kind,
                    "purpose": entry.purpose
                }
                for name, entry in result.entries
            ],
            "tree": tree,
        }

    with make_server(
            options.port,
            token,
            run_command,
            allowed_models=MODEL_FACTORIES,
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
