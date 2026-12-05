# PyQt5 user interface.

import sys


def run_gui():
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import QApplication

    from .. import app_info
    from ..settings import Settings
    from .icons import app_icon
    from .main_window import MainWindow
    from .theme import apply_theme

    if hasattr(Qt, "AA_EnableHighDpiScaling"):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    # Own taskbar icon on Windows instead of the Python icon
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_info.APP_ID)
    except Exception:
        pass

    app = QApplication(sys.argv)
    app.setApplicationName(app_info.APP_ID)
    app.setWindowIcon(app_icon())
    settings = Settings.load()
    apply_theme(app, settings.theme)
    window = MainWindow(settings)
    window.show()
    return app.exec_()
