"""The app's palette comes from the theme: no blue left from Qt or Windows."""

import pytest
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from serpentine3d.ui import theme

R = QPalette.ColorRole


def _bluish(colour: QColor) -> bool:
    return colour.blue() > colour.red() + 25 and colour.blue() > colour.green() + 10


@pytest.mark.parametrize("name", list(theme.PALETTES))
def test_no_role_of_the_palette_is_blue(name):
    palette = theme.palette_for(name)
    for role in (R.Highlight, R.Link, R.LinkVisited, R.Window, R.Base,
                 R.Button, R.ToolTipBase):
        colour = palette.color(QPalette.ColorGroup.Active, role)
        assert not _bluish(colour), (name, role, colour.name())


@pytest.mark.parametrize("name", list(theme.PALETTES))
def test_selection_and_links_use_the_accent(name):
    pal = theme.PALETTES[name]
    palette = theme.palette_for(name)
    assert palette.color(R.Highlight).name() == pal["acc_soft"]
    assert palette.color(R.Link).name() == pal["acc_text"]


def test_applying_a_theme_sets_the_app_palette(_qapp):
    app = QApplication.instance()
    before = theme.THEME
    sheet, palette = app.styleSheet(), QPalette(app.palette())
    try:
        theme.apply_theme(app, "light")
        assert app.palette().color(R.Highlight).name() == \
            theme.PALETTES["light"]["acc_soft"]
    finally:
        # Leave the app as it was found: later tests expect no sheet.
        theme.set_theme(before)
        app.setStyleSheet(sheet)
        app.setPalette(palette)
