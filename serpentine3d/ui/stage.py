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
REVIEW_WIDTH = 392        # Review's cards want more room than the tools

VIEWS = (("Top", "top"), ("Front", "front"), ("Right", "right"),
         ("3D", "perspective"), ("Split", "split"))
DISPLAYS = (("Shaded", "shaded"), ("Wire", "wireframe"), ("Ghost", "ghosted"),
            ("Zebra", "zebra"))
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


def _qss() -> str:
    t = theme.tok
    return (
        "#stage { background: transparent; }"
        f"#stageCanvas {{ background: {t('sf')}; }}"
        "#stageOverlay { background: transparent; }"
        "#stageOverlay QLabel { background: transparent; }"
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
        f"QLabel#stageFigure {{ color: {t('tx')}; font-size: 76px;"
        " font-weight: 200; }"
        f"QLabel#stageDetail {{ color: {t('tx')}; font-size: 13px; }}"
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


class _TabRow(_Overlay):
    """Exclusive text tabs: the views, or the display modes."""

    def __init__(self, parent, items, on_pick):
        super().__init__(parent)
        self.group = QButtonGroup(self)
        self.tabs: dict[str, QPushButton] = {}
        for text, key in items:
            tab = _tab(text)
            tab.clicked.connect(lambda _=False, k=key: on_pick(k))
            self.group.addButton(tab)
            self.tabs[key] = tab
            self.row.addWidget(tab)

    def check(self, key: str) -> None:
        if key in self.tabs:
            self.tabs[key].setChecked(True)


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

        # Model or Review, and the two things you call up: Copilot, Console.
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
        head.addWidget(self.copilot)
        head.addWidget(self.console)
        box.addLayout(head)
        box.addSpacing(10)

        self.pages = QStackedWidget()
        box.addWidget(self.pages, 1)

        # Model: the tools, then the panels.
        model = QWidget()
        mbox = QVBoxLayout(model)
        mbox.setContentsMargins(0, 0, 0, 0)
        mbox.setSpacing(0)
        from .tool_palette import ToolPalette
        self.palette = ToolPalette(TOOL_GROUPS, window.run_command, model,
                                   columns=3, labelled=True,
                                   headings=TOOL_FAMILIES)
        tools = QScrollArea()
        tools.setWidget(self.palette)
        tools.setWidgetResizable(False)
        tools.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tools.setFrameShape(QFrame.Shape.NoFrame)
        tools.setSizePolicy(QSizePolicy.Policy.Preferred,
                            QSizePolicy.Policy.Preferred)
        self.tools = tools
        mbox.addWidget(tools)
        self.palette.columnsChanged.connect(lambda _c: self._fit_tools())
        mbox.addSpacing(6)
        mbox.addWidget(_rule())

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
        QTimer.singleShot(0, self._fit_tools)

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
        self._fit_tools()

    def open_section_name(self) -> str | None:
        for name, (button, _body) in self.sections.items():
            if button.isChecked():
                return name
        return None

    def _fit_tools(self) -> None:
        """The tools take their own height, less when a panel is open."""
        hint = self.palette.sizeHint()
        cap = hint.height()
        if self.open_section_name() is not None:
            cap = min(cap, max(160, self.height() // 3))
        self.tools.setFixedHeight(cap + 2)
        self.tools.setMinimumWidth(min(hint.width(), SIDE_WIDTH - 40))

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

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_tools()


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
        # What the status bar would say ("Autosaved."), quietly, here.
        self.status = QLabel("")
        self.status.setObjectName("stageQuiet")
        self.status.setFont(theme.label_font(self.status.font(), 7.5))
        self.file_row.row.addWidget(self.status)
        self.file_row.row.addSpacing(8)
        self.menu_buttons = self._menu_buttons(self.file_row)
        window.windowTitleChanged.connect(self._title_changed)
        bar = window.statusBar()
        bar.messageChanged.connect(self._status_changed)
        bar.hide()

        # Top centre and top right of the view.
        self.views = _TabRow(self.canvas, VIEWS, self.show_view)
        self.views.check("perspective")
        # The single view's own menu (view, display, lens, layout), which
        # its pane title carries in Split.
        self.view_menu_button = self._more_button(
            self.views, "View options", self._pane_menu)
        self.displays = _TabRow(self.canvas, DISPLAYS, self.show_display)
        self.displays.check("shaded")

        # The foot of the view.
        self.figure = SelectionFigure(window, self.canvas)
        window.selection.add_listener(self.figure.refresh)
        self.command = CommandBar(window, self.canvas)
        self.toggles = self._toggles(self.canvas)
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
        QTimer.singleShot(0, self.place)

    def eventFilter(self, obj, event):
        from PySide6.QtCore import QEvent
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
        title = getattr(self, "_primary_title", None)
        pane_menu = getattr(getattr(title, "button", None), "menu",
                            lambda: None)()
        if pane_menu is None:
            return
        pane_menu.aboutToShow.emit()
        for action in pane_menu.actions():
            menu.addAction(action)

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
        self.status.setText(message)
        self.file_row.fit()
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
        self.views.check("split" if split else
                         getattr(window.active_viewport, "view_key", None)
                         or "perspective")

    def _title_changed(self, _title: str) -> None:
        self.file_label.setText(self._file_name())
        self.file_row.fit()

    # -- what the controls do ---------------------------------------------
    def show_view(self, key: str) -> None:
        """One view looking from `key`, or "split" for four at once."""
        window = self.window
        if key == "split":
            window.set_view_layout("quad")
        else:
            if any(d.isVisibleTo(window.viewport_area)
                   for d in getattr(window, "aux_docks", [])):
                window.set_view_layout("single")
            window.run_command(key)
        self.sync_titles()
        self.views.check(key)
        self.place()

    def show_display(self, mode: str) -> None:
        view = self.window.active_viewport
        if view is not None and view.set_display_mode(mode):
            self.displays.check(mode)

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
                for w in (self.command, self.history, self.figure)
                if w is not None and w.isVisible()]
        top = min(tops) if tops else area_widget.height()
        return top - 10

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
        self.views.fit()
        self.displays.fit()
        self.displays.move(right - self.displays.width() + 20, top)
        mid = r.left() + (r.width() - self.views.width()) // 2
        # The views centre on the view, unless that crowds the file row.
        mid = max(mid, self.file_row.geometry().right() + 24)
        self.views.move(mid, top)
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
        if self.history is not None:
            hw = max(260, min(640, r.width() - 2 * 300))
            self.history.setFixedWidth(hw)
            base = (self.command.y() if self.command.isVisible()
                    else bottom)
            self.history.move(r.left() + (r.width() - hw) // 2,
                              base - self.history.height() - 2)
        for overlay in (self.file_row, self.views, self.displays,
                        self.toggles, self.figure, self.command,
                        self.history):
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
    stage.sync_titles()
    return stage
