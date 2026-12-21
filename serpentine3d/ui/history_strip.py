"""The history strip: your steps as a timeline under the view (Cinema look).

One hairline runs across; each step you took is a dot on it with its name
under it, the newest on the right. The steps stand a fixed distance apart,
so names never run into each other: as many as fit are on the line (the
current step kept in view), and the mouse wheel scrolls back and forth
through the rest. A count at either end says how many are out of sight. The step you are at is the accent dot;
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

PITCH = 84.0          # the distance between two steps: room for a name
LEFT, RIGHT = 110.0, 34.0   # margins: the "History" label; the count at the end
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
        self.setToolTip("Click a step to go to it. Scroll for more.")
        self.setAccessibleName("History")
        self._hover = -1
        self._seen = None
        self._first = 0       # the first step on the line (scrolled)
        self._follow = True   # keep the current step in view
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
        return [_pretty(s) for s in done + undone], len(done) - 1

    # -- the window on the steps ------------------------------------------
    def capacity(self) -> int:
        """How many steps fit on the line at this width."""
        span = self.width() - LEFT - RIGHT
        return max(2, int(span // PITCH) + 1)

    def visible(self) -> range:
        """The indices (in steps()) on the line now."""
        labels, current = self.steps()
        cap = self.capacity()
        top = max(0, len(labels) - cap)
        if self._follow:
            # The current step near the right end, one undone step after it
            # when there is one, so redo is in reach.
            after = 1 if current + 1 < len(labels) else 0
            self._first = current + 1 + after - cap
        self._first = max(0, min(self._first, top))
        return range(self._first, min(len(labels), self._first + cap))

    def scroll_by(self, steps: int) -> None:
        """Move the window `steps` toward newer (+) or older (-) steps."""
        self.visible()
        self._first += steps
        self._follow = False
        shown = self.visible()
        # Back on the current step's own window: follow it again.
        _labels, current = self.steps()
        if current in shown and shown.stop >= min(len(_labels), current + 2):
            self._follow = True
        self.update()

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
            self._follow = True       # a new step, an undo: show it
            self.update()

    # -- drawing -----------------------------------------------------------
    def sizeHint(self) -> QSize:
        return QSize(600, HEIGHT)

    def _positions(self, count: int) -> list[float]:
        """x of each of `count` steps on the line, a pitch apart, from the
        left, by the "History" label."""
        return [LEFT + i * PITCH for i in range(count)]

    def _index_at(self, x: float) -> int:
        """The step (index in steps()) under x, or -1."""
        shown = self.visible()
        best, best_d = -1, min(28.0, PITCH / 2)
        for i, px in zip(shown, self._positions(len(shown))):
            if abs(px - x) < best_d:
                best, best_d = i, abs(px - x)
        return best

    def _hidden(self) -> tuple[int, int]:
        """How many steps are out of sight before and after the line."""
        labels, _current = self.steps()
        shown = self.visible()
        return shown.start, len(labels) - shown.stop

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

        all_labels, all_current = self.steps()
        shown = self.visible()
        labels = all_labels[shown.start:shown.stop]
        current = all_current - shown.start
        before, after = self._hidden()
        y = 22.0
        xs = self._positions(len(labels))
        if xs:
            # The line runs on past the ends when there is more that way.
            x0 = xs[0] - (PITCH / 2 if before else 0)
            x1 = xs[-1] + (PITCH / 3 if after else 0)
            p.setPen(QPen(QColor(t("bd2")), 1))
            p.drawLine(QPointF(x0, y), QPointF(x1, y))
            if all_current >= 0:
                end = xs[max(-1, min(current, len(xs) - 1))] if current >= 0 \
                    else x0
                p.setPen(QPen(QColor(t("acc")), 1.2))
                p.drawLine(QPointF(x0 if before else xs[0], y), QPointF(end, y))
            count_font = QFont(self.font())
            count_font.setPointSizeF(7.5)
            p.setFont(count_font)
            p.setPen(QColor(t("tx3")))
            if before:
                p.drawText(QRectF(x0 - 34, y - 8, 30, 16),
                           Qt.AlignmentFlag.AlignRight
                           | Qt.AlignmentFlag.AlignVCenter, f"‹ {before}")
            if after:
                p.drawText(QRectF(x1 + 4, y - 8, 30, 16),
                           Qt.AlignmentFlag.AlignLeft
                           | Qt.AlignmentFlag.AlignVCenter, f"{after} ›")
        else:
            p.setPen(QColor(t("tx3")))
            p.drawText(QRectF(110, 0, 400, 44), Qt.AlignmentFlag.AlignVCenter,
                       "Your steps show here as you model.")

        name_font = QFont(self.font())
        name_font.setPointSizeF(8.5)
        p.setFont(name_font)
        metrics = p.fontMetrics()
        for i, (x, name) in enumerate(zip(xs, labels)):
            name = metrics.elidedText(name, Qt.TextElideMode.ElideRight,
                                      int(PITCH - 8))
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
            if i + shown.start == self._hover and not now:
                r += 1.0
            p.drawEllipse(QPointF(x, y), r, r)
            ink = t("acc_text") if now else (t("tx") if done else t("tx3"))
            p.setPen(QColor(ink))
            p.drawText(QRectF(x - PITCH / 2, y + 9, PITCH, 18),
                       Qt.AlignmentFlag.AlignHCenter, name)
        p.end()

    # -- input -------------------------------------------------------------
    def mouseMoveEvent(self, event):
        hover = self._index_at(event.position().x())
        if hover != self._hover:
            self._hover = hover
            labels, _current = self.steps()
            # The whole name, which the line may have shortened.
            self.setToolTip(labels[hover] if hover >= 0 else
                            "Click a step to go to it. Scroll for more.")
            self.update()

    def leaveEvent(self, _event):
        self._hover = -1
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            x = event.position().x()
            index = self._index_at(x)
            if index >= 0:
                self.go_to(index)
                return
            # The counts at the ends page the line that way.
            before, after = self._hidden()
            xs = self._positions(len(self.visible()))
            if xs and before and x < xs[0]:
                self.scroll_by(-(self.capacity() - 1))
            elif xs and after and x > xs[-1]:
                self.scroll_by(self.capacity() - 1)

    def wheelEvent(self, event):
        """The wheel scrolls through the steps, one notch a step: up (or
        left) goes back to older steps, down (or right) on to newer ones."""
        delta = event.angleDelta()
        amount = -(delta.x() if abs(delta.x()) > abs(delta.y()) else delta.y())
        self._wheel = getattr(self, "_wheel", 0) + amount
        steps = int(self._wheel / 120)
        if steps:
            self._wheel -= steps * 120
            self.scroll_by(steps)
        event.accept()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update()
