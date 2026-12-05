# Builds a single portable exe with PyInstaller.
# Run: python build.py (or double-click build.bat). Output: dist/<APP_ID>.exe

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

from goho import app_info


def ensure_pyinstaller():
    import importlib.util
    if importlib.util.find_spec("PyInstaller") is None:
        print("[*] Cai PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])


def make_icon():
    # Draws the app icon into build/app.ico for the exe.
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    png = os.path.join(ROOT, "build", "app.png")
    ico = os.path.join(ROOT, "build", "app.ico")
    try:
        from PyQt5.QtWidgets import QApplication
        from goho.gui.icons import app_icon_image
        app = QApplication.instance() or QApplication([])
        img = app_icon_image(256)
        app.processEvents()
        img.save(png)
        try:
            from PIL import Image
            Image.open(png).save(ico, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
            return ico
        except Exception:
            return ico if img.save(ico) else None
    except Exception as e:
        print("[!] Khong tao duoc icon (%s), dung icon mac dinh." % e)
        return None


def main():
    ensure_pyinstaller()
    import PyInstaller.__main__

    args = [
        "main.py",
        "--name", app_info.APP_ID,
        # A single exe that runs anywhere
        "--onefile",
        # No black console window
        "--windowed",
        "--noconfirm",
        "--clean",
        "--exclude-module", "tkinter",
    ]
    icon = make_icon()
    if icon:
        args += ["--icon", icon]
    print("[*] PyInstaller " + " ".join(args))
    PyInstaller.__main__.run(args)
    exe = os.path.join(ROOT, "dist", app_info.APP_ID + (".exe" if os.name == "nt" else ""))
    print("\n[+] Xong: %s" % exe)
    print("    Copy file nay di dau cung chay duoc, khong can cai Python. "
          "Cai dat duoc luu vao settings.json canh file exe.")


if __name__ == "__main__":
    main()
