"""Preconfigured plots with mlpyqtgraph: saved to file or shown on screen.

`case_figures` and `overviews` make the plots of stored results; the other
functions draw any branch.
"""

import dataclasses
import itertools
import math
import os
import warnings
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import numpy as np
import numpy.typing as npt
lazy import pyqtgraph as pg
lazy from mlpyqtgraph.axes import Axis2D
lazy from pyqtgraph.Qt import QtCore, QtGui, QtWidgets

from autowhirl.branch import Branch, SpecialPoint
from autowhirl.characteristics import Characteristics, characteristics
from autowhirl.curves import StabilityMap
from autowhirl.integration import (
    Motions,
    MotionType,
    band_starts,
    motion_name,
)
from autowhirl.models import BEARINGS, MODELS
from autowhirl.modes import mode_name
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
# Color and legend text of the motions from the integration in time. The first
# two are drawn as areas, the last one as points.
_AREAS = frozendict(
    {
        MotionType.QUASI_PERIODIC: ('#c4c4c4', 'Quasi-periodic'),
        MotionType.CHAOTIC: ('#6a6a6a', 'Chaotic'),
    }
)
_PERIODIC = ('#000000', 'Periodic, integrated')
_SECTIONS = 8  # largest number of panels with sections
_SIZE = (1000, 600)
_LEGEND_HEIGHT = 30
_SPEED = 'Speed Ω*'
_ECCENTRICITY = 'Eccentricity ratio ε'
_BEARING_PANEL = (450, 330)
_COLUMNS = 4  # panels next to each other
_STABLE_COLOR = (215, 215, 215)
_PANEL = 300  # size of a panel in pixels
# Colors for the conical share, from cylindrical to conical, with the upper
# limit of each: a diverging scale, as both ends are a pure mode.
_SHARES = (
    (0.05, '#1a5fa8', 'Cylindrical: share 0 to 0.05'),
    (0.35, '#7db1dc', '0.05 to 0.35'),
    (0.65, '#9a9a9a', '0.35 to 0.65'),
    (0.95, '#eda268', '0.65 to 0.95'),
    (math.inf, '#c04a00', '0.95 to 1: conical'),
)
# The drawing of the rotor in the plots of the orbits: bearing 2 lies behind
# bearing 1, both without distortion. Lines join the centers of the journals.
_BEHIND = (3.2, 1.0)
_AXES = 16  # positions of the rotor in one period
_GLYPH = (420, 300)


def bifurcation_diagram(
    branches: Sequence[Branch],
    panels: Mapping[str, str],
    *,
    xlabel: str,
    names: Sequence[str] = (),
    motions: Motions | None = None,
) -> pg.GraphicsLayoutWidget:
    """Draw branches against their continuation parameter.

    Several quantities get a panel each, one below the other with the same
    horizontal axis. A branch looks the same in all of them.

    Stable parts are solid, unstable parts dashed and parts of unknown
    stability dotted. Each branch has its own color, and each type of
    bifurcation its own marker. On screen, pointing at a marker shows its
    type, AUTO label and values.

    Args:
        branches: the branches; the parameter is their first column.
        panels: the column on the vertical axis of each panel, and the text
            beside it. For a state such as `U(1)`, periodic orbits are drawn
            with their maximum, `MAX U(1)`. A branch without the column is left
            out.
        xlabel: name and symbol of the parameter.
        names: legend text of each branch; without it the legend explains only
            the markers and line styles.
        motions: motions from the integration in time, which are drawn behind
            the branches: the range of values of the quasi-periodic and chaotic
            ones as an area, and a point per revolution of the periodic ones.
    """
    figure = _new_figure(_SIZE[0], _SIZE[1] + 150 * (len(panels) - 1))
    # One row of legend entries above the axis, where they cover no curve.
    legend = _add_legend(figure, row=0)
    axes = [_new_axis(ylabel=ylabel) for ylabel in panels.values()]
    axes[-1].xlabel = xlabel
    for row, (axis, y) in enumerate(zip(axes, panels, strict=True), start=2):
        figure.ci.addItem(axis, row=row, col=0)
        if motions:
            _draw_motions(axis, motions, y)
        _draw_branches(axis, branches, y)
        if len(axes) > 1:
            axis.y_axis.setWidth(60)  # equal, so that the panels are aligned
            axis.x_axis.setStyle(showValues=axis is axes[-1])
            axis.getViewBox().setXLink(axes[0])
    axis = axes[0]
    _explain(legend, axis, branches, next(iter(panels)))
    if motions:
        _explain_motions(legend, [motions])
    if names:
        colors = _add_legend(figure, row=1)
        for i, name in enumerate(names):
            axis.add(np.empty(0), np.empty(0), color=axis.get_line_color(i))
            colors.addItem(axis.listDataItems()[-1], name)
    return figure


def case_figures(result: Result) -> dict[str, pg.GraphicsLayoutWidget]:
    """Return the default plots of a case, by name.

    These are the bifurcation diagram and, for periodic orbits, the motion of
    the rotor at the special points and the Floquet multipliers. If the case
    was also integrated in time, these are also sections of those motions.
    """
    model = MODELS[result.study.model]
    diagram = bifurcation_diagram(
        result.branches,
        model.panels,
        xlabel=_SPEED,
        names=[_title(run) for run in result.runs],
        motions=result.motions,
    )
    diagram.ci.getItem(2, 0).getViewBox().setXRange(
        *(result.study.plots.speeds or _speeds(result))
    )
    if model.journals > 1:
        for row in range(len(model.panels)):
            diagram.ci.getItem(2 + row, 0).getViewBox().setYRange(-0.03, 1.03)
    figures = {'diagram': diagram}
    # The number of a run gives it the color that it has in the diagram.
    runs = {i: r for i, r in enumerate(result.runs) if r.branch.periodic}
    if runs:
        draw = _draw_journal if model.journals == 1 else _draw_rotor
        figures['orbits'] = _orbits(runs, draw)
        figures['multipliers'] = _multipliers(runs)
    if result.motions and (chosen := _different_motions(result.motions)):
        figures['sections'] = _sections(result.motions, chosen)
    return figures


def equilibria(results: Sequence[Result]) -> pg.GraphicsLayoutWidget:
    """Draw the equilibria of several loads in one diagram.

    For a rotor that tilts, filled markers are Hopf points of the conical mode.
    """
    figure = bifurcation_diagram(
        [result.branches[0] for result in results],
        {'eccentricity': _ECCENTRICITY},
        xlabel=_SPEED,
        names=[f'F₀* = {result.case.load:g}' for result in results],
    )
    if MODELS[results[0].study.model].journals == 1:
        return figure
    conical = _scatter(
        'HB',
        [
            {
                'pos': (point.values['speed'], point.values['eccentricity']),
                'data': 'of the conical mode',
            }
            for result in results
            for point in result.runs[0].points('HB')
            if result.hopf_mode(point) == 'conical'
        ],
        13,
    )
    conical.setBrush('k')
    figure.ci.getItem(2, 0).addItem(conical)
    figure.ci.getItem(0, 0).addItem(conical, 'The same, conical mode')
    return figure


def overviews(results: Sequence[Result]) -> dict[str, pg.GraphicsLayoutWidget]:
    """Return the diagrams of many cases in grids, by name.

    Each column has one unbalance. For a symmetric rotor there is one grid with
    a load in each row. A rotor that tilts gets a grid for each load, with a
    phase of the unbalance in each row; the color then shows the mode.
    """
    loads = sorted({result.case.load for result in results})
    if MODELS[results[0].study.model].journals == 1:
        return {
            'overview': _grid(results, [r.case.load for r in results], 'F₀* =')
        }
    return {
        f'overview_load={load:g}': _grid(
            chosen := [r for r in results if r.case.load == load],
            [r.case.phase for r in chosen],
            'Phase',
        )
        for load in loads
    }


def _grid(
    results: Sequence[Result], rows: Sequence[float], symbol: str
) -> pg.GraphicsLayoutWidget:
    """Draw the diagram of each result in its row and the column of a*."""
    order = sorted(set(rows))
    unbalances = sorted({result.case.unbalance for result in results})
    tilting = MODELS[results[0].study.model].journals > 1
    width = 300 if tilting else 230
    figure = _new_figure(
        width * len(unbalances), 170 * len(order) + 2 * _LEGEND_HEIGHT
    )
    legend = _add_legend(figure, row=0, colspan=len(unbalances))
    axis = None
    for result, value in zip(results, rows, strict=True):
        case = result.case
        axis = _new_axis()
        axis.setTitle(
            f'a* = 0, F₀* = {case.load:g}'
            if tilting and not case.unbalance
            else f'{symbol} {value:g}{"°" * tilting}, a* = {case.unbalance:g}'
        )
        figure.ci.addItem(
            axis,
            row=2 + order.index(value),
            col=unbalances.index(case.unbalance),
        )
        if result.motions:
            _draw_motions(axis, result.motions, 'eccentricity')
        _draw_branches(
            axis, result.branches, 'eccentricity', size=8, by_share=tilting
        )
        axis.getViewBox().setXRange(*result.study.plots.overview_speeds)
        axis.getViewBox().setYRange(0, 1)
    if axis:
        branches = [branch for r in results for branch in r.branches]
        _explain(legend, axis, branches, 'eccentricity')
        _explain_motions(legend, [r.motions for r in results if r.motions])
        if tilting:
            colors = _add_legend(figure, row=1, colspan=len(unbalances))
            for _, color, text in _SHARES:
                axis.add(np.empty(0), np.empty(0), color=color)
                colors.addItem(axis.listDataItems()[-1], text)
    return figure


def map_figures(result: StabilityMap) -> dict[str, pg.GraphicsLayoutWidget]:
    """Return the default plots of a stability map, by name.

    These are the whole map and its part around the Hopf points.
    """
    onset = stability_map(result)
    if result.hopf_speeds:
        axis = onset.ci.getItem(2, 0)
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
    kinds_legend = _add_legend(figure, row=0)
    legend = _add_legend(figure, row=1)
    figure.ci.addItem(axis, row=2, col=0)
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
        kinds_legend.addItem(
            axis.listDataItems()[-1], f'{_MARKERS[kind][1]}, period {period}'
        )
    hopf = _scatter(
        'HB', [{'pos': (v, 0), 'data': 'HB'} for v in result.hopf_speeds], 13
    )
    axis.addItem(hopf)
    legend.addItem(hopf, _MARKERS['HB'][1])
    return figure


def bearing_figures(kappa: float) -> dict[str, pg.GraphicsLayoutWidget]:
    """Compare the steady state of all bearings, for one slenderness.

    The figures show the load capacity with the path of the equilibrium, the
    stiffness and the damping coefficients (thesis figs. 5.16 to 5.18).
    """
    eccentricities = np.linspace(0.002, 0.97, 485)
    bearings = {
        name.capitalize(): characteristics(bearing, eccentricities, kappa)
        for bearing, name in BEARINGS.items()
    }
    capacity = _new_figure(2 * _BEARING_PANEL[0], _BEARING_PANEL[1])
    legend = _add_legend(capacity, row=0, colspan=2)
    axis = _new_axis(_ECCENTRICITY, 'Load capacity F*')
    equilibrium = _new_axis('ε<sub>x</sub>', 'ε<sub>y</sub>')
    for name, values in bearings.items():
        axis.add(eccentricities, values.load)
        legend.addItem(axis.listDataItems()[-1], name)
        equilibrium.add(*values.position.T)
    equilibrium.add(*_circle(), color='k', width=1)
    equilibrium.getViewBox().setAspectLocked()
    equilibrium.getViewBox().setRange(xRange=(0, 1), yRange=(-1, 0))
    _set_logarithmic(axis)
    capacity.ci.addItem(axis, row=1, col=0)
    capacity.ci.addItem(equilibrium, row=1, col=1)
    return {
        'capacity': capacity,
        'stiffness': _coefficients(eccentricities, bearings, 'stiffness', 'k'),
        'damping': _coefficients(eccentricities, bearings, 'damping', 'b'),
    }


def _coefficients(
    eccentricities: npt.NDArray[np.float64],
    bearings: Mapping[str, Characteristics],
    quantity: str,
    symbol: str,
) -> pg.GraphicsLayoutWidget:
    """Draw the magnitude of four coefficients, dashed where negative."""
    figure = _new_figure(*(2 * size for size in _BEARING_PANEL))
    legend = _add_legend(figure, row=0, colspan=2)
    for (i, row), (j, column) in itertools.product(
        enumerate('xy'), enumerate('xy')
    ):
        axis = _new_axis(
            _ECCENTRICITY,
            f'{quantity.capitalize()} |{symbol}<sub>{row}{column}</sub>*|',
        )
        for number, (name, values) in enumerate(bearings.items()):
            curve = getattr(values, quantity)[:, i, j]
            for style, sign in (('-', 1), ('--', -1)):
                axis.add(
                    eccentricities,
                    np.where(sign * curve > 0, np.abs(curve), np.nan),
                    style=style,
                    color=axis.get_line_color(number),
                )
            if i == j == 0:
                legend.addItem(axis.listDataItems()[-2], name)
        if i == j == 0:
            axis.add(np.empty(0), np.empty(0), style='--', color='k')
            legend.addItem(axis.listDataItems()[-1], 'Negative')
        _set_logarithmic(axis)
        figure.ci.addItem(axis, row=1 + i, col=j)
    return figure


def _set_logarithmic(axis: Axis2D) -> None:
    """Use a logarithmic vertical axis from 0.1 to 100, as in the thesis."""
    axis.setLogMode(y=True)
    axis.getViewBox().setRange(xRange=(0, 1), yRange=(-1, 2))


def _orbits(
    runs: Mapping[int, Run],
    draw: Callable[[Axis2D, npt.NDArray[np.float64], int], None],
) -> pg.GraphicsLayoutWidget:
    """Draw the motion of the rotor at each special point of the runs."""
    shown: list[SpecialPoint] = []
    panels = []
    for i, run in runs.items():
        for point in run.points('PD', 'TR', 'LP', 'BP', 'UZ', 'MX'):
            # A doubled branch begins and ends at a point of its parent.
            if not any(same_place(point, other) for other in shown):
                shown.append(point)
                panels.append((i, run, point))
    tilting = draw is _draw_rotor
    figure = _panels(len(panels), _GLYPH if tilting else (_PANEL, _PANEL))
    for number, (i, run, point) in enumerate(panels):
        kind = _MARKERS.get(point.type, ('', 'End'))[1]
        title = f'{kind}, Ω* = {point.values["speed"]:.4f}'
        if tilting:
            title += f', conical {point.values["conical_share"]:.2f}'
        axis = _add_panel(
            figure, number, 'ε<sub>x</sub>', 'ε<sub>y</sub>', title
        )
        draw(axis, run.solution(point).states, i)
    return figure


def _draw_journal(
    axis: Axis2D, states: npt.NDArray[np.float64], color: int
) -> None:
    """Draw the path of the journal in the bearing."""
    axis.add(*_circle(), color='k', width=1)
    axis.add(states[:, 0], states[:, 2], color=axis.get_line_color(color))


def _draw_rotor(
    axis: Axis2D, states: npt.NDArray[np.float64], color: int
) -> None:
    """Draw the paths of both journals and the axis of the rotor between them.

    The thin lines are the axis at equal parts of the period: parallel lines
    are a cylindrical motion, crossing lines a conical one. The dots mark one
    position.
    """
    first = states[:, [0, 2]]
    second = states[:, [4, 6]] + _BEHIND
    circle = np.column_stack(_circle())
    for i in np.linspace(0, len(states) - 1, _AXES + 1).astype(int)[1:]:
        axis.add(*np.stack((first[i], second[i])).T, color='#b0b0b0', width=1)
    for bearing, path in ((circle, first), (circle + _BEHIND, second)):
        axis.add(*bearing.T, color='k', width=1)
        axis.add(*path.T, color=axis.get_line_color(color))
    ends = np.stack((first[0], second[0]))
    axis.add(*ends.T, color='k', width=2)
    axis.addItem(pg.ScatterPlotItem(*ends.T, size=7, brush='k', pen=None))
    _hide_axes(axis)


def _hide_axes(axis: Axis2D) -> None:
    for side in ('left', 'bottom', 'right', 'top'):
        axis.hideAxis(side)
    axis.showGrid(x=False, y=False)


def _different_motions(motions: Motions) -> list[int]:
    """Return a speed in the middle of each range with the same motion.

    These are the rows of the rising speeds, at most `_SECTIONS` for the longest
    ranges.
    """
    rows = np.flatnonzero(motions.rising & (motions.types != MotionType.WALL))
    ranges = [
        list(group)
        for _, group in itertools.groupby(
            rows.tolist(), lambda i: (motions.types[i], motions.periods[i])
        )
    ]
    longest = sorted(ranges, key=len, reverse=True)[:_SECTIONS]
    return sorted(group[len(group) // 2] for group in longest)


def _sections(motions: Motions, rows: list[int]) -> pg.GraphicsLayoutWidget:
    """Draw the positions of the journals after each revolution."""
    journals = motions.sections.shape[2] // 4
    figure = _panels(len(rows), (_PANEL, _PANEL) if journals == 1 else _GLYPH)
    for number, i in enumerate(rows):
        name = motion_name(motions.types[i], int(motions.periods[i]))
        axis = _add_panel(
            figure,
            number,
            'ε<sub>x</sub>',
            'ε<sub>y</sub>',
            f'Ω* = {motions.speeds[i]:.3f}, {name}',
        )
        for journal in range(journals):
            offset = np.multiply(journal, _BEHIND)
            axis.add(
                *(np.column_stack(_circle()) + offset).T, color='k', width=1
            )
            points = motions.sections[i][:, [4 * journal, 4 * journal + 2]]
            axis.addItem(_dots(*(points + offset).T, '#0071bc', size=3))
        if journals > 1:
            _hide_axes(axis)
    return figure


def _circle() -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    angle = np.linspace(0, 2 * math.pi, 181)
    return np.cos(angle), np.sin(angle)


def _multipliers(runs: Mapping[int, Run]) -> pg.GraphicsLayoutWidget:
    """Draw the Floquet multipliers of each run with the unit circle."""
    figure = _panels(len(runs))
    for number, (i, run) in enumerate(runs.items()):
        axis = _add_panel(figure, number, 'Re μ', 'Im μ', _title(run))
        axis.add(*_circle(), color='k', width=1)
        color = axis.get_line_color(i)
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
    if run.name.startswith('whirl') and 'conical_share' in run.branch.columns:
        # The first point is the equilibrium, which has no share.
        share = run.branch['conical_share'][1]
        return f'{mode_name(share)} whirl'.capitalize()
    name, _, number = run.name.replace('rotation', 'period-1').partition('-no')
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
    room = 1.5 if result.motions else 1.2
    return 0, min(room * last, result.study.last_speed)


def _new_axis(xlabel: str = '', ylabel: str = '') -> Axis2D:
    axis = Axis2D(index=0)
    if xlabel:
        axis.xlabel = xlabel
    if ylabel:
        axis.ylabel = ylabel
    axis.x_axis.enableAutoSIPrefix(enable=False)
    axis.y_axis.enableAutoSIPrefix(enable=False)
    axis.showGrid(x=True, y=True, alpha=0.15)
    return axis


def _panels(
    count: int, size: tuple[int, int] = (_PANEL, _PANEL)
) -> pg.GraphicsLayoutWidget:
    """Return a figure for a number of panels of equal size."""
    return _new_figure(
        size[0] * min(count, _COLUMNS), size[1] * math.ceil(count / _COLUMNS)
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
    axis: Axis2D,
    branches: Sequence[Branch],
    y: str,
    *,
    size: int = 13,
    by_share: bool = False,
) -> None:
    """Draw the branches that have a column `y`, each in its own color.

    With `by_share` the color shows the conical share, and equilibria are black.
    """
    for i, branch in enumerate(branches):
        if by_share:
            share = 'conical_share' in branch.columns
            parts = _split(branch) if share else [(branch, 'k')]
        else:
            parts = [(branch, axis.get_line_color(i))]
        for part, color in parts:
            for stable, line in _lines(part, y):
                axis.add(*line, style=_LINES[stable][0], color=color)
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
            if _column(branch, y) in branch.columns
            for p in branch.special_points()
            if p.type == kind
        ]
        if points:
            axis.addItem(_scatter(kind, points, size))


def _dots(
    x: npt.NDArray[np.floating],
    y: npt.NDArray[np.floating],
    color: str,
    size: float,
) -> pg.ScatterPlotItem:
    return pg.ScatterPlotItem(x, y, size=size, pen=None, brush=color)


def _draw_motions(axis: Axis2D, motions: Motions, y: str) -> None:
    """Draw the areas and the points of the integrated motions."""
    values = motions[y]
    for kind, (color, _) in _AREAS.items():
        if kind in motions.types:
            axis.addItem(_area(motions, values, kind, color))
    rows = motions.types == MotionType.PERIODIC
    speeds = np.broadcast_to(motions.speeds[:, None], values.shape)
    axis.addItem(
        _dots(speeds[rows].ravel(), values[rows].ravel(), _PERIODIC[0], 4)
    )


def _area(
    motions: Motions, values: npt.NDArray[np.float32], kind: str, color: str
) -> QtWidgets.QGraphicsPathItem:
    """Return the area between the smallest and the largest values of a motion.

    Its edges are interpolated between the speeds. Where the motion changes its
    type, the area ends halfway.
    """
    path = QtGui.QPainterPath()
    path.setFillRule(QtCore.Qt.FillRule.WindingFill)
    drawn = np.isin(motions.types, list(_AREAS))
    # The rows of a gap with rising, or with falling speed.
    for rising, group in itertools.groupby(
        range(len(values)), lambda i: motions.rising[i]
    ):
        # Equal directions: areas of opposite ones would cancel each other.
        rows = sorted(group, reverse=not rising)
        for a, b in itertools.pairwise(rows):
            pair = [i if drawn[i] else other for i, other in ((a, b), (b, a))]
            edges = _edges(*values[pair])
            speeds = motions.speeds[[a, b]]
            middle = speeds.mean()
            if motions.types[a] != kind:
                edges[0], speeds[0] = edges.mean(axis=0), middle
            if motions.types[b] != kind:
                edges[1], speeds[1] = edges.mean(axis=0), middle
            if kind in motions.types[[a, b]]:
                for (low, high), (next_low, next_high) in edges.swapaxes(0, 1):
                    path.moveTo(speeds[0], low)
                    path.lineTo(speeds[0], high)
                    path.lineTo(speeds[1], next_high)
                    path.lineTo(speeds[1], next_low)
                    path.closeSubpath()
    area = QtWidgets.QGraphicsPathItem(path)
    # The line, one pixel wide, closes the seams between the parts.
    area.setPen(pg.mkPen(color, width=0))
    area.setBrush(pg.mkBrush(color))
    return area


def _edges(
    first: npt.NDArray[np.float32], second: npt.NDArray[np.float32]
) -> npt.NDArray[np.float64]:
    """Return the edges of the bands of two motions that are to be joined.

    The indices are the motion, the band and the lower or upper edge. If only
    one motion has a hole, the other one gets a hole without width between the
    same shares of its values.
    """
    starts = np.union1d(band_starts(first), band_starts(second))
    ordered = np.sort([first, second], axis=1).astype(np.float64)
    lower = ordered[:, np.append(0, starts)]
    upper = ordered[:, np.append(starts, 0) - 1]
    return np.stack((lower, upper), axis=2)


def _explain_motions(legend: pg.LegendItem, motions: Sequence[Motions]) -> None:
    present = {kind for m in motions for kind in m.types.tolist()}
    for kind, (color, text) in _AREAS.items():
        if kind in present:
            sample = _dots(np.empty(0), np.empty(0), color, 12)
            sample.setSymbol('s')
            legend.addItem(sample, text)
    if MotionType.PERIODIC in present:
        color, text = _PERIODIC
        legend.addItem(_dots(np.empty(0), np.empty(0), color, 8), text)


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
    that of the first point on a branch that starts at a Hopf point. A branch
    without the column has no lines.
    """
    if _column(branch, y) not in branch.columns:
        return []
    curve = (branch[branch.columns[0]], branch[_column(branch, y)])
    if branch.stable is None:
        return [(None, curve)]
    # Whirl begins in an equilibrium, which has no conical share.
    first = 1 if y == 'conical_share' else 0
    stable = branch.stable[1:]
    changes = np.flatnonzero(np.diff(stable)) + 1
    bounds = [first, *changes[changes > first].tolist(), len(stable)]
    return [
        (bool(stable[a]), (curve[0][a : b + 1], curve[1][a : b + 1]))
        for a, b in itertools.pairwise(bounds)
        if b > a
    ]


def _split(branch: Branch) -> list[tuple[Branch, str]]:
    """Split a branch into parts with the same color for the conical share."""
    limits = [limit for limit, *_ in _SHARES[:-1]]
    level = np.digitize(branch['conical_share'], limits)
    level[0] = level[1]  # a branch can start in an equilibrium, without share
    bounds = [0, *(np.flatnonzero(np.diff(level)) + 1), len(level)]
    return [
        (
            dataclasses.replace(
                branch,
                # One point more, so that the parts join up.
                data=branch.data[a : b + 1],
                stable=None
                if branch.stable is None
                else branch.stable[a : b + 1],
            ),
            _SHARES[level[a]][1],
        )
        for a, b in itertools.pairwise(bounds)
        if b > a
    ]
