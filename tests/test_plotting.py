import dataclasses

import numpy as np
import pytest
from pyqtgraph import PlotDataItem
from PySide6.QtCore import QPointF
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QGraphicsPathItem
from reference_2014 import load_case

from autowhirl.integration import Motions
from autowhirl.plotting import bifurcation_diagram, save, show


def lines_and_texts(figure):
    """Curves with data per line style, and the legend texts."""
    legend, axis, *_ = figure.ci.items
    curves = [
        curve
        for curve in axis.listDataItems()
        if isinstance(curve, PlotDataItem) and curve.getData()[0] is not None
    ]
    return curves, [label.text for _, label in legend.items]


def diagram(branches):
    return bifurcation_diagram(
        branches, {'eccentricity': 'Eccentricity'}, xlabel='Speed'
    )


# First in this file: the background depends on what was imported before.
def test_diagram_is_saved_with_its_curves_on_white(tmp_path):
    path = tmp_path / 'plots' / 'case.png'
    save(diagram(load_case(6.0, 0.4)), path)
    image = QImage(str(path))
    colors = {
        image.pixelColor(x, y).name()
        for x in range(0, image.width(), 2)
        for y in range(0, image.height(), 2)
    }
    assert image.pixelColor(0, 0).name() == '#ffffff'
    assert '#0071bc' in colors  # first branch


def test_diagram_joins_stable_and_unstable_parts_at_the_hopf_point():
    equilibria = load_case(1.0, 0.0)[0]
    figure = diagram([equilibria])
    stable, unstable = lines_and_texts(figure)[0]
    assert stable.opts['pen'].style() != unstable.opts['pen'].style()
    # The parts meet at most one stored point after the Hopf point.
    assert stable.getData()[0][-1] == unstable.getData()[0][0]
    assert stable.getData()[0][-1] == pytest.approx(2.735, abs=1e-3)


def test_periodic_orbits_are_drawn_with_the_maximum_of_the_state():
    equilibria, orbits = load_case(1.0, 0.0)[:2]
    orbits = dataclasses.replace(orbits, columns=('speed', 'MAX eccentricity'))
    figure = diagram([equilibria, orbits])
    # The equilibria take the first two curves: stable and unstable.
    curves = lines_and_texts(figure)[0][2:]
    maximum = max(curve.getData()[1].max() for curve in curves)
    assert maximum == orbits['MAX eccentricity'].max()


def test_legend_names_only_what_the_diagram_shows():
    figure = diagram(load_case(2.0, 0.2))
    texts = lines_and_texts(figure)[1]
    assert texts == [
        'Branch point',
        'Fold',
        'Period doubling',
        'Stable',
        'Unstable',
    ]


def test_show_without_a_display_warns_instead_of_waiting(monkeypatch):
    monkeypatch.delenv('DISPLAY', raising=False)
    monkeypatch.delenv('WAYLAND_DISPLAY', raising=False)
    with pytest.warns(UserWarning, match='no display'):
        show({'Case': diagram(load_case(1.0, 0.0))})


def test_legend_names_the_branches_in_their_colors():
    figure = bifurcation_diagram(
        load_case(2.0, 0.2),
        {'eccentricity': 'Eccentricity'},
        xlabel='Speed',
        names=['Rotation', 'Doubled'],
    )
    *_, names = figure.ci.items
    entries = {
        label.text: sample.item.opts['pen'].color().name()
        for sample, label in names.items
    }
    curves = lines_and_texts(figure)[0]
    colors = [curve.opts['pen'].color().name() for curve in curves]
    assert list(entries) == ['Rotation', 'Doubled']
    assert list(entries.values()) == [colors[0], colors[-1]]


def test_integrated_motions_fill_the_area_between_their_speeds():
    """The rotor moves between 0 and 1, then between 0 and 2, then as before.

    With rising speed the last motion is a periodic one.
    """
    speeds = [1, 2, 3, 2.5, 1.5]
    ranges = np.array([1, 2, 2, 2, 1])
    motions = Motions(
        speeds=np.array(speeds),
        rising=np.array([True, True, True, False, False]),
        types=np.array(
            ['chaotic', 'chaotic', 'periodic', 'chaotic', 'chaotic']
        ),
        periods=np.zeros(5, int),
        exponents=np.zeros(5),
        sections=np.zeros((5, 300, 4), np.float32),
        names=np.array(['eccentricity']),
        measures=np.linspace(0, ranges, 300, dtype=np.float32).T[..., None],
    )
    figure = bifurcation_diagram(
        [], {'eccentricity': 'Eccentricity'}, xlabel='Speed', motions=motions
    )
    _, axis, *_ = figure.ci.items
    (area,) = (
        item
        for item in axis.allChildItems()
        if isinstance(item, QGraphicsPathItem) and item.path().elementCount()
    )
    inside = {
        point: area.path().contains(QPointF(*point))
        # Both directions, an interpolated edge, and halfway to the periodic.
        for point in [(1.7, 1), (1.25, 1.2), (1.25, 1.3), (2.49, 1), (2.51, 1)]
    }
    assert list(inside.values()) == [True, True, False, True, False]
