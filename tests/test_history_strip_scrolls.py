"""The history strip keeps its steps apart and scrolls through the rest."""

import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent

from serpentine3d.ui import history_strip as hs


class _History:
    def __init__(self, done, undone=()):
        self._undo = [(name, None) for name in done]
        self._redo = [(name, None) for name in reversed(list(undone))]


class _Window:
    def __init__(self, history):
        self.history = history
        self.ran = []

    def run_command(self, name):
        self.ran.append(name)


@pytest.fixture
def strip(_qapp):
    names = ["New", "Line", "Gumball move", "Paste", "Gumball move", "Loft",
             "Extrude", "Object delete", "Gumball scale", "New", "Fillet",
             "Shell", "Boolean union", "Mirror", "Box", "Sphere", "Revolve"]
    w = _Window(_History(names))
    s = hs.HistoryStrip(w)
    s.resize(560, hs.HEIGHT)
    yield s
    s.deleteLater()


def _wheel(widget, dy):
    ev = QWheelEvent(QPointF(200, 20), QPointF(200, 20), QPoint(0, 0),
                     QPoint(0, dy), Qt.MouseButton.NoButton,
                     Qt.KeyboardModifier.NoModifier,
                     Qt.ScrollPhase.NoScrollPhase, False)
    widget.wheelEvent(ev)


def test_steps_stand_a_pitch_apart_so_names_never_overlap(strip):
    xs = strip._positions(len(strip.visible()))
    gaps = {round(b - a, 3) for a, b in zip(xs, xs[1:])}
    assert gaps == {hs.PITCH}
    assert xs[-1] <= strip.width() - hs.RIGHT + 1


def test_only_as_many_as_fit_are_on_the_line_the_newest_in_view(strip):
    labels, current = strip.steps()
    shown = strip.visible()
    assert len(shown) == strip.capacity() < len(labels)
    assert current in shown and shown.stop == len(labels)
    assert strip._hidden() == (len(labels) - len(shown), 0)


def test_the_wheel_scrolls_back_and_forth(strip):
    start = strip.visible().start
    _wheel(strip, 120)            # up: back to older steps
    assert strip.visible().start == start - 1
    _wheel(strip, 120 * 3)
    assert strip.visible().start == start - 4
    _wheel(strip, -120 * 2)       # down: on to newer ones
    assert strip.visible().start == start - 2


def test_scrolling_stops_at_the_ends(strip):
    _wheel(strip, 120 * 50)
    assert strip.visible().start == 0
    _wheel(strip, -120 * 50)
    labels, _current = strip.steps()
    assert strip.visible().stop == len(labels)


def test_a_new_step_brings_the_line_back_to_it(strip):
    _wheel(strip, 120 * 5)
    strip.window.history._undo.append(("Loft", None))
    strip._poll()
    labels, current = strip.steps()
    assert current == len(labels) - 1 and current in strip.visible()


def test_a_click_on_a_scrolled_step_goes_to_that_step(strip):
    _wheel(strip, 120 * 3)
    shown = strip.visible()
    target = shown.start            # the leftmost step on the line
    x = strip._positions(len(shown))[0]
    assert strip._index_at(x) == target
    _labels, current = strip.steps()
    strip.go_to(target)
    assert strip.window.ran == ["undo"] * (current - target)


def test_a_short_history_starts_by_the_label_with_nothing_hidden(_qapp):
    s = hs.HistoryStrip(_Window(_History(["New", "Line", "Loft"])))
    s.resize(560, hs.HEIGHT)
    assert list(s.visible()) == [0, 1, 2]
    assert s._hidden() == (0, 0)
    xs = s._positions(3)
    assert xs[0] == hs.LEFT
    s.deleteLater()


def test_undone_steps_stay_in_reach(_qapp):
    done = [f"Step {i}" for i in range(12)]
    s = hs.HistoryStrip(_Window(_History(done, undone=["Redo me", "Later"])))
    s.resize(560, hs.HEIGHT)
    _labels, current = s.steps()
    shown = s.visible()
    assert current in shown and current + 1 in shown
    s.deleteLater()
