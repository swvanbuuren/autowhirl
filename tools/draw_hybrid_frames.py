"""Draw the hybrid bearing in two frames, for docs/theory/bearings/hybrid.md.

The definition of that page and the one of van de Vrande (2001, eq. 4.17) are
compared with the Galerkin bearing, with the equations in `tests/theory.py`.
Run with `mise run docs:hybrid`.
"""

import math
import os
from pathlib import Path

import numpy as np
import pyqtgraph as pg
import theory
from mlpyqtgraph.axes import Axis2D

FIGURE = Path('docs/theory/bearings/figures/hybrid-frames.png')
KAPPA = 0.5
ANGLES = np.linspace(0.5, 179.5, 1433)
BEARINGS = {
    'Galerkin bearing': lambda x, v: theory.galerkin_partials(x, v, KAPPA)[0],
    'Hybrid, squeeze velocity (here)': lambda x, v: theory.hybrid_partials(
        x, v, KAPPA
    )[0],
    'Hybrid, eccentricity (van de Vrande)': lambda x, v: (
        theory.van_de_vrande_force(x, v, KAPPA)
    ),
}


def main() -> None:
    """Draw a panel for each of two eccentricity ratios."""
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    pg.mkQApp()
    Axis2D(index=0)  # loads mlpyqtgraph, which sets the background color
    figure = pg.GraphicsLayoutWidget(size=(1000, 460))
    legend = pg.LegendItem(colCount=3)
    legend.setMaximumHeight(30)
    figure.ci.addItem(legend, row=0, col=0, colspan=2)
    for column, eccentricity in enumerate((0.5, 0.8)):
        axis = Axis2D(index=0)
        axis.xlabel = 'Angle &alpha; (degrees)'
        axis.ylabel = 'Force F* / v'
        axis.setTitle(f'ε = {eccentricity}')
        axis.showGrid(x=True, y=True, alpha=0.15)
        position = np.array([eccentricity, 0])
        for name, bearing in BEARINGS.items():
            force = [
                math.hypot(
                    *bearing(position, np.array([math.cos(a), -math.sin(a)]))
                )
                for a in np.radians(ANGLES)
            ]
            axis.add(ANGLES, np.array(force))
            if column == 0:
                legend.addItem(axis.listDataItems()[-1], name)
        axis.setLogMode(y=True)
        axis.getViewBox().setRange(xRange=(0, 180), yRange=(-0.5, 2))
        figure.ci.addItem(axis, row=1, col=column)
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    if not figure.grab().save(str(FIGURE)):
        raise OSError(f'cannot save the figure as {FIGURE}')


if __name__ == '__main__':
    main()
