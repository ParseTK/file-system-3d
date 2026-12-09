import shlex
from collections.abc import Mapping
from dataclasses import replace
from ..file_system import FileSystem, Path
from .contract import Command, CommandContext, CommandResult


class CommandSession:
    def __init__(
        self,
        file_system: FileSystem,
        commands: Mapping[str, Command],
    ) -> None:
        self.file_system = file_system
        self._commands = dict(commands)
        self.cwd: Path = ()
        self.view: Path = ()

    def _split_command(self, line: str) -> list[str]:
        if not self.file_system.path_rules.windows:
            return shlex.split(line)

        lexer = shlex.shlex(line, posix=True)
        lexer.whitespace_split = True
        lexer.commenters = ""
        lexer.escape = ""
        return list(lexer)

    def execute(self, line: str) -> CommandResult:
        context = CommandContext(
            file_system=self.file_system,
            cwd=self.cwd,
            view=self.view,
        )

        try:
            words = self._split_command(line)
            if not words:
                return context.result()

            name, *args = words
            handler = self._commands.get(name)
            if handler is None:
                raise ValueError(f"Unknown command: {name}. Try help.")

            result = handler.execute(context, args)
            result = replace(result, command_name=name)
        except ValueError as exc:
            return context.result(str(exc), error=True)

        if not result.error:
            self.cwd = result.cwd
            self.view = result.view

        return result