# Reminds the user to switch Unikey / EVKey to E mode.
#
# Other programs can't read Unikey's V/E mode without typing test keys,
# and test keys can leak into another window (e.g. the VM). So the app only
# checks whether Unikey / EVKey is running and shows a reminder.

from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton

from ..core.ime import ImeDetector


class ImeBanner(QFrame):
    def __init__(self, tr, parent=None):
        super().__init__(parent)
        self.tr = tr
        self.setObjectName("imeBanner")
        self.names = []
        self.per_app = False
        self.dismissed = False
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 8, 10, 8)
        self.label = QLabel()
        self.label.setObjectName("imeText")
        self.label.setWordWrap(True)
        row.addWidget(self.label, 1)
        # Hide for this session
        self.hide_button = QPushButton()
        self.hide_button.clicked.connect(self.dismiss)
        row.addWidget(self.hide_button)
        # Never remind again (saved in the settings)
        self.never_button = QPushButton()
        row.addWidget(self.never_button)
        self.enabled = True
        self.hide()
        self.retranslate()

    def retranslate(self):
        self.hide_button.setText(self.tr("ime_hide"))
        self.never_button.setText(self.tr("ime_never"))
        self.update_state(self.names)

    def dismiss(self):
        self.dismissed = True
        self.hide()

    def update_state(self, names, per_app=None):
        if per_app is not None:
            self.per_app = per_app
        if names != self.names:
            # An input method started / stopped: remind again
            self.dismissed = False
        self.names = names
        if not names or self.dismissed or not self.enabled:
            self.hide()
            return
        text = self.tr("ime_running", names=ImeDetector.display_names(names))
        if self.per_app and "unikey" in names:
            text += "\n" + self.tr("ime_per_app")
        self.label.setText(text)
        self.show()
