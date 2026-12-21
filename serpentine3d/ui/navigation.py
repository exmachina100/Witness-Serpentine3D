"""How the mouse and the number pad drive the view: presets and keys.

Two presets, and Custom for any mix of their settings:

- Witness (the default, Rhino-style): the right button orbits, a right
  click without a drag is Enter (repeat the last command), zoom goes to the
  cursor.
- Blender: the middle button orbits, Shift + middle pans, Ctrl + middle
  zooms, Ctrl + wheel and Shift + wheel pan sideways and up-down, a right
  click opens the menu, and the number pad turns the view (1 front, 3
  right, 7 top, Ctrl for the far side, 5 perspective/parallel, 9 the
  opposite view, 2 4 6 8 in 15 degree steps, + and - zoom, . frames the
  selection).

Every setting is stored under "mouse" in the configuration. One that was
never set falls back to the preset's value, so an old configuration keeps
working as it did (the Witness preset is the old behaviour).
"""

from __future__ import annotations

import math

from PySide6.QtCore import QEvent, QObject, Qt

PRESETS: dict[str, dict] = {
    "witness": {
        "orbit_button": "right",      # right | middle
        "rmb_click": "enter",         # enter | menu
        "orbit_around": "target",     # target | selection | cursor
        "zoom_to_cursor": True,
        "wheel_pan": False,           # Ctrl/Shift + wheel pan
        "numpad": False,              # number-pad view keys
        "emulate_3button": False,     # Alt + left drag navigates
        "emulate_numpad": False,      # the number row acts as the pad
    },
    "blender": {
        "orbit_button": "middle",
        "rmb_click": "menu",
        "orbit_around": "target",
        "zoom_to_cursor": False,
        "wheel_pan": True,
        "numpad": True,
        "emulate_3button": False,
        "emulate_numpad": False,
    },
}
KEYS = tuple(PRESETS["witness"])
LABELS = {"witness": "Witness (Rhino style)", "blender": "Blender",
          "custom": "Custom"}
DEFAULT = "blender"   # new installs navigate as in Blender
STEP = math.radians(15.0)


def _default() -> str:
    from ..utils.config import default_navigation
    return default_navigation()


def preset_name(cfg) -> str:
    name = cfg.get("mouse", "preset", default=None) if cfg else None
    return name if name in LABELS else _default()


def setting(cfg, key: str):
    """The value of `key`: as set, else the preset's."""
    base = PRESETS.get(preset_name(cfg), PRESETS[_default()])
    if cfg is None:
        return base[key]
    value = cfg.get("mouse", key, default=None)
    return base[key] if value is None else value


def apply_preset(cfg, name: str) -> None:
    """Set every navigation setting to preset `name`."""
    cfg.set("mouse", "preset", name)
    for key, value in PRESETS[name].items():
        cfg.set("mouse", key, value)


def matching_preset(values: dict) -> str:
    """The preset whose settings are exactly `values`, else "custom"."""
    for name, preset in PRESETS.items():
        if all(values.get(k) == v for k, v in preset.items()):
            return name
    return "custom"


def describe(cfg) -> list[tuple[str, str]]:
    """What the mouse and keys do, as (action, how) rows for Settings."""
    button = ("Right" if setting(cfg, "orbit_button") == "right"
              else "Middle")
    rows = [("Orbit", f"{button} drag"),
            ("Pan", f"Shift + {button.lower()} drag"),
            ("Zoom", f"Ctrl + {button.lower()} drag, or the wheel")]
    if setting(cfg, "wheel_pan"):
        rows.append(("Pan with the wheel",
                     "Ctrl + wheel sideways, Shift + wheel up and down"))
    rows.append(("Right click", "Menu" if setting(cfg, "rmb_click") == "menu"
                 else "Enter (repeat the last command)"))
    if setting(cfg, "emulate_3button"):
        rows.append(("Without a middle button",
                     "Alt + left drag orbits; add Shift to pan, Ctrl to zoom"))
    if setting(cfg, "numpad"):
        pad = "number row" if setting(cfg, "emulate_numpad") else "number pad"
        rows += [("Views", f"{pad}: 1 front, 3 right, 7 top; "
                           "Ctrl for back, left, bottom"),
                 ("", "5 perspective / parallel, 9 opposite, "
                      "2 4 6 8 turn 15°, + − zoom, . frame selection")]
    return rows


# -- the number pad -----------------------------------------------------------

_DIGITS = {Qt.Key.Key_0 + n: n for n in range(10)}


def key_action(cfg, key: int, modifiers, from_pad: bool):
    """What a key does on the view, or None to leave it alone.

    Gives ("view", name), ("projection",), ("opposite",),
    ("turn", d_azimuth, d_elevation), ("zoom", steps) or ("frame",).
    """
    if not setting(cfg, "numpad"):
        return None
    if not from_pad and not setting(cfg, "emulate_numpad"):
        return None
    ctrl = bool(modifiers & Qt.KeyboardModifier.ControlModifier)
    if key in _DIGITS:
        n = _DIGITS[key]
        if n == 1:
            return ("view", "back" if ctrl else "front")
        if n == 3:
            return ("view", "left" if ctrl else "right")
        if n == 7:
            return ("view", "bottom" if ctrl else "top")
        if n == 5:
            return ("projection",)
        if n == 9:
            return ("opposite",)
        if n == 4:
            return ("turn", -STEP, 0.0)
        if n == 6:
            return ("turn", STEP, 0.0)
        if n == 8:
            return ("turn", 0.0, STEP)
        if n == 2:
            return ("turn", 0.0, -STEP)
        return None
    if not from_pad:
        return None
    if key == Qt.Key.Key_Plus:
        return ("zoom", 1.0)
    if key == Qt.Key.Key_Minus:
        return ("zoom", -1.0)
    if key in (Qt.Key.Key_Period, Qt.Key.Key_Comma, Qt.Key.Key_Delete):
        return ("frame",)
    return None


def run(window, view, action) -> None:
    """Do `action` (from `key_action`) on `view`."""
    camera = view.camera
    kind = action[0]
    if kind == "view":
        view.go_to_view(action[1])
    elif kind == "projection":
        camera.projection = ("parallel" if camera.projection == "perspective"
                             else "perspective")
    elif kind == "opposite":
        camera.azimuth += math.pi
        camera.elevation = -camera.elevation
    elif kind == "turn":
        camera.azimuth += action[1]
        limit = math.radians(89.9)
        camera.elevation = max(-limit, min(limit,
                                           camera.elevation + action[2]))
    elif kind == "zoom":
        camera.zoom(action[1])
    elif kind == "frame":
        window.run_command("zoomselected")
    view.update()


class KeyFilter(QObject):
    """Takes the view keys before the command line does, when nothing is
    being typed there and no command is asking for anything."""

    def __init__(self, window):
        super().__init__(window)
        self.window = window

    def eventFilter(self, obj, event):
        if event.type() != QEvent.Type.KeyPress:
            return False
        window = self.window
        try:
            from PySide6.QtWidgets import QApplication
            if QApplication.activeWindow() is not window:
                return False
            if getattr(window.processor, "busy", False):
                return False
            if window.command_line.input.text():
                return False
        except (AttributeError, RuntimeError):
            return False
        from_pad = bool(event.modifiers() & Qt.KeyboardModifier.KeypadModifier)
        action = key_action(window.cfg, event.key(), event.modifiers(),
                            from_pad)
        view = getattr(window, "active_viewport", None)
        if action is None or view is None:
            return False
        run(window, view, action)
        return True


def install(window) -> KeyFilter:
    from PySide6.QtWidgets import QApplication
    keys = KeyFilter(window)
    QApplication.instance().installEventFilter(keys)
    window.destroyed.connect(
        lambda *_: QApplication.instance().removeEventFilter(keys))
    return keys
