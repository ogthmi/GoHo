# Light / dark / follow-system themes: Fusion + palette + QSS for cards, buttons and inputs.

import os
import tempfile

from PyQt5.QtCore import QEvent, QObject
from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import QApplication

from ..core import winapi

CHECK_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
             '<path d="M3.5 8.5l3 3 6-7" fill="none" stroke="white" stroke-width="2.2" '
             'stroke-linecap="round" stroke-linejoin="round"/></svg>')
PARTIAL_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
               '<path d="M4 8h8" stroke="white" stroke-width="2.2" stroke-linecap="round"/></svg>')


def _icon_files():
    # QSS can only load images from files, so the check marks are written to a temp folder.
    folder = os.path.join(tempfile.gettempdir(), "goho_theme")
    os.makedirs(folder, exist_ok=True)
    paths = {}
    for name, svg in (("check_svg", CHECK_SVG), ("partial_svg", PARTIAL_SVG)):
        path = os.path.join(folder, name + ".svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        paths[name] = path.replace("\\", "/")
    return paths

THEMES = {
    "dark": {
        "bg": "#17181c", "card": "#202227", "input": "#15161a", "alt_row": "#191a1f",
        "border": "#30333a", "check_border": "#4a4f59",
        "text": "#e7e9ee", "muted": "#8b919c", "disabled": "#5d626c",
        "button": "#2b2e35", "button_hover": "#343842", "button_pressed": "#262930", "button_disabled": "#23252a",
        "accent": "#3b82f6", "accent_hover": "#2f6fdc", "accent_pressed": "#2259b8",
        "accent_disabled_bg": "#2a3a55", "accent_disabled_text": "#8ea4c8",
        "selection": "#23395f", "scroll": "#3a3e47",
        "danger": "#e5484d",
        "warn_bg": "#3d3113", "warn_border": "#6b5317", "warn_text": "#f5c451",
    },
    "light": {
        "bg": "#f3f4f7", "card": "#ffffff", "input": "#ffffff", "alt_row": "#f7f8fa",
        "border": "#dcdfe5", "check_border": "#b4bac4",
        "text": "#1d2129", "muted": "#6b7280", "disabled": "#a5abb5",
        "button": "#f3f4f6", "button_hover": "#e8eaee", "button_pressed": "#dde0e5", "button_disabled": "#f5f6f8",
        "accent": "#2563eb", "accent_hover": "#1d4fd8", "accent_pressed": "#1a43b5",
        "accent_disabled_bg": "#b9cbf4", "accent_disabled_text": "#ffffff",
        "selection": "#dbe6fd", "scroll": "#c7ccd4",
        "danger": "#d92d32",
        "warn_bg": "#fff6dc", "warn_border": "#f0d58a", "warn_text": "#8a5a00",
    },
}
THEME_CHOICES = ("system", "light", "dark")


def system_prefers_dark():
    # Windows: reads HKCU\...\Personalize\AppsUseLightTheme. Defaults to dark if it can't be read.
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
            return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
    except Exception:
        return True


def resolve_theme(choice):
    if choice == "light" or choice == "dark":
        return choice
    return "dark" if system_prefers_dark() else "light"


QSS = """
QWidget {{ font-family: "Segoe UI", "Inter", sans-serif; font-size: 10pt; color: {text}; }}
QMainWindow, #root {{ background: {bg}; }}
QToolTip {{ background: {card}; color: {text}; border: 1px solid {border}; padding: 6px; }}
QMenuBar {{ background: {card}; color: {text}; border-bottom: 1px solid {border}; padding: 2px 8px; }}
QMenuBar::item {{ background: transparent; padding: 6px 12px; border-radius: 6px; }}
QMenuBar::item:selected {{ background: {button_hover}; }}
QMenuBar::item:pressed {{ background: {button_pressed}; }}
QMenu {{ background: {card}; color: {text}; border: 1px solid {border}; padding: 4px; }}
QMenu::item {{ padding: 6px 28px 6px 24px; border-radius: 4px; }}
QMenu::item:selected {{ background: {selection}; }}
QMenu::item:disabled {{ color: {disabled}; }}
QMenu::separator {{ height: 1px; background: {border}; margin: 4px 8px; }}
QTextBrowser {{ background: {input}; color: {text}; border: 1px solid {border}; border-radius: 8px; padding: 8px; }}

#appTitle {{ font-size: 17pt; font-weight: 600; }}
#appSubtitle {{ color: {muted}; }}

QFrame#card {{ background: {card}; border: 1px solid {border}; border-radius: 10px; }}
QLabel#cardTitle {{ font-size: 11pt; font-weight: 600; }}
QLabel#muted {{ color: {muted}; }}
QLabel#status {{ color: {muted}; }}

QFrame#imeBanner {{ background: {warn_bg}; border: 1px solid {warn_border}; border-radius: 10px; }}
QLabel#imeText {{ color: {warn_text}; font-weight: 600; }}
QFrame#imeBanner QPushButton {{ background: transparent; color: {warn_text}; border: 1px solid {warn_border}; }}
QFrame#imeBanner QPushButton:hover {{ background: {warn_border}; }}

QPushButton {{
    background: {button}; border: 1px solid {border}; border-radius: 7px;
    padding: 6px 14px;
}}
QPushButton:hover {{ background: {button_hover}; }}
QPushButton:pressed {{ background: {button_pressed}; }}
QPushButton:disabled {{ color: {disabled}; background: {button_disabled}; }}
QPushButton#primary {{
    background: {accent}; border: none; color: white; font-weight: 600;
    padding: 10px 18px; font-size: 11pt;
}}
QPushButton#primary:hover {{ background: {accent_hover}; }}
QPushButton::menu-indicator {{ subcontrol-origin: padding; subcontrol-position: right center; right: 8px; }}
QPushButton:menu {{ padding-right: 28px; }}
QPushButton#openButton {{
    background: {accent}; border: none; color: white; font-weight: 600;
    padding: 6px 30px 6px 14px; text-align: left; min-height: 20px;
}}
QPushButton#openButton:hover {{ background: {accent_hover}; }}
QPushButton#openButton:pressed {{ background: {accent_pressed}; }}
QPushButton#openButton:disabled {{ background: {accent_disabled_bg}; color: {accent_disabled_text}; }}
QPushButton#primary:pressed {{ background: {accent_pressed}; }}
QPushButton#primary:disabled {{ background: {accent_disabled_bg}; color: {accent_disabled_text}; }}
QPushButton#danger {{ color: {danger}; padding: 10px 18px; font-size: 11pt; }}
QPushButton#danger:disabled {{ color: {disabled}; }}

QLineEdit, QSpinBox, QComboBox {{
    background: {input}; border: 1px solid {border}; border-radius: 7px; padding: 5px 8px;
    selection-background-color: {accent};
}}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{ border: 1px solid {accent}; }}
QComboBox QAbstractItemView {{ background: {card}; border: 1px solid {border}; selection-background-color: {accent}; }}

QTextEdit#editor {{
    background: {input}; border: 1px solid {border}; border-radius: 8px; padding: 6px;
    font-family: "Cascadia Mono", "Consolas", monospace;
    selection-background-color: {accent};
}}
QTreeWidget {{
    background: {input}; border: 1px solid {border}; border-radius: 8px; padding: 4px;
    alternate-background-color: {alt_row};
}}
QTreeWidget::item {{ padding: 3px 2px; }}
QTreeWidget::item:selected {{ background: {selection}; color: {text}; }}

QCheckBox::indicator, QTreeView::indicator {{
    width: 15px; height: 15px; border: 1px solid {check_border}; border-radius: 4px; background: {input};
}}
QCheckBox::indicator:hover, QTreeView::indicator:hover {{ border: 1px solid {accent}; }}
QCheckBox::indicator:checked, QTreeView::indicator:checked {{
    background: {accent}; border: 1px solid {accent}; image: url({check_svg});
}}
QCheckBox::indicator:indeterminate, QTreeView::indicator:indeterminate {{
    background: {accent}; border: 1px solid {accent}; image: url({partial_svg});
}}
QCheckBox::indicator:disabled {{ background: {button_disabled}; border-color: {border}; }}
QTreeView::branch:selected {{ background: {selection}; }}

QProgressBar {{ background: {input}; border: 1px solid {border}; border-radius: 6px; height: 10px; text-align: center; color: transparent; }}
QProgressBar::chunk {{ background: {accent}; border-radius: 5px; }}

QSplitter::handle {{ background: transparent; width: 10px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {scroll}; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {scroll}; border-radius: 4px; min-width: 30px; }}
"""


def apply_theme(app, choice="system"):
    # choice: 'system' | 'light' | 'dark'. Returns the theme actually applied ('light' / 'dark').
    name = resolve_theme(choice)
    c = THEMES[name]
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(c["bg"]))
    pal.setColor(QPalette.WindowText, QColor(c["text"]))
    pal.setColor(QPalette.Base, QColor(c["input"]))
    pal.setColor(QPalette.AlternateBase, QColor(c["alt_row"]))
    pal.setColor(QPalette.Text, QColor(c["text"]))
    pal.setColor(QPalette.Button, QColor(c["button"]))
    pal.setColor(QPalette.ButtonText, QColor(c["text"]))
    pal.setColor(QPalette.Highlight, QColor(c["accent"]))
    pal.setColor(QPalette.HighlightedText, QColor("white"))
    pal.setColor(QPalette.ToolTipBase, QColor(c["card"]))
    pal.setColor(QPalette.ToolTipText, QColor(c["text"]))
    pal.setColor(QPalette.PlaceholderText, QColor(c["muted"]))
    pal.setColor(QPalette.Link, QColor(c["accent"]))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        pal.setColor(QPalette.Disabled, role, QColor(c["disabled"]))
    app.setPalette(pal)
    try:
        icons = _icon_files()
    except OSError:
        icons = {"check_svg": "", "partial_svg": ""}
    app.setStyleSheet(QSS.format(**c, **icons))
    _TitleBarFollower.install(app, name == "dark")
    return name


class _TitleBarFollower(QObject):
    # Makes the Windows title bar of EVERY window / dialog follow the theme.
    _instance = None

    def __init__(self, parent):
        super().__init__(parent)
        self.dark = False

    @classmethod
    def install(cls, app, dark):
        if not winapi.IS_WINDOWS:
            return
        if cls._instance is None:
            cls._instance = cls(app)
            app.installEventFilter(cls._instance)
        cls._instance.dark = dark
        for w in QApplication.topLevelWidgets():
            if w.isVisible():
                winapi.set_dark_title_bar(int(w.winId()), dark)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Show and getattr(obj, "isWindow", None) and obj.isWindow():
            winapi.set_dark_title_bar(int(obj.winId()), self.dark)
        return False
