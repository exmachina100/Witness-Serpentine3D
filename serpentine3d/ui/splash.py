"""Startup splash screen — shown while the geometry kernel and main window
load.

Built on Qt's QSplashScreen, which is designed for the "show, then do
blocking init" case and reliably paints its first frame on show — a custom
QWidget does not, because the ~2s kernel import is a pure C dlopen that
pumps no Qt events, so a custom splash would map but never paint.

The static art (graphite panel, Witness W tile, wordmark,
footer stamp, corner registration ticks) is baked into a pixmap once; the
status line and progress hairline are drawn live in drawContents().
"""

from __future__ import annotations

import os

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import (
    QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication, QSplashScreen
from . import theme

# Brand mark, kept in sync with assets/logo-mark.svg: the Witness W, the
# Tiny5 glyph Witness 3D sets its logo in (Tiny5 (c) The Tiny5 Project
# Authors, SIL Open Font License 1.1, see assets/fonts/Tiny5-OFL.txt), in
# Witness orange on a graphite tile, as on Witness 3D's own app icon. The
# glyph is a 5 x 5 grid of square pixels, copied here from the font's
# outline, so no font has to be loaded to draw it. Embedded so it works
# identically in source and packaged builds with no packaging changes.
_W_GLYPH = ("X.X.X", "X.X.X", "X.X.X", ".X.X.", ".X.X.")


def _mark_svg(tile: bool = True) -> bytes:
    """The W on its tile (the app icon), or the W alone (`tile=False`)."""
    cell, x0, y0 = 30.4, 52.0, 51.0
    # Each column's run of pixels as one bar: separate squares leave hairline
    # seams between them once the mark is drawn small.
    bars = []
    for x in range(len(_W_GLYPH[0])):
        y = 0
        while y < len(_W_GLYPH):
            if _W_GLYPH[y][x] != "X":
                y += 1
                continue
            top = y
            while y < len(_W_GLYPH) and _W_GLYPH[y][x] == "X":
                y += 1
            bars.append((x, top, y - top))
    cells = "".join(
        f'<rect x="{x0 + cell * x:.1f}" y="{y0 + cell * top:.1f}" '
        f'width="{cell:.1f}" height="{cell * n:.1f}"/>'
        for x, top, n in bars)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
            + ('<rect width="256" height="256" rx="40" fill="#0f0f11"/>'
               if tile else '')
            + f'<g fill="#ff4d00">{cells}</g></svg>').encode()


_MARK_SVG = _mark_svg()
_GLYPH_SVG = _mark_svg(tile=False)

_BG_TOP = QColor("#141417")
_BG_BOT = QColor("#0b0b0d")
_BORDER = QColor("#26262c")
_TICK = QColor("#3a3a42")
_GOLD = QColor("#ff4d00")            # Witness orange (the name is Serpentine's)
_WORDMARK = QColor("#ededef")
_MUTED = QColor("#a1a1aa")

_W, _H = 480, 320


def _base_pixmap(version: str) -> QPixmap:
    screen = QApplication.primaryScreen()
    dpr = screen.devicePixelRatio() if screen else 1.0
    pm = QPixmap(int(_W * dpr), int(_H * dpr))
    pm.setDevicePixelRatio(dpr)
    p = QPainter(pm)
    p.setRenderHints(QPainter.RenderHint.Antialiasing
                     | QPainter.RenderHint.TextAntialiasing)

    # opaque panel (rectangular — reads as a drafting sheet)
    grad = QLinearGradient(0, 0, 0, _H)
    grad.setColorAt(0, _BG_TOP)
    grad.setColorAt(1, _BG_BOT)
    p.fillRect(0, 0, _W, _H, grad)
    p.setPen(QPen(_BORDER, 1.4))
    p.drawRect(QRectF(0.7, 0.7, _W - 1.4, _H - 1.4))

    # corner registration ticks (drafting identity)
    p.setPen(QPen(_TICK, 1))
    m, t = 15, 10
    for cx, cy, dx, dy in ((m, m, 1, 1), (_W - m, m, -1, 1),
                           (m, _H - m, 1, -1), (_W - m, _H - m, -1, -1)):
        p.drawLine(cx, cy, cx + dx * t, cy)
        p.drawLine(cx, cy, cx, cy + dy * t)

    # mark: the pixel W tile
    mw = mh = 120
    QSvgRenderer(QByteArray(_GLYPH_SVG)).render(
        p, QRectF((_W - mw) / 2, 34, mw, mh))

    # wordmark
    wf = QFont()
    wf.setStyleHint(QFont.StyleHint.SansSerif)
    wf.setPointSizeF(24)
    wf.setWeight(QFont.Weight.Bold)
    wf.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 128)
    p.setFont(wf)
    p.setPen(_WORDMARK)
    p.drawText(QRectF(0, 152, _W, 42),
               Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
               "WITNESS")

    # the product line, quiet and spaced, the way Witness labels read
    lf = QFont("monospace")
    lf.setStyleHint(QFont.StyleHint.Monospace)
    lf.setPointSizeF(9)
    lf.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 140)
    p.setFont(lf)
    p.setPen(_MUTED)
    p.drawText(QRectF(0, 200, _W, 14), Qt.AlignmentFlag.AlignHCenter,
               "CLASSIC 3D  //  NURBS")

    # short orange rule under the wordmark
    p.setPen(QPen(_GOLD, 2))
    p.drawLine(int(_W / 2 - 22), 222, int(_W / 2 + 22), 222)

    # footer stamp
    ff = QFont("monospace")
    ff.setStyleHint(QFont.StyleHint.Monospace)
    ff.setPointSizeF(8.5)
    ff.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 112)
    p.setFont(ff)
    p.setPen(_MUTED)
    p.drawText(QRectF(0, _H - 40, _W, 18), Qt.AlignmentFlag.AlignHCenter,
               f"REF. W-CLASSIC-3D  ·  v{version}  ·  MIT")
    p.end()
    return pm


class SplashScreen(QSplashScreen):
    def __init__(self, version: str = "0.17.1"):
        super().__init__(_base_pixmap(version))
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self._status = ""
        self._progress = 0.0

    def message(self, text: str, progress: float | None = None):
        """Update status line (+ optional 0..1 progress) and repaint now."""
        self._status = text
        if progress is not None:
            self._progress = max(0.0, min(1.0, progress))
        self.repaint()
        QApplication.processEvents()

    def drawContents(self, painter: QPainter):
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        sf = QFont()
        sf.setPointSizeF(10.5)
        painter.setFont(sf)
        painter.setPen(_MUTED)
        painter.drawText(QRectF(0, 240, _W, 20),
                         Qt.AlignmentFlag.AlignHCenter, self._status)
        if self._progress > 0:
            y, x0, x1 = _H - 4, 20, _W - 20
            painter.setPen(QPen(QColor(255, 77, 0, 90), 2))
            painter.drawLine(x0, y, x1, y)
            painter.setPen(QPen(_GOLD, 2))
            painter.drawLine(x0, y, int(x0 + (x1 - x0) * self._progress), y)


def mark_pixmap(width: int) -> QPixmap:
    """The Witness W tile as a transparent QPixmap (shared with the welcome
    screen and About)."""
    h = width
    pm = QPixmap(width, h)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(_MARK_SVG)).render(p)
    p.end()
    return pm


def should_show() -> bool:
    """Skip the splash for headless/automation runs."""
    if os.environ.get("SERP3D_NO_SPLASH") == "1":
        return False
    if QApplication.platformName() in ("offscreen", "minimal", "vnc"):
        return False
    return True
