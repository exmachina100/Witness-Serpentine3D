"""Thin-line icons for the stage's view and display toolbars.

The same drawings as the Edge / F mockups: a cube with the viewed face
shaded for the six side views (the far sides, Back, Left and Bottom, show
that face as a dashed line, as hidden edges are drawn), a camera for
Perspective, a cube for Isometric, frames for the layouts, and a sphere in
each way it can be drawn for the display modes.

Each icon is drawn from SVG path data in the theme's colours: the quiet
ink normally, the accent when on, and the full ink under the pointer.
"""

from __future__ import annotations

from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from . import theme

CUBE = "M12 3l8 4.5v9L12 21l-8-4.5v-9zM4 7.5l8 4.5 8-4.5M12 12v9"
_FACE = {"top": "M12 3l8 4.5-8 4.5-8-4.5z",
         "front": "M4 7.5l8 4.5v9l-8-4.5z",
         "right": "M20 7.5l-8 4.5v9l8-4.5z"}
_HIDDEN = {"bottom": "M4 16.5l8-4.5 8 4.5",
           "back": "M12 3v9l8 4.5",
           "left": "M12 3v9l-8 4.5"}
_SPHERE = "M12 4a8 8 0 1 0 0 16a8 8 0 1 0 0-16"
_HALF = "M12 4a8 8 0 0 1 0 16a8 8 0 0 1-4-14.9"

# name -> (outline, shaded face, dashed path, whole drawing dashed)
ICONS: dict[str, tuple[str, str, str, bool]] = {
    "perspective": ("M3 8h10v8H3zM13 10.5l8-4v11l-8-4", "", "", False),
    "isometric": (CUBE, "", "", False),
    "top": (CUBE, _FACE["top"], "", False),
    "bottom": (CUBE, "", _HIDDEN["bottom"], False),
    "front": (CUBE, _FACE["front"], "", False),
    "back": (CUBE, "", _HIDDEN["back"], False),
    "right": (CUBE, _FACE["right"], "", False),
    "left": (CUBE, "", _HIDDEN["left"], False),
    "single": ("M4 5h16v14H4z", "", "", False),
    "four": ("M4 5h16v14H4zM12 5v14M4 12h16", "", "", False),
    "maximize": ("M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5", "", "", False),
    "zoomextents": ("M10.5 6a4.5 4.5 0 1 0 0 9a4.5 4.5 0 1 0 0-9M14 14l5 5"
                    "M3 7V3h4M21 7V3h-4M3 17v4h4", "", "", False),
    "shaded": (_SPHERE, _HALF, "", False),
    "wireframe": (_SPHERE + "M4 12h16M12 4c-3.5 3-3.5 13 0 16"
                  "M12 4c3.5 3 3.5 13 0 16", "", "", False),
    "ghosted": (_SPHERE, "", "", True),
    "zebra": (_SPHERE + "M6.5 7.5l10 10M4.5 11.5l8 8M10.5 4.5l9 9",
              "", "", False),
    "curvature": ("M3 17c5-9 13-9 18 0M6.5 12.5V9M9.5 10.3V6.5M12 9.7V5.5"
                  "M14.5 10.3V6.5M17.5 12.5V9", "", "", False),
    "draft": ("M4 19h16M7 19l3-11h4l3 11M12 3v3M10.5 4.5L12 3l1.5 1.5",
              "", "", False),
    "technical": (CUBE, "", "", False),
    "rendered": (_SPHERE + "M8.5 9.5a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0",
                 _HALF, "", False),
    "raytraced": ("M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8M12 2v3M12 19v3M2 12h3"
                  "M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17"
                  "M17 7l2.1-2.1", "", "", False),
    "anaglyph": ("M3 12a4.5 4.5 0 1 0 9 0a4.5 4.5 0 1 0-9 0M12 12a4.5 4.5 "
                 "0 1 0 9 0a4.5 4.5 0 1 0-9 0", "", "", False),
}

# Tools the command icons do not draw, for the rail and the Library: the
# same thin line. One without a drawing gets its initials (`glyph`).
TOOLS: dict[str, str] = {
    "filletedge": "M4 20V10a6 6 0 0 1 6-6h10M4 20h16V4",
    "chamferedge": "M4 20V9l5-5h11M4 20h16V4",
    "filletcorners": "M4 20V9a5 5 0 0 1 5-5h11",
    "chamfercorners": "M4 20V9l5-5h11",
    "shell": "M4 5h16v14H4zM7.5 8.5h9v7h-9z",
    "section": "M4 8l8-4 8 4v8l-8 4-8-4zM3 13h18",
    "contour": "M4 8l8-4 8 4v8l-8 4-8-4zM4 11h16M4 14h16M4 17h16",
    "intersect": "M3 12a6 6 0 1 0 12 0a6 6 0 1 0-12 0M9 12a6 6 0 1 0 12 0a6 6 0 1 0-12 0",
    "offsetsrf": "M3 15c4-5 14-5 18 0M3 10c4-5 14-5 18 0",
    "cap": "M5 7a7 2.5 0 1 0 14 0a7 2.5 0 1 0-14 0M5 7v10M19 7v10",
    "extendsrf": "M4 16c3-4 7-4 10 0M14 16l6 0M17 13l3 3-3 3",
    "blendsrf": "M3 18c4 0 4-6 9-6s5-6 9-6",
    "blendcrv": "M3 18h5M16 6h5M8 18c4 0 4-12 8-12",
    "matchcrv": "M3 16c4-8 8-8 9-4M12 12c1 4 5 4 9-4M12 9v6",
    "untrim": "M4 5h16v14H4zM9 9l6 6M15 9l-6 6",
    "rebuild": "M3 17c4-10 14-10 18 0M7 11v.01M12 8v.01M17 11v.01",
    "divide": "M3 12h18M7 9v6M12 9v6M17 9v6",
    "extend": "M3 17C8 17 10 9 14 9M14 9h6M17 6l3 3-3 3",
    "closecrv": "M5 12a7 5 0 1 0 14 0a7 5 0 1 0-14 0M12 7v-3",
    "smooth": "M3 14l3-6 3 8 3-9 3 8 3-6 3 5M3 18c6-4 12-4 18 0",
    "project": "M5 4h14M12 4v9M9 10l3 3 3-3M3 17c6-3 12-3 18 0",
    "insertknot": "M3 15c4-8 14-8 18 0M12 7v6M9 10h6",
    "pipe": "M4 17C8 17 10 7 20 7M4 13C8 13 10 3 20 3M4 21C8 21 10 11 20 11",
    "patch": "M4 6c4 2 12 2 16 0M4 18c4-2 12-2 16 0M4 6v12M20 6v12",
    "edgesrf": "M4 4h16v16H4zM4 4c6 4 10 12 16 16",
    "tweencurves": "M3 7c6-3 12-3 18 0M3 17c6 3 12 3 18 0M3 12h18",
    "curveboolean": "M3 12a6 6 0 1 0 12 0a6 6 0 1 0-12 0M9 12a6 6 0 1 0 12 0",
    "unrollsrf": "M4 8c3-3 7-3 8 0v10c-1-3-5-3-8 0zM12 8h8v10h-8",
    "dupborder": "M4 5h16v14H4z",
    "extractisocurve": "M4 5h16v14H4zM12 5v14",
    "array": "M4 4h5v5H4zM15 4h5v5h-5zM4 15h5v5H4zM15 15h5v5h-5z",
    "arraypolar": "M12 4a2 2 0 1 0 0 .1M20 12a2 2 0 1 0 0 .1M12 20a2 2 0 1 0 0 .1M4 12a2 2 0 1 0 0 .1M12 12h.01",
    "arraypath": "M3 18C8 18 10 6 21 6M5 16h2M11 10h2M17 6h2",
    "group": "M4 4h7v7H4zM13 13h7v7h-7zM3 3h18v18H3z",
    "ungroup": "M4 4h7v7H4zM13 13h7v7h-7z",
    "hide": "M3 12s3.5-6 9-6 9 6 9 6-3.5 6-9 6-9-6-9-6M4 4l16 16",
    "lock": "M6 11h12v9H6zM8 11V8a4 4 0 0 1 8 0v3",
    "isolate": "M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6M4 4h4M4 4v4M20 4h-4M20 4v4M4 20h4M4 20v-4M20 20h-4M20 20v-4",
    "boundingbox": "M5 5h14v14H5zM9 9h6v6H9z",
    "make2d": "M4 8l8-4 8 4v8l-8 4-8-4zM2 21h20",
    "zoomselected": "M10.5 5a5.5 5.5 0 1 0 0 11a5.5 5.5 0 1 0 0-11M14.5 14.5L20 20M8.5 10.5h4",
    "what": "M12 21a9 9 0 1 0 0-18a9 9 0 1 0 0 18M12 11v6M12 7.5v.01",
    "length": "M3 16h18M3 13v6M21 13v6M7 16v-2M11 16v-2M15 16v-2",
    "area": "M5 5h14v14H5zM5 12l7-7M5 19L19 5M12 19l7-7",
    "volume": "M4 8l8-4 8 4v8l-8 4-8-4zM4 8l8 4 8-4M12 12v8M8 14l4 2",
    "pushpull": "M5 14h14v6H5zM12 4v8M9 7l3-3 3 3",
    "extractsrf": "M4 9l8-4 8 4v8l-8 4-8-4zM15 3l5-1-1 5",
    "booleansplit": "M3 12a6 6 0 1 0 12 0a6 6 0 1 0-12 0M9 12a6 6 0 1 0 12 0a6 6 0 1 0-12 0M12 3v18",
    "bevel": "M4 20V10l6-6h10",
    "inset": "M4 4h16v16H4zM8 8h8v8H8z",
    "bridge": "M3 9h6v6H3zM15 9h6v6h-6zM9 12h6",
    "extrudesubd": "M5 15h14v5H5zM12 4v9M9 7l3-3 3 3",
    "fill": "M4 5h16v14H4zM9 10h6v4H9z",
    "orient": "M4 18l6-12 6 12M16 6l4 4-4 4",
    "align": "M4 4v16M8 7h10M8 12h6M8 17h12",
    "twist": "M7 4c6 4-6 12 0 16M17 4c-6 4 6 12 0 16",
    "taper": "M7 4h10l-3 16h-4z",
    "bend": "M5 20c0-10 4-14 14-14",
    "flow": "M3 18C8 18 10 6 21 6M4 10l3-3 3 3",
    "point": "M12 12h.01M12 8v-3M12 16v3M8 12H5M16 12h3",
    "ellipse": "M3 12a9 5 0 1 0 18 0a9 5 0 1 0-18 0",
    "helix": "M7 4c10 0 10 4 0 4s-10 4 0 4 10 4 0 4-10 4 0 4",
    "cone": "M12 3l7 15a7 2.5 0 0 1-14 0zM5 18a7 2.5 0 0 0 14 0",
    "dim": "M4 7v10M20 7v10M4 12h16M7 9l-3 3 3 3M17 9l3 3-3 3",
    "leader": "M4 20L14 10h6M4 20l1-4M4 20l4-1",
    "dot": "M12 12m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0",
}


def glyph(label: str, color: str) -> str:
    """A tool with no drawing: its initials in a rounded square."""
    words = [w for w in label.replace("-", " ").split() if w[:1].isalpha()]
    initials = "".join(w[0] for w in words[:2]) or label[:1]
    if len(words) == 1:
        initials = words[0][:2]
    initials = initials[:1].upper() + initials[1:].lower()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            f'<rect x="3.5" y="3.5" width="17" height="17" rx="3" fill="none" '
            f'stroke="{color}" stroke-width="1"/>'
            f'<text x="12" y="15.6" text-anchor="middle" font-size="9" '
            f'font-family="Witness Inter, Inter, sans-serif" '
            f'fill="{color}">{initials}</text></svg>')


def tool_icon(command: str, label: str, size: int = 20) -> QIcon:
    """The rail's icon for `command`: the app's own where it has one, then
    a drawing here, then the initials."""
    from .icons import command_icon
    own = command_icon(command) if command else None
    if own is not None:
        return own
    result = QIcon()
    for mode, color in ((QIcon.Mode.Normal, theme.tok("tx2")),
                        (QIcon.Mode.Active, theme.tok("tx")),
                        (QIcon.Mode.Selected, theme.tok("acc_text"))):
        path = TOOLS.get(command)
        doc = (_line_svg(path, color) if path else glyph(label, color))
        result.addPixmap(_render(doc, size), mode, QIcon.State.Off)
    return result


def _line_svg(path: str, color: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="1.1" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{path}"/></svg>')


def _render(doc: str, size: int, ratio: float = 2.0) -> QPixmap:
    px = QPixmap(round(size * ratio), round(size * ratio))
    px.fill(Qt.GlobalColor.transparent)
    painter = QPainter(px)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(doc.encode())).render(
        painter, QRectF(0, 0, px.width(), px.height()))
    painter.end()
    px.setDevicePixelRatio(ratio)
    return px


# The pane menu's entries, by their text, to the icon each carries.
MENU_LABELS = {
    "Perspective": "perspective", "Isometric": "isometric", "Top": "top",
    "Bottom": "bottom", "Front": "front", "Back": "back", "Right": "right",
    "Left": "left", "Shaded": "shaded", "Wireframe": "wireframe",
    "Ghosted": "ghosted", "Zebra": "zebra", "Curvature": "curvature",
    "Technical": "technical", "Draft": "draft", "Rendered": "rendered",
    "Raytraced": "raytraced", "Anaglyph Stereo": "anaglyph",
    "Zoom Extents": "zoomextents", "Maximize Viewport": "maximize",
    "Four Viewports": "four", "Single Viewport": "single",
}


def svg(name: str, color: str) -> str:
    """The icon `name` as an SVG document drawn in `color`."""
    outline, face, hidden, dashed = ICONS[name]
    dash = ' stroke-dasharray="2 2"' if dashed else ""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
             f'fill="none" stroke="{color}" stroke-width="1.1" '
             f'stroke-linecap="round" stroke-linejoin="round">']
    if face:
        parts.append(f'<path d="{face}" fill="{color}" fill-opacity=".38" '
                     'stroke="none"/>')
    parts.append(f'<path d="{outline}"{dash}/>')
    if hidden:
        parts.append(f'<path d="{hidden}" stroke-dasharray="1.6 1.8"/>')
    parts.append("</svg>")
    return "".join(parts)


def pixmap(name: str, color: str, size: int = 18, ratio: float = 2.0
           ) -> QPixmap:
    px = QPixmap(round(size * ratio), round(size * ratio))
    px.fill(Qt.GlobalColor.transparent)
    painter = QPainter(px)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(svg(name, color).encode())).render(
        painter, QRectF(0, 0, px.width(), px.height()))
    painter.end()
    px.setDevicePixelRatio(ratio)
    return px


def icon(name: str, size: int = 18) -> QIcon:
    """Quiet ink at rest, the accent when on, full ink under the pointer."""
    result = QIcon()
    quiet, ink = theme.tok("tx2"), theme.tok("tx")
    accent = theme.tok("acc_text")
    for mode, color in ((QIcon.Mode.Normal, quiet), (QIcon.Mode.Active, ink),
                        (QIcon.Mode.Selected, accent),
                        (QIcon.Mode.Disabled, theme.tok("tx3"))):
        result.addPixmap(pixmap(name, color, size), mode, QIcon.State.Off)
    for mode in (QIcon.Mode.Normal, QIcon.Mode.Active, QIcon.Mode.Selected):
        result.addPixmap(pixmap(name, accent, size), mode, QIcon.State.On)
    return result


def dress_menu(menu) -> None:
    """Give each entry of a pane menu its icon, where it has one."""
    for action in menu.actions():
        name = MENU_LABELS.get(action.text().replace("&", ""))
        if name is not None:
            action.setIcon(icon(name, 16))
