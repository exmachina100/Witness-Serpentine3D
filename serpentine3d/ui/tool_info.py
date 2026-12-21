"""The info card at the foot of the tool column: what you are working on.

It always answers one question, in this order:

1. A command is running: its name and what it is asking for, so the step
   you are on is in the same place as the tools that started it.
2. Something is selected: how many (a big thin numeral), what it is, and
   on which layer; for one object, its name.
3. Nothing: a one-line hint.

Editorial in look: a tracked label, one large thin figure, quiet lines.
"""

from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from . import theme

KINDS = {"curve": "Curve", "surface": "Surface", "solid": "Solid",
         "point": "Point", "compound": "Group", "mesh": "Mesh",
         "pointcloud": "Point cloud", "hatch": "Hatch", "picture": "Picture"}


def describe(window, selection: bool = True) -> tuple[str, str, str]:
    """(label, figure, detail) for the card, from the window's state.

    With `selection` False the card leaves the selection to someone else
    (the stage shows it on the view) and says only what a tool needs.
    """
    line = getattr(window, "command_line", None)
    prompt = line.prompt_label.text().strip() if line is not None else ""
    active = getattr(getattr(window, "processor", None), "active", None)
    if active is not None:
        name = getattr(active, "label", "") or getattr(active, "name", "Tool")
        return ("Tool", str(name), prompt)
    objects = (window.selection.objects()
               if selection and hasattr(window, "selection") else [])
    if objects:
        kinds = sorted({KINDS.get(o.kind, o.kind.capitalize()) for o in objects})
        if len(objects) == 1:
            obj = objects[0]
            try:
                layer = window.scene.layers.get(obj.layer_id)
            except Exception:  # noqa: BLE001 - a missing layer: say nothing
                layer = None
            where = getattr(layer, "name", "") if layer is not None else ""
            return ("Selected", obj.name or kinds[0],
                    " · ".join(p for p in (kinds[0], where) if p))
        return ("Selected", f"{len(objects):02d}", " · ".join(kinds))
    return ("Ready", "—", "Pick a tool above, or type a command below.")


class ToolInfo(QFrame):
    """The card. Refreshes on selection changes and as prompts change."""

    def __init__(self, window, parent=None, *, selection: bool = True):
        super().__init__(parent)
        self.window = window
        self.selection_shown = selection
        self.setObjectName("toolInfo")
        t = theme.tok
        self.setStyleSheet(
            f"#toolInfo {{ background: {t('sf2')}; border: 1px solid {t('bd')};"
            " border-radius: 14px; }"
            "#toolInfo QLabel { background: transparent; }"
            # Sizes here, not in QFont: the app's style sheet sets a size on
            # every widget, and a style sheet wins over a font set in code.
            f"#toolInfo QLabel#infoLabel {{ color: {t('tx3')}; font-size: 10px; }}"
            f"#toolInfo QLabel#infoFigure {{ color: {t('tx')}; font-size: 30px;"
            " font-weight: 200; }"
            f"#toolInfo QLabel#infoDetail {{ color: {t('tx2')}; font-size: 12px; }}")
        box = QVBoxLayout(self)
        box.setContentsMargins(14, 12, 14, 14)
        box.setSpacing(4)
        self.label = QLabel()
        self.label.setObjectName("infoLabel")
        self.label.setFont(theme.label_font(self.label.font(), 7.5))
        self.figure = QLabel()
        self.figure.setObjectName("infoFigure")
        big = QFont(self.figure.font())
        big.setPointSizeF(20)
        big.setWeight(QFont.Weight.ExtraLight)
        self.figure.setFont(big)
        self.detail = QLabel()
        self.detail.setObjectName("infoDetail")
        self.detail.setWordWrap(True)
        for w in (self.label, self.figure, self.detail):
            box.addWidget(w)
        self.refresh()
        selection = getattr(window, "selection", None)
        if selection is not None and hasattr(selection, "add_listener"):
            selection.add_listener(self.refresh)
        self._timer = QTimer(self)
        self._timer.setInterval(300)
        self._timer.timeout.connect(self.refresh)
        self._timer.start()

    def refresh(self, *_args) -> None:
        try:
            label, figure, detail = describe(self.window,
                                             self.selection_shown)
        except Exception:  # noqa: BLE001 - a card must never break the app
            return
        if self.label.text() != label:
            self.label.setText(label)
        if self.figure.text() != figure:
            self.figure.setText(figure)
        if self.detail.text() != detail:
            self.detail.setText(detail)
