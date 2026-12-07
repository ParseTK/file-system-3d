from .commands import format_path
from .file_system import Entry, FileSystem, Path


def build_directory_tree(
    file_system: FileSystem,
    view: Path,
    children: list[tuple[str, Entry]],
) -> list[dict[str, object]]:
    nodes: list[dict[str, object]] = []

    def add(path: Path, entry: Entry, role: str) -> None:
        nodes.append({
            "path": format_path(path),
            "parentPath": format_path(path[:-1]) if path else None,
            "name": path[-1] if path else "/",
            "kind": entry.kind,
            "purpose": entry.purpose,
            "depth": len(path),
            "role": role,
        })

    add((), file_system.entries[()], "active" if not view else "ancestor")
    for depth in range(1, len(view) + 1):
        parent = view[:depth - 1]
        for name, entry in file_system.list_directory(parent):
            path = (*parent, name)
            if path != view[:depth]:
                role = "sibling"
            else:
                role = "active" if path == view else "ancestor"
            add(path, entry, role)

    for name, entry in children:
        add((*view, name), entry, "child")

    return nodes