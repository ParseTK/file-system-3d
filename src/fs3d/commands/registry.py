from .contract import Command
from .handlers.help import HelpCommand
from .handlers.mutations import MkdirCommand, MvCommand, RmCommand, TouchCommand
from .handlers.navigation import CdCommand, LsCommand, PwdCommand
from .handlers.reading import CatCommand, HeadCommand, TailCommand


def build_command_registry() -> dict[str, Command]:
    commands: dict[str, Command] = {
        "pwd": PwdCommand(),
        "ls": LsCommand(),
        "cd": CdCommand(),
        "cat": CatCommand(),
        "head": HeadCommand(),
        "tail": TailCommand(),
        "mkdir": MkdirCommand(),
        "touch": TouchCommand(),
        "mv": MvCommand(),
        "rm": RmCommand(),
    }

    usage_lines = [command.usage for command in commands.values()]
    help_text = "\n".join(["Supported commands", *usage_lines, HelpCommand.usage])
    commands["help"] = HelpCommand(help_text)

    return commands