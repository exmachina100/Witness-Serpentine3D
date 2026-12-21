"""Quiet states with a little motion: the Witness way of showing hover and on.

A tool button never fills. When the pointer comes onto one, a faint tint
fades in behind its icon (and the style sheet darkens the ink); when it
leaves, the tint fades out. A button that is on keeps a light accent tint.
Only colour and opacity move, over 140 ms; nothing slides or bounces.

One event filter on the application does this for every QToolButton, so no
widget needs changing. Settings > Display > Interface motion off makes the
changes instant, and also turns off Qt's menu and tooltip fades.
"""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QEvent, QObject, QRectF, QVariantAnimation
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QApplication, QToolButton

from . import theme

FADE_MS = 140
HOVER_ALPHA = 0.05      # of the ink colour, at full hover
ON_ALPHA = 0.08         # of the accent, for a button that is on


def motion_enabled() -> bool:
    """Settings > Display > Interface motion (on unless switched off)."""
    try:
        from ..utils.config import Config
        return bool(Config().get("display", "motion", default=True))
    except Exception:  # noqa: BLE001 - motion must never stop the app
        return True


class QuietTint(QObject):
    """Paints the fading hover tint and the on tint behind tool buttons."""

    def __init__(self, parent=None, *, animate: bool = True):
        super().__init__(parent)
        self.animate = animate
        self._level: dict[int, float] = {}
        self._anims: dict[int, QVariantAnimation] = {}

    # -- state ------------------------------------------------------------
    def level(self, button) -> float:
        return self._level.get(id(button), 0.0)

    def _fade(self, button, target: float) -> None:
        key = id(button)
        old = self._anims.pop(key, None)
        if old is not None:
            try:
                old.stop()
            except RuntimeError:
                pass
        if not self.animate:
            self._level[key] = target
            button.update()
            return
        anim = QVariantAnimation(self)
        anim.setDuration(FADE_MS)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.setStartValue(self.level(button))
        anim.setEndValue(target)

        def step(value, b=button, k=key):
            self._level[k] = float(value)
            b.update()

        anim.valueChanged.connect(step)
        anim.finished.connect(lambda k=key: self._anims.pop(k, None))
        if not button.property("_quietTintWatched"):
            button.setProperty("_quietTintWatched", True)
            button.destroyed.connect(lambda *_a, k=key: self._forget(k))
        self._anims[key] = anim
        anim.start()

    def _forget(self, key: int) -> None:
        anim = self._anims.pop(key, None)
        if anim is not None:
            try:
                anim.stop()
            except RuntimeError:
                pass        # already gone with its owner
        self._level.pop(key, None)

    # -- events -----------------------------------------------------------
    def eventFilter(self, obj, event):
        kind = event.type()
        if kind not in (QEvent.Type.Enter, QEvent.Type.Leave,
                        QEvent.Type.Paint):
            return False
        if not isinstance(obj, QToolButton) or obj.property("framed"):
            return False
        if kind == QEvent.Type.Enter:
            if obj.isEnabled():
                self._fade(obj, 1.0)
        elif kind == QEvent.Type.Leave:
            self._fade(obj, 0.0)
        else:
            self._paint(obj)
        return False         # the button still paints its own icon on top

    def _paint(self, button) -> None:
        if button.icon().isNull():
            return          # a text button: no background at all, ink only
        hover = self.level(button)
        on = button.isCheckable() and button.isChecked()
        if hover <= 0.001 and not on:
            return
        if on:
            color = QColor(theme.tok("acc"))
            color.setAlphaF(ON_ALPHA + 0.03 * hover)
        else:
            color = QColor(theme.tok("tx"))
            color.setAlphaF(HOVER_ALPHA * hover)
        painter = QPainter(button)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(0, 0, 0, 0))
        painter.setBrush(color)
        rect = QRectF(button.rect()).adjusted(1, 1, -1, -1)
        painter.drawRoundedRect(rect, 8, 8)
        painter.end()


_INSTALLED: QuietTint | None = None


def install(app: QApplication | None = None, *, animate: bool | None = None):
    """Put the quiet tint on every tool button of `app`, once."""
    global _INSTALLED
    from PySide6.QtCore import Qt
    app = app or QApplication.instance()
    if app is None:
        return None
    animate = motion_enabled() if animate is None else animate
    if _INSTALLED is None:
        _INSTALLED = QuietTint(app, animate=animate)
        app.installEventFilter(_INSTALLED)
    else:
        _INSTALLED.animate = animate
    for effect in (Qt.UIEffect.UI_FadeMenu, Qt.UIEffect.UI_FadeTooltip,
                   Qt.UIEffect.UI_AnimateCombo):
        QApplication.setEffectEnabled(effect, animate)
    return _INSTALLED
