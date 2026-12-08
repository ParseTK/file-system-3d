from ..file_system import Entry, FileSystem
from ..paths import WINDOWS_PATHS


def create_windows() -> FileSystem:
    return FileSystem({
        (): Entry("folder", purpose="The top of the practice C: drive."),
        ("Windows",): Entry("folder", purpose="Holds operating system files."),
        ("Windows", "System32"): Entry("folder", purpose="Holds core Windows components."),
        ("Program Files",): Entry("folder", purpose="Holds installed desktop apps."),
        ("ProgramData",): Entry("folder", purpose="Holds app data shared by users."),
        ("Users",): Entry("folder", purpose="Contains user profiles."),
        ("Users", "Student"): Entry("folder", purpose="The practice user profile."),
        ("Users", "Student", "Documents"): Entry("folder", purpose="Personal files."),
        ("Users", "Student", "Documents", "notes.txt"): Entry(
            "file", content="Windows practice\n"
        ),
    }, path_rules=WINDOWS_PATHS)