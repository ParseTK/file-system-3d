from collections.abc import Callable
from dataclasses import dataclass
from ..commands import CommandResult
from ..file_system import Path
from ..commands.contract import FileOperation

DOCUMENTS: Path = ("home", "student", "Documents")
DOWNLOADS: Path = ("home", "student", "Downloads")
SOURCE: Path = (*DOCUMENTS, "practice.txt")
DESTINATION: Path = (*DOWNLOADS, "practice.txt")

@dataclass(frozen=True)
class LabStep:
    title: str
    task: str
    hint: str
    example_command: str
    passes: Callable[[CommandResult], bool]


def printed_location(result: CommandResult) -> bool:
    return result.command_name == "pwd"


def listed_root(result: CommandResult) -> bool:
    return result.command_name == "ls" and result.view == ()


def entered_documents(result: CommandResult) -> bool:
    return result.command_name == "cd" and result.cwd == DOCUMENTS


def touched_practice_file(result: CommandResult) -> bool:
    return (
        result.command_name == "touch"
        and result.file_operation == FileOperation(SOURCE, "file")
    )


def moved_practice_file(result: CommandResult) -> bool:
    return (
        result.command_name == "mv"
        and result.file_operation == FileOperation(SOURCE, "file", DESTINATION)
    )


def removed_practice_file(result: CommandResult) -> bool:
    return (
        result.command_name == "rm"
        and result.file_operation == FileOperation(DESTINATION, "file")
    )


STEPS = (
    LabStep(
        "Check your location", "Print your working directory.",
        "Try pwd.", "pwd", printed_location,
    ),
    LabStep(
        "List the root", "List the entries at /.",
        "Try ls /.", "ls /", listed_root,
    ),
    LabStep(
        "Enter Documents", "Change to the student’s Documents folder.",
        "Try cd /home/student/Documents.",
        "cd /home/student/Documents", entered_documents,
    ),
    LabStep(
        "Practice touch", "Use touch on practice.txt in Documents.",
        "From Documents, try touch practice.txt.",
        "touch practice.txt", touched_practice_file,
    ),
    LabStep(
        "Move the file", "Move practice.txt from Documents to Downloads.",
        "From Documents, try mv practice.txt ../Downloads/.",
        "mv practice.txt ../Downloads/", moved_practice_file,
    ),
    LabStep(
        "Remove the file", "Remove practice.txt from Downloads.",
        "From Documents, try rm ../Downloads/practice.txt.",
        "rm ../Downloads/practice.txt", removed_practice_file,
    ),
)