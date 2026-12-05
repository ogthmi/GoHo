# Saved settings. The portable exe keeps settings.json next to the exe;
# if that folder is not writable, it falls back to %APPDATA%/GoHo.

import json
import os
import sys
from dataclasses import asdict, dataclass, field, fields

from .app_info import APP_ID

SETTINGS_VERSION = 5


@dataclass
class Settings:
    version: int = SETTINGS_VERSION
    language: str = "vi"
    # system | light | dark
    theme: str = "system"
    delay: int = 5
    cps: int = 30
    # Target machine: windows (PowerShell) | linux (Terminal)
    target: str = "windows"
    # Show the reminder to switch Unikey to E
    ime_reminder: bool = True
    font_size: int = 15
    last_folder: str = ""
    ext_filter: str = ""
    # Window position / size (base64 from Qt)
    window_geometry: str = ""
    # "tree_width,preview_width"
    splitter_sizes: str = ""
    # Decoders already saved in the VM, e.g. ["windows@3"]: only the short call line is typed
    decoder_installed: list = field(default_factory=list)

    @staticmethod
    def _candidates():
        if getattr(sys, "frozen", False):
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        yield os.path.join(base, "settings.json")
        appdata = os.environ.get("APPDATA") or os.path.expanduser("~/.config")
        yield os.path.join(appdata, APP_ID, "settings.json")

    @classmethod
    def load(cls):
        for path in cls._candidates():
            if os.path.isfile(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    known = {f.name for f in fields(cls)}
                    s = cls(**{k: v for k, v in data.items() if k in known})
                    # v5: the old "mode" (exact_windows / exact_linux / text modes) became "target"
                    if data.get("version", 1) < 5:
                        s.target = "linux" if data.get("mode") == "exact_linux" else "windows"
                    if s.target not in ("windows", "linux"):
                        s.target = "windows"
                    if not isinstance(s.decoder_installed, list):
                        s.decoder_installed = []
                    s.version = SETTINGS_VERSION
                    return s
                except Exception:
                    break
        return cls()

    def save(self):
        for path in self._candidates():
            try:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(asdict(self), f, ensure_ascii=False, indent=2)
                return path
            except OSError:
                continue
        return None
