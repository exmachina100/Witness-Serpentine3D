"""The Witness stage: the whole window is the view, with the controls on it.

This is the layout of the Edge concept, built as its own window rather than
the old toolbars and docks in new colours:

- The view fills everything to the left of one column. Nothing frames it.
- On the view, in thin text: the file and the menus (as icons) at the top
  left, the views (Top, Front, Right, 3D, Split) at the top centre, the
  display modes at the top right; the selection as one large thin figure at
  the bottom left, the command line as a hairline at the bottom centre, and
  Grid, Snap and Ortho at the bottom right. The history strip sits just
  above the command line.
- The column on the right (MoI's place for tools) holds, from the top: the
  Model / Review switch, the tool families with the tools of the open one,
  the panels (Properties, Layers) folded to one line each until opened, and
  at the foot, always, the card for what you are working on.
- Review swaps the column for the Bento cards (ui/review.py).
- The console (history, script, Copilot) is a drawer under the view, shut
  until asked for.

The features are the app's own widgets, moved here: nothing is copied, so
every command, panel and shortcut works as before.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
    QSizePolicy, QStackedWidget, QToolButton, QVBoxLayout, QWidget)

from . import theme

SIDE_WIDTH = 296
EDGE = 26                 # the view's margin for the controls laid on it
BAND_TOP = 50             # Split: the band above the panes for the controls
BAND_BOTTOM = 104         # and the one below them
DRAWER_MAX = 960          # the drawer's panes read at this width at most
COMPOSER_MAX = 620        # Command / Ask AI: about the command line's width
REVIEW_WIDTH = 392        # Review's cards want more room than the tools

# The view toolbar: projection | the six sides | layout | zoom extents.
VIEW_GROUPS = [
    [("perspective", "Perspective", "perspective", "pick"),
     ("isometric", "Isometric", "isometric", "pick")],
    [("top", "Top", "top", "pick"), ("bottom", "Bottom", "bottom", "pick"),
     ("front", "Front", "front", "pick"), ("back", "Back", "back", "pick"),
     ("right", "Right", "right", "pick"), ("left", "Left", "left", "pick")],
    [("single", "Single viewport", "single", "do"),
     ("four", "Four viewports", "four", "do"),
     ("maximize", "Maximize viewport", "maximize", "switch")],
    [("zoomextents", "Zoom extents", "zoomextents", "do")],
]
# The display toolbar: basic | analysis | presentation.
DISPLAY_GROUPS = [
    [("shaded", "Shaded", "shaded", "pick"),
     ("wireframe", "Wireframe", "wireframe", "pick"),
     ("ghosted", "Ghosted", "ghosted", "pick")],
    [("zebra", "Zebra", "zebra", "pick"),
     ("curvature", "Curvature", "curvature", "pick"),
     ("draft", "Draft", "draft", "pick")],
    [("technical", "Technical", "technical", "pick"),
     ("rendered", "Rendered", "rendered", "pick"),
     ("raytraced", "Raytraced", "raytraced", "pick"),
     ("anaglyph", "Anaglyph stereo", "anaglyph", "switch")],
]
TOOL_GROUPS = [
    [("Line", "line"), ("Polyline", "polyline"), ("Curve", "curve"),
     ("Circle", "circle"), ("Arc", "arc"), ("Rectangle", "rectangle"),
     ("Polygon", "polygon")],
    [("Extrude", "extrude"), ("Revolve", "revolve"), ("Loft", "loft"),
     ("Planar surface", "planarsrf"), ("Sweep 1 rail", "sweep1"),
     ("Sweep 2 rails", "sweep2")],
    [("Box", "box"), ("Sphere", "sphere"), ("Cylinder", "cylinder"),
     ("Torus", "torus")],
    [("Move", "move"), ("Copy", "copy"), ("Rotate", "rotate"),
     ("Scale", "scale"), ("Mirror", "mirror")],
    [("Boolean union", "booleanunion"),
     ("Boolean difference", "booleandifference"),
     ("Boolean intersection", "booleanintersection")],
    [("Trim", "trim"), ("Split", "split"), ("Offset", "offset"),
     ("Fillet", "fillet"), ("Chamfer", "chamfer")],
    [("Join", "join"), ("Explode", "explode"), ("Control points", "pointson"),
     ("Delete", "delete")],
]
TOOL_FAMILIES = ["Curves", "Surfaces", "Solids", "Transform", "Boolean",
                 "Edit", "Structure"]


def _tint(color: str, alpha: int) -> str:
    """`color` at `alpha` (0-255), for a style sheet."""
    from PySide6.QtGui import QColor
    c = QColor(color)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha})"


def _qss() -> str:
    t = theme.tok
    return (
        "#stage { background: transparent; }"
        f"#stageCanvas {{ background: {t('sf')}; }}"
        "#stageOverlay { background: transparent; }"
        "#stageOverlay QLabel { background: transparent; }"
        "#stagePrompt, #stagePrompt QLabel { background: transparent; }"
        # Text tabs: no background, ever; a colour change and a hairline.
        f"QPushButton#stageTab {{ color: {t('tx3')}; background: transparent;"
        " border: none; border-bottom: 1px solid transparent;"
        " padding: 5px 1px; margin: 0 20px 0 0; border-radius: 0; }"
        f"QPushButton#stageTab:hover {{ color: {t('tx')}; }}"
        f"QPushButton#stageTab:checked {{ color: {t('acc_text')};"
        f" border-bottom-color: {t('acc')}; }}"
        f"QPushButton#stageTab:disabled {{ color: {t('tx3')}; }}"
        f"QLabel#stageFile {{ color: {t('tx')}; font-size: 13px; }}"
        f"QLabel#stageQuiet {{ color: {t('tx3')}; }}"
        "QToolButton#stageCall { background: transparent; border: none; }"
        f"QToolButton#stageCall:hover {{ background: {_tint(t('tx'), 14)}; }}"
        f"QToolButton#stageCall:checked {{ background: {_tint(t('acc'), 26)}; }}"
        f"QLabel#stageEarlier {{ color: {_tint(t('tx3'), 140)};"
        " font-size: 11px; }"
        f"QLabel#stageFigure {{ color: {t('tx')}; font-size: 76px;"
        " font-weight: 200; }"
        f"QLabel#stageDetail {{ color: {t('tx')}; font-size: 13px; }}"
        # Icon-only toolbar buttons: a tint on hover, the accent's tint on.
        "QToolButton#stageIcon { border: none; border-radius: 6px;"
        " background: transparent; padding: 0; }"
        f"QToolButton#stageIcon:hover {{ background: {_tint(t('tx'), 12)}; }}"
        f"QToolButton#stageIcon:checked {{ background: {_tint(t('acc'), 18)}; }}"
        f"QLabel#stageAsk {{ color: {t('tx2')}; font-size: 12px; }}"
        # The command line: a hairline, the prompt in the accent.
        "#stageCommand { background: transparent;"
        f" border: none; border-bottom: 1px solid {t('bd2')}; }}"
        "#stageCommand QLineEdit { background: transparent; border: none;"
        " padding: 3px 0; }"
        f"#stageCommand QLabel#commandPrompt {{ color: {t('acc_text')}; }}"
        # The column.
        f"#stageSide {{ background: {t('sf')}; border: none;"
        f" border-left: 1px solid {t('bd')}; }}"
        "#stageSide QScrollArea { background: transparent; border: none; }"
        "#stageSide QScrollArea > QWidget > QWidget { background: transparent; }"
        f"QPushButton#stageSection {{ color: {t('tx2')}; background: transparent;"
        " border: none; text-align: left; padding: 9px 0; font-size: 14px;"
        " font-weight: 300; }"
        f"QPushButton#stageSection:hover {{ color: {t('tx')}; }}"
        f"QPushButton#stageSection:checked {{ color: {t('acc_text')}; }}"
        f"QFrame#stageSep {{ background: {t('bd2')}; border: none; }}"
        f"QFrame#stageRule {{ background: {t('bd')}; border: none;"
        " max-height: 1px; min-height: 1px; }"
        # The card at the foot: editorial, a rule above it and no box.
        f"#stageSide #toolInfo {{ background: transparent; border: none;"
        " border-radius: 0; }")


def _tab(text: str, checkable: bool = True) -> QPushButton:
    tab = QPushButton(text)
    tab.setObjectName("stageTab")
    tab.setCheckable(checkable)
    tab.setFlat(True)
    tab.setCursor(Qt.CursorShape.PointingHandCursor)
    tab.setFont(theme.label_font(tab.font(), 7.5))
    tab.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    return tab


def _rule() -> QFrame:
    rule = QFrame()
    rule.setObjectName("stageRule")
    return rule


class _Overlay(QWidget):
    """A row of controls laid on the view: no background of its own."""

    def __init__(self, parent, spacing: int = 0):
        super().__init__(parent)
        self.setObjectName("stageOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(spacing)

    def fit(self) -> None:
        self.resize(self.sizeHint())


class IconBar(_Overlay):
    """Icon-only buttons in groups split by hairlines; the name on hover.

    `groups` is a list of lists of (key, label, icon name, kind), where
    kind is "pick" (one of an exclusive set, ticked), "switch" (on or off
    on its own) or "do" (a plain button). `on_pick(key)` runs for each.
    """

    def __init__(self, parent, groups, on_pick, vertical=False):
        super().__init__(parent)
        from PySide6.QtWidgets import QBoxLayout
        if vertical:
            self.row.setDirection(QBoxLayout.Direction.TopToBottom)
        self.row.setSpacing(2)
        self.vertical = vertical
        self.buttons: dict[str, QToolButton] = {}
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        from . import stage_icons
        for index, items in enumerate(groups):
            if index:
                rule = QFrame(self)
                rule.setObjectName("stageSep")
                if vertical:
                    rule.setFixedSize(16, 1)
                    self.row.addSpacing(5)
                    self.row.addWidget(rule, 0, Qt.AlignmentFlag.AlignHCenter)
                    self.row.addSpacing(5)
                else:
                    rule.setFixedSize(1, 16)
                    self.row.addSpacing(5)
                    self.row.addWidget(rule, 0, Qt.AlignmentFlag.AlignVCenter)
                    self.row.addSpacing(5)
            for key, label, icon_name, kind in items:
                button = QToolButton(self)
                button.setObjectName("stageIcon")
                button.setIcon(stage_icons.icon(icon_name))
                button.setIconSize(QSize(18, 18))
                button.setFixedSize(30, 30)
                button.setAutoRaise(True)
                button.setToolTip(label)
                button.setAccessibleName(label)
                button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setCheckable(kind in ("pick", "switch"))
                if kind == "pick":
                    self.group.addButton(button)
                button.clicked.connect(lambda _=False, k=key: on_pick(k))
                self.row.addWidget(button)
                self.buttons[key] = button

    def check(self, key: str | None) -> None:
        """Tick `key` in the exclusive set; None ticks none of it."""
        button = self.buttons.get(key) if key else None
        if button is not None and button.isCheckable():
            if not button.isChecked():
                button.setChecked(True)
            return
        checked = self.group.checkedButton()
        if checked is not None:
            self.group.setExclusive(False)
            checked.setChecked(False)
            self.group.setExclusive(True)

    def set_on(self, key: str, on: bool) -> None:
        """A switch's state (Maximize, Anaglyph)."""
        button = self.buttons.get(key)
        if button is not None and button.isChecked() != on:
            button.setChecked(on)


EARLIER_LINES = 2          # earlier news kept above the latest
EARLIER_SECONDS = 12.0     # and for how long


class PromptLine(_Overlay):
    """Stands on the command line and grows upward, the most relevant line
    nearest what you type: at the foot what the running command asks (its
    options and answers as plain links), above it the latest news, above
    that, fainter, the news before it."""

    def __init__(self, window, parent):
        super().__init__(parent, spacing=0)
        self.setObjectName("stagePrompt")
        self.window = window
        col = QVBoxLayout()
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(2)
        self.earlier = QLabel("")
        self.earlier.setObjectName("stageEarlier")
        self.earlier.setTextFormat(Qt.TextFormat.PlainText)
        self.news = QLabel("")
        self.news.setObjectName("stageQuiet")
        self.ask = QLabel("")
        self.ask.setObjectName("stageAsk")
        self.ask.setTextFormat(Qt.TextFormat.RichText)
        self.ask.setWordWrap(True)          # long options wrap upward
        self.ask.setTextInteractionFlags(
            Qt.TextInteractionFlag.LinksAccessibleByMouse)
        self.ask.linkActivated.connect(self._link)
        for label in (self.earlier, self.news, self.ask):
            label.setAlignment(Qt.AlignmentFlag.AlignLeft
                               | Qt.AlignmentFlag.AlignBottom)
            col.addWidget(label)
        self.row.addLayout(col, 1)
        self._past: list[tuple[str, float]] = []
        self._key = None

    def text_for(self, view) -> str:
        """The question as rich text; '' when nothing runs."""
        if view is None:
            return ""
        from html import escape
        t = theme.tok
        accent, quiet, ink = t("acc_text"), t("tx3"), t("tx2")
        parts = [f'<span style="color:{accent}">{escape(view.title)}</span>']
        prompt = view.prompt
        if view.picked:
            prompt += f" · {view.picked} picked"
        if prompt:
            parts.append(f'<span style="color:{quiet}">·</span> '
                         f'<span style="color:{accent}">{escape(prompt)}</span>')
        for name, value in view.options:
            parts.append(
                f'<a href="opt:{escape(name)}" style="color:{ink};'
                f'text-decoration:none">{escape(name)} '
                f'<span style="color:{accent}">{escape(str(value))}</span></a>')
        for word in view.answers:
            parts.append(f'<a href="ans:{escape(word)}" style="color:{ink};'
                         f'text-decoration:underline">{escape(word)}</a>')
        return "&nbsp;&nbsp;".join(parts)

    def refresh(self) -> bool:
        """Show the running command's question; True when it changed."""
        from . import capsule_model as cm
        try:
            view = cm.running_from(self.window.processor)
        except Exception:  # noqa: BLE001 - a prompt must never break the app
            view = None
        import time
        now = time.monotonic()
        self._past = [(m, t) for m, t in self._past
                      if now - t < EARLIER_SECONDS][:EARLIER_LINES]
        earlier = "\n".join(m for m, _t in reversed(self._past))
        key = (view, self.news.text(), earlier)
        if key == self._key:
            return False
        self._key = key
        self.ask.setText(self.text_for(view))
        self.earlier.setText(earlier)
        for label in (self.earlier, self.news, self.ask):
            label.setVisible(bool(label.text()))
        self.setVisible(bool(self.ask.text() or self.news.text() or earlier))
        return True

    def say(self, message: str) -> None:
        """The latest news goes nearest the command line; what it replaces
        moves up a line and fades out after a while."""
        import time
        old = self.news.text()
        if old and old != message:
            self._past.insert(0, (old, time.monotonic()))
            del self._past[EARLIER_LINES:]
        self.news.setText(message)
        self.refresh()

    def _link(self, href: str) -> None:
        kind, _, value = href.partition(":")
        if kind == "opt":
            self.window._on_option_chip(value)
        elif kind == "ans":
            self.window._on_keyword_chip(value)
        self.window.command_line.focus()


class SelectionFigure(_Overlay):
    """Bottom left: how many are selected, as one large thin figure."""

    def __init__(self, window, parent):
        super().__init__(parent, spacing=16)
        self.window = window
        self.figure = QLabel()
        self.figure.setObjectName("stageFigure")
        font = QFont(self.figure.font())
        font.setWeight(QFont.Weight.ExtraLight)
        self.figure.setFont(font)
        words = QVBoxLayout()
        words.setSpacing(1)
        words.setContentsMargins(0, 0, 0, 12)
        self.label = QLabel("Selected")
        self.label.setObjectName("stageQuiet")
        self.label.setFont(theme.label_font(self.label.font(), 7.5))
        self.detail = QLabel()
        self.detail.setObjectName("stageDetail")
        words.addStretch(1)
        words.addWidget(self.label)
        words.addWidget(self.detail)
        self.row.addWidget(self.figure, 0, Qt.AlignmentFlag.AlignBottom)
        self.row.addLayout(words)
        self._key = None
        self.refresh()

    def text(self) -> tuple[str, str]:
        """(figure, detail) for the selection; ("", "") for none."""
        from .review import measure, POWER
        from .tool_info import KINDS
        objects = self.window.selection.objects()
        if not objects:
            return "", ""
        kinds = sorted({KINDS.get(o.kind, o.kind.capitalize())
                        for o in objects})
        name = objects[0].name if len(objects) == 1 and objects[0].name else ""
        parts = [p for p in (name, " / ".join(kinds)) if p]
        try:
            value, what = measure(objects)
        except Exception:  # noqa: BLE001 - a figure must never break the app
            value, what = "", ""
        if value and value != "—":
            units = getattr(self.window.scene, "units", "") or ""
            unit = f" {units}{POWER.get(what, '')}" if units else ""
            parts.append(f"{value}{unit}")
        return f"{len(objects):02d}", " · ".join(parts)

    def refresh(self, *_args) -> None:
        try:
            objects = self.window.selection.objects()
        except Exception:  # noqa: BLE001
            return
        key = tuple(id(o) for o in objects)
        if key == self._key:
            return
        self._key = key
        figure, detail = self.text()
        self.figure.setText(figure)
        self.detail.setText(detail)
        self.setVisible(bool(figure))
        self.fit()
        parent = self.parentWidget()
        if isinstance(parent, Stage):
            parent.place()


class CommandBar(_Overlay):
    """Bottom centre: the command line, as a hairline."""

    def __init__(self, window, parent):
        super().__init__(parent)
        self.setObjectName("stageCommand")
        self.setFixedHeight(34)
        self.window = window
        self.hold(window.command_line)

    def hold(self, command_line) -> None:
        self.row.addWidget(command_line, 1)
        command_line.set_bare(True)
        command_line.show()


class SidePanel(QFrame):
    """The column on the right: mode, tools, folded panels, the info card."""

    def __init__(self, window, parent):
        super().__init__(parent)
        self.window = window
        self.setObjectName("stageSide")
        self.setFixedWidth(SIDE_WIDTH)
        box = QVBoxLayout(self)
        box.setContentsMargins(22, 16, 18, 16)
        box.setSpacing(0)

        # Model or Review. The tools are on the rail and in the Library, so
        # the column keeps no tools of its own. Copilot and Console are made
        # here, but the stage stands them by the command line.
        head = QHBoxLayout()
        head.setSpacing(0)
        self.mode_group = QButtonGroup(self)
        self.mode_tabs: dict[str, QPushButton] = {}
        for text, key in (("Model", "model"), ("Review", "review")):
            tab = _tab(text)
            tab.clicked.connect(lambda _=False, k=key: self.window.set_mode(k))
            self.mode_group.addButton(tab)
            self.mode_tabs[key] = tab
            head.addWidget(tab)
        self.mode_tabs["model"].setChecked(True)
        head.addStretch(1)
        from .workspace_icons import workspace_icon
        self.copilot = self._icon_button(
            workspace_icon("assistant", color=theme.tok("acc_text"),
                           active_color=theme.tok("acc")),
            "Copilot", "Copilot")
        self.console = self._icon_button(
            workspace_icon("command", color=theme.tok("tx2"),
                           active_color=theme.tok("acc")),
            "Console", "Console")
        self.console.setCheckable(True)
        box.addLayout(head)
        box.addSpacing(10)

        self.pages = QStackedWidget()
        box.addWidget(self.pages, 1)

        # Model: the panels (Properties, Layers).
        model = QWidget()
        mbox = QVBoxLayout(model)
        mbox.setContentsMargins(0, 0, 0, 0)
        mbox.setSpacing(0)

        # Panels, folded: one line each; one open at a time.
        self.sections: dict[str, tuple[QPushButton, QWidget]] = {}
        self._section_group = QButtonGroup(self)
        self._section_group.setExclusive(False)
        self.section_box = mbox
        self.pages.addWidget(model)
        self.model_page = model

        # The card for what you are working on: always at the foot.
        box.addSpacing(8)
        box.addWidget(_rule())
        foot = QVBoxLayout()
        foot.setContentsMargins(0, 6, 0, 0)
        foot.setSpacing(2)
        from .tool_info import ToolInfo
        self.info = ToolInfo(window, self, selection=False)
        self.info.layout().setContentsMargins(0, 6, 0, 4)
        t = theme.tok
        self.info.setStyleSheet(
            "#toolInfo { background: transparent; border: none; }"
            "#toolInfo QLabel { background: transparent; }"
            f"#toolInfo QLabel#infoLabel {{ color: {t('tx3')}; font-size: 10px; }}"
            f"#toolInfo QLabel#infoFigure {{ color: {t('tx')}; font-size: 22px;"
            " font-weight: 300; }"
            f"#toolInfo QLabel#infoDetail {{ color: {t('tx2')}; font-size: 12px; }}")
        foot.addWidget(self.info)
        actions = QHBoxLayout()
        actions.setSpacing(0)
        self.done = _tab("Done", checkable=False)
        self.cancel = _tab("Cancel", checkable=False)
        self.done.clicked.connect(self._done)
        self.cancel.clicked.connect(self._cancel)
        actions.addWidget(self.done)
        actions.addWidget(self.cancel)
        actions.addStretch(1)
        foot.addLayout(actions)
        box.addLayout(foot)
        self.info.figure.setVisible(False)
        self._timer = QTimer(self)
        self._timer.setInterval(250)
        self._timer.timeout.connect(self._sync_actions)
        self._timer.start()
        self._sync_actions()

    # -- pieces -----------------------------------------------------------
    def _icon_button(self, icon, name, tip) -> QToolButton:
        button = QToolButton(self)
        button.setIcon(icon)
        button.setIconSize(QSize(17, 17))
        button.setFixedSize(30, 30)
        button.setAutoRaise(True)
        button.setToolTip(tip)
        button.setAccessibleName(name)
        return button

    def add_section(self, title: str, body: QWidget) -> None:
        """A panel folded to one line; opening it folds the others."""
        button = QPushButton(title)
        button.setObjectName("stageSection")
        button.setCheckable(True)
        button.setFlat(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda on, t=title: self.open_section(
            t if on else None))
        self._section_group.addButton(button)
        self.section_box.addWidget(button)
        self.section_box.addWidget(body, 1)
        body.hide()
        self.sections[title] = (button, body)

    def finish_sections(self) -> None:
        self.section_box.addStretch(0)
        self._spacer = QWidget()
        self._spacer.setSizePolicy(QSizePolicy.Policy.Preferred,
                                   QSizePolicy.Policy.Expanding)
        self.section_box.addWidget(self._spacer, 1)

    def open_section(self, title: str | None) -> None:
        for name, (button, body) in self.sections.items():
            on = name == title
            button.setChecked(on)
            body.setVisible(on)
        if hasattr(self, "_spacer"):
            self._spacer.setVisible(title is None)

    def open_section_name(self) -> str | None:
        for name, (button, _body) in self.sections.items():
            if button.isChecked():
                return name
        return None

    def set_mode(self, mode: str) -> None:
        self.mode_tabs[mode].setChecked(True)
        self.pages.setCurrentIndex(0 if mode == "model" else 1)
        self.setFixedWidth(SIDE_WIDTH if mode == "model" else REVIEW_WIDTH)

    # -- the running command ----------------------------------------------
    def _active(self):
        return getattr(getattr(self.window, "processor", None), "active", None)

    def _sync_actions(self) -> None:
        running = self._active() is not None
        # The tool's name, large, only while one runs.
        self.info.figure.setVisible(running)
        self.done.setVisible(running)
        self.cancel.setVisible(running)

    def _done(self) -> None:
        line = self.window.command_line
        line.input.clear()
        line.submit_input()

    def _cancel(self) -> None:
        self.window.command_line.cancelled.emit()


class Stage(QWidget):
    """The window's central widget in the Witness layout."""

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.setObjectName("stage")
        self.setStyleSheet(theme.css(_qss()))
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)

        # The view, and the console drawer under it.
        self.canvas = QWidget(self)
        self.canvas.setObjectName("stageCanvas")
        self.canvas.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        canvas = QVBoxLayout(self.canvas)
        canvas.setContentsMargins(0, 0, 0, 0)
        canvas.setSpacing(0)
        canvas.addWidget(window.viewport_area, 1)
        self.drawer = window.command_workspace
        canvas.addWidget(self.drawer)
        self.drawer.hide()
        self.drawer.setMaximumHeight(300)
        # On the stage the snaps are the toggles at the foot of the view, so
        # the drawer drops its own snap row; its input row is no wider than
        # the command line.
        window.osnap_bar.hide()
        composer = self.drawer.composer
        composer.setMaximumWidth(COMPOSER_MAX)
        self.drawer.layout().setAlignment(composer, Qt.AlignmentFlag.AlignHCenter)
        self.drawer.installEventFilter(self)
        row.addWidget(self.canvas, 1)

        self.side = SidePanel(window, self)
        row.addWidget(self.side)
        self.side.copilot.clicked.connect(self.open_copilot)
        self.side.console.toggled.connect(self.set_console)

        # Top left: the mark, the file, and the menus as icons.
        from .brand import glyph_pixmap
        self.file_row = _Overlay(self.canvas, spacing=10)
        mark = QLabel()
        mark.setPixmap(glyph_pixmap(15))
        mark.setCursor(Qt.CursorShape.PointingHandCursor)
        mark.mousePressEvent = lambda _e: self.window._about()
        self.file_row.row.addWidget(mark)
        self.file_label = QLabel(self._file_name())
        self.file_label.setObjectName("stageFile")
        self.file_row.row.addWidget(self.file_label)
        self.file_row.row.addSpacing(8)
        self.menu_buttons = self._menu_buttons(self.file_row)
        window.windowTitleChanged.connect(self._title_changed)
        bar = window.statusBar()
        bar.messageChanged.connect(self._status_changed)
        bar.hide()

        # Top centre: the view toolbar, icons only, and at its end the
        # pane's whole menu (view, display, lens, layout) with icons.
        self.views = IconBar(self.canvas, VIEW_GROUPS, self.show_view)
        self.views.check("perspective")
        self.views.row.addSpacing(4)
        self.view_menu_button = self._more_button(
            self.views, "View options", self._pane_menu)
        # Down the right edge of the view: the display toolbar.
        self.displays = IconBar(self.canvas, DISPLAY_GROUPS,
                                self.show_display, vertical=True)
        self.displays.check("shaded")

        # The foot of the view.
        self.figure = SelectionFigure(window, self.canvas)
        window.selection.add_listener(self.figure.refresh)
        self.command = CommandBar(window, self.canvas)
        # Over the command line: the running command's question and the
        # app's short news ("Autosaved."), which used to be at the top.
        self.prompt = PromptLine(window, self.canvas)
        self.prompt.hide()
        self.status = self.prompt.news
        self.toggles = self._toggles(self.canvas)
        # Copilot and Console open the drawer under the view, so they stand
        # at the foot, at the end of the command line.
        self.calls = _Overlay(self.canvas, spacing=2)
        for button in (self.side.copilot, self.side.console):
            button.setObjectName("stageCall")
            button.setParent(self.calls)
            self.calls.row.addWidget(button)
        self.calls.fit()
        self.history = getattr(window, "history_strip", None)
        if self.history is not None:
            self.history.floating = True
            self.history.setParent(self.canvas)
            self.history.show()

        for overlay in (self.file_row, self.views, self.displays, self.figure,
                        self.toggles):
            overlay.fit()
        # The view changes size without the stage doing so (Review widens
        # the column, the console opens): place the controls again then.
        window.viewport_area.installEventFilter(self)
        # The bars follow the active pane: its view, display, layout.
        self._sync = QTimer(self)
        self._sync.setInterval(250)
        self._sync.timeout.connect(self.sync_bars)
        self._sync.start()
        QTimer.singleShot(0, self.place)

    def fit_drawer(self) -> None:
        """The drawer's panes centred, no wider than DRAWER_MAX; the Model
        and layout tabs only once there is a layout to go to."""
        drawer = self.drawer
        spare = max(0, drawer.width() - DRAWER_MAX)
        drawer.layout().setContentsMargins(spare // 2, 0, spare - spare // 2, 0)
        tabs = getattr(self.window, "space_tabs", None)
        if tabs is not None:
            layouts = bool(getattr(self.window.scene, "layouts", None))
            row = tabs.parentWidget()
            for child in row.findChildren(QWidget, options=
                                          Qt.FindChildOption.FindDirectChildrenOnly):
                if child is tabs or child.property("spaceAdd"):
                    child.setVisible(layouts)

    def eventFilter(self, obj, event):
        from PySide6.QtCore import QEvent
        if obj is self.drawer and event.type() in (QEvent.Type.Resize,
                                                   QEvent.Type.Show):
            self.fit_drawer()
            return False
        if (obj is self.window.viewport_area
                and event.type() in (QEvent.Type.Resize, QEvent.Type.Move)):
            QTimer.singleShot(0, self.place)
        return False

    # -- the parts --------------------------------------------------------
    def _menu_buttons(self, overlay) -> dict[str, QToolButton]:
        from .top_bar import MENU_ICONS
        from .workspace_icons import workspace_icon
        buttons: dict[str, QToolButton] = {}
        for action in self.window.menuBar().actions():
            menu = action.menu()
            if menu is None:
                continue
            title = action.text().replace("&", "")
            button = QToolButton(overlay)
            button.setIcon(workspace_icon(MENU_ICONS.get(title, "more"),
                                          color=theme.tok("tx2"),
                                          active_color=theme.tok("acc")))
            button.setIconSize(QSize(16, 16))
            button.setFixedSize(28, 28)
            button.setAutoRaise(True)
            button.setMenu(menu)
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            button.setToolTip(title)
            button.setAccessibleName(title)
            button.setStyleSheet("QToolButton::menu-indicator { image: none;"
                                 " width: 0; }")
            overlay.row.addWidget(button)
            buttons[title] = button
        return buttons

    def _toggles(self, parent) -> _Overlay:
        """Grid, Snap, Ortho: the object-snap bar's own switches, as text."""
        overlay = _Overlay(parent)
        bar = self.window.osnap_bar
        self.toggle_tabs: dict[str, QPushButton] = {}
        for text, source in (("Grid", getattr(bar, "_grid", None)),
                             ("Snap", getattr(bar, "_master", None)),
                             ("Ortho", getattr(bar, "_ortho", None))):
            if source is None:
                continue
            tab = _tab(text)
            tab.setChecked(source.isChecked())
            tab.setToolTip(source.toolTip())
            tab.clicked.connect(lambda _=False, s=source: s.click())
            source.toggled.connect(tab.setChecked)
            overlay.row.addWidget(tab)
            self.toggle_tabs[text] = tab
        # Each object snap (End, Mid, Center, ...), as the snap bar has them.
        self.snap_menu_button = self._more_button(
            overlay, "Object snaps", self._snap_menu)
        return overlay

    def _more_button(self, overlay, tip: str, fill) -> QToolButton:
        from PySide6.QtWidgets import QMenu
        from .workspace_icons import workspace_icon
        button = QToolButton(overlay)
        button.setIcon(workspace_icon("more", color=theme.tok("tx2"),
                                      active_color=theme.tok("acc")))
        button.setIconSize(QSize(14, 14))
        button.setFixedSize(24, 24)
        button.setAutoRaise(True)
        button.setToolTip(tip)
        button.setAccessibleName(tip)
        menu = QMenu(button)
        menu.aboutToShow.connect(lambda m=menu: fill(m))
        button.setMenu(menu)
        button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        button.setStyleSheet("QToolButton::menu-indicator { image: none;"
                             " width: 0; }")
        overlay.row.addWidget(button)
        return button

    def _pane_menu(self, menu) -> None:
        """The active pane's title menu, built fresh."""
        menu.clear()
        view = self.window.active_viewport
        if view is not None:
            self.window._viewport_menu(view, into=menu)

    def _snap_menu(self, menu) -> None:
        """The snap bar's switches as checkable entries."""
        menu.clear()
        bar = self.window.osnap_bar
        buttons = [getattr(bar, "_master", None)]
        buttons += list(getattr(bar, "_buttons", {}).values())
        for button in buttons:
            if button is None:
                continue
            action = menu.addAction(button.toolTip() or button.text())
            action.setCheckable(True)
            action.setChecked(button.isChecked())
            action.toggled.connect(
                lambda on, b=button: b.isChecked() != on and b.click())
            if button is buttons[0]:
                menu.addSeparator()

    def _file_name(self) -> str:
        title = self.window.windowTitle()
        return title.split(" — ")[0] if " — " in title else "Untitled"

    def show_notice(self, text: str, on_click) -> QPushButton:
        """A notice by the file name that waits to be clicked (a new
        version, for one): the status bar is not on the stage."""
        if getattr(self, "notice", None) is None:
            self.notice = _tab(text, checkable=False)
            self.notice.setObjectName("stageTab")
            self.file_row.row.addWidget(self.notice)
            self.notice.clicked.connect(on_click)
        self.notice.setText(text)
        self.notice.show()
        self.file_row.fit()
        self.place()
        return self.notice

    def show_panel(self, name: str) -> None:
        """Open a panel in the column: Properties, Layers or Sheets."""
        self.window.set_mode("model")
        if name == "Sheets":
            self.window._lists_title.show_page(1)
            name = "Layers"
        elif name == "Layers":
            self.window._lists_title.show_page(0)
        self.side.open_section(name)

    def add_view_menu(self) -> None:
        """The View menu opens the stage's panels and the console."""
        from PySide6.QtGui import QAction
        view = None
        for action in self.window.menuBar().actions():
            if action.text().replace("&", "") == "View" and action.menu():
                view = action.menu()
        if view is None:
            return
        view.addSeparator()
        for text, run in (("Properties", lambda: self.show_panel("Properties")),
                          ("Layers", lambda: self.show_panel("Layers")),
                          ("Sheets", lambda: self.show_panel("Sheets"))):
            action = QAction(text, view)
            action.triggered.connect(run)
            view.addAction(action)
        console = QAction("Console", view)
        console.setCheckable(True)
        console.toggled.connect(self.set_console)
        self.side.console.toggled.connect(console.setChecked)
        view.addAction(console)
        self.console_action = console

    def _status_changed(self, message: str) -> None:
        # Short news only ("Autosaved."): the standing summary of the
        # selection is the figure at the bottom left already.
        message = message.strip()
        if len(message) > 48 or " · " in message:
            message = ""
        self.prompt.say(message)
        self.place()

    def sync_titles(self) -> None:
        """No title on the single view (the views are named at the top);
        in Split each pane keeps its title, which names it and is its menu."""
        window = self.window
        dock = getattr(window, "_primary_dock", None)
        if dock is None:
            return
        split = any(d.isVisibleTo(window.viewport_area)
                    for d in getattr(window, "aux_docks", []))
        if not hasattr(self, "_primary_title"):
            self._primary_title = dock.titleBarWidget()
            self._no_title = QWidget()
            self._no_title.setFixedHeight(0)
        want = self._primary_title if split else self._no_title
        if dock.titleBarWidget() is not want:
            dock.setTitleBarWidget(want)
            want.show()
        # Split: the panes have titles of their own at their tops, so the
        # controls get a band above and below the panes instead of lying
        # on them.
        margins = (0, BAND_TOP, 0, BAND_BOTTOM) if split else (0, 0, 0, 0)
        self.canvas.layout().setContentsMargins(*margins)
        self.split = split
        QTimer.singleShot(0, self.place)
        self.sync_bars()

    def _title_changed(self, _title: str) -> None:
        self.file_label.setText(self._file_name())
        self.file_row.fit()

    # -- what the controls do ---------------------------------------------
    def show_view(self, key: str) -> None:
        """A button of the view toolbar: a view, a layout, zoom extents."""
        window = self.window
        if key in ("four", "split"):
            window.set_view_layout("quad")
        elif key == "single":
            window.set_view_layout("single")
        elif key == "maximize":
            window.toggle_maximized_viewport()
        elif key == "zoomextents":
            window.run_command("zoomextents")
        else:
            view = window.active_viewport
            if view is not None:
                view.go_to_view(key)
        self.sync_titles()
        self.place()

    def show_display(self, mode: str) -> None:
        """A button of the display toolbar, for the active pane."""
        view = self.window.active_viewport
        if view is None:
            return
        if mode == "anaglyph":
            self.window._toggle_stereo(view)
        else:
            view.set_display_mode(mode)
        self.sync_bars()

    def sync_bars(self) -> None:
        """Tick what the active pane is: its view, display and stereo."""
        view = self.window.active_viewport
        if view is None:
            return
        name = getattr(view, "_view_name", None)
        self.views.check(name if name in self.views.buttons else None)
        self.views.set_on("maximize",
                          getattr(self.window, "_maximized_vp", None)
                          is not None)
        self.displays.check(view.display_mode)
        self.displays.set_on("anaglyph", bool(getattr(view, "stereo", False)))
        if self.prompt.refresh():
            self.place()

    def set_console(self, shown: bool) -> None:
        """The drawer under the view: history, script and Copilot."""
        line = self.window.command_line
        workspace = self.drawer
        if shown:
            line.set_bare(False)
            workspace.inputs.insertWidget(0, line)
            if workspace.mode == "command":
                workspace.inputs.setCurrentIndex(0)
            self.command.hide()
            workspace.show()
        else:
            workspace.hide()
            self.command.hold(line)
            self.command.show()
        for switch in (self.side.console, getattr(self, "console_action", None)):
            if switch is not None and switch.isChecked() != shown:
                switch.blockSignals(True)
                switch.setChecked(shown)
                switch.blockSignals(False)
        QTimer.singleShot(0, self.place)

    def open_copilot(self) -> None:
        self.set_console(True)
        self.drawer.show_assistant()

    # -- layout -----------------------------------------------------------
    def view_rect(self) -> QRect:
        """The view's rectangle in canvas coordinates."""
        area = self.window.viewport_area
        return QRect(area.mapTo(self.canvas, QPoint(0, 0)), area.size())

    def floor(self, area_widget) -> int:
        """The lowest y, in `area_widget`, a floating panel may reach."""
        # Siblings of the view, not children: map through the screen.
        tops = [area_widget.mapFromGlobal(w.mapToGlobal(QPoint(0, 0))).y()
                for w in (self.command, self.prompt, self.figure)
                if w is not None and w.isVisible()]
        top = min(tops) if tops else area_widget.height()
        return top - 10

    def ceiling(self, area_widget) -> int:
        """The highest y, in `area_widget`, the rail may reach: under the
        file row at the top left."""
        point = self.file_row.mapToGlobal(QPoint(0, self.file_row.height()))
        return area_widget.mapFromGlobal(point).y() + 24

    def place(self) -> None:
        r = self.view_rect()
        if r.width() <= 0:
            return
        if getattr(self, "split", False):
            # The controls go in the bands, not on the panes.
            r = r.adjusted(0, -BAND_TOP, 0, BAND_BOTTOM)
        left, right = r.left() + EDGE, r.right() - EDGE
        top, bottom = r.top() + 18, r.bottom() - 18
        self.file_row.fit()
        self.file_row.move(left, top - 2)
        # The view toolbar centres on the view, clear of the file row; the
        # history sits right under it.
        self.views.fit()
        mid = r.left() + (r.width() - self.views.width()) // 2
        mid = max(mid, self.file_row.geometry().right() + 24)
        self.views.move(mid, top - 4)
        # Down the right edge, a quarter of the way down the view.
        self.displays.fit()
        self.displays.move(right - self.displays.width() + 6,
                           r.top() + max(96, int(r.height() * 0.26)))
        self.toggles.fit()
        self.toggles.move(right - self.toggles.width() + 20,
                          bottom - self.toggles.height() + 2)
        self.figure.fit()
        self.figure.move(left - 4, bottom - self.figure.height() + 8)
        width = max(260, min(480, r.width() - 2 * 320))
        if self.command.isVisible() or not self.drawer.isVisible():
            self.command.setFixedWidth(width)
            self.command.move(r.left() + (r.width() - width) // 2,
                              bottom - self.command.height())
        # Up from the command line: the prompt (nearest), then the history.
        # The prompt's text starts where the typed text starts.
        line = self.window.command_line.input
        if self.command.isVisible():
            base = self.command.y()
            start = max(self.command.x(),
                        line.mapTo(self.canvas, QPoint(0, 0)).x() + 2)
        else:
            base = bottom
            start = self.command.x()
        span = self.command.x() + width - start
        self.prompt.setFixedWidth(span)
        self.prompt.setFixedHeight(self.prompt.heightForWidth(span)
                                   if self.prompt.hasHeightForWidth()
                                   else self.prompt.sizeHint().height())
        self.prompt.move(start, base - self.prompt.height() - 4)
        stack = (self.prompt.y() - 4 if self.prompt.isVisible() else base - 2)
        if self.history is not None:
            hw = max(260, min(560, r.width() - 2 * 300))
            self.history.setFixedWidth(hw)
            self.history.move(r.left() + (r.width() - hw) // 2,
                              stack - self.history.height())
        # Copilot and Console at the end of the command line.
        self.calls.fit()
        if self.command.isVisible():
            self.calls.move(self.command.geometry().right() + 10,
                            self.command.y()
                            + (self.command.height() - self.calls.height()) // 2)
        else:
            self.calls.move(r.left() + (r.width() + width) // 2 + 10,
                            bottom - self.calls.height() + 6)
        for overlay in (self.file_row, self.views, self.displays,
                        self.toggles, self.figure, self.command,
                        self.prompt, self.history, self.calls):
            if overlay is not None:
                overlay.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.place()

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self.place)


def _with_tabs(tabs, body) -> QWidget:
    """A panel with its row of tabs above it (None: the panel alone)."""
    box = QWidget()
    col = QVBoxLayout(box)
    col.setContentsMargins(0, 0, 0, 0)
    col.setSpacing(4)
    if tabs is not None:
        col.addWidget(tabs)
    col.addWidget(body, 1)
    return box


def build(window) -> Stage:
    """Put the stage in `window` and move the app's widgets into it."""
    # Take the view out first: setCentralWidget deletes the old one.
    window.takeCentralWidget()
    # The old chrome goes; its contents move into the stage.
    for bar in ("_witness_bar", "_tools_toolbar", "_history_bar"):
        toolbar = getattr(window, bar, None)
        if toolbar is not None:
            toolbar.hide()
            toolbar.toggleViewAction().setVisible(False)
    stage = Stage(window)
    window.setCentralWidget(stage)
    side = stage.side
    # Each panel keeps the tabs its old title bar had: Properties its
    # selection / layer tabs, Layers its Layers / Sheets tabs.
    subject = window._prop_dock.titleBarWidget()
    side.add_section("Properties", _with_tabs(
        getattr(subject, "tabs", None), window.properties))
    lists_tabs = window._lists_title.tabs
    lists_tabs.show()
    side.add_section("Layers", _with_tabs(lists_tabs, window._lists))
    side.finish_sections()
    stage.add_view_menu()
    # In the column the cards sit on the column's own paper, edge to edge.
    review = window.review_panel
    review.body_layout.setContentsMargins(0, 4, 0, 4)
    review.widget().setStyleSheet(
        f"QWidget#reviewBody {{ background: {theme.tok('sf')}; }}")
    side.pages.addWidget(review)
    for dock in (window._cmd_dock, window._prop_dock, window._layer_dock,
                 window._review_dock):
        dock.hide()
        dock.toggleViewAction().setVisible(False)
    window.tool_info = side.info
    # The capsule, which floated at the foot of the view, is the left rail.
    capsule = getattr(window, "capsule", None)
    if capsule is not None:
        capsule.make_rail()
    stage.sync_titles()
    return stage
