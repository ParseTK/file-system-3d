from dataclasses import dataclass

@dataclass(frozen=True)
class PathRules:
    windows: bool = False

    def normalize(self, text: str) -> str:
        if not self.windows:
            return text

        text = text.replace("\\", "/")
        if text.startswith("//"):
            raise ValueError("Network paths are outside this model.")

        if len(text) >= 2 and text[1] == ":":
            if not text.lower().startswith("c:/"):
                raise ValueError("Use an absolute path on the C: drive.")
            text = text[2:]

        if ":" in text:
            raise ValueError("Invalid Windows path.")
        return text

    def display(self, path: tuple[str, ...]) -> str:
        if self.windows:
            return "C:\\" + "\\".join(path)
        return "/" + "/".join(path)

    def name_key(self, name: str) -> str:
        return name.casefold() if self.windows else name

POSIX_PATHS = PathRules()
WINDOWS_PATHS = PathRules(windows=True)