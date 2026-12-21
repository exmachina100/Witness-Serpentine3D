"""The Witness top bar: one quiet line across the top of the window.

Left to right: the W and the file's name; the menus as thin-line icons
(File, Edit, View, Drafting, Tools, Plugins, Help: each opens the very menu
the old menu bar held); the views as plain text tabs (Top, Front, Right, 3D,
and Split for four at once); the display modes as text; and Copilot.

It replaces the text menu bar on screen, not the menus: the menu bar stays
(hidden, or the system's own on macOS) as where the menus live, and its
actions are put on the window too, so every shortcut works as before.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (QButtonGroup, QHBoxLayout, QLabel, QPushButton,
                               QToolButton, QWidget)

from . import theme
from .brand import BrandMark
from .workspace_icons import workspace_icon

# Which icon each menu wears, by its title without the & mnemonic.
MENU_ICONS = {
    "File": "file", "Edit": "edit", "View": "view", "Drafting": "drafting",
    "Tools": "tools", "Plugins": "plugins", "Help": "help",
}
VIEW_TABS = (("Top", "top"), ("Front", "front"), ("Right", "right"),
             ("3D", "perspective"), ("Split", "split"))
DISPLAY_TABS = (("Shaded", "shaded"), ("Wire", "wireframe"),
                ("Ghost", "ghosted"), ("Zebra", "zebra"))


def _text_tab(text: str) -> QPushButton:
    button = QPushButton(text)
    button.setCheckable(True)
    button.setFlat(True)
    button.setFont(theme.label_font(button.font(), 8.5))
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setObjectName("topTab")
    return button


class WitnessTopBar(QWidget):
    """The bar itself. `window` is the MainWindow it drives."""

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.setObjectName("witnessTopBar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        t = theme.tok
        self.setStyleSheet(
            f"#witnessTopBar {{ background: {t('sf')};"
            f" border-bottom: 1px solid {t('bd')}; }}"
            "#witnessTopBar QLabel { background: transparent; }"
            f"#witnessTopBar QLabel#topFile {{ color: {t('tx')}; }}"
            f"#witnessTopBar QPushButton#topTab {{ color: {t('tx3')};"
            " background: transparent; border: none; padding: 6px 2px;"
            " margin: 0 9px; border-bottom: 1px solid transparent; }"
            f"#witnessTopBar QPushButton#topTab:hover {{ color: {t('tx')}; }}"
            f"#witnessTopBar QPushButton#topTab:checked {{ color: {t('acc_text')};"
            f" border-bottom-color: {t('acc')}; }}"
            f"#witnessTopBar QPushButton#modeTab {{ color: {t('tx2')};"
            " background: transparent; border: none; border-radius: 14px;"
            " padding: 5px 14px; }"
            f"#witnessTopBar QPushButton#modeTab:hover {{ color: {t('tx')}; }}"
            f"#witnessTopBar QPushButton#modeTab:checked {{ color: {t('sf')};"
            f" background: {t('tx')}; }}")
        row = QHBoxLayout(self)
        row.setContentsMargins(4, 4, 10, 4)
        row.setSpacing(2)

        self.brand = BrandMark(self)
        self.brand.clicked.connect(window._about)
        row.addWidget(self.brand)
        self.file_label = QLabel(self._file_name())
        self.file_label.setObjectName("topFile")
        row.addWidget(self.file_label)
        row.addSpacing(14)

        # The menus, as icons.
        self.menu_buttons: dict[str, QToolButton] = {}
        for action in window.menuBar().actions():
            menu = action.menu()
            if menu is None:
                continue
            title = action.text().replace("&", "")
            button = QToolButton(self)
            button.setIcon(workspace_icon(MENU_ICONS.get(title, "more"),
                                          color=theme.tok("tx2"),
                                          active_color=theme.tok("acc")))
            button.setIconSize(QSize(17, 17))
            button.setMenu(menu)
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            button.setToolTip(title)
            button.setAccessibleName(title)
            button.setStyleSheet("QToolButton::menu-indicator { image: none;"
                                 " width: 0; }")
            button.setFixedSize(34, 32)
            row.addWidget(button)
            self.menu_buttons[title] = button
        row.addStretch(1)

        # Model (make) or Review (judge): a pill switch, Bento-style.
        self.mode_group = QButtonGroup(self)
        self.mode_tabs: dict[str, QPushButton] = {}
        for text, key in (("Model", "model"), ("Review", "review")):
            tab = QPushButton(text)
            tab.setCheckable(True)
            tab.setObjectName("modeTab")
            tab.setCursor(Qt.CursorShape.PointingHandCursor)
            tab.clicked.connect(lambda _=False, k=key: window.set_mode(k))
            self.mode_group.addButton(tab)
            self.mode_tabs[key] = tab
            row.addWidget(tab)
        self.mode_tabs["model"].setChecked(True)
        row.addSpacing(18)

        # The views: one view, or Split for four.
        self.view_group = QButtonGroup(self)
        self.view_tabs: dict[str, QPushButton] = {}
        for text, key in VIEW_TABS:
            tab = _text_tab(text)
            tab.clicked.connect(lambda _=False, k=key: self.show_view(k))
            self.view_group.addButton(tab)
            self.view_tabs[key] = tab
            row.addWidget(tab)
        self.view_tabs["perspective"].setChecked(True)
        row.addStretch(1)

        # The display modes of the active view.
        self.display_group = QButtonGroup(self)
        self.display_tabs: dict[str, QPushButton] = {}
        for text, mode in DISPLAY_TABS:
            tab = _text_tab(text)
            tab.clicked.connect(lambda _=False, m=mode: self.show_mode(m))
            self.display_group.addButton(tab)
            self.display_tabs[mode] = tab
            row.addWidget(tab)
        self.display_tabs["shaded"].setChecked(True)
        row.addSpacing(10)

        self.copilot = QToolButton(self)
        self.copilot.setIcon(workspace_icon("assistant",
                                            color=theme.tok("acc_text"),
                                            active_color=theme.tok("acc")))
        self.copilot.setIconSize(QSize(17, 17))
        self.copilot.setFixedSize(34, 32)
        self.copilot.setToolTip("Copilot: ask the assistant")
        self.copilot.setAccessibleName("Copilot")
        self.copilot.clicked.connect(self._open_copilot)
        row.addWidget(self.copilot)

        window.windowTitleChanged.connect(
            lambda _t: self.file_label.setText(self._file_name()))

    # -- what the tabs do -------------------------------------------------
    def _file_name(self) -> str:
        title = self.window.windowTitle()
        name = title.split(" — ")[0] if " — " in title else "Untitled"
        return name

    def show_view(self, key: str) -> None:
        """One view looking from `key`, or "split" for four at once."""
        window = self.window
        if key == "split":
            window.set_view_layout("quad")
        else:
            if getattr(window, "aux_docks", None) and any(
                    d.isVisibleTo(window.viewport_area)
                    for d in window.aux_docks):
                window.set_view_layout("single")
            window.run_command(key)
        self.view_tabs[key].setChecked(True)

    def show_mode(self, mode: str) -> None:
        view = self.window.active_viewport
        if view is not None and view.set_display_mode(mode):
            self.display_tabs[mode].setChecked(True)

    def _open_copilot(self) -> None:
        workspace = getattr(self.window, "command_workspace", None)
        if workspace is not None:
            workspace.show_assistant()
