from ..file_system import Entry, FileSystem


def create_macos() -> FileSystem:
    return FileSystem({
        (): Entry("folder", purpose="The top of the practice macOS filesystem."),
        ("Applications",): Entry("folder", purpose="Holds apps installed for users."),
        ("System",): Entry("folder", purpose="Holds macOS operating system files."),
        ("Library",): Entry("folder", purpose="Holds resources shared by users."),
        ("Volumes",): Entry("folder", purpose="Shows mounted disks and volumes."),
        ("Users",): Entry("folder", purpose="Contains user home folders."),
        ("Users", "student"): Entry("folder", purpose="The practice home folder."),
        ("Users", "student", "Documents"): Entry("folder", purpose="Personal files."),
        ("Users", "student", "Documents", "notes.txt"): Entry(
            "file", content="macOS practice\n"
        ),
    })