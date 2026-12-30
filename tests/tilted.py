"""The equations of the page on tilted journals, for checking them.

This is a plain transcription of `docs/theory/bearings/galerkin-tilted.md`,
independent of the C++ models. `test_tilted.py` compares it with a
finite-difference solution, with the thesis and with the tables on the pages.
"""

import math
from functools import cache
from typing import NamedTuple

import numpy as np
import theory
from numpy.polynomial import legendre
from scipy.linalg import block_diag
from scipy.sparse import coo_array, csc_array, diags_array
from scipy.sparse.linalg import spsolve
from theory import ROTATE, Array


class Motion(NamedTuple):
    """Eccentricity and pure squeeze velocity: middle plane and variation."""

    position: Array
    tilt: Array
    squeeze: Array
    turn: Array


class Size(NamedTuple):
    """Harmonics N, axial functions M and cross-sections K."""

    order: int
    modes: int
    sections: int


FINE = Size(40, 9, 16)
SCAN = 64  # angles at which the sign of the pressure is evaluated
OBLIQUE = Motion(
    np.array([0.55, 0.3]),
    np.array([0.1, -0.25]),
    np.array([0.4, -0.8]),
    np.array([0.2, 0.15]),
)
# The velocity turns along the bearing, and the boundaries with it.
SHIFTED = Motion(
    np.array([0.4, 0]),
    np.array([0.2, 0.3]),
    np.array([0.5, 0.1]),
    np.array([-0.1, 1.4]),
)
# The middle hardly moves, so two of eight cross-sections have four zeros.
FOUR_ZEROS = Motion(
    np.array([0.6, 0]),
    np.array([0.194, 0.0485]),
    np.array([-0.0326, -0.0239]),
    np.array([0.1585, 0.1219]),
)


@cache
def sections(count: int) -> tuple[Array, Array]:
    """Return the nodes and weights of eq:tilted-force."""
    nodes, weights = legendre.leggauss(count)
    return nodes / 2, weights / 2


@cache
def axial_coefficients(count: int) -> Array:
    """Return the functions of eq:tilted-axial, divided by 1/4 - z^2.

    The columns hold their coefficients in Legendre polynomials of 2 z.
    """
    z, weights = sections(count + 2)
    values, slopes = axial_products(np.eye(count), z)
    inverse = np.linalg.inv(np.linalg.cholesky(values.T * weights @ values))
    _, vectors = np.linalg.eigh(
        inverse @ (slopes.T * weights @ slopes) @ inverse.T
    )
    return inverse.T @ vectors


def axial_products(coefficients: Array, z: Array) -> tuple[Array, Array]:
    """Return the functions of eq:tilted-axial at z, and their slopes."""
    factor = 0.25 - z**2
    values = legendre.legval(2 * z, coefficients)
    slopes = 2 * legendre.legval(2 * z, legendre.legder(coefficients))
    return (factor * values).T, (factor * slopes - 2 * z * values).T


@cache
def axial_integrals(count: int) -> tuple[Array, Array, Array]:
    """Return Z and Y of eq:tilted-axial-integrals, and the moments s."""
    z, weights = sections(count + 4)
    values, slopes = axial_products(axial_coefficients(count), z)
    powers = weights * z ** np.arange(4)[:, None]
    return (
        np.einsum('jk,km,kn->jmn', powers, values, values),
        np.einsum('jk,km,kn->jmn', powers, slopes, slopes),
        powers[:2] @ values,
    )


class Circle(NamedTuple):
    """Functions of the angle in eq:tilted-system, at equal steps.

    The sums over them are exact integrals.
    """

    step: float
    waves: Array
    operator: Array  # G of the harmonics
    operator_e: Array  # its derivative with respect to epsilon
    vector: Array  # d
    vector_e: Array


def circle(e: float, order: int) -> Circle:
    """Return the functions of eq:tilted-system on a circle."""
    n = np.arange(order + 1)
    x, step = np.linspace(
        0, 2 * math.pi, 2 * order + 8, endpoint=False, retstep=True
    )
    c, s = np.cos(x)[:, None], np.sin(x)[:, None]
    cosines, sines = np.cos(np.outer(x, n)), np.sin(np.outer(x, n))
    waves = np.hstack((cosines, sines[:, 1:]))
    rates = np.hstack((-n * sines, (n * cosines)[:, 1:]))
    root = math.sqrt((1 - e) * (1 + e))
    return Circle(
        step=float(step),
        waves=waves,
        operator=(1 - e * c) * rates + 2 * e * s * waves,
        operator_e=-c * rates + 2 * s * waves,
        vector=np.hstack((c - e, root * s)),
        vector_e=np.hstack((-np.ones_like(c), -e / root * s)),
    )


class System(NamedTuple):
    """eq:tilted-system: the matrix, its axial part and the right-hand sides."""

    matrix: Array
    axial: Array
    right: Array


def assemble(films: Array, left: Array, right: Array, axial: Array) -> Array:
    """Sum the products of eq:tilted-system over the powers of z."""
    blocks = np.einsum('jx,xi,xk->jik', films, left, right, optimize=True)
    count = blocks.shape[1] * axial.shape[1]
    return np.einsum('jik,jmn->imkn', blocks, axial, optimize=True).reshape(
        count, count
    )


def cube(d: float, r: Array) -> Array:
    """Return (d + z r)^3 as coefficients of the powers of z, in rows."""
    return np.array([d**3 + 0 * r, 3 * d**2 * r, 3 * d * r**2, r**3])


def cube_change(d: float, r: Array, d_dot: float, r_dot: Array) -> Array:
    """Return the derivative of `cube`."""
    square = 3 * np.array([d**2 + 0 * r, 2 * d * r, r**2, 0 * r])
    return square * d_dot + np.roll(square, 1, axis=0) * r_dot


def right_side(around: Circle, vector: Array, moments: Array) -> Array:
    """Return the right-hand sides for the vector D d in eq:tilted-system."""
    single = -2 * around.step * around.waves.T @ vector
    return np.hstack([np.kron(single, m[:, None]) for m in moments])


def system(e: float, tilt: Array, kappa: float, size: Size) -> System:
    """Return eq:tilted-system."""
    d = (1 - e) * (1 + e)
    around = circle(e, size.order)
    z, y, moments = axial_integrals(size.modes)
    films = around.step * cube(d, around.vector @ tilt)
    axial = kappa**2 * d * assemble(films, around.waves, around.waves, y)
    return System(
        assemble(films, around.operator, around.operator, z) + axial,
        axial,
        right_side(around, d * around.vector, moments),
    )


def system_partials(
    e: float, tilt: Array, kappa: float, size: Size
) -> list[tuple[Array, Array]]:
    """Return the derivatives of the matrix and of the right-hand sides.

    They are those with respect to the eccentricity ratio, and to the tilt
    along and across it.
    """
    d = (1 - e) * (1 + e)
    around = circle(e, size.order)
    z, y, moments = axial_integrals(size.modes)
    r = around.vector @ tilt

    def change(d_dot: float, r_dot: Array) -> Array:
        films = around.step * cube_change(d, r, d_dot, r_dot)
        return assemble(
            films, around.operator, around.operator, z
        ) + kappa**2 * d * assemble(films, around.waves, around.waves, y)

    films = around.step * cube(d, r)
    mixed = assemble(films, around.operator_e, around.operator, z)
    by_e = (
        change(-2 * e, around.vector_e @ tilt)
        + mixed
        + mixed.T
        - 2 * e * kappa**2 * assemble(films, around.waves, around.waves, y)
    )
    vector = d * around.vector_e - 2 * e * around.vector
    right = right_side(around, vector, moments)
    return [(by_e, right)] + [
        (change(0, r_dot), np.zeros_like(right)) for r_dot in around.vector.T
    ]


def series_at(x: Array, cosine: Array, sine: Array) -> tuple[Array, ...]:
    """Return a Fourier series and its first two derivatives."""
    n = np.arange(cosine.size)
    c, s = np.cos(np.outer(x, n)), np.sin(np.outer(x, n))
    return (
        c @ cosine + s @ sine,
        c @ (n * sine) - s @ (n * cosine),
        -c @ (n**2 * cosine) - s @ (n**2 * sine),
    )


def boundary_steps(cosine: Array, sine: Array) -> tuple[Array, list[Array]]:
    """Return the zeros of a Fourier series, found as on the page.

    The first result is 1 where the series rises and -1 where it falls, the
    second one the start and the results of three steps of eq:tilted-step.
    """
    grid, spacing = np.linspace(
        0, 2 * math.pi, SCAN, endpoint=False, retstep=True
    )
    value, _, _ = series_at(grid, cosine, sine)
    following = np.roll(value, -1)
    [change] = np.nonzero((value > 0) != (following > 0))
    value, following = value[change], following[change]
    side = np.where(following > 0, 1, -1)
    steps = [grid[change] + spacing * value / (value - following)]
    for _ in range(3):
        u, u_1, u_2 = series_at(steps[-1], cosine, sine)
        root = np.sqrt(np.maximum(u_1**2 - 2 * u * u_2, 0))
        steps.append(steps[-1] - 2 * u / (u_1 + side * root))
    return side, steps


def positive_ranges(cosine: Array, sine: Array) -> list[tuple[float, float]]:
    """Return where a Fourier series is positive, for any number of zeros."""
    side, [*_, zeros] = boundary_steps(cosine, sine)
    if not zeros.size:
        return [(0, 2 * math.pi)] if cosine.sum() > 0 else []
    if side[0] < 0:
        zeros = np.append(zeros[1:], zeros[0] + 2 * math.pi)
    return [(float(low), float(high)) for low, high in zeros.reshape(-1, 2)]


def polynomial_zeros(cosine: Array, sine: Array) -> Array:
    """Return the zeros of a Fourier series in one turn, without a start.

    They are the roots on the unit circle of a polynomial in exp(i x).
    """
    upper = (cosine - 1j * sine)[1:] / 2
    roots = np.roots(np.concatenate((upper[::-1], cosine[:1], np.conj(upper))))
    on_circle = roots[np.abs(np.abs(roots) - 1) < 1e-6]
    zeros = np.arctan2(on_circle.imag, on_circle.real) % (2 * math.pi)
    return np.sort(zeros).astype(np.float64)


class Solution(NamedTuple):
    """The pressure of a motion, in the frame of the eccentricity."""

    e: float
    frame: Array
    tilt: Array
    velocity: Array
    system: System
    coefficients: Array


def solve(motion: Motion, kappa: float, size: Size) -> Solution:
    """Solve eq:tilted-system."""
    e = math.hypot(*motion.position)
    along = motion.position / e
    frame = np.column_stack((along, ROTATE @ along))
    tilt = frame.T @ motion.tilt
    velocity = np.concatenate((frame.T @ motion.squeeze, frame.T @ motion.turn))
    linear = system(e, tilt, kappa, size)
    coefficients = np.linalg.solve(linear.matrix, linear.right @ velocity)
    return Solution(e, frame, tilt, velocity, linear, coefficients)


def in_sections(
    coefficients: Array, size: Size
) -> tuple[Array, list[tuple[Array, Array]]]:
    """Return the axial functions and the series of eq:tilted-section."""
    nodes, _ = sections(size.sections)
    axial, _ = axial_products(axial_coefficients(size.modes), nodes)
    series = coefficients.reshape(-1, size.modes) @ axial.T
    return axial, [
        (column[: size.order + 1], np.append(0, column[size.order + 1 :]))
        for column in series.T
    ]


def functionals(e: float, coefficients: Array, size: Size) -> tuple[Array, ...]:
    """Return L of eq:tilted-functional, and its derivative for epsilon.

    The rows are the components of the force and of the moment.
    """
    d = (1 - e) * (1 + e)
    root = math.sqrt(d)
    axial, series = in_sections(coefficients, size)
    result = np.zeros((2, 4, coefficients.size))
    for z, weight, shape, section in zip(
        *sections(size.sections), axial, series, strict=True
    ):
        integrals = sum(
            (
                theory.harmonic_integrals(*ends, size.order + 1)
                for ends in positive_ranges(*section)
            ),
            np.zeros((size.order + 3, 2)),
        )
        below, same, above = integrals[:-2], integrals[1:-1], integrals[2:]
        # The harmonics times cos(x) and sin(x), as sums of harmonics.
        with_c = (above + below) / 2
        with_s = (
            np.column_stack(
                (above[:, 1] - below[:, 1], below[:, 0] - above[:, 0])
            )
            / 2
        )
        along = 3 * root * (with_c - e * same)
        pairs = (
            (along, 3 * d * with_s),
            (-e / d * along - 3 * root * same, -6 * e * with_s),
        )
        for target, pair in zip(result, pairs, strict=True):
            part = np.array(
                [
                    np.kron(np.append(p[:, 0], p[1:, 1]), weight * shape)
                    for p in pair
                ]
            )
            target += np.vstack((part, z * part))
    return tuple(result)


def film_force(motion: Motion, kappa: float, size: Size) -> Array:
    """Return the force and the moment along x and y (eq:tilted-force)."""
    solution = solve(motion, kappa, size)
    rows, _ = functionals(solution.e, solution.coefficients, size)
    local = (rows @ solution.coefficients).reshape(2, 2)
    return (local @ solution.frame.T).ravel()


def film_partials(motion: Motion, kappa: float, size: Size) -> Array:
    """Return the derivatives of `film_force` (eq:tilted-adjoint).

    The columns are the components of the motion, and kappa.
    """
    e, frame, tilt, velocity, linear, coefficients = solve(motion, kappa, size)
    rows, rows_e = functionals(e, coefficients, size)
    adjoint = np.linalg.solve(linear.matrix, rows.T).T
    by_e, *by_tilts = (
        adjoint @ (right @ velocity - matrix @ coefficients)
        for matrix, right in system_partials(e, tilt, kappa, size)
    )
    by_tilt = np.column_stack(by_tilts)
    by_velocity = adjoint @ linear.right
    # The displacement across the eccentricity, eq:tilted-turn.
    turned = np.kron(np.eye(2), ROTATE)
    by_turn = (
        turned @ rows @ coefficients
        - by_tilt @ ROTATE @ tilt
        - by_velocity @ turned @ velocity
    ) / e
    return (
        np.kron(np.eye(2), frame)
        @ np.column_stack(
            (
                by_e + rows_e @ coefficients,
                by_turn,
                by_tilt,
                by_velocity,
                -2 / kappa * adjoint @ linear.axial @ coefficients,
            )
        )
        @ block_diag(*[frame.T] * 4, 1)
    )


def boundary_errors(motion: Motion, kappa: float, size: Size) -> Array:
    """Return the largest error of the boundaries at the start and each step."""
    solution = solve(motion, kappa, size)
    errors = []
    for series in in_sections(solution.coefficients, size)[1]:
        exact = polynomial_zeros(*series)
        _, steps = boundary_steps(*series)
        difference = np.array(steps) - exact
        errors.append(
            np.abs((difference + math.pi) % (2 * math.pi) - math.pi).max(1)
        )
    return np.max(errors, axis=0)


class Grid(NamedTuple):
    """Faces and centers of the cells, in one direction."""

    faces: Array
    centers: Array
    sizes: Array


def graded(faces: Array) -> Grid:
    """Return the grid with these faces."""
    return Grid(faces, (faces[1:] + faces[:-1]) / 2, np.diff(faces))


def reynolds_matrix(
    motion: Motion, kappa: float, x: Grid, z: Grid
) -> csc_array:
    """Return the balance of the flow between the cells."""

    def mobility(angle: Array, axial: Array) -> Array:
        center = motion.position[:, None] + motion.tilt[:, None] * axial
        return (
            1 + np.column_stack((np.cos(angle), np.sin(angle))) @ center
        ) ** 3

    shape = x.centers.size, z.centers.size
    index = np.arange(shape[0] * shape[1]).reshape(shape)
    following = np.roll(np.arange(shape[0]), -1)
    distance = (x.sizes + x.sizes[following])[:, None] / 2
    around = mobility(x.faces[1:], z.centers) / distance * z.sizes
    # The pressure is zero at both ends, half a cell from the first center.
    steps = np.diff(z.centers, prepend=z.faces[0], append=z.faces[-1])
    along = kappa**2 * mobility(x.centers, z.faces) * x.sizes[:, None] / steps
    first = np.concatenate((index.ravel(), index[:, :-1].ravel()))
    second = np.concatenate((index[following].ravel(), index[:, 1:].ravel()))
    flow = np.concatenate((around.ravel(), along[:, 1:-1].ravel()))
    coupling = coo_array((-flow, (first, second)), shape=(index.size,) * 2)
    coupling = coupling + coupling.T
    ends = np.zeros(shape)
    ends[:, 0], ends[:, -1] = along[:, 0], along[:, -1]
    diagonal = ends.ravel() - np.asarray(coupling.sum(axis=1)).ravel()
    return csc_array(coupling + diags_array(diagonal))


def finite_differences(
    motion: Motion, kappa: float, points: tuple[int, int] = (240, 120)
) -> Array:
    """Return force and moment from a finite-volume solution.

    The points concentrate where the film is thinnest, at one end.
    """
    # The end with the thinnest film is that at z = 1/2, if needed after
    # exchanging both ends.
    side = 1 if motion.position @ motion.tilt >= 0 else -1
    motion = motion._replace(tilt=side * motion.tilt, turn=side * motion.turn)
    end = motion.position + motion.tilt / 2
    gap = 1 - math.hypot(*end)
    width = math.sqrt(gap)
    depth = min(gap / max(math.hypot(*motion.tilt), 1e-9), 0.3)
    steps = np.linspace(-1, 1, points[0] + 1) * math.asinh(math.pi / width)
    x = graded(math.atan2(-end[1], -end[0]) + width * np.sinh(steps))
    steps = np.linspace(1, 0, points[1] + 1) * math.asinh(1 / depth)
    z = graded(0.5 - depth * np.sinh(steps))
    directions = np.column_stack((np.cos(x.centers), np.sin(x.centers)))
    area = x.sizes[:, None] * z.sizes
    squeeze = motion.squeeze[:, None] + motion.turn[:, None] * z.centers
    pressure = spsolve(
        reynolds_matrix(motion, kappa, x, z),
        (-2 * area * (directions @ squeeze)).ravel(),
    ).reshape(points)
    line = 3 * np.maximum(pressure, 0) * area
    return np.concatenate(
        (line.sum(1) @ directions, side * (line @ z.centers) @ directions)
    )


def at_rest(position: Array, tilt: Array, speed: float = 1) -> Motion:
    """Return the motion of a journal whose axis does not move."""
    return Motion(
        position,
        tilt,
        -speed / 2 * ROTATE @ position,
        -speed / 2 * ROTATE @ tilt,
    )


def conical_partials(
    position: Array, squeeze: Array, *, kappa: float, span: float, size: Size
) -> tuple[Array, Array, Array]:
    """Return the force and eq:misaligned-rotor-tilted-stiffness."""
    zero = np.zeros(2)
    motion = Motion(position, zero, squeeze, zero)
    blocks = film_partials(motion, kappa, size)[:, :8].reshape(2, 2, 4, 2)
    return (
        film_force(motion, kappa, size)[:2],
        blocks[0, :, 0] + 4 / span**2 * blocks[1, :, 1],
        blocks[0, :, 2] + 4 / span**2 * blocks[1, :, 3],
    )


def motions(end: float, tilt: float) -> list[Motion]:
    """Return motions with this eccentricity ratio at the end of the bearing.

    The axis tilts along, across and against the eccentricity, and the journal
    approaches the wall, moves along it or leaves it.
    """
    result = []
    for direction in np.radians([0, 90, 180]):
        lean = tilt * np.array([math.cos(direction), math.sin(direction)])
        e = math.sqrt(end**2 - (lean[1] / 2) ** 2) - abs(lean[0]) / 2
        for alpha in np.radians([30, 90, 150]):
            squeeze = np.array([math.cos(alpha), math.sin(alpha)])
            result.append(
                Motion(np.array([e, 0]), lean, squeeze, tilt * ROTATE @ squeeze)
            )
    return result
