from fs3d.file_system import Entry, FileSystem, Path

UBUNTU_ENTRIES: dict[Path, Entry] = {
    (): Entry("folder", purpose="Starting point for absolute paths."),
    ("etc",): Entry("folder", purpose="Holds system-wide configuration files."),
    ("bin",): Entry("folder", purpose="Provides essential command-line programs."),
    ("media",): Entry("folder", purpose="A common place for removable drives to appear when mounted."),
    ("sbin",): Entry("folder", purpose="Provides commands used for system administration."),
    ("etc", "apt"): Entry("folder", purpose="Holds settings for APT, Ubuntu's package manager."),
    ("etc", "systemd"): Entry("folder", purpose="Holds local settings and service definitions for systemd."),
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