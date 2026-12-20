"""The Witness brand at the left end of the menu bar.

The orange Tiny5 W, then WITNESS and, quieter, the product name: the same
lockup Witness 3D shows at the top of its window. Clicking it opens About.
"""

from __future__ import annotations

from PySide6.QtCore import QByteArray, QRectF, Qt, Signal
from PySide6.QtGui import QFont, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from . import theme

PRODUCT = "Classic 3D"


def glyph_pixmap(size: int) -> QPixmap:
    """The W alone, orange on transparent, `size` pixels square."""
    from .splash import _GLYPH_SVG
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    # The glyph's own box inside the 256 square, so the W fills the size.
    QSvgRenderer(QByteArray(_GLYPH_SVG)).render(
        p, QRectF(-size * 52 / 152, -size * 51 / 152,
                  size * 256 / 152, size * 256 / 152))
    p.end()
    return pm


class BrandMark(QWidget):
    """W · WITNESS · Classic 3D, for the menu bar's top-left corner."""

    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("brandMark")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("About Witness Classic 3D")
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 0, 14, 0)
        row.setSpacing(8)
        mark = QLabel()
        mark.setPixmap(glyph_pixmap(16))
        row.addWidget(mark)
        word = QLabel("WITNESS")
        font = QFont()
        font.setBold(True)
        font.setPointSizeF(10.5)
        font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 125)
        word.setFont(font)
        word.setStyleSheet(theme.css("color: #e8e9ea;"))
        row.addWidget(word)
        product = QLabel(PRODUCT)
        product.setStyleSheet(theme.css("color: #85868a;"))
        row.addWidget(product)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)
