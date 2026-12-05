# Main window: menu bar, panes and control of the typing session.

import os
import re
import time

from PyQt5.QtCore import QByteArray, QEvent, Qt
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (QAction, QActionGroup, QApplication, QHBoxLayout, QInputDialog, QLabel,
                             QMainWindow, QMessageBox, QProgressBar, QPushButton, QShortcut, QSizePolicy,
                             QSplitter, QVBoxLayout, QWidget)

from .. import app_info
from ..core.ime import ImeDetector
from ..core import winapi
from ..core.keyboard import KeySender
from ..core.session import Result, Segment, State, TypingSession
from ..core.transfer import DECODER_VERSION, TransferPackage
from ..i18n import LANGUAGES, Translator
from .dialogs import show_about, show_guide, show_shortcuts
from .editor_panel import EditorPanel
from .file_tree import LOOSE_DIR_PATTERN, FileTreePanel
from .icons import app_icon
from .ime_guard import ImeBanner
from .options_panel import OptionsPanel
from .typing_worker import TypingWorker
from .theme import THEME_CHOICES, apply_theme, resolve_theme

# The decoder / call line has no checksum, so it is typed at a moderate speed
BOOT_MAX_CPS = 40


class MainWindow(QMainWindow):
    CANCEL_HOTKEY_ID = 0xB0B0

    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self.tr = Translator(settings.language)
        self.keys = KeySender()
        self.session = TypingSession(self.keys, should_pause=self._is_self_foreground)
        self.worker = None
        self._hwnd = 0
        self._hotkey_registered = False
        self.ime_names = []
        self._last_ime_check = 0.0
        # Package just sent, for "Resend missing lines"
        self._last_pkg = None
        # Which target this run installs the decoder for
        self._run_install = ""
        self._run_what = ""
        self._exact_info = ""
        self._theme = settings.theme if settings.theme in THEME_CHOICES else "system"

        self.setWindowIcon(app_icon())
        self._build_menu()
        self._build_ui()
        self._restore_geometry()
        self.options.load(settings)
        if settings.ext_filter:
            self.tree_panel.name_filter.setText(settings.ext_filter)
        if settings.last_folder and os.path.isdir(settings.last_folder):
            self.tree_panel.set_folder(settings.last_folder)
        self.retranslate()

        self._hwnd = int(self.winId())
        for spin in (self.options.delay_input, self.options.cps_input):
            spin.valueChanged.connect(self._sync_options)
        self.recheck_ime(force=True)

    # Menu bar
    def _build_menu(self):
        bar = self.menuBar()
        # Preferences: language, theme, reinstall the decoder
        self.menu_prefs = bar.addMenu("")
        self.menu_lang = self.menu_prefs.addMenu("")
        self.lang_group = QActionGroup(self)
        self.lang_actions = {}
        for code, name in LANGUAGES.items():
            act = QAction(name, self, checkable=True)
            act.setChecked(code == self.tr.language)
            act.triggered.connect(lambda _=False, c=code: self._set_language(c))
            self.lang_group.addAction(act)
            self.menu_lang.addAction(act)
            self.lang_actions[code] = act
        self.menu_theme = self.menu_prefs.addMenu("")
        self.theme_group = QActionGroup(self)
        self.theme_actions = {}
        for choice in THEME_CHOICES:
            act = QAction("", self, checkable=True)
            act.setChecked(choice == self._theme)
            act.triggered.connect(lambda _=False, c=choice: self._set_theme(c))
            self.theme_group.addAction(act)
            self.menu_theme.addAction(act)
            self.theme_actions[choice] = act
        self._applied_theme = resolve_theme(self._theme)
        self.menu_prefs.addSeparator()
        self.act_reinstall = self.menu_prefs.addAction("", self.reinstall_decoder)

        # Help: shortcuts, user guide
        self.menu_help = bar.addMenu("")
        self.act_shortcuts = self.menu_help.addAction("", lambda: show_shortcuts(self, self.tr))
        self.act_guide = self.menu_help.addAction("", lambda: show_guide(self, self.tr))
        self.act_guide.setShortcut(QKeySequence("F1"))

        # About: opens on click
        self.act_about = bar.addAction("")
        self.act_about.triggered.connect(lambda: show_about(self, self.tr))

    # Layout
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(18, 12, 18, 16)
        outer.setSpacing(12)

        # Unikey reminder
        self.banner = ImeBanner(self.tr)
        self.banner.enabled = self.settings.ime_reminder
        self.banner.never_button.clicked.connect(self._never_remind_ime)
        outer.addWidget(self.banner)

        # Files to send | Preview
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        self.splitter = splitter
        self.tree_panel = FileTreePanel(self.tr)
        self.tree_panel.fileActivated.connect(lambda p: self.editor_panel.load_path(p))
        self.editor_panel = EditorPanel(self.tr, self.settings.font_size)
        splitter.addWidget(self.tree_panel)
        splitter.addWidget(self.editor_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)
        outer.addWidget(splitter, 1)

        # Settings
        self.options = OptionsPanel(self.tr)
        outer.addWidget(self.options)

        # Status + buttons
        bottom = QHBoxLayout()
        bottom.setSpacing(12)
        status_box = QVBoxLayout()
        status_box.setSpacing(6)
        self.status_label = QLabel()
        self.status_label.setObjectName("status")
        self.status_label.setWordWrap(True)
        # Long text must not push the buttons out or clip their labels
        self.status_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.progress = QProgressBar()
        self.progress.setRange(0, 1000)
        self.progress.setFixedHeight(10)
        status_box.addWidget(self.status_label)
        status_box.addWidget(self.progress)
        bottom.addLayout(status_box, 1)
        self.cancel_button = QPushButton()
        self.cancel_button.setObjectName("danger")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_typing)
        bottom.addWidget(self.cancel_button)
        self.resend_button = QPushButton()
        self.resend_button.setEnabled(False)
        self.resend_button.clicked.connect(self.resend_missing)
        bottom.addWidget(self.resend_button)
        self.start_button = QPushButton()
        self.start_button.setObjectName("primary")
        self.start_button.setMinimumWidth(160)
        self.start_button.clicked.connect(self.start_typing)
        bottom.addWidget(self.start_button)
        outer.addLayout(bottom)

        # Shortcuts (Ctrl+C is left alone for copying)
        def shortcut(seq, slot):
            QShortcut(QKeySequence(seq), self).activated.connect(slot)
        for seq in ("Ctrl+Return", "Ctrl+Enter"):
            shortcut(seq, self.start_typing)
        shortcut("Escape", self.cancel_typing)
        shortcut("Ctrl+O", self._shortcut_open_folder)
        shortcut("Ctrl+Shift+O", self._shortcut_open_files)
        shortcut("Ctrl+R", self.resend_missing)
        shortcut("Ctrl+F", lambda: self.tree_panel.name_filter.setFocus())
        for seq in ("Ctrl++", "Ctrl+="):
            shortcut(seq, lambda: self.editor_panel.zoom(1))
        shortcut("Ctrl+-", lambda: self.editor_panel.zoom(-1))

    def _shortcut_open_folder(self):
        if self.session.state == State.IDLE:
            self.tree_panel.browse_folder()

    def _shortcut_open_files(self):
        if self.session.state == State.IDLE:
            self.tree_panel.browse_files()

    def retranslate(self):
        tr = self.tr
        self.setWindowTitle("%s %s" % (app_info.APP_NAME, app_info.VERSION))
        self.menu_prefs.setTitle(tr("menu_prefs"))
        self.menu_lang.setTitle(tr("language"))
        self.menu_theme.setTitle(tr("theme"))
        for choice, act in self.theme_actions.items():
            act.setText(tr("theme_" + choice))
        self.act_reinstall.setText(tr("act_reinstall"))
        self.menu_help.setTitle(tr("menu_help"))
        self.act_shortcuts.setText(tr("act_shortcuts"))
        self.act_guide.setText(tr("act_guide"))
        self.act_about.setText(tr("menu_about"))
        # Shortcuts live in tooltips and Help > Shortcuts, not on the buttons
        self.start_button.setText(tr("start"))
        self.start_button.setToolTip("Ctrl+Enter")
        self.cancel_button.setText(tr("cancel"))
        self.cancel_button.setToolTip("Esc")
        self.resend_button.setText(tr("resend"))
        self.resend_button.setToolTip(tr("resend_tip") + "  (Ctrl+R)")
        for panel in (self.banner, self.tree_panel, self.editor_panel, self.options):
            panel.retranslate()
        if self.session.state == State.IDLE:
            self.status_label.setText(tr("ready"))

    def _set_language(self, code):
        self.tr.set_language(code)
        self.retranslate()

    def _set_theme(self, choice):
        self._theme = choice
        self._applied_theme = apply_theme(QApplication.instance(), choice)

    def _follow_system_theme(self):
        # "Follow system": when Windows switches light/dark, follow it when the window is re-activated
        if self._theme == "system" and resolve_theme("system") != self._applied_theme:
            self._applied_theme = apply_theme(QApplication.instance(), "system")

    def reinstall_decoder(self):
        self.settings.decoder_installed = []
        self.settings.save()
        self.status_label.setText(self.tr("reinstall_done"))

    def set_busy(self, busy):
        self.start_button.setEnabled(not busy)
        self.cancel_button.setEnabled(busy)
        self.resend_button.setEnabled(not busy and self._last_pkg is not None)
        self.menu_prefs.setEnabled(not busy)
        for panel in (self.tree_panel, self.editor_panel, self.options):
            panel.set_busy(busy)

    # Typing
    def _collect_files(self):
        # [(name_in_package, bytes)]: raw bytes, folder structure kept; loose files go into their own folder.
        files = []
        loose_dir = time.strftime(LOOSE_DIR_PATTERN)
        entries = self.tree_panel.selected_entries(loose_dir)
        if entries:
            for path, name in entries:
                with open(path, "rb") as f:
                    files.append((name, f.read()))
            return files
        # Nothing ticked: send the previewed file, STILL keeping its subfolder path from the tree
        path = self.editor_panel.path
        name = self.tree_panel.archive_name(path, loose_dir) if path else "goho.txt"
        original = self.editor_panel.unchanged_file()
        # Unedited: send the original bytes (keeps CRLF, BOM, binary files...)
        if original:
            with open(original, "rb") as f:
                return [(name, f.read())]
        text = self.editor_panel.text()
        if text:
            files.append((name, text.encode("utf-8")))
        return files

    @staticmethod
    def _install_key(target):
        return "%s@%d" % (target, DECODER_VERSION)

    def _build_segments(self, target):
        try:
            files = self._collect_files()
        except Exception as e:
            QMessageBox.critical(self, self.tr("error"), self.tr("err_read", err=e))
            return None
        if not files:
            return []
        pkg = TransferPackage(files, target)
        key = self._install_key(target)
        install = key not in self.settings.decoder_installed
        self._run_install = key if install else ""
        self._run_what = self.tr("done_what_files", n=len(files))
        self._last_pkg = pkg
        self._exact_info = self.tr("exact_info", files=len(files), raw=pkg.raw_size,
                                   typed=pkg.typed_length(target, True, install))
        boot_cps = min(self.options.cps_input.value(), BOOT_MAX_CPS)
        segments = []
        if install:
            segments.append(Segment(self.tr("seg_install"), pkg.install_command(target) + "\n", cps=boot_cps))
        segments.append(Segment(self.tr("seg_boot"), pkg.decoder_call(target) + "\n", cps=boot_cps,
                                pause_before=0.5, no_wait=bool(segments)))
        segments.append(Segment(self.tr("seg_data"), pkg.data_text(True), pause_before=1.5, no_wait=True))
        return segments

    def start_typing(self):
        if self.session.state != State.IDLE or self.worker is not None:
            return
        segments = self._build_segments(self.options.target)
        if segments is None:
            return
        if not segments:
            QMessageBox.information(self, app_info.APP_NAME, self.tr("nothing_to_type"))
            return
        self._pending_segments = segments
        self.set_busy(True)
        self._begin()

    def resend_missing(self):
        # The decoder in the VM printed "GOHO MISSING LINES: 3 17" and is waiting: retype only those lines.
        pkg = self._last_pkg
        if pkg is None or self.session.state != State.IDLE or self.worker is not None:
            return
        text, ok = QInputDialog.getText(self, self.tr("resend_title"), self.tr("resend_prompt"))
        if not ok:
            return
        text = re.sub(r"(?i)goho\s*(missing\s*lines|thieu\s*dong)\s*:?", " ", text)
        indexes = sorted({int(x) for x in re.findall(r"\d+", text) if int(x) < len(pkg.chunks)})
        data = pkg.resend_text(indexes)
        if not data:
            QMessageBox.information(self, app_info.APP_NAME, self.tr("resend_none", n=len(pkg.chunks) - 1))
            return
        self._exact_info = ""
        self._run_install = ""
        self._run_what = self.tr("done_what_resend", n=len(indexes))
        self._pending_segments = [Segment(self.tr("seg_resend"), data)]
        self.set_busy(True)
        self._begin()

    def _begin(self):
        self._sync_options()
        self.progress.setValue(0)
        if not self.session.start(self._pending_segments):
            self.set_busy(False)
            return
        # Esc cancels from ANY window while typing (registered only for the run, then released)
        self._hotkey_registered = winapi.register_hotkey(self._hwnd, self.CANCEL_HOTKEY_ID, winapi.VK_ESCAPE)
        self.worker = TypingWorker(self.session, self)
        self.worker.updated.connect(self._on_worker_update)
        self.worker.done.connect(self._on_worker_done)
        self.worker.start()

    def cancel_typing(self):
        if self.session.state != State.IDLE:
            self.session.cancel()

    def _is_self_foreground(self):
        # Called from the typing thread: True if the Go Ho window is focused, so typing pauses instead of typing into itself.
        return bool(self._hwnd) and winapi.foreground_root() == self._hwnd

    def _sync_options(self):
        o = self.session.options
        o.delay = self.options.delay_input.value()
        o.cps = self.options.cps_input.value()
        # Segments after the first continue without a countdown (Segment.no_wait)
        o.wait_between = False

    def _on_worker_update(self, snap):
        name = "%s (%d/%d)" % (snap["name"], snap["index"] + 1, snap["count"])
        if snap["state"] == State.WAITING:
            text = self.tr("waiting", name=name, sec=snap["delay_left"])
            if self._exact_info:
                text += " " + self.tr("exact_hint") + " " + self._exact_info
            self.status_label.setText(text)
        elif snap["state"] == State.TYPING:
            self.status_label.setText(self.tr("typing", name=name, pos=snap["pos"], total=snap["length"]))
        self.progress.setValue(int(snap["progress"] * 1000))

    def _on_worker_done(self, result):
        if self._hotkey_registered:
            winapi.unregister_hotkey(self._hwnd, self.CANCEL_HOTKEY_ID)
            self._hotkey_registered = False
        if self.worker is not None:
            self.worker.wait(2000)
            self.worker = None
        self.set_busy(False)
        key = {Result.DONE: "done", Result.CANCELLED: "cancelled", Result.FAILSAFE: "failsafe"}.get(result)
        self.status_label.setText(self.tr(key) if key else self.tr("ready"))
        if result == Result.DONE:
            self.progress.setValue(1000)
            if self._run_install and self._run_install not in self.settings.decoder_installed:
                self.settings.decoder_installed.append(self._run_install)
                self.settings.save()
            self._show_done_popup()

    def _show_done_popup(self):
        # Flash the taskbar button
        QApplication.alert(self)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Information)
        box.setWindowTitle("%s: %s" % (app_info.APP_NAME, self.tr("done_title")))
        box.setText(self.tr("done_body", what=self._run_what))
        # Stay on top of the VM window instead of hiding behind it
        box.setWindowFlags(box.windowFlags() | Qt.WindowStaysOnTopHint)
        box.exec_()

    def nativeEvent(self, event_type, message):
        # WM_HOTKEY: the user pressed Esc in any window while typing
        try:
            if self._hotkey_registered and winapi.parse_hotkey_message(message) == self.CANCEL_HOTKEY_ID:
                self.cancel_typing()
                return True, 0
        except Exception:
            pass
        return super().nativeEvent(event_type, message)

    # Unikey / EVKey
    def recheck_ime(self, force=False):
        # Only checks whether Unikey / EVKey is running (never types anything to test).
        # Unikey's V/E mode can't be read, so the app only reminds the user to switch to E.
        if self.session.state != State.IDLE:
            return
        if not force and time.monotonic() - self._last_ime_check < 3:
            return
        self._last_ime_check = time.monotonic()
        self.ime_names = ImeDetector.running()
        per_app = ImeDetector.unikey_per_app_mode() if "unikey" in self.ime_names else False
        self.banner.update_state(self.ime_names, bool(per_app))

    def _never_remind_ime(self):
        self.settings.ime_reminder = False
        self.banner.enabled = False
        self.banner.hide()
        self.settings.save()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.ActivationChange and self.isActiveWindow() and hasattr(self, "banner"):
            self._follow_system_theme()
            self.recheck_ime()

    def _restore_geometry(self):
        # First run: the window takes ~80% of the screen, centered. Later: the saved position / size.
        screen = QApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else None
        # Small screens (laptop at 125%...): never force the window larger than the screen
        if avail is not None:
            self.setMinimumSize(min(900, avail.width()), min(580, avail.height()))
        else:
            self.setMinimumSize(900, 580)
        restored = False
        if self.settings.window_geometry:
            try:
                restored = self.restoreGeometry(QByteArray.fromBase64(self.settings.window_geometry.encode()))
            except Exception:
                restored = False
        if not restored:
            if avail is not None:
                w = max(self.minimumWidth(), min(int(avail.width() * 0.8), 1600))
                h = max(self.minimumHeight(), min(int(avail.height() * 0.85), 1100))
                w, h = min(w, avail.width()), min(h, avail.height())
                self.setGeometry(avail.x() + (avail.width() - w) // 2,
                                 avail.y() + (avail.height() - h) // 2, w, h)
            else:
                self.resize(1280, 820)
        try:
            sizes = [int(x) for x in self.settings.splitter_sizes.split(",") if x.strip()]
        except ValueError:
            sizes = []
        if len(sizes) == 2 and min(sizes) > 100:
            self.splitter.setSizes(sizes)
        else:
            total = max(self.width() - 40, 800)
            self.splitter.setSizes([int(total * 0.4), int(total * 0.6)])

    def closeEvent(self, event):
        if self.worker is not None:
            self.session.cancel()
            self.worker.wait(2000)
        s = self.settings
        s.language = self.tr.language
        s.theme = self._theme
        s.font_size = self.editor_panel.font_size
        s.last_folder = self.tree_panel.folder
        s.ext_filter = self.tree_panel.name_filter.text()
        s.window_geometry = bytes(self.saveGeometry().toBase64()).decode()
        s.splitter_sizes = ",".join(str(x) for x in self.splitter.sizes())
        self.options.store(s)
        s.save()
        super().closeEvent(event)
