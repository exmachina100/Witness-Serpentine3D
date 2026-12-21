"""The history strip: your steps as a timeline under the view (Cinema look).

One hairline runs across; each step you took is a dot on it with its name
under it, the newest on the right. The step you are at is the accent dot;
steps you undid sit after it, hollow. Click any dot to go back (or forward)
to it: the strip runs Undo or Redo that many times, through the same
commands the keyboard uses, so nothing about undo changes.

It reads the History's own lists, so it needs no hook in the model; a light
timer notices new steps.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from . import theme

SHOWN = 12            # the last this many steps; older ones fold into "…"
HEIGHT = 58


def _pretty(label: str) -> str:
    text = (label or "Step").strip()
    return text[:1].upper() + text[1:]


class HistoryStrip(QWidget):
    """The timeline. `window` supplies .history and .run_command."""

    # Laid on the view (the stage): no panel behind it, the view shows through.
    floating = False

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.setObjectName("historyStrip")
        self.setFixedHeight(HEIGHT)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("History: click a step to go back to it")
        self.setAccessibleName("History")
        self._hover = -1
        self._seen = None
        self._timer = QTimer(self)
        self._timer.setInterval(400)
        self._timer.timeout.connect(self._poll)
        self._timer.start()

    # -- the model ---------------------------------------------------------
    def steps(self) -> tuple[list[str], int]:
        """(labels, index of the current step) of what the strip shows.

        Done steps run oldest to newest and end at the current one; undone
        steps follow. The index is -1 when nothing has been done yet.
        """
        history = self.window.history
        done = [label for label, _snap in history._undo]
        undone = [label for label, _snap in reversed(history._redo)]
        current = len(done) - 1
        start = max(0, len(done) - SHOWN + min(len(undone), SHOWN // 3))
        shown = done[start:] + undone[: SHOWN - (len(done) - start)]
        return [_pretty(s) for s in shown], current - start

    def go_to(self, index: int) -> None:
        """Undo or redo until step `index` (in steps()) is the current one."""
        _labels, current = self.steps()
        delta = index - current
        command = "redo" if delta > 0 else "undo"
        for _ in range(abs(delta)):
            self.window.run_command(command)
        self.update()

    def _poll(self) -> None:
        history = self.window.history
        seen = (len(history._undo), len(history._redo))
        if seen != self._seen:
            self._seen = seen
            self.update()

    # -- drawing -----------------------------------------------------------
    def sizeHint(self) -> QSize:
        return QSize(600, HEIGHT)

    def _positions(self, count: int) -> list[float]:
        left, right = 110.0, self.width() - 24.0
        if count <= 1:
            return [left + 20.0] * count
        step = (right - left) / (count - 1)
        return [left + i * step for i in range(count)]

    def _index_at(self, x: float) -> int:
        labels, _current = self.steps()
        best, best_d = -1, 28.0
        for i, px in enumerate(self._positions(len(labels))):
            if abs(px - x) < best_d:
                best, best_d = i, abs(px - x)
        return best

    def paintEvent(self, _event):
        t = theme.tok
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.floating:
            p.fillRect(self.rect(), QColor(t("sf")))
            p.setPen(QPen(QColor(t("bd")), 1))
            p.drawLine(0, 0, self.width(), 0)

        label_font = theme.label_font(QFont(self.font()), 7.5)
        p.setFont(label_font)
        p.setPen(QColor(t("tx3")))
        p.drawText(QRectF(16, 0, 90, 26), Qt.AlignmentFlag.AlignVCenter,
                   "History")

        labels, current = self.steps()
        y = 22.0
        xs = self._positions(len(labels))
        if xs:
            p.setPen(QPen(QColor(t("bd2")), 1))
            p.drawLine(QPointF(xs[0], y), QPointF(xs[-1], y))
            if current >= 0:
                p.setPen(QPen(QColor(t("acc")), 1.2))
                p.drawLine(QPointF(xs[0], y), QPointF(xs[current], y))
        else:
            p.setPen(QColor(t("tx3")))
            p.drawText(QRectF(110, 0, 400, 44), Qt.AlignmentFlag.AlignVCenter,
                       "Your steps show here as you model.")

        name_font = QFont(self.font())
        name_font.setPointSizeF(8.5)
        p.setFont(name_font)
        for i, (x, name) in enumerate(zip(xs, labels)):
            done, now = i <= current, i == current
            r = 5.0 if now else 3.5
            if now:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(t("acc")))
            elif done:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(t("tx")))
            else:
                p.setPen(QPen(QColor(t("tx3")), 1))
                p.setBrush(QColor(t("sf")))
            if i == self._hover and not now:
                r += 1.0
            p.drawEllipse(QPointF(x, y), r, r)
            ink = t("acc_text") if now else (t("tx") if done else t("tx3"))
            p.setPen(QColor(ink))
            p.drawText(QRectF(x - 60, y + 9, 120, 18),
                       Qt.AlignmentFlag.AlignHCenter, name)
        p.end()

    # -- input -------------------------------------------------------------
    def mouseMoveEvent(self, event):
        hover = self._index_at(event.position().x())
        if hover != self._hover:
            self._hover = hover
            self.update()

    def leaveEvent(self, _event):
        self._hover = -1
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            index = self._index_at(event.position().x())
            if index >= 0:
                self.go_to(index)
