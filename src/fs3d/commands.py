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
def parse_read_args(command: str, args: list[str]) -> tuple[str, int]:
    count = 10
    usage = f"Usage: {command} <file>"

    if command in {"head", "tail"}:
        usage = f"Usage: {command} [-n N] <file>"
        if len(args) == 3 and args[0] == "-n":
            if not (args[1].isascii() and args[1].isdecimal()):
                raise ValueError("Line count must be a nonnegative integer.")
            count = int(args[1])
            args = args[2:]

    if len(args) != 1 or args[0].startswith("-"):
        raise ValueError(usage)
    return args[0], count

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
                elif command in {"cat", "head", "tail"}:
                    argument, count = parse_read_args(command, args)
                    path = self.file_system.resolve(cwd, argument)
                    output = self.file_system.read_text(path)

                    if command != "cat":
                        lines = output.splitlines(keepends=True)
                        if command == "head":
                            output = "".join(lines[:count])
                        else:
                            output = "".join(lines[-count:]) if count else ""

                    view = path[:-1]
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