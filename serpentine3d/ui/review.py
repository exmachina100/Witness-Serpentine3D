"""Review mode: the Bento cards you judge a model by.

Model mode is for making; Review is for stopping to look. It folds the tool
column and the panels away and shows a column of rounded cards beside the
view instead:

* Selection: how many objects, and the one measure that matters for them
  (volume of solids, else area of surfaces, else length of curves), as a
  large thin figure.
* Analyse: the view's checking modes (Zebra, Curvature, Draft, Shaded).
* Copilot: the accent card, which opens the assistant.
* Layers: each layer with its colour and how many objects it holds.

The top bar's Model | Review switch turns it on and off.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)

from . import theme
from .tool_info import KINDS


def _figure(value: float) -> str:
    """A number for a large thin figure: grouped thousands, few decimals."""
    if abs(value) >= 1000:
        return f"{value:,.0f}"
    if abs(value) >= 10:
        return f"{value:,.1f}"
    return f"{value:.3g}"


POWER = {"Volume": "³", "Area": "²", "Length": ""}


def measure(objects) -> tuple[str, str]:
    """(figure, what it is) for a selection: volume, area or length."""
    from ..core import geometry as g
    solids = [o for o in objects if o.kind in ("solid", "subd")]
    surfaces = [o for o in objects if o.kind in ("surface", "solid", "subd")]
    curves = [o for o in objects if o.kind == "curve"]
    try:
        if solids:
            return _figure(sum(g.volume(o.shape) for o in solids)), "Volume"
        if surfaces:
            return (_figure(sum(g.surface_area(o.shape) for o in surfaces)),
                    "Area")
        if curves:
            return (_figure(sum(g.curve_length(o.shape) for o in curves)),
                    "Length")
    except Exception:  # noqa: BLE001 - a card says less rather than break
        pass
    return "—", "Measure"


class Card(QFrame):
    """One rounded card: a tracked label on top, then its content."""

    def __init__(self, title: str, *, tone: str = "paper", parent=None):
        super().__init__(parent)
        self.setObjectName("reviewCard")
        t = theme.tok
        bg, ink, quiet, line = {
            "paper": (t("sf2"), t("tx"), t("tx3"), t("bd")),
            "accent": (t("acc"), "#17171a", "#17171a", t("acc")),
            "ink": ("#17171a", "#f4f4f5", "#a1a1aa", "#17171a"),
        }[tone]
        self.setStyleSheet(
            f"QFrame#reviewCard {{ background: {bg}; border: 1px solid {line};"
            " border-radius: 20px; }"
            f"QFrame#reviewCard QLabel {{ background: transparent; color: {ink}; }}"
            f"QFrame#reviewCard QLabel#cardTitle {{ color: {quiet};"
            " font-size: 10px; }"
            f"QFrame#reviewCard QLabel#cardFigure {{ font-size: 44px;"
            " font-weight: 200; }"
            f"QFrame#reviewCard QLabel#cardNote {{ color: {quiet}; font-size: 12px; }}"
            f"QFrame#reviewCard QPushButton {{ color: {ink}; background: transparent;"
            f" border: 1px solid {quiet}; border-radius: 14px; padding: 5px 10px; }}"
            f"QFrame#reviewCard QPushButton:hover {{ background: {line}; }}"
            f"QFrame#reviewCard QPushButton:checked {{ background: {ink};"
            f" color: {bg}; border-color: {ink}; }}")
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(20, 16, 20, 18)
        self.box.setSpacing(8)
        head = QLabel(title)
        head.setObjectName("cardTitle")
        head.setFont(theme.label_font(head.font()))
        self.box.addWidget(head)


class ReviewPanel(QScrollArea):
    """The column of cards. `window` is the MainWindow."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.setObjectName("reviewPanel")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        body.setObjectName("reviewBody")
        body.setStyleSheet(f"QWidget#reviewBody {{ background: {theme.tok('bg')}; }}")
        col = QVBoxLayout(body)
        self.body_layout = col
        col.setContentsMargins(12, 12, 12, 12)
        col.setSpacing(12)

        # Selection
        self.selection_card = Card("Selection")
        self.figure = QLabel("—")
        self.figure.setObjectName("cardFigure")
        self.note = QLabel("Select objects to see their measure.")
        self.note.setObjectName("cardNote")
        self.note.setWordWrap(True)
        self.selection_card.box.addWidget(self.figure)
        self.selection_card.box.addWidget(self.note)
        col.addWidget(self.selection_card)

        # Analyse
        self.analyse_card = Card("Analyse")
        row = QHBoxLayout()
        row.setSpacing(6)
        self.mode_buttons = {}
        for text, mode in (("Shaded", "shaded"), ("Zebra", "zebra"),
                           ("Curvature", "curvature"), ("Draft", "draft")):
            b = QPushButton(text)
            b.setCheckable(True)
            b.clicked.connect(lambda _=False, m=mode: self.show_mode(m))
            row.addWidget(b)
            self.mode_buttons[mode] = b
        row.addStretch(1)
        self.analyse_card.box.addLayout(row)
        hint = QLabel("Highlights and curvature on the active view.")
        hint.setObjectName("cardNote")
        self.analyse_card.box.addWidget(hint)
        col.addWidget(self.analyse_card)

        # Copilot
        self.copilot_card = Card("Copilot", tone="accent")
        ask = QLabel("Ask Copilot to look the model over: continuity, "
                     "gaps, what to fix next.")
        ask.setWordWrap(True)
        ask.setStyleSheet("font-size: 16px; font-weight: 300;")
        self.copilot_card.box.addWidget(ask)
        open_btn = QPushButton("Ask Copilot")
        open_btn.clicked.connect(self._ask)
        self.copilot_card.box.addWidget(open_btn, 0, Qt.AlignmentFlag.AlignLeft)
        col.addWidget(self.copilot_card)

        # Layers
        self.layers_card = Card("Layers")
        self.layer_rows = QVBoxLayout()
        self.layer_rows.setSpacing(2)
        self.layers_card.box.addLayout(self.layer_rows)
        col.addWidget(self.layers_card)
        col.addStretch(1)
        self.setWidget(body)

        selection = getattr(window, "selection", None)
        if selection is not None and hasattr(selection, "add_listener"):
            selection.add_listener(self.refresh)
        self._timer = QTimer(self)
        self._timer.setInterval(800)
        self._timer.timeout.connect(self.refresh)
        self.refresh()

    # -- content -----------------------------------------------------------
    def refresh(self, *_args) -> None:
        if not self.isVisible() and self._timer.isActive():
            pass
        try:
            objects = self.window.selection.objects()
        except Exception:  # noqa: BLE001
            objects = []
        if objects:
            figure, what = measure(objects)
            kinds = sorted({KINDS.get(o.kind, o.kind.capitalize())
                            for o in objects})
            units = getattr(self.window.scene, "units", "")
            self.figure.setText(figure)
            unit = f"{units}{POWER.get(what, '')}" if units else ""
            self.note.setText(" · ".join(p for p in (
                f"{what} {unit}".strip(), f"{len(objects)} selected",
                ", ".join(kinds)) if p))
        else:
            self.figure.setText("—")
            self.note.setText("Select objects to see their measure.")
        view = getattr(self.window, "active_viewport", None)
        current = getattr(view, "display_mode", None)
        for mode, b in self.mode_buttons.items():
            b.setChecked(mode == current)
        self._refresh_layers()

    def _refresh_layers(self) -> None:
        while self.layer_rows.count():
            item = self.layer_rows.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        try:
            layers = self.window.scene.layers.all()
            objects = self.window.scene.all()
        except Exception:  # noqa: BLE001
            return
        for layer in layers[:6]:
            count = sum(1 for o in objects if o.layer_id == layer.id)
            r, g, b = (int(c * 255) for c in layer.color[:3])
            row = QLabel(f"<span style='color: rgb({r},{g},{b})'>●</span>"
                         f"&nbsp;&nbsp;{layer.name}"
                         f"<span style='color:{theme.tok('tx3')}'>"
                         f"&nbsp;&nbsp;·&nbsp;{count}</span>")
            row.setTextFormat(Qt.TextFormat.RichText)
            self.layer_rows.addWidget(row)

    def show_mode(self, mode: str) -> None:
        view = self.window.active_viewport
        if view is not None:
            view.set_display_mode(mode)
        self.refresh()

    def _ask(self) -> None:
        workspace = getattr(self.window, "command_workspace", None)
        if workspace is not None:
            workspace.show_assistant()

    def showEvent(self, event):
        super().showEvent(event)
        self._timer.start()
        self.refresh()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._timer.stop()
