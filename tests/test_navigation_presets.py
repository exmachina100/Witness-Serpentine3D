"""Settings › Navigation: the Witness (Rhino) and Blender presets."""

import math

import numpy as np
import pytest
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QKeyEvent, QWheelEvent
from PySide6.QtWidgets import QApplication

from serpentine3d.ui import navigation as nav
from serpentine3d.ui.camera import Camera
from serpentine3d.utils.config import Config

K = Qt.KeyboardModifier
PAD = K.KeypadModifier


@pytest.fixture(autouse=True)
def _real_default(monkeypatch):
    """These tests check the real default, not the suite's pinned one."""
    monkeypatch.delenv("SERP3D_NAV_PRESET", raising=False)


@pytest.fixture
def cfg(tmp_path):
    return Config(path=str(tmp_path / "settings.json"))


def test_the_witness_preset_is_rhino_style(cfg):
    nav.apply_preset(cfg, "witness")
    assert nav.preset_name(cfg) == "witness"
    assert nav.setting(cfg, "orbit_button") == "right"
    assert nav.setting(cfg, "rmb_click") == "enter"
    assert nav.setting(cfg, "zoom_to_cursor") is True
    assert nav.setting(cfg, "numpad") is False


def test_the_blender_preset(cfg):
    nav.apply_preset(cfg, "blender")
    assert nav.setting(cfg, "orbit_button") == "middle"
    assert nav.setting(cfg, "rmb_click") == "menu"
    assert nav.setting(cfg, "wheel_pan") is True
    assert nav.setting(cfg, "numpad") is True
    values = {k: nav.setting(cfg, k) for k in nav.KEYS}
    assert nav.matching_preset(values) == "blender"
    values["emulate_3button"] = True
    assert nav.matching_preset(values) == "custom"


def test_the_table_says_what_the_mouse_does(cfg):
    nav.apply_preset(cfg, "blender")
    rows = dict(nav.describe(cfg))
    assert rows["Orbit"] == "Middle drag"
    assert rows["Pan"].startswith("Shift")
    assert rows["Zoom"].startswith("Ctrl")
    assert rows["Right click"] == "Menu"


@pytest.mark.parametrize("key, mods, action", [
    (Qt.Key.Key_1, PAD, ("view", "front")),
    (Qt.Key.Key_1, PAD | K.ControlModifier, ("view", "back")),
    (Qt.Key.Key_3, PAD, ("view", "right")),
    (Qt.Key.Key_3, PAD | K.ControlModifier, ("view", "left")),
    (Qt.Key.Key_7, PAD, ("view", "top")),
    (Qt.Key.Key_7, PAD | K.ControlModifier, ("view", "bottom")),
    (Qt.Key.Key_5, PAD, ("projection",)),
    (Qt.Key.Key_9, PAD, ("opposite",)),
    (Qt.Key.Key_Plus, PAD, ("zoom", 1.0)),
    (Qt.Key.Key_Minus, PAD, ("zoom", -1.0)),
    (Qt.Key.Key_Period, PAD, ("frame",)),
])
def test_the_number_pad_keys(cfg, key, mods, action):
    nav.apply_preset(cfg, "blender")
    assert nav.key_action(cfg, key, mods, True) == action


def test_the_pad_turns_in_fifteen_degree_steps(cfg):
    nav.apply_preset(cfg, "blender")
    kind, d_az, d_el = nav.key_action(cfg, Qt.Key.Key_6, PAD, True)
    assert kind == "turn" and d_az == pytest.approx(math.radians(15))
    kind, d_az, d_el = nav.key_action(cfg, Qt.Key.Key_8, PAD, True)
    assert d_el == pytest.approx(math.radians(15))


def test_no_view_keys_without_the_setting_and_the_number_row_only_emulated(cfg):
    nav.apply_preset(cfg, "witness")
    assert nav.key_action(cfg, Qt.Key.Key_7, PAD, True) is None
    nav.apply_preset(cfg, "blender")
    assert nav.key_action(cfg, Qt.Key.Key_7, K.NoModifier, False) is None
    cfg.set("mouse", "emulate_numpad", True)
    assert nav.key_action(cfg, Qt.Key.Key_7, K.NoModifier, False) == \
        ("view", "top")


def _screen(camera, point):
    return camera.project(np.array([point]), 800, 600)[0][:2]


def test_orbit_about_a_pivot_keeps_the_pivot_still_on_screen():
    camera = Camera()
    camera.target = np.array([0.0, 0.0, 0.0])
    pivot = np.array([8.0, -3.0, 2.0])
    before = _screen(camera, pivot)
    camera.orbit_about(pivot, 40, 25)
    after = _screen(camera, pivot)
    assert np.allclose(before, after, atol=0.5)
    assert not np.allclose(camera.target, [0, 0, 0])


# -- in the window --------------------------------------------------------------

@pytest.fixture
def win(_qapp, monkeypatch):
    monkeypatch.setenv("SERP3D_SHELL", "stage")
    from serpentine3d.app import MainWindow
    w = MainWindow()
    w.resize(1200, 800)
    w.show()
    QApplication.processEvents()
    yield w
    nav.apply_preset(w.cfg, "blender")
    w.mark_saved()
    w.close()


def test_the_pad_turns_the_view_in_the_window(win):
    nav.apply_preset(win.cfg, "blender")
    win.activateWindow()
    QApplication.setActiveWindow(win)
    QApplication.processEvents()
    keys = win._view_keys
    event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_7, PAD)
    if QApplication.activeWindow() is not win:
        pytest.skip("no active window on this platform")
    assert keys.eventFilter(win.command_line.input, event)
    win.active_viewport.land_flight()           # the turn is animated
    assert win.active_viewport._view_name == "top"


def test_the_pad_leaves_numbers_being_typed_alone(win):
    nav.apply_preset(win.cfg, "blender")
    win.command_line.input.setText("10")
    event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_7, PAD)
    assert not win._view_keys.eventFilter(win.command_line.input, event)
    win.command_line.input.clear()


def test_ctrl_wheel_pans_in_the_blender_preset(win):
    nav.apply_preset(win.cfg, "blender")
    view = win.active_viewport
    before = view.camera.target.copy()
    distance = view.camera.distance
    event = QWheelEvent(QPointF(200, 200), QPointF(200, 200), QPoint(0, 0),
                        QPoint(0, 120), Qt.MouseButton.NoButton,
                        K.ControlModifier, Qt.ScrollPhase.NoScrollPhase,
                        False)
    view.wheelEvent(event)
    assert not np.allclose(view.camera.target, before)
    assert view.camera.distance == pytest.approx(distance)


def test_the_wheel_still_zooms_in_the_witness_preset(win):
    nav.apply_preset(win.cfg, "witness")
    view = win.active_viewport
    distance = view.camera.distance
    event = QWheelEvent(QPointF(200, 200), QPointF(200, 200), QPoint(0, 0),
                        QPoint(0, 120), Qt.MouseButton.NoButton,
                        K.ControlModifier, Qt.ScrollPhase.NoScrollPhase,
                        False)
    view.wheelEvent(event)
    assert view.camera.distance != pytest.approx(distance)


def test_the_orbit_button_follows_the_preset(win):
    view = win.active_viewport
    assert view._nav_button() == Qt.MouseButton.MiddleButton  # the default
    nav.apply_preset(win.cfg, "witness")
    assert view._nav_button() == Qt.MouseButton.RightButton


def test_the_settings_page_switches_presets(win):
    from serpentine3d.ui.settings_dialog import SettingsDialog
    dialog = SettingsDialog(win)
    try:
        nav.apply_preset(win.cfg, "witness")
        dialog.close()
        dialog = SettingsDialog(win)
        assert dialog.nav_preset.currentData() == "witness"
        index = dialog.nav_preset.findData("blender")
        dialog.nav_preset.setCurrentIndex(index)
        assert dialog.rb_middle.isChecked()
        assert dialog.nav_checks["numpad"].isChecked()
        assert dialog.nav_rmb.currentData() == "menu"
        assert nav.setting(win.cfg, "orbit_button") == "middle"
        assert "Middle drag" in dialog.nav_table.text()
        # one option changed: the preset reads Custom
        dialog.nav_checks["emulate_3button"].setChecked(True)
        assert dialog.nav_preset.currentData() == "custom"
        assert win.cfg.get("mouse", "preset") == "custom"
    finally:
        dialog.close()


def test_a_new_install_navigates_as_in_blender(cfg):
    assert nav.preset_name(cfg) == "blender"
    assert nav.setting(cfg, "orbit_button") == "middle"
    assert nav.setting(cfg, "rmb_click") == "menu"
    assert nav.setting(cfg, "numpad") is True


def test_a_file_saved_before_presets_starts_on_blender(tmp_path):
    """Old files held every default, Rhino's right button among them."""
    import json
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"mouse": {
        "orbit_button": "right", "orbit_speed": 1.5, "invert_scroll": True}}))
    cfg = Config(path=str(path))
    assert nav.preset_name(cfg) == "blender"
    assert nav.setting(cfg, "orbit_button") == "middle"
    assert cfg.get("mouse", "orbit_speed") == 1.5       # speeds stay
    assert cfg.get("mouse", "invert_scroll") is True


def test_a_chosen_preset_survives_a_restart(tmp_path):
    path = str(tmp_path / "settings.json")
    cfg = Config(path=path)
    nav.apply_preset(cfg, "witness")
    cfg.save()
    again = Config(path=path)
    assert nav.preset_name(again) == "witness"
    assert nav.setting(again, "orbit_button") == "right"
