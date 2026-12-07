from dataclasses import dataclass
from multiprocessing.managers import Value
from typing import Literal

Path = tuple[str, ...]

@dataclass(frozen=True)
class Entry:
    kind: Literal["folder", "file"]
    content: str = ""
    purpose: str | None = None

class FileSystem:
    def __init__(self, entries: dict[Path, Entry]) -> None:
        self.entries = dict(entries)

    def list_directory(self, folder: Path) -> list[tuple[str, Entry]]:

        entry: Entry = self.entries.get(folder)

        if entry is None:
            raise ValueError("Folder does not exist")

        if entry.kind != "folder":
            raise ValueError("Expected a folder")

        children = [
            (path[-1], item)
            for path, item in self.entries.items()
            if path and path[:-1] == folder
        ]

        return sorted(children, key=lambda child: child[0].casefold())

    def resolve(self, cwd: Path, text: str) -> Path:
        if not text:
            raise ValueError("Expected a path.")
        if text.startswith("/"):
            current = ()
        else:
            current = cwd

        for segment in text.split("/"):
            if not segment:
                continue

            entry = self.entries.get(current)
            if entry is None or entry.kind != "folder":
                raise ValueError("Cannot walk through an entry that is not a folder.")

            if segment == ".":
                continue

            if segment == "..":
                current = current[:-1]
                continue

            candidate = (*current, segment)
            if candidate not in self.entries:
                raise ValueError(f"Entry does not exist: /{'/'.join(candidate)}")

            current = candidate

        return current


    def read_text(self, path: Path) -> str:
        entry = self.entries.get(path)
        if entry is None or entry.kind != "file":
            raise ValueError("Expected an existing file.")
        return entry.content

    def _child_path(self, cwd: Path, text: str) -> Path:
        parent_text, separator, name = text.rpartition("/")
        if name in {"", ".", ".."}:
            raise ValueError("Expected an entry name.")

        if separator:
            parent_text = parent_text or "/"
        else:
            parent_text = "."

        parent = self.resolve(cwd, parent_text)
        if self.entries[parent].kind !=  "folder":
            raise ValueError("Expected a parent folder.")
        return (*parent, name)

    def mkdir(self, cwd: Path, text: str) -> Path:
        path = self._child_path(cwd, text.rstrip("/"))
        if path in self.entries:
            raise ValueError("An entry already exists at that path.")
        self.entries[path] = Entry("folder")
        return path

    def touch(self, cwd: Path, text: str) -> Path:
        path = self._child_path(cwd, text)
        existing = self.entries.get(path)
        if existing is None:
            self.entries[path] = Entry("file")
        elif existing.kind != "file":
            raise ValueError("Expected a file.")
        return path

