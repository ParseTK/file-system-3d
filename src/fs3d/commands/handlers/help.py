from ..contract import Command, CommandContext, CommandResult


class HelpCommand(Command):
    usage = "help"

    def __init__(self, help_text: str) -> None:
        self._help_text = help_text

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        if args:
            raise ValueError(f"Usage: {self.usage}")

        return context.result(self._help_text)