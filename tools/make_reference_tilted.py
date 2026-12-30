"""Calculate force and moment of tilted journals with the Python theory.

Usage: PYTHONPATH=tests uv run --no-sync python tools/make_reference_tilted.py

Writes `tests/reference/tilted_bearing.csv` with `tests/tilted.py`, which
assembles the linear system by numerical integration and solves it without use
of its structure. `tests/test_tilted.py` compares it with finite differences.
"""

import csv
from itertools import cycle
from pathlib import Path

import tilted
from theory import ROTATE

SIZE = tilted.Size(16, 8, 8)  # as in cpp/tests/test_tilted_bearing.cpp
OUTPUT = Path(__file__).parents[1] / 'tests/reference/tilted_bearing.csv'
COLUMNS = (
    'x', 'y', 'tilt_x', 'tilt_y', 'vx', 'vy', 'turn_x', 'turn_y',
    'speed', 'kappa', 'fx', 'fy', 'mx', 'my',
)  # fmt: skip


def main() -> None:
    """Write the reference data."""
    motions = [
        tilted.OBLIQUE,
        tilted.SHIFTED,
        tilted.FOUR_ZEROS,
        *tilted.motions(0.5, 0.2),
        *tilted.motions(0.95, 0.2),
        *tilted.motions(0.95, 0.5),
    ]
    with OUTPUT.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(COLUMNS)
        for motion, speed, kappa in zip(
            motions, cycle((0.0, 2.7)), cycle((0.5, 0.5, 1.0)), strict=False
        ):
            position, tilt, squeeze, turn = motion
            state = [
                *position,
                *tilt,
                *(squeeze + speed / 2 * ROTATE @ position),
                *(turn + speed / 2 * ROTATE @ tilt),
                speed,
                kappa,
            ]
            force = tilted.film_force(motion, kappa, SIZE)
            writer.writerow([repr(float(v)) for v in (*state, *force)])


if __name__ == '__main__':
    main()
