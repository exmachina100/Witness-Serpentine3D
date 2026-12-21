"""Witness Mini 3D has a dark and a light theme, both on Witness orange.

The choice lives in Settings > Display > Theme. Serpentine's old literal
colours in other panels go through theme.css()/col(), which give each one
the colour of the same role in the active theme.
"""

import json

import pytest

from serpentine3d.ui import theme


@pytest.fixture(autouse=True)
def _back_to_dark():
    yield
    theme.set_theme("light")


def test_both_themes_build_a_style_sheet_on_the_witness_accent():
    for name in ("dark", "light"):
        qss = theme.set_theme(name)
        assert theme.THEME == name
        assert "#ff4d00" in qss and "$" not in qss, "every token filled in"
        assert "#d9a441" not in qss, "no Serpentine gold left"


def test_light_is_the_edge_concept_and_the_default(tmp_path, monkeypatch):
    monkeypatch.setenv("SERP3D_CONFIG", str(tmp_path / "settings.json"))
    assert theme.saved_theme() == "light"
    theme.set_theme("light")
    assert theme.tok("sf") == "#f7f7f6" and theme.tok("tx") == "#17171a"
    assert theme.ACCENT == "#c43d00", "accent text that reads on paper"
    assert theme.LIGHT_VIEW, "pale view: linework in dark ink"
    theme.set_theme("dark")
    assert not theme.LIGHT_VIEW


def test_old_literal_colours_follow_the_theme():
    theme.set_theme("dark")
    assert theme.css("color: #D9A441; background: #26272b") == (
        "color: #ff4d00; background: #141417")
    theme.set_theme("light")
    assert theme.css("color: #cfd0d2; background: #26272b") == (
        "color: #17171a; background: #f7f7f6")
    assert theme.col("#7fb3d8") == "#7fb3d8", "colours with a meaning stay"


def test_the_reference_palettes_are_themes_too():
    for name, accent in (("lime", "#c6e80c"), ("sage", "#1f9e6e"),
                         ("halo", "#d6352b")):
        qss = theme.set_theme(name)
        assert theme.THEME == name and accent in qss
        assert "$" not in qss
        assert max(theme.VIEWPORT_BG_TOP) < 0.75, "pale curves still show"
        assert name in theme.THEME_LABELS
    theme.set_theme("lime")
    assert theme.css("color: #d9a441") == "color: #c6e80c"
    assert theme.ACCENT == "#5f7300", "accent text stays readable on white"


def test_settings_offers_every_theme(tmp_path, monkeypatch):
    monkeypatch.setenv("SERP3D_CONFIG", str(tmp_path / "settings.json"))
    assert list(theme.THEMES) == ["dark", "light", "lime", "sage", "halo"]


def test_the_saved_choice_is_the_theme(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"display": {"theme": "dark"}}))
    monkeypatch.setenv("SERP3D_CONFIG", str(path))
    assert theme.saved_theme() == "dark"
    path.write_text(json.dumps({"display": {"theme": "sepia"}}))
    assert theme.saved_theme() == "light", "an unknown name falls back"


def test_the_mark_is_the_witness_tiny5_w():
    from serpentine3d.ui import splash
    assert splash._W_GLYPH == ("X.X.X", "X.X.X", "X.X.X", ".X.X.", ".X.X.")
    assert b"#ff4d00" in splash._MARK_SVG and b"#0f0f11" in splash._MARK_SVG
    assert b"#0f0f11" not in splash._GLYPH_SVG, "the bare W has no tile"


def test_tool_buttons_get_a_quiet_tint_that_fades(_qapp):
    """Hover fades a faint tint in behind an icon button; motion off makes
    it instant; a text button never gets a background."""
    from PySide6.QtCore import QEvent
    from PySide6.QtGui import QIcon, QPixmap
    from PySide6.QtWidgets import QToolButton
    from serpentine3d.ui.motion import QuietTint
    tint = QuietTint(animate=False)
    icon_button = QToolButton()
    pm = QPixmap(8, 8)
    icon_button.setIcon(QIcon(pm))
    tint.eventFilter(icon_button, QEvent(QEvent.Type.Enter))
    assert tint.level(icon_button) == 1.0
    tint.eventFilter(icon_button, QEvent(QEvent.Type.Leave))
    assert tint.level(icon_button) == 0.0
    animated = QuietTint(animate=True)
    animated.eventFilter(icon_button, QEvent(QEvent.Type.Enter))
    assert animated.level(icon_button) < 1.0, "it fades rather than jumps"


def test_the_moi_palette_shows_names_under_icons_by_family(_qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QPushButton, QToolButton
    from serpentine3d.ui.tool_palette import LABELLED_H, LABELLED_W, ToolPalette
    groups = [[("Line", "line"), ("Curve", "curve")], [("Box", "box")]]
    pal = ToolPalette(groups, lambda c: None, columns=3, labelled=True,
                      headings=["Curves", "Solids"])
    buttons = pal.findChildren(QToolButton)
    assert all(b.size().toTuple() == (LABELLED_W, LABELLED_H) for b in buttons)
    assert all(b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextUnderIcon
               for b in buttons if not b.icon().isNull())
    assert [h.text() for h in pal.findChildren(QPushButton)] == ["Curves",
                                                                 "Solids"]
    line, curve, box = buttons
    assert line.isVisibleTo(pal) and not box.isVisibleTo(pal), (
        "a stack: only the open family shows its tools")
    pal.open_family_of("box")
    assert box.isVisibleTo(pal) and not line.isVisibleTo(pal)


def test_the_info_card_says_what_you_are_working_on(_qapp):
    from types import SimpleNamespace as NS
    from serpentine3d.ui.tool_info import describe
    prompt = NS(text=lambda: "Pick curves in order")
    win = NS(command_line=NS(prompt_label=prompt),
             processor=NS(active=NS(label="Loft", name="loft")),
             selection=NS(objects=lambda: []), scene=NS())
    assert describe(win) == ("Tool", "Loft", "Pick curves in order")
    win.processor.active = None
    win.selection = NS(objects=lambda: [NS(kind="surface", name="", layer_id="")] * 3)
    assert describe(win)[:2] == ("Selected", "03")
    win.selection = NS(objects=lambda: [])
    assert describe(win)[0] == "Ready"
