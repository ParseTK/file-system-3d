from dataclasses import dataclass
from .file_system import Entry, FileSystem, Path
import shlex

HELP_TEXT = """Supported commands
pwd         Print the working directory
ls [path]   List a directory
cd [path]   Change directory (defaults to /)
help        Show this command list"""

@dataclass
class CommandResult:
    cwd: Path
    view: Path
    entries: list[tuple[str, Entry]]
    output: str = ""
    error: bool = False

def format_path(path: Path) -> str:
    return "/" + "/".join(path)

class CommandSession:
    def __init__(self, file_system: FileSystem) -> None:
        self.file_system = file_system
        self.cwd: Path = ()
        self.view: Path = ()

    def execute(self, line: str) -> CommandResult:
        cwd, view = self.cwd, self.view
        output = ""

        try:
            words = shlex.split(line)
            if words:
                command, *args = words
                if command in {"ls", "cd"}:
                    if len(args) > 1:
                        raise ValueError(f"Usage: {command} [path]")
                    if command == "ls":
                        default = "."
                    else:
                        default = "/"
                    view = self.file_system.resolve(cwd, args[0] if args else default)
                    if command == "cd":
                        cwd = view
                elif command in {"pwd", "help"}:
                    if args:
                        raise ValueError(f"Usage: {command}")
                    if command == "pwd":
                        output = format_path(cwd)
                    else:
                        output = HELP_TEXT
                else:
                    raise ValueError(f"Unknown command: {command}. Try help.")

            entries = self.file_system.list_directory(view)
            if words and words[0] == "ls":
                output = "\n".join(name for name, entry in entries)
        except ValueError as exception:
            entries = self.file_system.list_directory(self.view)
            return CommandResult(self.cwd, self.view, entries, str(exception), error=True)

        self.cwd, self.view = cwd, view
        return CommandResult(cwd, view, entries, output)