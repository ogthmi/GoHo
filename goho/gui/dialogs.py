# Dialogs opened from the menu bar: shortcuts, user guide, about.

import html

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QDialogButtonBox, QMessageBox, QTextBrowser, QVBoxLayout

from .. import app_info
from ..core.transfer import DECODER_VERSION
from .icons import app_icon


def _html_dialog(parent, title, body, width=640, height=520):
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setWindowIcon(app_icon())
    dlg.resize(width, height)
    lay = QVBoxLayout(dlg)
    view = QTextBrowser()
    view.setOpenExternalLinks(True)
    view.setHtml(body)
    lay.addWidget(view, 1)
    buttons = QDialogButtonBox(QDialogButtonBox.Close)
    buttons.rejected.connect(dlg.reject)
    buttons.accepted.connect(dlg.accept)
    lay.addWidget(buttons)
    dlg.exec_()


def show_shortcuts(parent, tr):
    rows = "".join("<tr><td style='padding:6px 18px 6px 4px'><b>%s</b></td><td style='padding:6px 4px'>%s</td></tr>"
                   % (html.escape(k), html.escape(v)) for k, v in tr("shortcuts"))
    _html_dialog(parent, tr("shortcuts_title"), "<table>%s</table>" % rows, 560, 400)


def show_guide(parent, tr):
    _html_dialog(parent, tr("guide_title"), tr("guide_body", v=DECODER_VERSION), 700, 620)


def show_about(parent, tr):
    desc = app_info.DESCRIPTION_VI if tr.language == "vi" else app_info.DESCRIPTION_EN
    box = QMessageBox(parent)
    box.setWindowTitle(tr("about_title", app=app_info.APP_NAME))
    box.setIconPixmap(app_icon().pixmap(64, 64))
    box.setTextFormat(Qt.RichText)
    box.setText(tr("about_body", app=app_info.APP_NAME, subtitle=tr("subtitle"), version=app_info.VERSION,
                   desc=desc, url=app_info.ORIGINAL_URL, original=app_info.ORIGINAL_PROJECT))
    box.exec_()
