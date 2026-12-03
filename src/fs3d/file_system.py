from dataclasses import dataclass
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


