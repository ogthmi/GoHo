# Icon drawn in code, so no image file is needed.

from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QIcon, QImage, QLinearGradient, QPainter, QPainterPath, QPixmap


def app_icon_image(size=256):
    # A blue keyboard key with the letter 'G'.
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    s = float(size)
    grad = QLinearGradient(0, 0, 0, s)
    grad.setColorAt(0, QColor("#4f8ff7"))
    grad.setColorAt(1, QColor("#2259b8"))
    outer = QPainterPath()
    outer.addRoundedRect(QRectF(s * 0.04, s * 0.04, s * 0.92, s * 0.92), s * 0.2, s * 0.2)
    p.fillPath(outer, grad)
    inner = QPainterPath()
    inner.addRoundedRect(QRectF(s * 0.16, s * 0.12, s * 0.68, s * 0.64), s * 0.12, s * 0.12)
    p.fillPath(inner, QColor(255, 255, 255, 40))
    font = QFont("Segoe UI", max(1, int(size * 0.36)))
    font.setBold(True)
    p.setFont(font)
    p.setPen(QColor("white"))
    p.drawText(QRectF(s * 0.16, s * 0.12, s * 0.68, s * 0.64), Qt.AlignCenter, "G")
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255, 200))
    p.drawRoundedRect(QRectF(s * 0.3, s * 0.82, s * 0.4, s * 0.05), s * 0.02, s * 0.02)
    p.end()
    return img


def app_icon():
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(QPixmap.fromImage(app_icon_image(size)))
    return icon
