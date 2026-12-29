# /// script
# requires-python = ">=3.15"
# dependencies = ["mpmath>=1.3"]
# ///
"""Calculate the bearing forces and their derivatives in 40 digits.

Usage: uv run --script tools/make_reference_force.py

Writes `<bearing>_bearing.csv` in `tests/reference/` for the short, the long,
the hybrid and the Galerkin bearing. The forces are numerical integrals over the
pressure and the derivatives are central differences of them, so the values
depend neither on the closed forms nor on the derivatives in the C++ kernels.
For the Galerkin bearing the linear systems are also assembled by numerical
integration of the weak form, and solved without use of their structure.
"""

import csv
import itertools
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 40
# The error of a central difference: 1e-26 from the step and 1e-27 from
# rounding, before the factors that grow towards the wall.
STEP = mpf('1e-13')
HARMONICS, AXIAL = 24, 4  # as in cpp/tests/test_bearings.cpp
OUTPUT = Path(__file__).parent.parent / 'tests' / 'reference'
COLUMNS = (
    'x', 'y', 'vx', 'vy', 'speed', 'kappa',
    'fx', 'fy',
    'fx_x', 'fx_y', 'fy_x', 'fy_y',
    'fx_vx', 'fx_vy', 'fy_vx', 'fy_vy',
    'fx_speed', 'fy_speed', 'fx_kappa', 'fy_kappa',
)  # fmt: skip


def integrate(
    position: list[mpf], velocity: list[mpf], *, short: bool
) -> list[mpf]:
    """Integrate -(velocity . m) m / h^3, or with (1 + h) / h^2.

    The range is the half circle where the pressure is positive.
    """
    x, y = position
    a, b = velocity
    start = mp.atan2(-b, -a) - mp.pi / 2
    # Refine around the thinnest film, where the integrand is a narrow peak.
    thinnest = mp.atan2(-y, -x)
    width = mp.sqrt(1 - mp.sqrt(x * x + y * y))
    nodes = {start, start + mp.pi}
    for turn, factor in itertools.product((-1, 0, 1), (-9, -3, -1, 0, 1, 3, 9)):
        node = thinnest + 2 * mp.pi * turn + factor * width
        if start < node < start + mp.pi:
            nodes.add(node)

    def integrand(angle: mpf) -> mpf:
        c, s = mp.cos(angle), mp.sin(angle)
        h = 1 + x * c + y * s
        shape = 1 / h**3 if short else (1 + h) / h**2
        # Both components in one complex number.
        return -(a * c + b * s) * shape * mp.mpc(c, s)

    value = mp.quad(integrand, sorted(nodes))
    return [value.real, value.imag]


@cache
def axial_functions() -> list[tuple[mpf, mpf]]:
    """Return beta^2 and s^2 of eq:galerkin-axial."""
    size = range(AXIAL)
    functions = [
        lambda z, i=i: (mpf(1) / 4 - z * z) * z ** (2 * i) for i in size
    ]

    def integral(function: Callable[[mpf], mpf]) -> mpf:
        return mp.quad(function, [-0.5, 0.5])

    mass, slopes = (
        mp.matrix(
            [
                [integral(lambda z, a=a, b=b: a(z) * b(z)) for a in group]
                for b in group
            ]
        )
        for group in (
            functions,
            [lambda z, f=f: mp.diff(f, z) for f in functions],
        )
    )
    inverse = mp.cholesky(mass) ** -1
    values, vectors = mp.eigsy(inverse * slopes * inverse.T)
    sums = vectors.T * inverse * mp.matrix([integral(f) for f in functions])
    return [(values[i], sums[i] ** 2) for i in size]


def mean_pressure(
    e: mpf, kappa: mpf, along: mpf, across: mpf
) -> Callable[[mpf], mpf]:
    """Return U of eq:galerkin-mean-pressure for a squeeze velocity.

    The matrices are integrals of eq:galerkin-operator with the trapezoidal
    rule, which is exact for trigonometric polynomials.
    """
    d = 1 - e * e
    count = 2 * HARMONICS + 4
    angles = [2 * mp.pi * i / count for i in range(count)]
    # Each function with its derivative; the cosines and the sines decouple.
    cosines = [
        (lambda t, n=n: mp.cos(n * t), lambda t, n=n: -n * mp.sin(n * t))
        for n in range(HARMONICS + 1)
    ]
    sines = [
        (lambda t, n=n: mp.sin(n * t), lambda t, n=n: n * mp.cos(n * t))
        for n in range(1, HARMONICS + 1)
    ]
    terms = []
    for basis, load in (
        (cosines, lambda t: along * (mp.cos(t) - e)),
        (sines, lambda t: across * mp.sqrt(d) * mp.sin(t)),
    ):
        value = mp.matrix([[u(t) for t in angles] for u, _ in basis])
        slope = mp.matrix(
            [
                [
                    (1 - e * mp.cos(t)) * u_t(t) + 2 * e * mp.sin(t) * u(t)
                    for t in angles
                ]
                for u, u_t in basis
            ]
        )
        right = value * mp.matrix([-2 * mp.sqrt(d) * load(t) for t in angles])
        stiffness = d ** mpf(2.5) * slope * slope.T
        mass = d ** mpf(3.5) * value * value.T
        total = mp.zeros(len(basis), 1)
        for eigenvalue, weight in axial_functions():
            matrix = stiffness + kappa**2 * eigenvalue * mass
            total += weight * mp.lu_solve(matrix, right)
        terms += zip(total, [u for u, _ in basis], strict=True)
    return lambda t: mp.fsum(factor * u(t) for factor, u in terms)


def galerkin(position: list[mpf], velocity: list[mpf], kappa: mpf) -> list[mpf]:
    """Return the force of the Galerkin bearing (eq:galerkin-force)."""
    e = mp.hypot(*position)
    c, s = [x / e for x in position] if e else (mpf(1), mpf(0))
    a, b = velocity
    along, across = a * c + b * s, b * c - a * s
    root = mp.sqrt(1 - e * e)
    mean = mean_pressure(e, kappa, along, across)

    # In the middle between the zeros of the short bearing, where m . v = 0,
    # the mean pressure is positive, and on the opposite side negative.
    low, high = (
        mp.atan2(root * y, x + e * mp.hypot(x, y))
        for x, y in ((-across, along), (across, -along))
    )
    if high < low:
        high += 2 * mp.pi
    middle = (low + high) / 2
    start, end = (
        mp.findroot(mean, bracket, solver='anderson', maxsteps=100)
        for bracket in ((middle - mp.pi, middle), (middle, middle + mp.pi))
    )

    def integrand(t: mpf) -> mpf:
        return mean(t) * mp.mpc(mp.cos(t) - e, root * mp.sin(t))

    value = 3 * root * mp.quad(integrand, mp.linspace(start, end, 5))
    value *= mp.mpc(c, s)
    return [value.real, value.imag]


def force(bearing: str, state: list[mpf]) -> list[mpf]:
    """Return the force of eq:bearing-force for one of the bearings."""
    x, y, vx, vy, speed, kappa = state
    a, b = vx + speed / 2 * y, vy - speed / 2 * x
    if bearing == 'short':
        values = integrate([x, y], [a, b], short=True)
        return [value / (2 * kappa**2) for value in values]
    if bearing == 'long':
        # The modified velocity of eq:long-bearing-velocity.
        along = x * a + y * b
        scale = 2 + x * x + y * y
        w = [(2 * a + along * x) / scale, (2 * b + along * y) / scale]
        return [3 * value for value in integrate([x, y], w, short=False)]
    if bearing == 'galerkin':
        return galerkin([x, y], [a, b], kappa)
    return combine(a, b, force('short', state), force('long', state))


def combine(a: mpf, b: mpf, short: list[mpf], long: list[mpf]) -> list[mpf]:
    """Combine two forces along and across a velocity.

    This is eq:hybrid-bearing-force.
    """
    size = mp.sqrt(a * a + b * b)
    n, t = (-a / size, -b / size), (b / size, -a / size)
    result = [mpf(0), mpf(0)]
    for direction in (n, t):
        w_s, w_l = (
            sum(p * d for p, d in zip(part, direction, strict=True))
            for part in (short, long)
        )
        if w_s + w_l != 0:
            for i in (0, 1):
                result[i] += w_s * w_l / (w_s + w_l) * direction[i]
    return result


def row(bearing: str, state: tuple[float, ...]) -> list[mpf]:
    """Return the force and its derivatives, in the order of `COLUMNS`."""
    values = [mpf(value) for value in state]

    def derivative(index: int) -> list[mpf]:
        ends = []
        for step in (-STEP, STEP):
            moved = values.copy()
            moved[index] += step
            ends.append(force(bearing, moved))
        return [(b - a) / (2 * STEP) for a, b in zip(*ends, strict=True)]

    x, y, vx, vy, speed, kappa = map(derivative, range(6))
    return [
        *force(bearing, values),
        *(e for i in (0, 1) for e in (x[i], y[i])),
        *(e for i in (0, 1) for e in (vx[i], vy[i])),
        *speed,
        *kappa,
    ]


def states(bearing: str) -> list[tuple[float, ...]]:
    """Return positions up to the wall, each with 12 squeeze directions.

    The Galerkin bearing ends where the series with 24 harmonics does.
    """
    wall = (0.95, 0.98) if bearing == 'galerkin' else (0.99, 0.9999)
    result = []
    for eccentricity in (0.0, 1e-8, 0.1, 0.5, 0.9, *wall):
        x, y = 0.6 * eccentricity, -0.8 * eccentricity
        for step in range(12):
            angle = 2 * mp.pi * (step + mpf('0.3')) / 12
            speed = (0.01, 2.7, 30.0)[step % 3]
            result.append(
                (
                    x, y,
                    float(0.7 * mp.cos(angle) - speed / 2 * y),
                    float(0.7 * mp.sin(angle) + speed / 2 * x),
                    speed, (0.5, 1.0)[step % 2],
                )
            )  # fmt: skip
    return result


def main() -> None:
    """Write the reference data."""
    with ProcessPoolExecutor() as pool:
        for bearing in ('short', 'long', 'hybrid', 'galerkin'):
            rows = pool.map(row, itertools.repeat(bearing), states(bearing))
            path = OUTPUT / f'{bearing}_bearing.csv'
            with path.open('w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file, lineterminator='\n')
                writer.writerow(COLUMNS)
                for state, values in zip(states(bearing), rows, strict=True):
                    writer.writerow(
                        [repr(v) for v in state]
                        + [mp.nstr(v, 17) for v in values]
                    )


if __name__ == '__main__':
    main()
