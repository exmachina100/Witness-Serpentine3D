"""The Witness stage: the window as one view with the controls laid on it."""

import pytest
from PySide6.QtWidgets import QApplication

from serpentine3d.app import MainWindow


@pytest.fixture
def stage_win(_qapp, monkeypatch):
    monkeypatch.setenv("SERP3D_SHELL", "stage")
    w = MainWindow()
    w.resize(1440, 900)
    w.show()
    QApplication.processEvents()
    yield w
    w.mark_saved()     # no "Save changes?" on close
    w.close()


def test_the_stage_is_the_window_and_the_old_chrome_is_gone(stage_win):
    w = stage_win
    assert w.stage is not None
    assert w.centralWidget() is w.stage
    # The view fills the canvas; the docks and toolbars are not shown.
    assert w.viewport_area.parentWidget() is w.stage.canvas
    for part in (w._cmd_dock, w._prop_dock, w._layer_dock, w._review_dock,
                 w._tools_toolbar, w._witness_bar, w._history_bar):
        assert not part.isVisible()
    assert not w.statusBar().isVisible()


def test_classic_stays_available(_qapp, monkeypatch):
    monkeypatch.setenv("SERP3D_SHELL", "classic")
    w = MainWindow()
    try:
        assert w.stage is None
        assert w.shell() == "classic"
    finally:
        w.close()


def test_the_panels_are_folded_until_opened_and_one_at_a_time(stage_win):
    side = stage_win.stage.side
    assert set(side.sections) == {"Properties", "Layers"}
    assert side.open_section_name() is None
    assert not stage_win.properties.isVisibleTo(side)
    side.open_section("Properties")
    assert stage_win.properties.isVisibleTo(side)
    side.open_section("Layers")
    assert not stage_win.properties.isVisibleTo(side)
    assert stage_win._lists.isVisibleTo(side)
    side.open_section(None)
    assert side.open_section_name() is None


def test_review_swaps_the_column_for_the_cards(stage_win):
    w = stage_win
    side = w.stage.side
    w.set_mode("review")
    assert w.mode == "review"
    assert side.pages.currentWidget() is w.review_panel
    assert side.mode_tabs["review"].isChecked()
    w.set_mode("model")
    assert side.pages.currentWidget() is side.model_page


def test_split_gives_the_panes_titles_and_one_view_has_none(stage_win):
    w = stage_win
    stage = w.stage
    assert w._primary_dock.titleBarWidget().height() == 0
    stage.show_view("four")
    assert len(w.aux_docks) == 3
    assert w._primary_dock.titleBarWidget() is stage._primary_title
    stage.show_view("single")
    assert w._primary_dock.titleBarWidget().height() == 0


def test_the_selection_is_a_figure_on_the_view(stage_win):
    w = stage_win
    figure = w.stage.figure
    assert not figure.isVisible()
    w.run_command("sphere 0,0,0 10")
    w.run_command("selall")
    QApplication.processEvents()
    figure.refresh()
    assert figure.figure.text() == "01"
    assert "Solid" in figure.detail.text()
    assert "mm³" in figure.detail.text()


def test_the_command_line_moves_between_the_hairline_and_the_console(stage_win):
    w = stage_win
    stage = w.stage
    line = w.command_line
    assert line.parentWidget() is stage.command
    stage.set_console(True)
    assert stage.drawer.isVisible()
    assert stage.drawer.inputs.indexOf(line) == 0
    assert stage.side.console.isChecked()
    stage.set_console(False)
    assert line.parentWidget() is stage.command
    assert not stage.drawer.isVisible()


def test_grid_snap_ortho_mirror_the_snap_bar(stage_win):
    stage = stage_win.stage
    bar = stage_win.osnap_bar
    tab = stage.toggle_tabs["Ortho"]
    before = bar._ortho.isChecked()
    tab.click()
    assert bar._ortho.isChecked() is not before
    assert tab.isChecked() == bar._ortho.isChecked()


def test_done_and_cancel_show_only_while_a_tool_runs(stage_win):
    side = stage_win.stage.side
    side._sync_actions()
    assert side.done.isHidden() and side.cancel.isHidden()
    stage_win.run_command("loft")
    side._sync_actions()
    assert not side.done.isHidden()
    side._cancel()
    side._sync_actions()
    assert side.done.isHidden()


def test_short_status_news_is_kept_short(stage_win):
    stage = stage_win.stage
    stage_win.statusBar().showMessage("Autosaved.")
    assert stage.status.text() == "Autosaved."
    stage_win.statusBar().showMessage("2 object(s) · 2 selected · layer: Default")
    assert stage.status.text() == ""


def test_the_capsule_stops_above_the_stage_controls(stage_win):
    w = stage_win
    stage = w.stage
    stage.place()
    area = w.viewport_area
    floor = w.capsule_floor(area)
    top = area.mapFromGlobal(stage.command.mapToGlobal(
        stage.command.rect().topLeft())).y()
    assert floor is not None and floor < top


# -- nothing the old layout had is lost ---------------------------------------

def test_sheets_and_the_property_tabs_are_in_the_column(stage_win):
    w = stage_win
    stage = w.stage
    tabs = w._lists_title.tabs
    assert tabs.isVisibleTo(w) or tabs.parentWidget() is not None
    _button, body = stage.side.sections["Layers"]
    assert body.isAncestorOf(tabs) and body.isAncestorOf(w._lists)
    stage.show_panel("Sheets")
    assert w._lists.currentIndex() == 1
    assert stage.side.open_section_name() == "Layers"
    subject = w._prop_dock.titleBarWidget()
    _button, body = stage.side.sections["Properties"]
    assert body.isAncestorOf(subject.tabs)


def test_the_view_menu_opens_panels_console_and_modes(stage_win):
    w = stage_win
    view = next(a.menu() for a in w.menuBar().actions()
                if a.text().replace("&", "") == "View")
    texts = [a.text() for a in view.actions()]
    for name in ("Properties", "Layers", "Sheets", "Console", "Model",
                 "Review"):
        assert name in texts, name
    w._mode_actions["review"].trigger()
    assert w.mode == "review"
    w.stage.console_action.trigger()
    assert w.stage.drawer.isVisible()
    w.stage.console_action.trigger()
    assert not w.stage.drawer.isVisible()
    w.set_mode("model")
    assert w._mode_actions["model"].isChecked()


def test_classic_keeps_model_and_review_in_the_view_menu(_qapp, monkeypatch):
    monkeypatch.setenv("SERP3D_SHELL", "classic")
    w = MainWindow()
    try:
        w._mode_actions["review"].trigger()
        assert w.mode == "review" and not w._review_dock.isHidden()
        w._mode_actions["model"].trigger()
        assert w.mode == "model" and w._review_dock.isHidden()
    finally:
        w.close()


def test_the_ai_panel_opens_the_console_on_the_stage(stage_win):
    stage_win.show_ai_panel()
    assert stage_win.stage.drawer.isVisible()


def test_the_single_view_keeps_its_pane_menu(stage_win):
    from PySide6.QtWidgets import QMenu
    menu = QMenu()
    stage_win.stage._pane_menu(menu)
    assert len(menu.actions()) > 3


def test_every_object_snap_is_in_the_snap_menu(stage_win):
    from PySide6.QtWidgets import QMenu
    bar = stage_win.osnap_bar
    menu = QMenu()
    stage_win.stage._snap_menu(menu)
    checkable = [a for a in menu.actions() if a.isCheckable()]
    assert len(checkable) == len(bar._buttons) + 1
    first = next(iter(bar._buttons.values()))
    entry = next(a for a in checkable if a.text() == (first.toolTip() or first.text()))
    before = first.isChecked()
    entry.setChecked(not before)
    assert first.isChecked() is not before


def test_an_update_notice_shows_on_the_stage(stage_win):
    stage_win._on_update_available({"version": "9.9.9"})
    notice = stage_win.stage.notice
    assert "9.9.9" in notice.text() and notice.isVisibleTo(stage_win)


def test_maximize_and_back_keeps_the_controls_right(stage_win):
    stage = stage_win.stage
    stage.show_view("four")
    assert stage.split
    stage_win.toggle_maximized_viewport()
    assert not stage.split
    stage_win.toggle_maximized_viewport()
    assert stage.split



# -- layout F: icon toolbars, the rail, the prompt line ------------------------

def test_the_view_toolbar_is_icons_in_groups_with_names_on_hover(stage_win):
    bar = stage_win.stage.views
    keys = list(bar.buttons)
    assert keys == ["perspective", "isometric", "top", "bottom", "front",
                    "back", "right", "left", "single", "four", "maximize",
                    "zoomextents"]
    for button in bar.buttons.values():
        assert button.text() == "" and not button.icon().isNull()
        assert button.toolTip()
    from PySide6.QtWidgets import QFrame
    seps = [f for f in bar.findChildren(QFrame) if f.objectName() == "stageSep"]
    assert len(seps) == 3


def test_a_view_button_turns_the_active_pane_and_is_ticked(stage_win):
    stage = stage_win.stage
    stage.show_view("top")
    stage_win.active_viewport.land_flight()     # the turn is animated
    stage.sync_bars()
    assert stage_win.active_viewport._view_name == "top"
    assert stage.views.buttons["top"].isChecked()
    assert not stage.views.buttons["perspective"].isChecked()


def test_the_display_toolbar_stands_on_the_right_and_sets_the_mode(stage_win):
    stage = stage_win.stage
    bar = stage.displays
    assert bar.vertical
    assert list(bar.buttons)[:3] == ["shaded", "wireframe", "ghosted"]
    stage.show_display("zebra")
    assert stage_win.active_viewport.display_mode == "zebra"
    assert bar.buttons["zebra"].isChecked()
    stage.place()
    view = stage.view_rect()
    assert bar.geometry().right() > view.right() - 60
    assert bar.y() > view.top() + 60          # down the edge, not the top


def test_the_text_tabs_are_gone_from_the_top(stage_win):
    from PySide6.QtWidgets import QPushButton
    texts = {b.text() for b in stage_win.stage.canvas.findChildren(QPushButton)}
    for gone in ("Top", "Front", "Right", "3D", "Split", "Shaded", "Wire",
                 "Ghost", "Zebra"):
        assert gone not in texts


def test_history_stands_over_the_command_line(stage_win):
    stage = stage_win.stage
    stage.place()
    assert stage.history.geometry().bottom() < stage.command.y()
    assert stage.history.y() > stage.view_rect().bottom() - 160


def test_the_stack_grows_up_from_the_command_line(stage_win):
    """Nearest what you type: the prompt; above it the history."""
    stage = stage_win.stage
    stage_win.run_command("loft")
    stage.sync_bars()
    stage.place()
    prompt, command = stage.prompt.geometry(), stage.command.geometry()
    assert 0 <= command.top() - prompt.bottom() <= 8
    assert stage.history.geometry().bottom() <= prompt.top()
    # the prompt's text starts where the typed text starts
    line = stage_win.command_line.input
    start = line.mapTo(stage.canvas, line.rect().topLeft()).x()
    assert abs(prompt.left() - start) <= 4
    stage_win.command_line.cancelled.emit()


def test_a_long_question_wraps_upward_not_off_the_side(stage_win):
    stage = stage_win.stage
    stage.prompt.ask.setText(" ".join(["Option"] * 60))
    stage.prompt.ask.show()
    stage.prompt.show()
    stage.place()
    assert stage.prompt.height() > 2 * stage.prompt.ask.fontMetrics().height()
    assert stage.prompt.geometry().bottom() <= stage.command.y()


def test_news_lines_stack_with_the_newest_nearest(stage_win):
    stage = stage_win.stage
    bar = stage_win.statusBar()
    bar.showMessage("Saved.")
    bar.showMessage("Autosaved.")
    assert stage.prompt.news.text() == "Autosaved."
    assert stage.prompt.earlier.text() == "Saved."
    news, earlier = stage.prompt.news, stage.prompt.earlier
    assert earlier.y() < news.y()


def test_the_column_keeps_no_tools(stage_win):
    from serpentine3d.ui.tool_palette import ToolPalette
    side = stage_win.stage.side
    assert side.findChildren(ToolPalette) == []
    assert "Properties" in side.sections and "Layers" in side.sections
    assert set(side.mode_tabs) == {"model", "review"}


def test_copilot_and_console_stand_by_the_command_line(stage_win):
    stage = stage_win.stage
    stage.place()
    calls = stage.calls.geometry()
    assert stage.side.copilot.parentWidget() is stage.calls
    assert stage.side.console.parentWidget() is stage.calls
    assert calls.left() >= stage.command.geometry().right()
    assert abs(calls.center().y() - stage.command.geometry().center().y()) <= 4
    stage.set_console(True)
    stage.place()
    assert stage.calls.isVisible()
    assert stage.calls.geometry().bottom() <= stage.view_rect().bottom()
    stage.set_console(False)


def test_the_capsule_is_the_left_rail(stage_win):
    capsule = stage_win.capsule
    assert capsule.rail and capsule.edge == "left" and capsule.upright
    stage_win.run_command("sphere 0,0,0 5")
    stage_win.run_command("selall")
    capsule.refresh_now()
    from PySide6.QtWidgets import QToolButton
    buttons = [b for b in capsule.widget.findChildren(QToolButton)
               if b.isVisibleTo(capsule.widget)]
    names = [b.objectName() for b in buttons]
    assert names[-1] == "capsulePlus"           # + at the foot
    for b in buttons:
        if b.objectName() == "capsuleMaker":
            assert b.text() == "" and b.toolTip()


def test_a_running_command_asks_by_the_command_line_not_on_the_rail(stage_win):
    stage = stage_win.stage
    stage_win.run_command("loft")
    stage.sync_bars()
    assert "Loft" in stage.prompt.ask.text()
    assert stage.prompt.isVisibleTo(stage_win)
    stage.place()
    assert stage.prompt.geometry().bottom() <= stage.command.y()
    stage_win.command_line.cancelled.emit()


def test_short_news_shows_by_the_command_line(stage_win):
    stage_win.statusBar().showMessage("Autosaved.")
    assert stage_win.stage.prompt.news.text() == "Autosaved."
    assert stage_win.stage.prompt.news.parentWidget() is stage_win.stage.prompt


def test_the_pane_menu_entries_carry_icons(stage_win):
    menu = stage_win._viewport_menu(stage_win.active_viewport)
    texts = {a.text(): a for a in menu.actions() if a.text()}
    for name in ("Perspective", "Top", "Shaded", "Zebra", "Zoom Extents",
                 "Four Viewports"):
        assert not texts[name].icon().isNull(), name


def test_the_stage_style_sheet_parses():
    """A stray brace drops every rule after it: the figure loses its size
    and the command line gets a box."""
    from serpentine3d.ui.stage import _qss
    qss = _qss()
    assert qss.count("{") == qss.count("}")
    assert "}}" not in qss and "{{" not in qss


def test_the_drawer_reads_at_a_width_and_its_input_row_is_short(stage_win):
    from serpentine3d.ui.stage import COMPOSER_MAX, DRAWER_MAX
    stage = stage_win.stage
    stage_win.resize(1900, 900)
    stage.open_copilot()
    QApplication.processEvents()
    stage.fit_drawer()
    drawer = stage.drawer
    margins = drawer.layout().contentsMargins()
    assert drawer.width() - margins.left() - margins.right() <= DRAWER_MAX
    assert abs(margins.left() - margins.right()) <= 1
    assert drawer.composer.width() <= COMPOSER_MAX
    centre = drawer.composer.geometry().center().x()
    assert abs(centre - drawer.width() // 2) <= 4
    assert not stage_win.osnap_bar.isVisible()   # the stage has its own snaps
    stage.set_console(False)


def test_the_space_tabs_wait_for_a_layout(stage_win):
    stage = stage_win.stage
    stage.open_copilot()
    stage.fit_drawer()
    assert not stage_win.space_tabs.isVisibleTo(stage.drawer)
    stage.set_console(False)


def test_the_connection_cards_take_the_theme():
    from PySide6.QtGui import QImage
    from serpentine3d.ui import theme
    from serpentine3d.ui.connection_choice import ConnectionChoice
    card = ConnectionChoice("ChatGPT", "Use your account", "account")
    card.resize(140, 58)
    image = QImage(card.size(), QImage.Format.Format_ARGB32)
    image.fill(0)
    card.render(image)
    fill = image.pixelColor(70, 50)
    assert fill.name() == theme.tok("sf2")
