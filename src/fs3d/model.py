from .file_system import Entry, FileSystem, Path

UBUNTU_ENTRIES: dict[Path, Entry] = {
    (): Entry("folder", purpose="Starting point for absolute paths."),
    ("etc",): Entry("folder", purpose="Holds system-wide configuration files."),
    ("home",): Entry("folder"),
    ("home", "student"): Entry("folder"),
    ("home", "student", "Documents"): Entry("folder"),
    ("home", "student", "Documents", "notes.txt"): Entry("file", content=(
                                                                            "Filesystem practice\n"
                                                                            "Check your location.\n"
                                                                            "Remove the file.\n"
                                                                        )),
    ("home", "student", "Downloads"): Entry("folder"),
}

def create_ubuntu() -> FileSystem:
    return FileSystem(UBUNTU_ENTRIES)