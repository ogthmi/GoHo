# Preview pane: shows the selected file. If no file is ticked, the content here
# (typed or pasted) is sent as one file.

import os

from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QTextEdit

from ..core.files import FileUtils
from .widgets import Card


class EditorPanel(Card):
    def __init__(self, tr, font_size=15, parent=None):
        super().__init__(parent)
        self.tr = tr
        self.font_size = font_size
        # File being previewed
        self.path = ""
        # Content when opened (to know whether the user edited it)
        self._loaded_text = None
        self._binary = False

        self.editor = QTextEdit()
        self.editor.setObjectName("editor")
        self.editor.setAcceptRichText(False)
        self.editor.setLineWrapMode(QTextEdit.NoWrap)
        self.set_font_size(font_size)
        self.body().addWidget(self.editor, 1)
        self.retranslate()

    def retranslate(self):
        self.title.setText(self.tr("content_title"))
        self.editor.setPlaceholderText(self.tr("editor_ph"))
        if self._binary and self.path:
            self._show_binary(self.path)

    # Content
    def text(self):
        return self.editor.toPlainText()

    def set_font_size(self, size):
        self.font_size = max(6, min(size, 48))
        font = QFont("Cascadia Mono")
        font.setStyleHint(QFont.Monospace)
        font.setPointSize(self.font_size)
        self.editor.setFont(font)

    def zoom(self, delta):
        self.set_font_size(self.font_size + delta)

    def _show_binary(self, path):
        try:
            size = os.path.getsize(path)
        except OSError:
            size = 0
        self.editor.setPlainText(self.tr("binary_preview", size=size))
        self.editor.setReadOnly(True)
        self._loaded_text = self.editor.toPlainText()

    def load_path(self, path):
        # Previews a file. Binary files only show a note (they can still be sent).
        self.path = path
        self._binary = False
        try:
            if FileUtils.is_binary(path):
                self._binary = True
                self._show_binary(path)
                return True
            self.editor.setReadOnly(False)
            self.editor.setPlainText(FileUtils.read_text(path))
        except UnicodeDecodeError:
            self._binary = True
            self._show_binary(path)
            return True
        except Exception as e:
            self.editor.setReadOnly(False)
            self.editor.setPlainText(self.tr("err_read", err=e))
            self.path = ""
            self._loaded_text = None
            return False
        self._loaded_text = self.editor.toPlainText()
        return True

    def unchanged_file(self):
        # Original file path if the content is unedited (sent as the original bytes: keeps CRLF, BOM...).
        if self.path and self._loaded_text is not None and self.text() == self._loaded_text \
                and os.path.isfile(self.path):
            return self.path
        return ""

    def clear(self):
        self.path = ""
        self._binary = False
        self._loaded_text = None
        self.editor.setReadOnly(False)
        self.editor.clear()

    def set_busy(self, busy):
        self.editor.setReadOnly(busy or self._binary)
