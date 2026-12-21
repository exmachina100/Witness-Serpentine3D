"""Witness Mini 3D themes: Witness graphite (dark) and Witness paper
(light) on Witness orange, and three light themes taken from reference
palettes: Signal lime, Sage and Halo. The active theme is read from
Settings > Display > Theme when this module is first imported, so that every
module-level constant here (and every style sheet other modules build from
them) already holds the right colours when the first window is made.

Other modules still name some of Serpentine's old colours as hex literals.
`css()` and `col()` turn each of those into the colour that has the same
role in the active theme, so those panels follow the theme as well.
"""

# viewport colors (linear-ish RGB floats); set_theme() replaces them.
VIEWPORT_BG_TOP = (0.085, 0.085, 0.10)
VIEWPORT_BG_BOTTOM = (0.045, 0.045, 0.055)
# A text background is the drawing's own colour, the middle of its gradient,
# so it reads as a gap cut out of whatever lies behind the lettering.
TEXT_BACKGROUND = tuple((a + b) / 2 for a, b in zip(VIEWPORT_BG_TOP,
                                                    VIEWPORT_BG_BOTTOM))
GRID_MINOR = (1.0, 1.0, 1.0, 0.045)
GRID_MAJOR = (1.0, 1.0, 1.0, 0.095)
GRID_AXIS_X = (0.90, 0.33, 0.29, 0.85)
GRID_AXIS_Y = (0.42, 0.75, 0.29, 0.85)
SELECTION_COLOR = (1.0, 0.30, 0.0)            # Witness orange
# The selection while Properties shows something else, a picked layer say:
# still selected, still orange, but about half way back towards the
# background, so full orange keeps meaning "this is what Properties edits".
HELD_SELECTION_COLOR = (0.58, 0.22, 0.06)
ACCENT = "#ff4d00"

# Control points, when they are on. Cool, because everything else in the
# viewport is not: curves are white or their layer colour and the selection is
# gold, so a cool blue marker cannot be mistaken for a bit of the drawing.
# White markers were the trouble to begin with — a control point drawn white
# sits on a white curve and disappears into it. EDGE is the dark border drawn
# round each marker, which is what keeps it legible on a pale object as well
# as against the background; NET is the control polygon joining them, kept
# quiet so the points read louder than the lines between them.
CONTROL_POINT = (0.99, 0.99, 0.98)      # paper white, in an accent ring
CONTROL_POINT_EDGE = (0.04, 0.06, 0.09, 0.95)
CONTROL_NET = (0.42, 0.42, 0.46, 0.45)  # a quiet hairline

# Smart guides. A guide along a CPlane axis takes that axis's colour from the
# grid, so the line you are on says which way it runs. A direction borrowed
# from an edge (parallel, perpendicular) is lavender, as far from gold, white
# and control point blue as the palette goes; extensions and angle steps are
# a quiet grey. A tracked point is a pale cross: there to be lined up with,
# not acted on.
GUIDE_PARALLEL = (0.71, 0.55, 0.86)
GUIDE_OTHER = (0.64, 0.65, 0.67)
TRACKED_POINT = (0.90, 0.91, 0.92, 0.85)
TRACKED_POINT_PAPER = (0.16, 0.20, 0.25, 0.85)   # the same, on a pale sheet

# Direction arrows, while Dir is running. Green, because the two things it can
# be showing you at once are a curve's direction and a surface's normal, and
# both have to stand out against a drawing that is already white, gold and
# control point blue.
DIRECTION_ARROW = (0.40, 0.95, 0.50, 0.95)
# What a command such as Join or Explode just made lights up white for a
# moment and settles back to gold, so a change that looks like nothing on
# screen is still seen.
CHANGE_FLASH = (1.0, 1.0, 1.0)
CHANGE_FLASH_HOLD = 0.06          # fully white this long
CHANGE_FLASH_SECONDS = 0.19       # back to gold by then

# The arrow on a clipping plane, pointing at the half of the model it takes
# away. Magenta because it is the one colour left: the drawing is white, the
# selection gold, control points blue and direction arrows green, and this
# arrow has to be readable while sitting on top of a plane that is often
# selected and being dragged. PAUSED is the same arrow on a plane that has
# been switched off: half strength reads as a plan rather than a cut, and
# any fainter than this disappears entirely against a pale face, which is
# where a paused plane usually sits.
CLIP_NORMAL = (0.95, 0.40, 0.85, 0.95)
CLIP_NORMAL_PAUSED = (0.95, 0.40, 0.85, 0.55)

ACCENT_DIM = "#a8380a"
# Secondary text: a heading, a hint, a row that is switched off.
# The same grey QSS spells out below for headers and placeholders,
# named here because a widget that dims a row has to reach for it in
# code, and Qt's own disabled grey is not what this window paints.
TEXT_MUTED = "#a1a1aa"

# Panel spacing, shared so Properties and Layers line up with each other and
# with the layers mockup they were drawn from: a page stands this far in from
# its sides, and a list row is this tall.
PANEL_INSET = 10
LIST_ROW_HEIGHT = 28
SEAM = "#0b0b0d"               # the dark line between two parts of a panel

# Shaded-mode lighting. SHADED_AMBIENT mirrors a constant hardcoded in
# viewport.MESH_FRAG (`uColor * (0.40 + 0.60 * diff)`); a test pins the two
# together. FILL_FLOOR is what a pure black object is shaded as, and colours
# at or above FILL_KNEE are left exactly as they are. The floor must stay
# below the knee: the two ends define a ramp, and a floor above the knee tips
# it backwards, rendering pure black lighter than dark grey.
SHADED_AMBIENT = 0.40
FILL_FLOOR = 0.42
FILL_KNEE = 0.50


def shaded_fill(color):
    """The colour to shade a surface with, lifted clear of black.

    Shading is multiplicative, so a black object has nothing left to shade: it
    came out flat black against a background that is itself nearly black
    (0.10-0.18) and read as a hole rather than a solid — you had to change the
    layer colour to see the model at all. Rhino keeps black-layer objects
    legible in shaded mode; this does the same, adding grey to colours below
    the knee and more of it the darker they are.

    Gated on the largest channel rather than luminance, so saturated hues that
    are dark in luminance but perfectly visible — pure blue most of all — are
    left alone. Only the fill is lifted: edges keep the object's true colour,
    so a black object still draws black wireframe over a grey surface.
    """
    r, g, b = color[0], color[1], color[2]
    v = max(r, g, b)
    if v >= FILL_KNEE:
        return (r, g, b)
    lift = FILL_FLOOR * (1.0 - v / FILL_KNEE)
    return (min(1.0, r + lift), min(1.0, g + lift), min(1.0, b + lift))


# Fixed-pitch faces to name in a style sheet where the "monospace" alias names
# nothing, each platform's own coding font first.
MONO_FAMILIES = ("Witness Mono", "Menlo", "SF Mono", "Consolas", "Cascadia Mono",
                 "DejaVu Sans Mono", "Liberation Mono", "Courier New")


def _monospace_alias():
    """The installed family the "monospace" alias comes to, or None.

    Linux has fontconfig's alias, which someone may have pointed at a face
    of their own. Windows has no font by that name, and Qt's stand-in there
    is the proportional default, so it counts only when it is fixed pitch.
    """
    from PySide6.QtGui import QFont, QFontDatabase, QFontInfo
    asked = QFont("monospace")
    asked.setStyleHint(QFont.StyleHint.Monospace)
    found = QFontInfo(asked)
    if found.fixedPitch() and QFontDatabase.hasFamily(found.family()):
        return found.family()
    return None


def mono_family() -> str:
    """An installed fixed-pitch family, for a style sheet's font-family.

    A style sheet that says `font-family: monospace` drew in the proportional
    default on Windows: the alias names nothing there, and a style sheet
    carries no style hint for Qt to fall back on. A family that is really
    installed is matched exactly everywhere.
    """
    from PySide6.QtGui import QFontDatabase
    load_fonts()
    alias = _monospace_alias()
    if alias:
        return alias
    for family in MONO_FAMILIES:
        if (QFontDatabase.hasFamily(family)
                and QFontDatabase.isFixedPitch(family)):
            return family
    return "monospace"

# ---------------------------------------------------------------- the themes
#
# Two palettes with the same roles, taken from Witness 3D's Soft Graphite
# theme (dark) and Witness AI's light surfaces (light). bg is the window
# behind everything, sf a panel, sf2 a field or a button, sf3 a raised or
# hovered one; bd and bd2 are hairlines; tx, tx2 and tx3 are body, secondary
# and quiet text; acc is the accent, acc_soft its tint behind what is on.
THEMES = ("dark", "light", "lime", "sage", "halo")
# What Settings > Display > Theme calls each one.
THEME_LABELS = {
    "dark": "Witness dark", "light": "Witness light",
    "lime": "Signal lime", "sage": "Sage", "halo": "Halo",
}

PALETTES = {
    "dark": {
        "bg": "#0b0b0d", "sf": "#141417", "sf2": "#1b1b1f", "sf3": "#26262c",
        "bd": "#1f1f24", "bd2": "#2c2c33", "hover": "#222227",
        "tx": "#ededef", "tx2": "#a1a1aa", "tx3": "#6b6b74",
        "acc": "#ff4d00", "acc_hover": "#ff6a2b", "acc_soft": "#3a1a0d",
        "acc_text": "#ff8a5c", "acc_dim": "#a8380a", "on_acc": "#ffffff",
    },
    # Witness light is the Edge concept: paper, mist and ink, hairlines,
    # and the orange only where something is on.
    "light": {
        "bg": "#efeff0", "sf": "#f7f7f6", "sf2": "#ffffff", "sf3": "#ececee",
        "bd": "#e4e4e6", "bd2": "#d4d4d8", "hover": "#efeff0",
        "tx": "#17171a", "tx2": "#55555d", "tx3": "#6b6b74",
        "acc": "#ff4d00", "acc_hover": "#ff6a2b", "acc_soft": "#ffeee6",
        "acc_text": "#c43d00", "acc_dim": "#f5b79d", "on_acc": "#ffffff",
        "accent_const": "#c43d00",
    },
    # Signal lime: lilac-grey glass, ink text, a lime that fills and never
    # carries small text (acc_text is a deep olive that reads on white).
    "lime": {
        "bg": "#e7e6ec", "sf": "#f1f0f4", "sf2": "#ffffff", "sf3": "#e2e1e8",
        "bd": "#dad9e0", "bd2": "#c8c7cf", "hover": "#ebeaf0",
        "tx": "#111113", "tx2": "#55555d", "tx3": "#76767f",
        "acc": "#c6e80c", "acc_hover": "#d6f53a", "acc_soft": "#eef8bf",
        "acc_text": "#4f5e00", "acc_dim": "#b3cf2a", "on_acc": "#111113",
        # Other panels draw ACCENT as text too, so lime gives them a
        # deeper olive that still reads as the accent on white.
        "accent_const": "#5f7300",
    },
    # Sage: concrete white, deep and mid greens.
    "sage": {
        "bg": "#eceeea", "sf": "#f6f7f4", "sf2": "#ffffff", "sf3": "#e3e8e2",
        "bd": "#dde3dc", "bd2": "#c7d0c6", "hover": "#edf1ec",
        "tx": "#14231d", "tx2": "#4b5852", "tx3": "#727d77",
        "acc": "#1f9e6e", "acc_hover": "#22b07b", "acc_soft": "#d8efe2",
        "acc_text": "#146b4b", "acc_dim": "#8acdad", "on_acc": "#ffffff",
    },
    # Halo: paper white, soft greys and one red.
    "halo": {
        "bg": "#f0f0ef", "sf": "#f8f8f7", "sf2": "#ffffff", "sf3": "#e8e8e7",
        "bd": "#e1e1df", "bd2": "#cdcdcb", "hover": "#efefee",
        "tx": "#232325", "tx2": "#5f5f64", "tx3": "#7e7e83",
        "acc": "#d6352b", "acc_hover": "#e4473d", "acc_soft": "#fbe3e1",
        "acc_text": "#ad281f", "acc_dim": "#eba29d", "on_acc": "#ffffff",
    },
}

# What the 3D view and the drawing colours become in each theme. The light
# theme keeps a mid-grey studio viewport: layer colours default to a pale
# grey and curves are white until coloured, so a white view would lose them.
_VIEW = {
    "dark": dict(
        VIEWPORT_BG_TOP=(0.085, 0.085, 0.10),
        VIEWPORT_BG_BOTTOM=(0.045, 0.045, 0.055),
        GRID_MINOR=(1.0, 1.0, 1.0, 0.045), GRID_MAJOR=(1.0, 1.0, 1.0, 0.095),
        SELECTION_COLOR=(1.0, 0.30, 0.0),
        HELD_SELECTION_COLOR=(0.58, 0.22, 0.06)),
    "light": dict(
        VIEWPORT_BG_TOP=(0.985, 0.985, 0.98),
        VIEWPORT_BG_BOTTOM=(0.875, 0.878, 0.894),
        GRID_MINOR=(0.0, 0.0, 0.0, 0.035), GRID_MAJOR=(0.0, 0.0, 0.0, 0.07),
        SELECTION_COLOR=(1.0, 0.30, 0.0),
        HELD_SELECTION_COLOR=(0.72, 0.36, 0.20)),
    "lime": dict(
        VIEWPORT_BG_TOP=(0.70, 0.70, 0.74),
        VIEWPORT_BG_BOTTOM=(0.55, 0.55, 0.60),
        GRID_MINOR=(0.0, 0.0, 0.0, 0.07), GRID_MAJOR=(0.0, 0.0, 0.0, 0.15),
        SELECTION_COLOR=(0.84, 0.97, 0.08),
        HELD_SELECTION_COLOR=(0.62, 0.70, 0.22)),
    "sage": dict(
        VIEWPORT_BG_TOP=(0.66, 0.69, 0.67),
        VIEWPORT_BG_BOTTOM=(0.50, 0.54, 0.52),
        GRID_MINOR=(0.0, 0.0, 0.0, 0.07), GRID_MAJOR=(0.0, 0.0, 0.0, 0.15),
        SELECTION_COLOR=(0.20, 0.88, 0.58),
        HELD_SELECTION_COLOR=(0.24, 0.55, 0.42)),
    "halo": dict(
        VIEWPORT_BG_TOP=(0.72, 0.72, 0.72),
        VIEWPORT_BG_BOTTOM=(0.57, 0.57, 0.58),
        GRID_MINOR=(0.0, 0.0, 0.0, 0.07), GRID_MAJOR=(0.0, 0.0, 0.0, 0.15),
        SELECTION_COLOR=(0.92, 0.22, 0.16),
        HELD_SELECTION_COLOR=(0.68, 0.34, 0.30)),
}

# Serpentine's own colours, still written as literals in some panels, by the
# role each one plays. css() and col() look a literal up here.
_ROLES = {
    "#1b1c1f": "bg", "#1e1f22": "sf2", "#232427": "sf", "#232428": "sf",
    "#26272b": "sf", "#2b2c30": "sf", "#2c2d32": "sf2", "#2e2f34": "sf2",
    "#34353b": "sf3", "#35363c": "sf3", "#3a3b40": "bd2", "#3a3b41": "bd2",
    "#3d3e44": "bd2", "#3f4047": "hover", "#45464d": "bd2", "#4a4b52": "bd2",
    "#55565e": "tx3", "#6b6c72": "tx3", "#85868a": "tx2", "#9a9b9e": "tx2",
    "#a4a6ab": "tx2", "#cfd0d2": "tx", "#cfcfd2": "tx", "#e6e6e8": "tx",
    "#e6e7e9": "tx", "#e8e8ea": "tx", "#e8e9ea": "tx", "#ececee": "tx",
    "#d9a441": "acc", "#d8b44a": "acc", "#aa8b49": "acc_dim",
    "#dbc087": "acc_text", "#e6d896": "acc_text", "#f0d9a8": "acc_text",
    "#8a6a2f": "acc_dim", "#4a3f28": "acc_soft",
    # panels: the command workspace, library, capsule, view card, app
    "#1a1b1f": "bg", "#1d1b16": "sf2", "#202226": "sf", "#212226": "sf",
    "#242529": "sf", "#2a2b30": "sf2", "#2f3035": "sf2", "#303236": "bd2",
    "#33343a": "bd2", "#33363a": "bd2", "#383a3c": "bd2", "#393a40": "bd2",
    "#2b3b4d": "sf3", "#2c343f": "sf3",
    # the assistant's teal tints, which become the accent's
    "#202b28": "acc_soft", "#29473f": "acc_soft", "#294b42": "acc_soft",
    "#39372f": "acc_soft", "#477d73": "acc_dim", "#4c8273": "acc_dim",
    "#50766b": "acc_dim", "#867352": "acc_dim", "#7d6546": "acc_dim",
    "#9bd3c3": "acc_text", "#a9dfce": "acc_text", "#d0e5dc": "acc_text",
    "#efe1c6": "acc_text", "#fbf3e4": "acc_text",
    "#c9a867": "acc", "#e6b65a": "acc_hover",
    # greys of text and icon strokes
    "#5c5f65": "tx3", "#5d5646": "tx3", "#626b70": "tx3", "#62676b": "tx3",
    "#657d98": "tx3", "#6a6b70": "tx3", "#6a6b72": "tx3", "#74757b": "tx3",
    "#7a7b80": "tx3", "#8a8272": "tx2", "#8fa3b8": "tx2", "#9ca6ad": "tx2",
    "#adb3b4": "tx2", "#b8b9bd": "tx2", "#b9b9bd": "tx2", "#bacbdf": "tx2",
    "#c8c9cc": "tx", "#c9cacd": "tx", "#c9ccd1": "tx", "#d4d6d5": "tx",
    "#e0e6e5": "tx", "#e7e7de": "tx",
}

_QSS_TEMPLATE = """
* { outline: none; }

QMainWindow { background-color: $sf; }
QWidget {
    background-color: $sf;
    color: $tx;
    font-size: 13px;
    font-weight: 300;
    selection-background-color: $acc_soft;
    selection-color: $tx;
}
QMainWindow::separator { background: $bg; width: 6px; height: 6px; }
QMainWindow::separator:hover { background: $acc; }

QDockWidget { color: $tx2; titlebar-close-icon: none; font-size: 12px; }
QDockWidget::title {
    background: $sf; padding: 10px 14px; border-bottom: 1px solid $bd;
}
/* Editorial side panels: read like a page, on the panel itself, a
   hairline between them and the view. Cards are for Review, not here. */
QDockWidget > QWidget { background: $sf; border: none; border-left: 1px solid $bd; }

QToolBar { background: $sf; border: none; spacing: 2px; padding: 6px; }
QToolBar::separator { background: $bd; width: 1px; margin: 6px 4px; }
/* The tool rail: the Edge column, on the panel itself, a hairline beside
   the view and no box. */
QToolBar#toolPalette {
    background: $sf; border: none; border-left: 1px solid $bd;
    border-right: 1px solid $bd; margin: 0; padding: 8px 6px;
}
QToolBar#toolPalette QWidget { background: transparent; }
QToolBar#toolPalette QFrame[frameShape="4"] { color: $bd2; background: $bd2; max-height: 1px; }
QWidget#brandMark, QWidget#brandMark QLabel { background: transparent; }

/* Quiet states: hover and on change the ink only. The faint tint behind
   a tool fades in and out (ui/motion.py); nothing here fills a button. */
QToolButton {
    background: transparent; border: none;
    border-radius: 8px; padding: 6px; color: $tx2;
}
QToolButton:hover { color: $tx; }
QToolButton:pressed, QToolButton:checked { color: $acc_text; }

QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QDoubleSpinBox {
    background: $sf2; border: 1px solid $bd2; border-radius: 6px;
    padding: 6px 10px; color: $tx;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus,
QSpinBox:focus, QDoubleSpinBox:focus { border-color: $acc; }

QListWidget, QTreeWidget, QTableWidget, QTreeView, QListView {
    background: $sf; border: none; alternate-background-color: $sf;
}
QListWidget::item, QTreeWidget::item, QTreeView::item {
    padding: 5px 6px; border-radius: 6px;
}
QListWidget::item:hover, QTreeWidget::item:hover, QTreeView::item:hover {
    background: $hover;
}
QListWidget::item:selected, QTreeWidget::item:selected,
QTreeView::item:selected, QTableWidget::item:selected {
    background: $acc_soft; color: $tx;
}
QTableWidget QLineEdit { padding: 0 6px; border-radius: 0; }
QHeaderView::section {
    background: $sf; border: none; border-bottom: 1px solid $bd;
    padding: 6px 8px; color: $tx3; font-weight: 400;
}

/* Text buttons are plain text: no box, no fill. Hover darkens the ink, the
   main action is in the accent, and a 1 px line marks what is on. */
QPushButton {
    background: transparent; border: none; border-bottom: 1px solid transparent;
    border-radius: 0; padding: 6px 10px; color: $tx2;
}
QPushButton:hover { color: $tx; }
QPushButton:pressed { color: $acc_text; }
QPushButton:checked { color: $acc_text; border-bottom-color: $acc; }
QPushButton:default { color: $acc_text; font-weight: 400; }
QPushButton:default:hover { color: $acc; }
QPushButton:disabled { color: $bd2; }

QToolButton[framed="true"] {
    background: transparent; border: none; padding: 5px 10px; color: $tx2;
}
QWidget#popupButtons { background: transparent; }
QToolButton[framed="true"]:hover { color: $tx; }
QToolButton[framed="true"]:pressed { color: $acc_text; }
QPushButton#toolFamily {
    color: $tx3; background: transparent; border: none; text-align: left;
    padding: 4px 2px;
}
QPushButton#toolFamily:hover { color: $tx; }
QPushButton#toolFamily[open="true"] { color: $acc_text; }

/* Tabs read as a segmented control: a quiet track, the chosen one raised
   with the accent under it. */
QTabWidget::pane { border: none; }
QTabBar { background: transparent; }
QTabBar::tab {
    background: transparent; color: $tx3; padding: 7px 12px; margin: 0 2px;
    border: none; border-bottom: 1px solid transparent;
}
QTabBar::tab:hover { color: $tx; }
QTabBar::tab:selected { color: $acc_text; border-bottom-color: $acc; }

QSlider::groove:horizontal {
    height: 4px; background: $sf3; border: none; border-radius: 2px;
}
QSlider::sub-page:horizontal { background: $acc; border-radius: 2px; }
QSlider::handle:horizontal {
    background: $sf2; border: 1px solid $bd2; width: 14px;
    margin: -6px 0; border-radius: 8px;
}
QSlider::handle:horizontal:hover { border-color: $acc; }

QMenuBar { background: $sf; padding: 4px 6px; border-bottom: 1px solid $bd; }
QMenuBar::item { padding: 6px 10px; background: transparent; border-radius: 6px; color: $tx2; }
QMenuBar::item:selected { background: $sf3; color: $tx; }
QMenu {
    background: $sf2; border: 1px solid $bd2; border-radius: 10px; padding: 6px;
}
QMenu::item { padding: 6px 26px 6px 12px; border-radius: 6px; }
QMenu::item:selected { background: $acc_soft; color: $tx; }
QMenu::item:disabled { color: $tx3; }
QMenu::separator { height: 1px; background: $bd; margin: 5px 8px; }

QToolTip {
    background: $sf3; color: $tx; border: 1px solid $bd2;
    border-radius: 6px; padding: 5px 8px;
}

QStatusBar { background: $sf; border-top: 1px solid $bd; color: $tx3; font-size: 11px; }
QStatusBar QLabel { background: transparent; color: $tx3; }

QScrollBar:vertical { background: transparent; width: 8px; margin: 2px; }
QScrollBar::handle:vertical { background: $sf3; border-radius: 4px; min-height: 24px; }
QScrollBar::handle:vertical:hover { background: $bd2; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QScrollBar:horizontal { background: transparent; height: 8px; margin: 2px; }
QScrollBar::handle:horizontal { background: $sf3; border-radius: 4px; min-width: 24px; }

QComboBox {
    background: $sf2; border: 1px solid $bd2; border-radius: 6px;
    padding: 5px 10px; color: $tx;
}
QComboBox:hover { border-color: $tx3; }
QComboBox::drop-down { border: none; width: 20px; }
QComboBox:disabled, QLineEdit:disabled { color: $tx3; border-color: $bd; }
QComboBox QAbstractItemView {
    background: $sf2; border: 1px solid $bd2; border-radius: 8px;
    selection-background-color: $acc_soft; selection-color: $tx; padding: 4px;
}

QGroupBox {
    border: 1px solid $bd; border-radius: 10px; margin-top: 14px; padding: 10px;
}
QGroupBox::title {
    subcontrol-origin: margin; left: 12px; padding: 0 4px; color: $tx2;
}

QLabel { background: transparent; }
QLabel#commandPrompt { color: $acc_text; font-weight: 400; }
QPushButton[link="true"] {
    background: transparent; border: none; padding: 2px 0; min-height: 0;
    color: $acc_text; text-align: left;
}
QPushButton[link="true"]:hover { color: $acc_hover; text-decoration: underline; }
QPushButton[link="true"]:disabled { color: $acc_dim; }
QLabel#commandEcho { color: $tx2; font-family: "Witness Mono", monospace; }
/* The command line is a hairline, Edge style: no box, one line under it. */
QWidget#workspaceComposer QLineEdit, QWidget#workspaceComposer QPlainTextEdit,
QLineEdit#workspaceComposer, QPlainTextEdit#workspaceComposer {
    background: transparent; border: none; border-bottom: 1px solid $bd2;
    border-radius: 0; padding: 6px 2px; font-family: "Witness Mono", monospace;
}
QWidget#workspaceComposer QLineEdit:focus, QLineEdit#workspaceComposer:focus,
QPlainTextEdit#workspaceComposer:focus { border-bottom-color: $acc; }

QCheckBox, QRadioButton { background: transparent; spacing: 8px; }
QCheckBox::indicator {
    width: 15px; height: 15px; border: 1px solid $bd2;
    border-radius: 4px; background: $sf2;
}
QCheckBox::indicator:hover { border-color: $acc; }
QCheckBox::indicator:checked { background: $acc; border-color: $acc; }
"""

THEME = "light"
QSS = ""
# True when the 3D view is pale: it then draws linework in dark ink, the way
# a drawing sheet does, so pale layer colours still read.
LIGHT_VIEW = True
DEFAULT_THEME = "light"


def _hex_lookup(name: str) -> dict:
    pal = PALETTES[name]
    return {old: pal[role] for old, role in _ROLES.items()}


_LOOKUP = _hex_lookup("light")


def tok(role: str) -> str:
    """A colour of the active theme by its role: "bg", "tx2", "acc" ..."""
    return PALETTES[THEME][role]


def label_font(base=None, size: float | None = None):
    """The Witness label: small capitals, tracked wide, regular weight.

    Shown in capitals by the font, so the text itself (what tests, search
    and screen readers see) keeps its own case.
    """
    from PySide6.QtGui import QFont
    font = QFont(base) if base is not None else QFont()
    font.setCapitalization(QFont.Capitalization.AllUppercase)
    font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 114)
    if size:
        font.setPointSizeF(size)
    return font


def css(text):
    """A style sheet with Serpentine's old literal colours in this theme's.

    Every other module passes the style sheets it builds through here, so a
    panel that still writes a colour as hex follows the theme too.
    """
    if not isinstance(text, str) or "#" not in text:
        return text
    import re
    return re.sub(r"#[0-9a-fA-F]{6}\b",
                  lambda m: _LOOKUP.get(m.group(0).lower(), m.group(0)), text)


def col(value):
    """One literal colour in this theme's terms, for QColor("#...")."""
    return css(value)


def set_theme(name: str) -> str:
    """Make `name` (one of THEMES) the active theme; return its QSS.

    Changes this module's colours. Code that reads them when it draws (the
    viewport, painted rows) follows at once; a style sheet a panel built
    earlier keeps its colours until the panel is made again.
    """
    global THEME, QSS, _LOOKUP, ACCENT, ACCENT_DIM, TEXT_MUTED, SEAM
    global VIEWPORT_BG_TOP, VIEWPORT_BG_BOTTOM, TEXT_BACKGROUND
    global GRID_MINOR, GRID_MAJOR, SELECTION_COLOR, HELD_SELECTION_COLOR
    global LIGHT_VIEW
    name = name if name in PALETTES else DEFAULT_THEME
    pal = PALETTES[name]
    view = _VIEW[name]
    THEME = name
    _LOOKUP = _hex_lookup(name)
    ACCENT, ACCENT_DIM, TEXT_MUTED, SEAM = (
        pal.get("accent_const", pal["acc"]), pal["acc_dim"], pal["tx2"],
        pal["bg"])
    VIEWPORT_BG_TOP = view["VIEWPORT_BG_TOP"]
    VIEWPORT_BG_BOTTOM = view["VIEWPORT_BG_BOTTOM"]
    TEXT_BACKGROUND = tuple((a + b) / 2 for a, b in zip(VIEWPORT_BG_TOP,
                                                        VIEWPORT_BG_BOTTOM))
    GRID_MINOR, GRID_MAJOR = view["GRID_MINOR"], view["GRID_MAJOR"]
    SELECTION_COLOR = view["SELECTION_COLOR"]
    LIGHT_VIEW = name == "light"
    HELD_SELECTION_COLOR = view["HELD_SELECTION_COLOR"]
    from string import Template
    QSS = Template(_QSS_TEMPLATE).safe_substitute(pal)
    return QSS


def saved_theme() -> str:
    """The theme chosen in Settings > Display (Witness light when none)."""
    try:
        from ..utils.config import Config
        name = (Config().get("display", "theme", default=DEFAULT_THEME)
                or DEFAULT_THEME)
    except Exception:  # noqa: BLE001 - a theme must never stop the app
        return DEFAULT_THEME
    return name if name in PALETTES else DEFAULT_THEME


def palette_for(name: str | None = None):
    """The theme as a QPalette, so that nothing falls back on Qt's or the
    system's own colours: no blue selection, focus ring, link or default
    button in a list, menu, message box or file dialog."""
    from PySide6.QtGui import QColor, QPalette
    pal = PALETTES.get(name or THEME, PALETTES[DEFAULT_THEME])
    c = {k: QColor(v) for k, v in pal.items() if str(v).startswith("#")}
    R = QPalette.ColorRole
    palette = QPalette()
    for group in (QPalette.ColorGroup.Active, QPalette.ColorGroup.Inactive,
                  QPalette.ColorGroup.Disabled):
        quiet = group == QPalette.ColorGroup.Disabled
        text = c["tx3"] if quiet else c["tx"]
        for role, colour in (
                (R.Window, c["bg"]), (R.WindowText, text),
                (R.Base, c["sf2"]), (R.AlternateBase, c["sf"]),
                (R.Text, text), (R.PlaceholderText, c["tx3"]),
                (R.Button, c["sf"]), (R.ButtonText, text),
                (R.BrightText, c["on_acc"]),
                (R.ToolTipBase, c["sf2"]), (R.ToolTipText, c["tx"]),
                (R.Highlight, c["acc_soft"]), (R.HighlightedText, c["tx"]),
                (R.Link, c["acc_text"]), (R.LinkVisited, c["acc_text"]),
                (R.Light, c["sf2"]), (R.Midlight, c["sf3"]),
                (R.Mid, c["bd2"]), (R.Dark, c["bd2"]), (R.Shadow, c["bd"])):
            palette.setColor(group, role, colour)
        if hasattr(R, "Accent"):            # Qt 6.6: the system accent
            palette.setColor(group, R.Accent, c["acc"])
    return palette


def apply_theme(app, name: str | None = None) -> None:
    """Put a theme (the saved one when no name) on the whole application."""
    qss = set_theme(name or saved_theme())
    app.setPalette(palette_for(THEME))
    app.setStyleSheet(qss)


set_theme(saved_theme())



# The Witness faces, bundled (SIL Open Font License 1.1, see ui/fonts):
# Inter for the interface, JetBrains Mono for the command line and code.
# They are registered under names of their own, so they never stand in for
# a family something else asks for: model text is cut from "sans", and a
# variable Inter answering for it would change the letters' outlines.
WITNESS_FONT = "Witness Inter"
WITNESS_MONO = "Witness Mono"
_FONTS_LOADED = False


def load_fonts() -> bool:
    """Register the bundled faces with Qt, once. True when Inter is there."""
    global _FONTS_LOADED
    from PySide6.QtGui import QFontDatabase
    if not _FONTS_LOADED:
        import os
        here = os.path.join(os.path.dirname(__file__), "fonts")
        # Inter Light and ExtraLight (the thin Witness text) beside the
        # regular cut, all as one family, "Witness Inter".
        for name in ("Inter.ttf", "InterLight.otf", "InterExtraLight.otf",
                     "JetBrainsMono.ttf"):
            path = os.path.join(here, name)
            if os.path.exists(path):
                QFontDatabase.addApplicationFont(path)
        _FONTS_LOADED = True
    return QFontDatabase.hasFamily(WITNESS_FONT)


def apply_interface_font(app, family: str) -> None:
    """The interface font onto the whole app ("" = the Witness default,
    Inter, or the system's own when Inter cannot load).

    Live-safe: widgets repolish on the font-change event. The kind line
    sets its own fixed-pitch font and keeps it — tests say so.
    """
    from PySide6.QtGui import QFont
    if not family and load_fonts():
        family = WITNESS_FONT
    font = QFont(family)
    if family == WITNESS_FONT:
        # Thin, crisp text (the Witness look): Inter Light throughout.
        font.setWeight(QFont.Weight.Light)
    app.setFont(font)


def apply_saved_interface_font(app) -> None:
    """The saved interface font (Settings → Display) onto the app.

    Called at startup, before any window is built, so everything inherits
    it from the beginning.
    """
    from ..utils.config import Config
    family = Config().get("display", "interface_font", default="") or ""
    apply_interface_font(app, family)
