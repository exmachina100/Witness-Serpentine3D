"""Witness Classic 3D has a dark and a light theme, both on Witness orange.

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
    theme.set_theme("dark")


def test_both_themes_build_a_style_sheet_on_the_witness_accent():
    for name, accent in (("dark", "#ff4d00"), ("light", "#e03c0c")):
        qss = theme.set_theme(name)
        assert theme.THEME == name
        assert theme.ACCENT == accent
        assert accent in qss and "$" not in qss, "every token filled in"
        assert "#d9a441" not in qss, "no Serpentine gold left"


def test_old_literal_colours_follow_the_theme():
    theme.set_theme("dark")
    assert theme.css("color: #D9A441; background: #26272b") == (
        "color: #ff4d00; background: #141417")
    theme.set_theme("light")
    assert theme.css("color: #cfd0d2; background: #26272b") == (
        "color: #17171a; background: #f6f6f8")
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


def test_light_keeps_a_grey_viewport_so_pale_curves_still_show():
    theme.set_theme("light")
    assert max(theme.VIEWPORT_BG_TOP) < 0.75
    assert theme.GRID_MAJOR[:3] == (0.0, 0.0, 0.0)


def test_the_saved_choice_is_the_theme(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"display": {"theme": "light"}}))
    monkeypatch.setenv("SERP3D_CONFIG", str(path))
    assert theme.saved_theme() == "light"
    path.write_text(json.dumps({"display": {"theme": "sepia"}}))
    assert theme.saved_theme() == "dark", "an unknown name falls back"


def test_the_mark_is_the_witness_tiny5_w():
    from serpentine3d.ui import splash
    assert splash._W_GLYPH == ("X.X.X", "X.X.X", "X.X.X", ".X.X.", ".X.X.")
    assert b"#ff4d00" in splash._MARK_SVG and b"#0f0f11" in splash._MARK_SVG
    assert b"#0f0f11" not in splash._GLYPH_SVG, "the bare W has no tile"
