"""Draw where the pressure in a tilted bearing is positive.

The figures of `docs/theory/bearings/galerkin-tilted.md` are calculated with
the equations of that page in `tests/tilted.py`: run `mise run docs:schematics`.
"""

import math
from pathlib import Path
from typing import NamedTuple

import numpy as np
import tilted
from theory import Array
from tilted import Motion, Size

MINUS = '&#8722;'
FIGURES = Path('docs/theory/bearings/figures')
SIZE = Size(16, 8, 8)
KAPPA = 0.5
TOP, HEIGHT = 34, 330
MAP, WIDTH = 62, 300  # left edge and width of the unrolled bearing
CURVE, SPAN = 430, 200  # the same for the pressure in one cross-section
STYLE = (
    'text{font:16px serif;fill:#111}.i{font-style:italic}.s{font-size:12px}'
    '.m{text-anchor:middle}.r{text-anchor:end}'
    'path,line,rect{fill:none;stroke:#111;stroke-width:1.2}'
    '.p{fill:#cfe3f3;stroke:none;shape-rendering:crispEdges}'
    '.o{stroke:#777;stroke-dasharray:3 4}'
    '.b{stroke:#0071bc;stroke-width:2}.a{stroke:#d85218;stroke-width:2.5}'
    'circle{stroke:#fff;fill:#0071bc}.z{fill:#d85218}'
    '.g{fill:#111;stroke:none}'
)


class Example(NamedTuple):
    """A motion, the cross-section shown for it, and a description."""

    motion: Motion
    section: int
    title: str
    positive: tuple[float, float]  # z and angle in degrees of the sign +
    negative: tuple[float, float]


EXAMPLES = {
    'positive-range': Example(
        tilted.SHIFTED,
        5,
        'Positive pressure with two boundaries',
        (0, 180),
        (0, 30),
    ),
    'four-zeros': Example(
        tilted.FOUR_ZEROS,
        6,
        'Positive pressure with four boundaries',
        (0, 40),
        (0, 180),
    ),
}


def height(angle: float) -> float:
    """Return the vertical position of an angle in rad."""
    return TOP + HEIGHT * (1 - angle / (2 * math.pi))


def across(z: float) -> float:
    """Return the horizontal position of a cross-section."""
    return MAP + WIDTH * (z + 0.5)


def path(x: Array, y: Array, style: str) -> str:
    """Return a line through these points."""
    points = ' '.join(f'{a:.1f},{b:.1f}' for a, b in zip(x, y, strict=True))
    return f'<path d="M{points}" class="{style}"/>'


def line(
    start: tuple[float, float], end: tuple[float, float], style: str
) -> str:
    """Return a straight line."""
    return path(*np.array((start, end)).T, style)


def dot(x: float, y: float, style: str, radius: float) -> str:
    """Return a point."""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" class="{style}"/>'


def text(x: float, y: float, content: str, style: str = '') -> str:
    """Return a label."""
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{style}">{content}</text>'


def symbol(letter: str, index: str = '', after: str = '') -> str:
    """Return an italic letter, with an index and what follows it."""
    result = f'<tspan class="i">{letter}</tspan>'
    if index:
        result += f'<tspan class="i s" dy="4">{index}</tspan>'
    if after:
        result += f'<tspan dy="-4">{after}</tspan>'
    return result


def shade(coefficients: Array) -> list[str]:
    """Fill the positive pressure in the unrolled bearing."""
    # Narrow strips, so that the boundary looks continuous.
    count = 300
    width = WIDTH / count
    z = (np.arange(count) + 0.5) / count - 0.5
    axial, _ = tilted.axial_products(tilted.axial_coefficients(SIZE.modes), z)
    return [
        f'<rect x="{across(place) - width / 2:.2f}" y="{height(high):.1f}" '
        f'width="{width:.2f}" height="{height(low) - height(high):.1f}" '
        'class="p"/>'
        for place, column in zip(
            z, axial @ coefficients.reshape(-1, SIZE.modes).T, strict=True
        )
        for low, high in one_turn(tilted.positive_ranges(*split(column)))
    ]


def draw_map(coefficients: Array, chosen: int) -> list[str]:
    """Draw the unrolled bearing with its cross-sections."""
    parts = shade(coefficients)
    nodes, _ = tilted.sections(SIZE.sections)
    _, sections = tilted.in_sections(coefficients, SIZE)
    for k, (node, section) in enumerate(zip(nodes, sections, strict=True)):
        x = across(node)
        style, mark = ('a', 'z') if k == chosen else ('b', '')
        parts.append(line((x, height(0)), (x, TOP), 'o'))
        ranges = tilted.positive_ranges(*section)
        parts += [
            line((x, height(low)), (x, height(high)), style)
            for low, high in one_turn(ranges)
        ]
        parts += [
            dot(x, height(zero % (2 * math.pi)), mark, 4.5)
            for zero in np.ravel(ranges)
        ]
    return [
        *parts,
        f'<rect x="{MAP}" y="{TOP}" width="{WIDTH}" height="{HEIGHT}"/>',
        text(across(-0.5), height(0) + 20, f'{MINUS}½', 'm'),
        text(across(0.5), height(0) + 20, '½', 'm'),
        text(across(0), height(0) + 20, symbol('z*'), 'm'),
        text(across(nodes[chosen]), TOP - 10, symbol('z', 'k'), 'm'),
    ]


def draw_section(section: tuple[Array, Array]) -> list[str]:
    """Draw the pressure of one cross-section on the same angles."""
    x = np.linspace(0, 2 * math.pi, 400)
    values, _, _ = tilted.series_at(x, *section)
    low, high = min(values.min(), 0), max(values.max(), 0)

    def right(value: Array | float) -> Array | float:
        return CURVE + SPAN * (value - low) / (high - low)

    parts = []
    for start, end in one_turn(tilted.positive_ranges(*section)):
        inside = np.linspace(start, end, 200)
        value, _, _ = tilted.series_at(inside, *section)
        value = np.pad(value, 1)
        inside = np.pad(inside, 1, mode='edge')
        parts.append(path(right(value), height(inside), 'p'))
    parts += [
        line((right(0), height(0)), (right(0), TOP), ''),
        path(right(values), height(x), 'a'),
    ]
    grid = np.arange(tilted.SCAN) * 2 * math.pi / tilted.SCAN
    parts += [
        dot(right(value), height(angle), 'g', 2.2)
        for angle, value in zip(
            grid, tilted.series_at(grid, *section)[0], strict=True
        )
    ]
    side, [*_, zeros] = tilted.boundary_steps(*section)
    for rising, zero in zip(side, zeros, strict=True):
        y = height(zero)
        parts += [
            line((MAP + WIDTH, y), (right(0), y), 'o'),
            dot(right(0), y, 'z', 4.5),
            text(
                right(0) + 9,
                y + (16 if rising > 0 else -7),
                'rises' if rising > 0 else 'falls',
                's',
            ),
        ]
    return [
        *parts,
        text(right(0), height(0) + 20, '0', 'm'),
        text(CURVE + SPAN / 2, TOP - 10, symbol('U', 'k', '(ϑ)'), 'm'),
        text(right(low / 2), height(0) + 20, MINUS, 'm'),
        text(right(high / 2), height(0) + 20, '+', 'm'),
    ]


def split(column: Array) -> tuple[Array, Array]:
    """Return the coefficients of the cosines and of the sines."""
    count = SIZE.order + 1
    return column[:count], np.append(0, column[count:])


def one_turn(ranges: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Cut the range that passes a full turn."""
    turn = 2 * math.pi
    result = []
    for low, high in ranges:
        if high > turn:
            result += [(low, turn), (0, high - turn)]
        else:
            result.append((low, high))
    return result


def figure(example: Example) -> str:
    """Return the drawing of an example."""
    coefficients = tilted.solve(example.motion, KAPPA, SIZE).coefficients
    _, sections = tilted.in_sections(coefficients, SIZE)
    angles = [
        text(MAP - 8, height(math.radians(angle)) + 5, f'{angle}°', 'r')
        for angle in range(0, 361, 90)
    ]
    signs = [
        text(across(z), height(math.radians(angle)) + 6, sign, 'm')
        for sign, (z, angle) in (
            ('+', example.positive),
            (MINUS, example.negative),
        )
    ]
    parts = [
        f'<style>{STYLE}</style>',
        '<rect width="650" height="396" style="fill:#fff;stroke:none"/>',
        *draw_map(coefficients, example.section),
        *draw_section(sections[example.section]),
        *signs,
        *angles,
        text(MAP - 30, height(math.radians(135)) + 5, symbol('ϑ'), 'm'),
    ]
    head = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 396" '
        f'width="650" height="396" role="img" aria-label="{example.title}">'
    )
    return '\n'.join((head, *parts, '</svg>\n'))


if __name__ == '__main__':
    FIGURES.mkdir(exist_ok=True)
    for name, example in EXAMPLES.items():
        (FIGURES / f'{name}.svg').write_text(figure(example), encoding='utf-8')
