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

    def _subtree(self, path: Path) -> list[Path]:
        return [key for key in self.entries if key[:len(path)] == path]

    def move(self, cwd: Path, source: Path, text: str) -> Path:
        if not source or source not in self.entries:
            raise ValueError("Expected an existing source below the root.")

        leaf = text.rsplit("/", 1)[-1]
        if text.endswith("/") or leaf in {".", ".."}:
            target = self.resolve(cwd, text)
            if self.entries[target].kind != "folder":
                raise ValueError("Expected destination folder.")
            else:
                target = self._child_path(cwd, text)

            existing = self.entries.get(target)
            if existing is not None and existing.kind == "folder":
                target = (*target, source[-1])

            if target[:len(source)] == source:
                raise ValueError("Cannot move entry into itself.")
            if target in self.entries:
                raise ValueError("Destination already exists.")

            originals = self._subtree(source)
            replacements = {
                (*target, *key[len(source):]): self.entries[key]
                for key in originals
            }
            for key in originals:
                del self.entries[key]

            self.entries.update(replacements)
            return target

    def remove(self, path: Path, *, recursive: bool = False) -> None:
        entry = self.entries.get(path)
        if not path or entry is None:
            raise ValueError("Expected an existing entry below the root.")
        if entry.kind == "folder" and not recursive:
            raise ValueError("Use rm -r to remove a folder and its contents.")

        paths = self._subtree(path) if entry.kind == "folder" else [path]
        for key in paths:
            del self.entries[key]

