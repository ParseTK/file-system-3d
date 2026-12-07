from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..file_system import Entry, FileSystem, Path


@dataclass
class CommandResult:
    cwd: Path
    view: Path
    entries: list[tuple[str, Entry]]
    output: str = ""
    error: bool = False


@dataclass(frozen=True)
class CommandContext:
    file_system: FileSystem
    cwd: Path
    view: Path

    def result(
        self,
        output: str = "",
        *,
        cwd: Path | None = None,
        view: Path | None = None,
        error: bool = False,
    ) -> CommandResult:
        working_directory = self.cwd if cwd is None else cwd
        displayed_directory = self.view if view is None else view

        return CommandResult(
            cwd=working_directory,
            view=displayed_directory,
            entries=self.file_system.list_directory(displayed_directory),
            output=output,
            error=error,
        )


class Command(ABC):
    usage: str

    @abstractmethod
    def execute(
        self, context: CommandContext, args: list[str]
    ) -> CommandResult:
        """Run a command and return its result."""


def format_path(path: Path) -> str:
    return "/" + "/".join(path)