# Small shared widgets.

from PyQt5.QtWidgets import QFrame, QLabel, QVBoxLayout


class Card(QFrame):
    # Rounded card with a title.

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(14, 12, 14, 14)
        self.layout_.setSpacing(10)
        self.title = QLabel()
        self.title.setObjectName("cardTitle")
        self.layout_.addWidget(self.title)

    def body(self):
        return self.layout_


def muted_label(text="", wrap=True):
    label = QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(wrap)
    return label
