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
    stage.show_view("split")
    assert len(w.aux_docks) == 3
    assert stage.views.tabs["split"].isChecked()
    assert w._primary_dock.titleBarWidget() is stage._primary_title
    stage.show_view("perspective")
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


def test_short_status_news_shows_by_the_file_name(stage_win):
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
