"""Preconfigured plots with mlpyqtgraph: saved to file or shown on screen."""

import itertools
import os
import warnings
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
lazy import pyqtgraph as pg
lazy from mlpyqtgraph.axes import Axis2D
lazy from pyqtgraph.Qt import QtWidgets

from autowhirl.branch import Branch

# Marker and legend text per type of special point; other types get none. The
# last one lies on top: AUTO often also reports a branch point or a fold where
# a branch of doubled period starts or ends.
_MARKERS = frozendict(
    {
        'BP': ('s', 'Branch point'),
        'LP': ('o', 'Fold'),
        'HB': ('t2', 'Hopf bifurcation'),
        'PD': ('star', 'Period doubling'),
        'TR': ('d', 'Torus bifurcation'),
        'MX': ('x', 'No convergence'),
    }
)
_LINES = frozendict(
    {
        True: ('-', 'Stable'),
        False: ('--', 'Unstable'),
        None: (':', 'Stability unknown'),
    }
)
_SIZE = (1000, 600)
_LEGEND_HEIGHT = 30


def bifurcation_diagram(
    branches: Sequence[Branch],
    y: str,
    *,
    xlabel: str,
    ylabel: str,
    names: Sequence[str] = (),
) -> pg.GraphicsLayoutWidget:
    """Draw branches against their continuation parameter.

    Stable parts are solid, unstable parts dashed and parts of unknown
    stability dotted. Each branch has its own color, and each type of
    bifurcation its own marker. On screen, pointing at a marker shows its
    type, AUTO label and values.

    Args:
        branches: the branches; the parameter is their first column.
        y: the column on the vertical axis. For a state such as `U(1)`,
            periodic orbits are drawn with their maximum, `MAX U(1)`.
        xlabel: name and symbol of the parameter.
        ylabel: name and symbol of `y`.
        names: legend text of each branch; without it the legend explains only
            the markers and line styles.
    """
    _start_qt()
    axis = Axis2D(index=0)  # first: loads mlpyqtgraph, which sets the colors
    figure = pg.GraphicsLayoutWidget(size=_SIZE)
    axis.xlabel = xlabel
    axis.ylabel = ylabel
    axis.x_axis.enableAutoSIPrefix(enable=False)
    axis.y_axis.enableAutoSIPrefix(enable=False)
    axis.showGrid(x=True, y=True, alpha=0.15)
    # One row of legend entries above the axis, where they cover no curve.
    legend = pg.LegendItem(colCount=len(_MARKERS) + len(_LINES))
    legend.setMaximumHeight(_LEGEND_HEIGHT)
    figure.ci.addItem(legend, row=0, col=0)
    figure.ci.addItem(axis, row=2, col=0)

    for i, branch in enumerate(branches):
        for stable, line in _lines(branch, y):
            axis.add(
                *line, style=_LINES[stable][0], color=axis.get_line_color(i)
            )
    # Markers come after all lines, to lie on top of them.
    present = {p.type for b in branches for p in b.special_points()}
    for kind, (symbol, text) in _MARKERS.items():
        if kind in present:
            markers = pg.ScatterPlotItem(
                symbol=symbol,
                size=13,
                brush='k' if kind == 'LP' else 'w',
                pen='k',
                hoverable=True,
                tip=f'{text} {{data}}: ({{x:.6g}}, {{y:.6g}})'.format,
            )
            markers.addPoints(
                [
                    {
                        'pos': (
                            p.values[branch.columns[0]],
                            p.values[_column(branch, y)],
                        ),
                        'data': p.label,
                    }
                    for branch in branches
                    for p in branch.special_points()
                    if p.type == kind
                ]
            )
            axis.addItem(markers)
            legend.addItem(markers, text)
    styles = {stable for b in branches for stable, _ in _lines(b, y)}
    for stable, (style, text) in _LINES.items():
        if stable in styles:
            # An empty line gives the legend a neutral color.
            axis.add(np.empty(0), np.empty(0), style=style, color='k')
            legend.addItem(axis.listDataItems()[-1], text)
    if names:
        colors = pg.LegendItem(colCount=len(names))
        colors.setMaximumHeight(_LEGEND_HEIGHT)
        figure.ci.addItem(colors, row=1, col=0)
        for i, name in enumerate(names):
            axis.add(np.empty(0), np.empty(0), color=axis.get_line_color(i))
            colors.addItem(axis.listDataItems()[-1], name)
    return figure


def save(figure: pg.GraphicsLayoutWidget, path: Path) -> None:
    """Save a figure as an image, without showing it; needs no display."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not figure.grab().save(str(path)):
        raise OSError(f'cannot save the figure as {path}')


def show(figures: Mapping[str, pg.GraphicsLayoutWidget]) -> None:
    """Show figures in one window and wait until it is closed.

    Each figure has its own tab. The mouse wheel zooms at the pointer,
    dragging moves the plot, and the button in the corner shows all again.
    Without a display this only gives a warning.

    Args:
        figures: the figures by title.
    """
    if not _has_display():
        warnings.warn('no display to show the figures on', stacklevel=2)
        return
    window = QtWidgets.QTabWidget(tabBarAutoHide=True, documentMode=True)
    for title, figure in figures.items():
        window.addTab(figure, title)
    window.setWindowTitle(', '.join(figures))
    window.resize(*_SIZE)
    window.show()
    pg.exec()


def _has_display() -> bool:
    return bool(os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'))


def _start_qt() -> None:
    """Create the Qt application that every figure needs."""
    if not _has_display():
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    pg.mkQApp()


def _column(branch: Branch, y: str) -> str:
    """Return the name of column `y`; AUTO stores maxima for orbits."""
    maximum = f'MAX {y}'
    return maximum if maximum in branch.columns else y


def _lines(
    branch: Branch, y: str
) -> list[tuple[bool | None, tuple[np.ndarray, np.ndarray]]]:
    """Split a branch into lines of equal stability that join up.

    A step has the stability of the point where it ends: AUTO does not know
    that of the first point on a branch that starts at a Hopf point.
    """
    curve = (branch[branch.columns[0]], branch[_column(branch, y)])
    if branch.stable is None:
        return [(None, curve)]
    stable = branch.stable[1:]
    changes = np.flatnonzero(np.diff(stable)) + 1
    bounds = [0, *changes.tolist(), len(stable)]
    return [
        (bool(stable[a]), (curve[0][a : b + 1], curve[1][a : b + 1]))
        for a, b in itertools.pairwise(bounds)
        if b > a
    ]
