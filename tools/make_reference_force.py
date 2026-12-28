# /// script
# requires-python = ">=3.15"
# dependencies = ["mpmath>=1.3"]
# ///
"""Calculate the short-bearing force and its derivatives in 40 digits.

Usage: uv run --script tools/make_reference_force.py

Writes `tests/reference/short_bearing.csv`. The integrals over the pressure
(eq:short-bearing-integral and its derivatives) are evaluated numerically, so
the values do not depend on the closed form that the C++ kernel uses.
"""

import csv
import itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 40
OUTPUT = (
    Path(__file__).parent.parent / 'tests' / 'reference' / 'short_bearing.csv'
)
COLUMNS = (
    'x', 'y', 'vx', 'vy', 'speed', 'kappa',
    'fx', 'fy',
    'fx_x', 'fx_y', 'fy_x', 'fy_y',
    'fx_vx', 'fx_vy', 'fy_vx', 'fy_vy',
    'fx_speed', 'fy_speed', 'fx_kappa', 'fy_kappa',
)  # fmt: skip


def integrals(position: list[mpf], squeeze: list[mpf]) -> list[mpf]:
    """Integrate over the half circle where the pressure is positive.

    Returns the integrals of w m / h^3 (2), m m / h^3 (3) and w m m / h^4 (3)
    with w = v . m and the pure squeeze velocity v.
    """
    x, y = position
    a, b = squeeze
    start = mp.atan2(-b, -a) - mp.pi / 2
    # Refine around the thinnest film, where the integrand is a narrow peak.
    thinnest = mp.atan2(-y, -x)
    width = mp.sqrt(1 - mp.sqrt(x * x + y * y))
    nodes = {start, start + mp.pi}
    for turn, factor in itertools.product((-1, 0, 1), (-9, -3, -1, 0, 1, 3, 9)):
        node = thinnest + 2 * mp.pi * turn + factor * width
        if start < node < start + mp.pi:
            nodes.add(node)
    nodes = sorted(nodes)

    def integrate(power: int, *, weighted: bool, cos: int, sin: int) -> mpf:
        def integrand(angle: mpf) -> mpf:
            c, s = mp.cos(angle), mp.sin(angle)
            weight = a * c + b * s if weighted else 1
            return weight * c**cos * s**sin / (1 + x * c + y * s) ** power

        return mp.quad(integrand, nodes)

    return [
        *(
            integrate(3, weighted=True, cos=c, sin=s)
            for c, s in ((1, 0), (0, 1))
        ),
        *(
            integrate(power, weighted=weighted, cos=c, sin=s)
            for power, weighted in ((3, False), (4, True))
            for c, s in ((2, 0), (1, 1), (0, 2))
        ),
    ]


def row(state: tuple[float, ...]) -> list[mpf]:
    """Return the force and its derivatives, in the order of `COLUMNS`."""
    x, y, vx, vy, speed, kappa = map(mpf, state)
    rate = speed / 2
    values = [
        -value / (2 * kappa**2)
        for value in integrals([x, y], [vx + rate * y, vy - rate * x])
    ]
    force, by_velocity, third = values[:2], values[2:5], values[5:]
    # Rows of the symmetric matrices F_v and F_eps at constant v.
    rows = [
        (-3 * third[i], -3 * third[i + 1], by_velocity[i], by_velocity[i + 1])
        for i in (0, 1)
    ]
    return [
        *force,
        *(e for p, q, a, b in rows for e in (p - rate * b, q + rate * a)),
        *(e for _, _, a, b in rows for e in (a, b)),
        *((y * a - x * b) / 2 for _, _, a, b in rows),
        *(-2 * component / kappa for component in force),
    ]


def states() -> list[tuple[float, ...]]:
    """Return positions up to the wall, each with 12 squeeze directions."""
    result = []
    for eccentricity in (0.0, 1e-8, 0.1, 0.5, 0.9, 0.99, 0.9999):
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
    with (
        ProcessPoolExecutor() as pool,
        OUTPUT.open('w', encoding='utf-8', newline='') as file,
    ):
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(COLUMNS)
        for state, values in zip(
            states(), pool.map(row, states()), strict=True
        ):
            writer.writerow(
                [repr(v) for v in state] + [mp.nstr(v, 17) for v in values]
            )


if __name__ == '__main__':
    main()
