from ..contract import Command, CommandContext, CommandResult


class LsCommand(Command):
    usage = "ls [path]"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        if len(args) > 1:
            raise ValueError(f"Usage: {self.usage}")

        view = context.file_system.resolve(context.cwd, args[0] if args else ".")
        result = context.result(view=view)
        result.output = "\n".join(name for name, _entry in result.entries)
        return result


class CdCommand(Command):
    usage = "cd [path]"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        if len(args) > 1:
            raise ValueError(f"Usage: {self.usage}")

        target = context.file_system.resolve(context.cwd, args[0] if args else "/")
        return context.result(cwd=target, view=target)


class PwdCommand(Command):
    usage = "pwd"

    def execute(self, context: CommandContext, args: list[str]) -> CommandResult:
        if args:
            raise ValueError(f"Usage: {self.usage}")

        return context.result(context.file_system.format_path(context.cwd))