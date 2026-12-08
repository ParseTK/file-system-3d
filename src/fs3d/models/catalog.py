from .ubuntu import create_ubuntu
from .macos import create_macos
from .windows import create_windows


MODEL_FACTORIES = {
    "ubuntu": create_ubuntu,
    "windows": create_windows,
    "macos": create_macos,
}