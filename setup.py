"""Set up FS3D for local development on Windows and Linux."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend"
VENV = ROOT / ".venv"
MIN_PYTHON = (3, 10)
WINDOWS = os.name == "nt"


def run(step: str, command: list[str], cwd: Path) -> None:
    print(f"\n{step}", flush=True)
    try:
        subprocess.run(command, cwd=cwd, check=True)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{step} failed with exit code {exc.returncode}.") from None
    except OSError as exc:
        raise SystemExit(f"{step} could not start: {exc}") from None


def main() -> None:
    if sys.version_info < MIN_PYTHON:
        raise SystemExit("FS3D requires Python 3.10 or newer.")

    for path in (
        ROOT / "pyproject.toml",
        FRONTEND / "package.json",
        FRONTEND / "package-lock.json",
        FRONTEND / "tsconfig.json",
    ):
        if not path.is_file():
            raise SystemExit(f"Missing project file: {path.relative_to(ROOT)}")

    npm = shutil.which("npm.cmd" if WINDOWS else "npm")
    if shutil.which("node") is None or npm is None:
        raise SystemExit("Install Node.js with npm, then run setup again.")

    scripts = VENV / ("Scripts" if WINDOWS else "bin")
    python = scripts / ("python.exe" if WINDOWS else "python")

    if not VENV.exists():
        run("Create the Python virtual environment",
            [sys.executable, "-m", "venv", str(VENV)], ROOT)

    if not python.is_file():
        raise SystemExit(
            "Could not find Python in .venv. If the environment was copied "
            "from another machine or setup was interrupted, rename .venv "
            "and run setup again."
        )

    run("Check the virtual environment's Python version",
        [str(python), "-c",
         "import sys; "
         "sys.exit(0 if sys.version_info >= (3, 10) "
         "else 'The .venv interpreter must be Python 3.10 or newer.')"],
        ROOT)

    run("Install frontend dependencies", [npm, "ci"], FRONTEND)
    run("Compile TypeScript", [npm, "run", "build"], FRONTEND)
    run("Install FS3D in editable mode",
        [str(python), "-m", "pip", "install", "-e", "."], ROOT)

    print("\nSetup complete. Launch FS3D with:")
    print(r"  .\.venv\Scripts\fs3d.exe" if WINDOWS else "  ./.venv/bin/fs3d")


if __name__ == "__main__":
    main()