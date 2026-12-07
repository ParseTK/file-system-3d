from ...file_system import Path
from ..contract import Command, CommandContext, CommandResult


def _read_file(
    context: CommandContext,
    args: list[str],
    usage: str,
    *,
    allow_count: bool = False,
) -> tuple[Path, str, int]:
    count = 10

    if allow_count and len(args) == 3 and args[0] == "-n":
        raw_count = args[1]
        if not (raw_count.isascii() and raw_count.isdecimal()):
            raise ValueError("Line count must be a nonnegative integer.")
        count = int(raw_count)
        args = args[2:]

    if len(args) != 1 or args[0].startswith("-"):
        raise ValueError(f"Usage: {usage}")

    path = context.file_system.resolve(context.cwd, args[0])
    return path, context.file_system.read_text(path), count


class CatCommand(Command):
    usage = "cat <file>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        path, text, _count = _read_file(context, args, self.usage)
        return context.result(text, view=path[:-1])


class HeadCommand(Command):
    usage = "head [-n N] <file>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        path, text, count = _read_file(context, args, self.usage, allow_count=True)
        lines = text.splitlines(keepends=True)
        return context.result("".join(lines[:count]), view=path[:-1])


class TailCommand(Command):
    usage = "tail [-n N] <file>"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        path, text, count = _read_file(context, args, self.usage, allow_count=True)
        lines = text.splitlines(keepends=True)
        output = "".join(lines[-count:]) if count else ""
        return context.result(output, view=path[:-1])