from dataclasses import dataclass
from typing import Literal
from .paths import POSIX_PATHS, PathRules

Path = tuple[str, ...]

@dataclass(frozen=True)
class Entry:
    kind: Literal["folder", "file"]
    content: str = ""
    purpose: str | None = None

class FileSystem:
    def __init__(
        self, entries: dict[Path, Entry], path_rules: PathRules = POSIX_PATHS
    ) -> None:
        self._entries = dict(entries)
        self.path_rules = path_rules

    def format_path(self, path: Path) -> str:
        return self.path_rules.display(path)

    def get_entry(self, path: Path) -> Entry:
        """Read an entry using an already resolved path tuple."""
        entry = self._entries.get(path)
        if entry is None:
            raise ValueError(f"Entry does not exist: {self.format_path(path)}")
        return entry

    def _canonical_child(self, parent: Path, name: str) -> Path:
        candidate = (*parent, name)
        if candidate in self._entries or not self.path_rules.windows:
            return candidate

        lookup = self.path_rules.name_key(name)
        for path in self._entries:
            if path and path[:-1] == parent:
                if self.path_rules.name_key(path[-1]) == lookup:
                    return path
        return candidate

    def list_directory(self, folder: Path) -> list[tuple[str, Entry]]:
        entry: Entry = self._entries.get(folder)

        if entry is None:
            raise ValueError("Folder does not exist")
        if entry.kind != "folder":
            raise ValueError("Expected a folder")

        children = [
            (path[-1], item)
            for path, item in self._entries.items()
            if path and path[:-1] == folder
        ]
        return sorted(children, key=lambda child: child[0].casefold())

    def resolve(self, cwd: Path, text: str) -> Path:
        if not text:
            raise ValueError("Expected a path.")

        return self._resolve_normalized(cwd, self.path_rules.normalize(text))

    def _resolve_normalized(self, cwd: Path, text: str) -> Path:
        current = () if text.startswith("/") else cwd

        for segment in text.split("/"):
            if not segment:
                continue

            entry = self._entries.get(current)
            if entry is None or entry.kind != "folder":
                raise ValueError("Cannot walk through an entry that is not a folder.")

            if segment == ".":
                continue
            if segment == "..":
                current = current[:-1]
                continue

            candidate = self._canonical_child(current, segment)
            if candidate not in self._entries:
                raise ValueError(f"Entry does not exist: {self.format_path(candidate)}")

            current = candidate

        return current


    def read_text(self, path: Path) -> str:
        entry = self._entries.get(path)
        if entry is None or entry.kind != "file":
            raise ValueError("Expected an existing file.")
        return entry.content

    def _child_path_from_normalized_text(self, cwd: Path, text: str) -> Path:
        parent_text, separator, name = text.rpartition("/")
        if name in {"", ".", ".."}:
            raise ValueError("Expected an entry name.")

        parent_text = (parent_text or "/") if separator else "."
        parent = self._resolve_normalized(cwd, parent_text)
        if self.get_entry(parent).kind != "folder":
            raise ValueError("Expected a parent folder.")

        return self._canonical_child(parent, name)

    def mkdir(self, cwd: Path, text: str) -> Path:
        normalized = self.path_rules.normalize(text)
        path = self._child_path_from_normalized_text(cwd, normalized.rstrip("/"))

        if path in self._entries:
            raise ValueError("An entry already exists at that path.")

        self._entries[path] = Entry("folder")
        return path

    def touch(self, cwd: Path, text: str) -> Path:
        normalized = self.path_rules.normalize(text)
        path = self._child_path_from_normalized_text(cwd, normalized)
        existing = self._entries.get(path)

        if existing is None:
            self._entries[path] = Entry("file")
        elif existing.kind != "file":
            raise ValueError("Expected a file.")

        return path

    def _subtree(self, path: Path) -> list[Path]:
        return [key for key in self._entries if key[:len(path)] == path]

    def move(self, cwd: Path, source: Path, text: str) -> Path:
        if not source or source not in self._entries:
            raise ValueError("Expected an existing source below the root.")

        normalized = self.path_rules.normalize(text)
        leaf = normalized.rsplit("/", 1)[-1]
        if normalized.endswith("/") or leaf in {".", ".."}:
            target = self._resolve_normalized(cwd, normalized)
            if self.get_entry(target).kind != "folder":
                raise ValueError("Expected destination folder.")
        else:
            target = self._child_path_from_normalized_text(cwd, normalized)

        existing = self._entries.get(target)
        if existing is not None and existing.kind == "folder":
            target = self._canonical_child(target, source[-1])

        if target[:len(source)] == source:
            raise ValueError("Cannot move entry into itself.")
        if target in self._entries:
            raise ValueError("Destination already exists.")

        originals = self._subtree(source)
        replacements = {
            (*target, *key[len(source):]): self._entries[key]
            for key in originals
        }

        for key in originals:
            del self._entries[key]

        self._entries.update(replacements)
        return target


    def remove(self, path: Path, *, recursive: bool = False) -> None:
            entry = self._entries.get(path)
            if not path or entry is None:
                raise ValueError("Expected an existing entry below the root.")
            if entry.kind == "folder" and not recursive:
                raise ValueError("Use rm -r to remove a folder and its contents.")

            paths = self._subtree(path) if entry.kind == "folder" else [path]
            for key in paths:
                del self._entries[key]

