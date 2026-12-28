"""Preconfigured plots with mlpyqtgraph: saved to file or shown on screen.

`case_figures` and `overview` make the plots of stored results; the other
functions draw any branch.
"""

import itertools
import math
import os
import warnings
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
lazy import pyqtgraph as pg
lazy from mlpyqtgraph.axes import Axis2D
lazy from pyqtgraph.Qt import QtWidgets

from autowhirl.branch import Branch, SpecialPoint
from autowhirl.curves import StabilityMap
from autowhirl.study import Result, Run, same_place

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
_SPEED = 'Speed Ω*'
_ECCENTRICITY = 'Eccentricity ratio ε'
_COLUMNS = 4  # panels next to each other
_STABLE_COLOR = (215, 215, 215)
_PANEL = 300  # size of a panel in pixels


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
    figure = _new_figure(*_SIZE)
    axis = _new_axis(xlabel, ylabel)
    # One row of legend entries above the axis, where they cover no curve.
    legend = _add_legend(figure, row=0)
    figure.ci.addItem(axis, row=2, col=0)
    _draw_branches(axis, branches, y)
    _explain(legend, axis, branches, y)
    if names:
        colors = _add_legend(figure, row=1)
        for i, name in enumerate(names):
            axis.add(np.empty(0), np.empty(0), color=axis.get_line_color(i))
            colors.addItem(axis.listDataItems()[-1], name)
    return figure


def case_figures(result: Result) -> dict[str, pg.GraphicsLayoutWidget]:
    """Return the default plots of a case, by name.

    These are the bifurcation diagram and, for periodic orbits, the path of the
    journal at the special points and the Floquet multipliers.
    """
    diagram = bifurcation_diagram(
        result.branches,
        'eccentricity',
        xlabel=_SPEED,
        ylabel=_ECCENTRICITY,
        names=[_title(run) for run in result.runs],
    )
    axis = diagram.ci.getItem(2, 0)
    axis.getViewBox().setXRange(*(result.study.plots.speeds or _speeds(result)))
    figures = {'diagram': diagram}
    runs = [run for run in result.runs if run.branch.periodic]
    if runs:
        figures['orbits'] = _orbits(runs)
        figures['multipliers'] = _multipliers(runs)
    return figures


def equilibria(results: Sequence[Result]) -> pg.GraphicsLayoutWidget:
    """Draw the equilibria of several loads in one diagram."""
    return bifurcation_diagram(
        [result.branches[0] for result in results],
        'eccentricity',
        xlabel=_SPEED,
        ylabel=_ECCENTRICITY,
        names=[f'F₀* = {result.case.load:g}' for result in results],
    )


def overview(results: Sequence[Result]) -> pg.GraphicsLayoutWidget:
    """Draw the diagrams of many cases in a grid.

    Each row has one load and each column one unbalance.
    """
    loads = sorted({result.case.load for result in results})
    unbalances = sorted({result.case.unbalance for result in results})
    figure = _new_figure(
        230 * len(unbalances), 170 * len(loads) + _LEGEND_HEIGHT
    )
    legend = _add_legend(figure, row=0, colspan=len(unbalances))
    axis = None
    for result in results:
        case = result.case
        axis = _new_axis()
        axis.setTitle(f'F₀* = {case.load:g}, a* = {case.unbalance:g}')
        figure.ci.addItem(
            axis,
            row=1 + loads.index(case.load),
            col=unbalances.index(case.unbalance),
        )
        _draw_branches(axis, result.branches, 'eccentricity', size=8)
        axis.getViewBox().setXRange(*result.study.plots.overview_speeds)
        axis.getViewBox().setYRange(0, 1)
    if axis:
        branches = [branch for r in results for branch in r.branches]
        _explain(legend, axis, branches, 'eccentricity')
    return figure


def map_figures(result: StabilityMap) -> dict[str, pg.GraphicsLayoutWidget]:
    """Return the default plots of a stability map, by name.

    These are the whole map and its part around the Hopf points.
    """
    onset = stability_map(result)
    if result.hopf_speeds:
        axis = onset.ci.getItem(1, 0)
        axis.getViewBox().setXRange(0, 2 * max(result.hopf_speeds))
    return {'map': stability_map(result), 'onset': onset}


def stability_map(result: StabilityMap) -> pg.GraphicsLayoutWidget:
    """Draw the curves of bifurcations against speed and unbalance.

    Curves of the same type and period have the same color. Gray lines show
    where the motion of period 1 is stable, for the unbalances with which the
    map was calculated.
    """
    figure = _new_figure(*_SIZE)
    axis = _new_axis(_SPEED, 'Unbalance a*')
    legend = _add_legend(figure, row=0)
    figure.ci.addItem(axis, row=1, col=0)
    for motion in result.motions:
        rotation = motion.branches[0]
        for stable, (speed, _) in _lines(rotation, 'eccentricity'):
            if stable:
                axis.add(
                    speed,
                    np.full_like(speed, motion.case.unbalance),
                    color=_STABLE_COLOR,
                    width=6,
                )
    if result.motions:
        legend.addItem(axis.listDataItems()[-1], 'Period 1 stable')
    kinds = sorted({(curve.period, curve.type) for curve in result.curves})
    for i, (period, kind) in enumerate(kinds):
        for curve in result.curves:
            if (curve.period, curve.type) == (period, kind):
                axis.add(
                    curve.speed, curve.unbalance, color=axis.get_line_color(i)
                )
        legend.addItem(
            axis.listDataItems()[-1], f'{_MARKERS[kind][1]}, period {period}'
        )
    hopf = _scatter(
        'HB', [{'pos': (v, 0), 'data': 'HB'} for v in result.hopf_speeds], 13
    )
    axis.addItem(hopf)
    legend.addItem(hopf, _MARKERS['HB'][1])
    return figure


def _orbits(runs: Sequence[Run]) -> pg.GraphicsLayoutWidget:
    """Draw the path of the journal at each special point of the runs."""
    shown: list[SpecialPoint] = []
    panels = []
    for i, run in enumerate(runs):
        for point in run.points('PD', 'TR', 'LP', 'UZ'):
            # A doubled branch begins and ends at a point of its parent.
            if not any(same_place(point, other) for other in shown):
                shown.append(point)
                kind = _MARKERS.get(point.type, ('', 'End'))[1]
                speed = point.values['speed']
                panels.append((i, run, point, f'{kind}, Ω* = {speed:.4f}'))
    angle = np.linspace(0, 2 * math.pi, 181)
    figure = _panels(len(panels))
    for number, (i, run, point, title) in enumerate(panels):
        axis = _add_panel(
            figure, number, 'ε<sub>x</sub>', 'ε<sub>y</sub>', title
        )
        axis.add(np.cos(angle), np.sin(angle), color='k', width=1)
        states = run.solution(point).states
        axis.add(states[:, 0], states[:, 2], color=axis.get_line_color(i))
    return figure


def _multipliers(runs: Sequence[Run]) -> pg.GraphicsLayoutWidget:
    """Draw the Floquet multipliers of each run with the unit circle."""
    angle = np.linspace(0, 2 * math.pi, 181)
    figure = _panels(len(runs))
    for number, run in enumerate(runs):
        axis = _add_panel(figure, number, 'Re μ', 'Im μ', _title(run))
        axis.add(np.cos(angle), np.sin(angle), color='k', width=1)
        color = axis.get_line_color(number)
        special = {p.index: p.type for p in run.branch.special_points()}
        values = np.concatenate([s.values for s in run.spectra])
        axis.addItem(
            pg.ScatterPlotItem(
                values.real, values.imag, size=3, pen=None, brush=color
            )
        )
        for spectrum in run.spectra:
            if (kind := special.get(spectrum.index, '')) in _MARKERS:
                axis.addItem(
                    _scatter(
                        kind,
                        [
                            {'pos': (v.real, v.imag), 'data': kind}
                            for v in spectrum.values
                        ],
                        size=9,
                    )
                )
        axis.getViewBox().setRange(xRange=(-1.5, 1.5), yRange=(-1.5, 1.5))
    return figure


def _title(run: Run) -> str:
    """Return the name of a run for a plot: `period-2-no2` is `Period 2 (2)`."""
    if run.name == 'rotation':
        return 'Period 1'
    name, _, number = run.name.partition('-no')
    title = name.replace('-', ' ').capitalize()
    return f'{title} ({number})' if number else title


def _speeds(result: Result) -> tuple[float, float]:
    """Return a speed range with all bifurcations and some room."""
    last = max(
        (
            point.values['speed']
            for run in result.runs
            for point in run.points('HB', 'PD', 'TR', 'LP')
        ),
        default=result.study.last_speed,
    )
    return 0, min(1.2 * last, result.study.last_speed)


def _new_axis(xlabel: str = '', ylabel: str = '') -> Axis2D:
    axis = Axis2D(index=0)
    if xlabel:
        axis.xlabel = xlabel
        axis.ylabel = ylabel
    axis.x_axis.enableAutoSIPrefix(enable=False)
    axis.y_axis.enableAutoSIPrefix(enable=False)
    axis.showGrid(x=True, y=True, alpha=0.15)
    return axis


def _panels(count: int) -> pg.GraphicsLayoutWidget:
    """Return a figure for a number of square panels."""
    return _new_figure(
        _PANEL * min(count, _COLUMNS), _PANEL * math.ceil(count / _COLUMNS)
    )


def _add_panel(
    figure: pg.GraphicsLayoutWidget,
    number: int,
    xlabel: str,
    ylabel: str,
    title: str,
) -> Axis2D:
    axis = _new_axis(xlabel, ylabel)
    axis.setTitle(title)
    axis.getViewBox().setAspectLocked()
    row, column = divmod(number, _COLUMNS)
    figure.ci.addItem(axis, row=row, col=column)
    return axis


def _add_legend(
    figure: pg.GraphicsLayoutWidget, *, row: int, colspan: int = 1
) -> pg.LegendItem:
    legend = pg.LegendItem(colCount=20)  # all entries in one row
    legend.setMaximumHeight(_LEGEND_HEIGHT)
    figure.ci.addItem(legend, row=row, col=0, colspan=colspan)
    return legend


def _scatter(
    kind: str, points: Sequence[Mapping[str, object]], size: int
) -> pg.ScatterPlotItem:
    symbol, text = _MARKERS[kind]
    markers = pg.ScatterPlotItem(
        symbol=symbol,
        size=size,
        brush='k' if kind == 'LP' else 'w',
        pen='k',
        hoverable=True,
        tip=f'{text} {{data}}: ({{x:.6g}}, {{y:.6g}})'.format,
    )
    markers.addPoints(list(points))
    return markers


def _draw_branches(
    axis: Axis2D, branches: Sequence[Branch], y: str, *, size: int = 13
) -> None:
    for i, branch in enumerate(branches):
        for stable, line in _lines(branch, y):
            axis.add(
                *line, style=_LINES[stable][0], color=axis.get_line_color(i)
            )
    # Markers come after all lines, to lie on top of them.
    for kind in _MARKERS:
        points = [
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
        if points:
            axis.addItem(_scatter(kind, points, size))


def _explain(
    legend: pg.LegendItem, axis: Axis2D, branches: Sequence[Branch], y: str
) -> None:
    """Add the markers and line styles that occur to a legend."""
    present = {p.type for b in branches for p in b.special_points()}
    for kind, (_, text) in _MARKERS.items():
        if kind in present:
            legend.addItem(_scatter(kind, [], 13), text)
    styles = {stable for b in branches for stable, _ in _lines(b, y)}
    for stable, (style, text) in _LINES.items():
        if stable in styles:
            # An empty line gives the legend a neutral color.
            axis.add(np.empty(0), np.empty(0), style=style, color='k')
            legend.addItem(axis.listDataItems()[-1], text)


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


def _new_figure(width: int, height: int) -> pg.GraphicsLayoutWidget:
    """Return an empty figure, with the Qt application that it needs."""
    if not _has_display():
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    pg.mkQApp()
    Axis2D(index=0)  # loads mlpyqtgraph, which sets the background color
    return pg.GraphicsLayoutWidget(size=(width, height))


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
