from ...file_system import Path
from ..contract import Command, CommandContext, CommandResult, FileOperation


def _require_paths(args: list[str], count: int, usage: str) -> None:
    if len(args) != count or any(arg.startswith("-") for arg in args):
        raise ValueError(f"Usage: {usage}")


def _protect_working_directory(path: Path, cwd: Path) -> None:
    if not path or cwd[:len(path)] == path:
        raise ValueError("Cannot change the root, working folder, or its ancestors.")


class MkdirCommand(Command):
    usage = "mkdir <path>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        _require_paths(args, 1, self.usage)
        path = context.file_system.mkdir(context.cwd, args[0])
        return context.result(context.file_system.format_path(path), view=path[:-1])


class TouchCommand(Command):
    usage = "touch <path>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        _require_paths(args, 1, self.usage)
        path = context.file_system.touch(context.cwd, args[0])
        return context.result(
            context.file_system.format_path(path), view=path[:-1],
            file_operation=FileOperation(path, "file"),
        )


class MvCommand(Command):
    usage = "mv <source> <destination>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        _require_paths(args, 2, self.usage)
        source = context.file_system.resolve(context.cwd, args[0])
        _protect_working_directory(source, context.cwd)
        kind = context.file_system.get_entry(source).kind
        target = context.file_system.move(context.cwd, source, args[1])
        display = context.file_system.format_path
        output = f"Moved {display(source)} to {display(target)}"
        return context.result(
            output, view=target[:-1],
            file_operation=FileOperation(source, kind, target),
        )


class RmCommand(Command):
    usage = "rm [-r] <path>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        recursive = args[:1] == ["-r"]
        paths = args[1:] if recursive else args
        _require_paths(paths, 1, self.usage)

        path = context.file_system.resolve(context.cwd, paths[0])
        _protect_working_directory(path, context.cwd)
        kind = context.file_system.get_entry(path).kind
        context.file_system.remove(path, recursive=recursive)
        removed_path = context.file_system.format_path(path)

        return context.result(
            f"Removed {removed_path}", view=path[:-1],
            file_operation=FileOperation(path, kind),
        )
