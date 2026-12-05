# Detects running Vietnamese input methods (Unikey, EVKey).

import os
import subprocess


class ImeDetector:
    KNOWN = ("unikey", "evkey")

    @classmethod
    def running(cls):
        # Running input methods, e.g. ['unikey']. Windows only.
        if os.name != "nt":
            return []
        try:
            out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                                 timeout=5, creationflags=0x08000000).stdout.lower()
        except Exception:
            return []
        return [name for name in cls.KNOWN if name in out]

    @staticmethod
    def unikey_per_app_mode():
        # Reads Unikey's per-app on/off option from HKCU\Software\PkLong\UniKey\PerAppMode.
        # Unikey only writes the registry when it exits, so this is the last saved value.
        # The V/E mode is stored there too (value 'Vietnamese') but is not updated while running,
        # so it can't tell the current V/E mode. Returns True/False, or None if it can't be read.
        if os.name != "nt":
            return None
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\PkLong\UniKey") as key:
                return bool(winreg.QueryValueEx(key, "PerAppMode")[0])
        except Exception:
            return None

    @staticmethod
    def display_names(names):
        return ", ".join({"unikey": "Unikey", "evkey": "EVKey"}.get(n, n) for n in names)
