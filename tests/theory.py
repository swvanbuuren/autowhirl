"""The equations of the theory pages, for checking them against the literature.

This is a plain transcription of `docs/theory/`, independent of the C++ models,
and only as accurate as double precision allows. `test_theory.py` compares it
with published values and with the tables on the pages.
"""

import math
from collections.abc import Callable
from functools import cache
from typing import NamedTuple

import numpy as np
import numpy.typing as npt
from scipy.optimize import brentq
from scipy.sparse import diags_array, eye_array, kron, sparray
from scipy.sparse.linalg import spsolve

type Array = npt.NDArray[np.float64]
type Force = Callable[[Array, Array, float, float], Array]
type Partials = Callable[[Array, Array], tuple[Array, Array, Array]]

ROTATE = np.array([[0.0, -1.0], [1.0, 0.0]])  # S


class Derivatives(NamedTuple):
    """Derivatives of the function I (eq:short-bearing-function)."""

    nn: float
    nt: float
    tt: float
    nnn: float
    nnt: float
    ntt: float


def recurrence(n: float, t: float) -> Derivatives:
    """Evaluate eq:short-bearing-recurrence."""
    d = 1 - n**2 - t**2
    b = 1 - t**2
    c = 2 * n / b
    i = 2 / math.sqrt(d) * math.atan2(math.sqrt(d), n)
    i_n = (n * i - 2) / d
    i_t = t * (i - c) / d
    nn = (i + 3 * n * i_n) / d
    nt = (n * i_t + 2 * t * i_n) / d
    tt = (i - c + 3 * t * i_t - 2 * t**2 * c / b) / d
    return Derivatives(
        nn=nn,
        nt=nt,
        tt=tt,
        nnn=(4 * i_n + 5 * n * nn) / d,
        nnt=(i_t + 3 * n * nt + 2 * t * nn) / d,
        ntt=(2 * i_n + n * tt + 4 * t * nt) / d,
    )


def series(n: float, t: float) -> Derivatives:
    """Evaluate eq:short-bearing-series with 16 terms."""
    s = (1 - n**2 - t**2) / n**2
    q = 1 + s
    r = (t / n) ** 2
    g, g1, g2, g3 = (
        sum(
            (-1) ** k * math.perm(k, j) * s ** (k - j) / (2 * k + 1)
            for k in range(j, 16 + j)
        )
        for j in range(4)
    )
    return Derivatives(
        nn=4 / n**3 * (g + 5 * q * g1 + 2 * q**2 * g2),
        nt=4 * t / n**4 * (3 * g1 + 2 * q * g2),
        tt=-4 / n**3 * (g1 - 2 * r * g2),
        nnn=-4 / n**4 * (3 * g + 27 * q * g1 + 24 * q**2 * g2 + 4 * q**3 * g3),
        nnt=-8 * t / n**5 * (6 * g1 + 9 * q * g2 + 2 * q**2 * g3),
        ntt=4 / n**4 * (3 * g1 + 2 * q * g2 - 2 * r * (5 * g2 + 2 * q * g3)),
    )


def force(
    position: Array, velocity: Array, speed: float, kappa: float
) -> Array:
    """Return the force of the short bearing (eq:short-bearing-force)."""
    squeeze = velocity - speed / 2 * ROTATE @ position
    size = math.hypot(*squeeze)
    n = -squeeze / size
    t = ROTATE @ n
    i = recurrence(position @ n, position @ t)
    return size / (4 * kappa**2) * (i.nn * n + i.nt * t)


def fixed_film_force(
    position: Array, velocity: Array, speed: float, kappa: float
) -> Array:
    """Return the force if the film always covers 0 < theta < pi.

    This is not the model of the pages, but that of van Breemen (2016),
    eqs. 2.18 and 2.19. Both are equal for a journal at rest.
    """
    eccentricity = math.hypot(*position)
    along = position / eccentricity
    across = ROTATE @ along
    squeeze = velocity - speed / 2 * ROTATE @ position
    d = 1 - eccentricity**2
    cos2 = math.pi * (1 + 2 * eccentricity**2) / (2 * d**2.5)
    sincos = -2 * eccentricity / d**2
    sin2 = math.pi / (2 * d**1.5)
    a, b = squeeze @ along, squeeze @ across
    return -(
        (a * cos2 + b * sincos) * along + (a * sincos + b * sin2) * across
    ) / (2 * kappa**2)


def force_derivatives(
    position: Array, velocity: Array, speed: float, kappa: float
) -> tuple[Array, Array, Array]:
    """Return eq:short-bearing-derivatives for position, velocity, speed."""
    squeeze = velocity - speed / 2 * ROTATE @ position
    size = math.hypot(*squeeze)
    n = -squeeze / size
    q = np.column_stack((n, ROTATE @ n))
    i = recurrence(*(position @ q))
    f_v = -q @ np.array([[i.nn, i.nt], [i.nt, i.tt]]) @ q.T / (4 * kappa**2)
    f_e = (
        size
        * q
        @ np.array([[i.nnn, i.nnt], [i.nnt, i.ntt]])
        @ q.T
        / (4 * kappa**2)
    )
    return (
        f_e - speed / 2 * f_v @ ROTATE,
        f_v,
        -f_v @ ROTATE @ position / 2,
    )


def bisect(
    function: Callable[[float], float], low: float, high: float
) -> float:
    """Return the zero of a function that is negative at low only."""
    for _ in range(60):
        middle = (low + high) / 2
        if function(middle) < 0:
            low = middle
        else:
            high = middle
    return low


def equilibrium(speed: float, load: float, kappa: float) -> Array:
    """Return the journal position from eq:short-bearing-load."""

    def excess(e: float) -> float:
        root = math.sqrt(16 * e**2 + math.pi**2 * (1 - e**2))
        return speed * e * root / (8 * kappa**2 * (1 - e**2) ** 2) - load / 2

    e = bisect(excess, 0.0, 1 - 1e-9)
    angle = math.atan2(math.pi * math.sqrt(1 - e**2), 4 * e)
    return e * np.array([math.sin(angle), -math.cos(angle)])


def jacobian(speed: float, load: float, kappa: float) -> Array:
    """Return eq:symmetric-rotor-dfdu at the equilibrium, without oscillator.

    The states are ordered as position and velocity.
    """
    position = equilibrium(speed, load, kappa)
    f_e, f_v, _ = force_derivatives(position, np.zeros(2), speed, kappa)
    return np.block(
        [
            [np.zeros((2, 2)), np.eye(2)],
            [2 / load * f_e, 2 / load * f_v],
        ]
    )


def hopf(load: float, kappa: float = 0.5) -> tuple[float, float, float]:
    """Return speed, eccentricity and whirl frequency of the Hopf point."""

    def growth(speed: float) -> float:
        values = np.linalg.eigvals(jacobian(speed, load, kappa))
        return max(v.real for v in values if v.imag > 0)

    speed = bisect(growth, 2.0, 4.0 + load)
    values = np.linalg.eigvals(jacobian(speed, load, kappa))
    whirl = max((v for v in values if v.imag > 0), key=lambda v: v.real).imag
    return speed, math.hypot(*equilibrium(speed, load, kappa)), whirl


def multilinear(
    function: Callable[[Array], Array], point: Array, step: float
) -> tuple[Callable[[Array, Array], Array], Callable[[Array], Array]]:
    """Return the second and third directional derivatives at a point."""

    def f(change: Array) -> Array:
        return function(point + step * change)

    def second(x: Array, y: Array) -> Array:
        return (f(x + y) - f(x - y) - f(y - x) + f(-x - y)) / (4 * step**2)

    def third(x: Array) -> Array:
        return (f(2 * x) - 2 * f(x) + 2 * f(-x) - f(-2 * x)) / (2 * step**3)

    return second, third


def cubic_form(
    third: Callable[[Array], Array], x: Array, y: Array
) -> npt.NDArray[np.complex128]:
    """Return C(q, q, conj q) of the third derivative C for q = x + iy."""
    xxy = (third(x + y) - third(x - y) - 2 * third(y)) / 6
    xyy = (third(x + y) + third(x - y) - 2 * third(x)) / 6
    return third(x) + xyy + 1j * (xxy + third(y))


def eigenvector(matrix: Array, value: complex) -> npt.NDArray[np.complex128]:
    """Return the eigenvector of the eigenvalue closest to a value."""
    values, vectors = np.linalg.eig(matrix)
    return vectors[:, np.argmin(abs(values - value))].astype(np.complex128)


def lyapunov(load: float, force: Force, kappa: float = 0.5) -> float:
    """Return the first Lyapunov coefficient at the Hopf point.

    Negative for a supercritical bifurcation, positive for a subcritical one
    (projection method of Kuznetsov, Elements of Applied Bifurcation Theory).
    """
    speed, eccentricity, whirl = hopf(load, kappa)
    a = jacobian(speed, load, kappa)

    def rates(u: Array) -> Array:
        acceleration = 2 / load * force(u[:2], u[2:], speed, kappa)
        return np.concatenate((u[2:], acceleration))

    second, third = multilinear(
        rates,
        np.concatenate((equilibrium(speed, load, kappa), np.zeros(2))),
        1e-3 * (1 - eccentricity),
    )
    q = eigenvector(a, 1j * whirl)
    p = eigenvector(a.T, -1j * whirl)
    p /= np.conj(np.vdot(p, q))

    # Forms of the complex vector q = x + iy, from those of real vectors.
    x, y = q.real, q.imag
    s = np.linalg.solve(a, second(x, x) + second(y, y))
    r = np.linalg.solve(
        2j * whirl * np.eye(4) - a,
        second(x, x) - second(y, y) + 2j * second(x, y),
    )
    with_s = second(x, s) + 1j * second(y, s)
    with_r = (
        second(r.real, x)
        + second(r.imag, y)
        + 1j * (second(r.imag, x) - second(r.real, y))
    )
    form = cubic_form(third, x, y) - 2 * with_s + with_r
    return np.vdot(p, form).real / (2 * whirl)


def childs_impedance(
    eccentricity: float, alpha: float, slenderness: float
) -> tuple[float, float]:
    """Return the impedance along and across the eccentricity.

    Childs et al. (1977), eqs. 17 and 18, integrated numerically between the
    limits of eq. 9.
    """
    nodes, weights = np.polynomial.legendre.leggauss(60)
    theta = math.pi - alpha + math.pi / 2 * nodes
    sin, cos = np.sin(theta), np.cos(theta)
    weights *= math.pi / 2 / (1 + eccentricity * cos) ** 3
    pressure = cos * math.cos(alpha) - sin * math.sin(alpha)
    return (
        2 * slenderness**2 * float(weights @ (cos * pressure)),
        2 * slenderness**2 * float(weights @ (sin * pressure)),
    )


def reynolds_operator(
    eccentricity: float, kappa: float, around: int, along: int
) -> Array:
    """Return the left side of eq:reynolds as a finite-difference matrix.

    The points cover the circumference and half the length, from the middle of
    the bearing, about which the pressure is symmetric.
    """
    dt, dz = 2 * math.pi / around, 0.5 / along
    theta = np.linspace(0, 2 * math.pi, around, endpoint=False)
    middle = (1 + eccentricity * np.cos(theta)) ** 3
    after = (1 + eccentricity * np.cos(theta + dt / 2)) ** 3 / dt**2
    before = (1 + eccentricity * np.cos(theta - dt / 2)) ** 3 / dt**2
    shift = np.roll(np.eye(around), 1, axis=1)
    circumferential = (
        np.diag(after) @ shift
        + np.diag(before) @ shift.T
        - np.diag(after + before)
    )
    axial = np.eye(along, k=1) + np.eye(along, k=-1) - 2 * np.eye(along)
    axial[0, 1] = 2
    return np.kron(circumferential, np.eye(along)) + np.kron(
        np.diag(kappa**2 * middle / dz**2), axial
    )


def reynolds_condition(matrix: Array, right: Array) -> Array:
    """Return the pressure that is zero, with zero gradient, after rupture."""
    ruptured = np.zeros(right.size, dtype=np.bool)
    for _ in range(50):
        film = np.where(ruptured[:, None], np.eye(right.size), matrix)
        pressure = np.linalg.solve(film, np.where(ruptured, 0, right))
        new = np.where(ruptured, matrix @ pressure <= right, pressure < 0)
        if (new == ruptured).all():
            return pressure
        ruptured = new
    message = 'the ruptured region did not converge'
    raise RuntimeError(message)


def finite_bearing_force(
    eccentricity: float,
    alpha: float,
    slenderness: float,
    *,
    reynolds: bool = False,
) -> Array:
    """Return the force of a finite bearing with L/D at squeeze velocity 1.

    The components are those along and across the eccentricity, at the angle
    alpha from the velocity. Negative pressure is set to zero after the solution
    (Guembel) or, with `reynolds`, during the solution.
    """
    around, along = 144, 10
    matrix = reynolds_operator(
        eccentricity, 1 / (2 * slenderness), around, along
    )
    theta = np.linspace(0, 2 * math.pi, around, endpoint=False)
    right = np.repeat(2 * np.cos(alpha + theta), along)
    if reynolds:
        pressure = reynolds_condition(matrix, right)
    else:
        pressure = np.linalg.solve(matrix, right)
    mean = np.full(along, 1 / along)
    mean[0] /= 2
    line = np.maximum(pressure, 0).reshape(around, along) @ mean
    scale = 3 * 2 * math.pi / around
    return scale * np.array([line @ np.cos(theta), line @ np.sin(theta)])


def finite_bearing_load(
    eccentricity: float, slenderness: float, *, reynolds: bool = False
) -> float:
    """Return the load of a finite bearing with L/D, at rest and speed 1."""
    force = finite_bearing_force(
        eccentricity, math.pi / 2, slenderness, reynolds=reynolds
    )
    return eccentricity / 2 * math.hypot(*force)


def long_recurrence(n: float, t: float) -> Derivatives:
    """Evaluate eq:long-bearing-integrals."""
    d = 1 - n**2 - t**2
    b = 1 - t**2
    i = 2 / math.sqrt(d) * math.atan2(math.sqrt(d), n)
    return Derivatives(
        nn=(b * i - 2 * n) / d,
        nt=t * (n * i - 2) / d,
        tt=((1 - n**2) * i - 2 * n * t**2 / b) / d,
        nnn=(3 * n * b * i - 2 * (2 + n**2 - 2 * t**2)) / d**2,
        nnt=t * ((1 + 2 * n**2 - t**2) * i - 6 * n) / d**2,
        ntt=(
            n * (1 - n**2 + 2 * t**2) * i
            - 2 * (1 - n**2 + 2 * n**2 * t**2 - t**4) / b
        )
        / d**2,
    )


def long_series(n: float, t: float) -> Derivatives:
    """Evaluate eq:long-bearing-series with 16 terms."""
    s = (1 - n**2 - t**2) / n**2
    q = 1 + s
    r = (t / n) ** 2
    k = sum(-((-s) ** j) / (2 * j + 3) for j in range(16))
    k1 = sum(j * (-s) ** (j - 1) / (2 * j + 3) for j in range(1, 17))
    return Derivatives(
        nn=2 / n * (1 + q * k),
        nt=2 * t / n**2 * k,
        tt=2 / n * (1 + s * k - 2 * r * (k + s * k1)),
        nnn=-2 / n**2 * (1 + 3 * q * k + 2 * q**2 * k1),
        nnt=-4 * t / n**3 * (k + q * k1),
        ntt=2 / n**2 * (k - 2 * r * k1),
    )


def long_pressure(
    position: Array, velocity: Array, speed: float, theta: Array
) -> Array:
    """Return the pressure of the long bearing (eq:long-bearing-pressure)."""
    along = position / math.hypot(*position)
    m = np.outer(np.cos(theta), along) + np.outer(np.sin(theta), ROTATE @ along)
    h = 1 + m @ position
    squeeze = velocity - speed / 2 * ROTATE @ position
    return -(m @ modified_velocity(position, squeeze)) * (1 + h) / h**2


def modified_velocity(position: Array, squeeze: Array) -> Array:
    """Return eq:long-bearing-velocity."""
    return (2 * squeeze + (position @ squeeze) * position) / (
        2 + position @ position
    )


def long_partials(
    position: Array, squeeze: Array
) -> tuple[Array, Array, Array]:
    """Return the force and eq:long-bearing-partials."""
    w = modified_velocity(position, squeeze)
    size = math.hypot(*w)
    q = np.column_stack((-w / size, ROTATE @ -w / size))
    i = long_recurrence(*(position @ q))
    f_w = -3 * q @ np.array([[i.nn, i.nt], [i.nt, i.tt]]) @ q.T
    f_e = 3 * size * q @ np.array([[i.nnn, i.nnt], [i.nnt, i.ntt]]) @ q.T
    scale = 2 + position @ position
    by_squeeze = (2 * np.eye(2) + np.outer(position, position)) / scale
    by_position = (
        (position @ squeeze) * np.eye(2)
        + np.outer(position, squeeze)
        - 2 * np.outer(w, position)
    ) / scale
    return (
        3 * size * q @ np.array([i.nn, i.nt]),
        f_e + f_w @ by_position,
        f_w @ by_squeeze,
    )


def short_partials(
    position: Array, squeeze: Array, kappa: float
) -> tuple[Array, Array, Array]:
    """Return the force and eq:short-bearing-partials."""
    f_e, f_v, _ = force_derivatives(position, squeeze, 0.0, kappa)
    return force(position, squeeze, 0.0, kappa), f_e, f_v


def hybrid_partials(
    position: Array, squeeze: Array, kappa: float
) -> tuple[Array, Array, Array]:
    """Return eq:hybrid-bearing-force and eq:hybrid-bearing-partials.

    Not for a squeeze velocity along the eccentricity, where the weight across
    it is a limit.
    """
    size = math.hypot(*squeeze)
    n = -squeeze / size
    q = np.column_stack((n, ROTATE @ n))
    parts = (
        short_partials(position, squeeze, kappa),
        long_partials(position, squeeze),
    )
    short, long = (q.T @ part[0] / size for part in parts)
    impedance = short * long / (short + long)

    def turn(w: Array) -> Array:
        return np.array([[0, -w[1]], [0, w[0]]])

    by_position = np.zeros((2, 2))
    by_squeeze = -turn(impedance)
    for (_, f_e, f_v), own in zip(parts, (short, long), strict=True):
        weight = np.diag((impedance / own) ** 2)
        by_position += weight @ q.T @ f_e
        by_squeeze += weight @ (q.T @ f_v @ q + turn(own))
    return size * q @ impedance, q @ by_position, q @ by_squeeze @ q.T


def eccentricity_components(
    eccentricity: float, alpha: float, kappa: float
) -> tuple[Array, Array]:
    """Return the impedances of the short and the long bearing at speed 1.

    The components are those along and across the eccentricity, at the angle
    alpha from the squeeze velocity.
    """
    position = np.array([eccentricity, 0])
    squeeze = np.array([math.cos(alpha), -math.sin(alpha)])
    return (
        -short_partials(position, squeeze, kappa)[0],
        -long_partials(position, squeeze)[0],
    )


def van_de_vrande_force(position: Array, squeeze: Array, kappa: float) -> Array:
    """Return the hybrid force of van de Vrande (2001), eq. 4.17."""
    along = position / math.hypot(*position)
    frame = np.column_stack((along, ROTATE @ along))
    short, long = (
        frame.T @ part[0]
        for part in (
            short_partials(position, squeeze, kappa),
            long_partials(position, squeeze),
        )
    )
    return frame @ (short * long / (short + long))


def van_de_vrande_partials(
    position: Array, squeeze: Array, kappa: float
) -> tuple[Array, Array, Array]:
    """Return the force of eq. 4.17 with its central differences."""
    step = 1e-6
    by_position, by_squeeze = (
        np.column_stack(
            [
                (force(step * unit) - force(-step * unit)) / (2 * step)
                for unit in np.eye(2)
            ]
        )
        for force in (
            lambda x: van_de_vrande_force(position + x, squeeze, kappa),
            lambda x: van_de_vrande_force(position, squeeze + x, kappa),
        )
    )
    return (
        van_de_vrande_force(position, squeeze, kappa),
        by_position,
        by_squeeze,
    )


def mean_impedances(position: Array, kappa: float) -> tuple[Array, Array]:
    """Return minus F_v of short and long bearing without squeeze velocity."""
    d = 1 - position @ position
    outer = np.outer(position, position)
    short = math.pi / (4 * kappa**2 * d**1.5) * (np.eye(2) + 3 / d * outer)
    long = (
        3
        * math.pi
        / math.sqrt(d)
        * (np.eye(2) + outer / d)
        @ (2 * np.eye(2) + outer)
        / (2 + position @ position)
    )
    return short, long


@cache
def axial_eigenvalues(count: int) -> tuple[Array, Array]:
    """Return beta^2 and s^2 of eq:galerkin-axial."""
    x, weights = np.polynomial.legendre.leggauss(2 * count + 2)
    z, weights = x / 2, weights / 2
    even = z[:, None] ** (2 * np.arange(count))
    shape = (0.25 - z[:, None] ** 2) * even
    slope = (
        -2 * z[:, None] * even
        + (0.25 - z[:, None] ** 2)
        * np.array([2 * j * z ** max(2 * j - 1, 0) for j in range(count)]).T
    )
    mass = np.linalg.cholesky(shape.T * weights @ shape)
    inverse = np.linalg.inv(mass)
    values, vectors = np.linalg.eigh(
        inverse @ (slope.T * weights @ slope) @ inverse.T
    )
    return values, (vectors.T @ inverse @ (weights @ shape)) ** 2


# Harmonics N and axial functions M. The error is below 1e-4 for eccentricity
# ratios up to 0.9 and kappa = 1/2.
SIZE = (24, 4)


def galerkin_operator(eccentricity: float, order: int) -> tuple[Array, Array]:
    """Return g u' + 2 g' u of cos(n x) and of sin(n x), in columns.

    The rows are the coefficients of sin and of cos (eq:galerkin-operator).
    """
    e = eccentricity
    of_cosine = np.zeros((order + 2, order + 1))
    of_sine = np.zeros((order + 2, order + 1))
    for n in range(order + 1):
        for row, value in (
            (n, -n),
            (n + 1, e * (n / 2 + 1)),
            (n - 1, e * (n / 2 - 1)),
        ):
            # sin(-x) = -sin(x) and cos(-x) = cos(x)
            of_cosine[abs(row), n] += value if row >= 0 else -value
            of_sine[abs(row), n] -= value
    of_cosine[0] = 0
    return of_cosine, of_sine


def galerkin_coefficients(
    eccentricity: float, kappa: float, size: tuple[int, int]
) -> tuple[Array, Array]:
    """Return the coefficients of C and S (eq:galerkin-mean-pressure).

    The systems are solved without using their structure.
    """
    order, modes = size
    d = (1 - eccentricity) * (1 + eccentricity)
    of_cosine, of_sine = galerkin_operator(eccentricity, order)
    norm = np.ones(order + 2)
    norm[0] = 2
    even = of_cosine.T @ of_cosine
    odd = (of_sine.T * norm @ of_sine)[1:, 1:]
    even_right, odd_right = np.zeros(order + 1), np.zeros(order)
    even_right[:2] = -2 * eccentricity, 1
    odd_right[0] = math.sqrt(d)
    cosine, sine = np.zeros((2, order + 1))
    for beta2, s2 in zip(*axial_eigenvalues(modes), strict=True):
        shift = kappa**2 * beta2 * d
        scale = -2 * s2 / d**2
        cosine += scale * np.linalg.solve(
            even + shift * np.diag(norm[:-1]), even_right
        )
        sine[1:] += scale * np.linalg.solve(
            odd + shift * np.eye(order), odd_right
        )
    return cosine, sine


@cache
def circle(order: int) -> tuple[Array, Array, Array]:
    """Return angles around the circle, with cos(n x) and sin(n x) in rows."""
    # Not from 0, where a journal at rest has a zero.
    angle = np.linspace(-1, 2 * math.pi - 1, 1441)
    products = np.outer(angle, np.arange(order + 1))
    return angle, np.cos(products), np.sin(products)


def positive_range(cosine: Array, sine: Array) -> tuple[float, float]:
    """Return where a Fourier series is positive, from its only two zeros."""
    n = np.arange(cosine.size)
    grid, cosines, sines = circle(cosine.size - 1)
    values = cosines @ cosine + sines @ sine
    before = np.flatnonzero((values[:-1] > 0) != (values[1:] > 0))
    if before.size != 2:
        message = f'{before.size} zeros instead of 2'
        raise ValueError(message)
    zeros = grid[before]
    for _ in range(5):
        c, s = np.cos(np.outer(zeros, n)), np.sin(np.outer(zeros, n))
        zeros = zeros - (c @ cosine + s @ sine) / (
            c @ (n * sine) - s @ (n * cosine)
        )
    if values[before[0]] > 0:
        return float(zeros[1]) - 2 * math.pi, float(zeros[0])
    return float(zeros[0]), float(zeros[1])


def boundary_steps(
    eccentricity: float, alpha: float, kappa: float, size: tuple[int, int]
) -> tuple[Array, Array]:
    """Return the boundaries of the positive range, and their calculation.

    The rows of the second array are eq:galerkin-start and 3 steps of Halley.
    """
    cosine, sine = galerkin_coefficients(eccentricity, kappa, size)
    cosine, sine = math.cos(alpha) * cosine, math.sin(alpha) * sine
    n = np.arange(cosine.size)
    theta = alpha + np.array([1, 3]) * math.pi / 2
    root = math.sqrt(1 - eccentricity**2)
    angle = np.arctan2(root * np.sin(theta), np.cos(theta) + eccentricity)
    steps = [angle]
    for _ in range(3):
        c, s = np.cos(np.outer(angle, n)), np.sin(np.outer(angle, n))
        u = c @ cosine + s @ sine
        u_1 = c @ (n * sine) - s @ (n * cosine)
        u_2 = -c @ (n**2 * cosine) - s @ (n**2 * sine)
        # Half the step of eq:galerkin-halley.
        angle = angle - 2 * np.arctan(u * u_1 / (2 * u_1**2 - u * u_2))
        steps.append(angle)
    return np.array(positive_range(cosine, sine)), np.array(steps)


def harmonic_integrals(low: float, high: float, order: int) -> Array:
    """Integrate cos(n x) and sin(n x), in columns, for n from -1 to order."""
    n = np.arange(-1, order + 1)
    divisor = np.where(n == 0, 1, n)

    def primitive(x: float) -> Array:
        return np.column_stack(
            (
                np.where(n == 0, x, np.sin(n * x) / divisor),
                np.where(n == 0, 0, -np.cos(n * x) / divisor),
            )
        )

    return primitive(high) - primitive(low)


def galerkin_matrix(
    eccentricity: float,
    alpha: float | None,
    kappa: float,
    size: tuple[int, int] = SIZE,
) -> Array:
    """Return the matrix M of eq:galerkin-force.

    alpha is the angle from the eccentricity to the squeeze velocity. Without
    it, half of the full film is the value at rest.
    """
    e = eccentricity
    d = (1 - e) * (1 + e)
    cosine, sine = galerkin_coefficients(e, kappa, size)
    if alpha is None:
        integrals = harmonic_integrals(0, 2 * math.pi, cosine.shape[-1]) / 2
    else:
        integrals = harmonic_integrals(
            *positive_range(math.cos(alpha) * cosine, math.sin(alpha) * sine),
            cosine.size,
        )
    # Products with cos(x) and sin(x) as sums of harmonics.
    below, same, above = integrals[:-2], integrals[1:-1], integrals[2:]
    cos_c, cos_s = ((above + below) / 2).T
    sin_c, sin_s = (
        (above[:, 1] - below[:, 1]) / 2,
        (below[:, 0] - above[:, 0]) / 2,
    )
    root = math.sqrt(d)
    return (
        3
        * root
        * np.array(
            [
                [
                    cosine @ (cos_c - e * same[:, 0]),
                    sine @ (cos_s - e * same[:, 1]),
                ],
                [root * cosine @ sin_c, root * sine @ sin_s],
            ]
        )
    )


def galerkin_force(
    position: Array,
    squeeze: Array,
    kappa: float,
    size: tuple[int, int] = SIZE,
) -> Array:
    """Return eq:galerkin-force along x and y."""
    along = position / math.hypot(*position)
    frame = np.column_stack((along, ROTATE @ along))
    v = frame.T @ squeeze
    alpha = math.atan2(v[1], v[0])
    matrix = galerkin_matrix(math.hypot(*position), alpha, kappa, size)
    return frame @ matrix @ v


def galerkin_partials(
    position: Array, squeeze: Array, kappa: float
) -> tuple[Array, Array, Array]:
    """Return the force and its derivatives for position and velocity.

    That for the velocity is the matrix of eq:galerkin-force; the other one is a
    central difference, whose error is about 1e-9.
    """
    along = position / math.hypot(*position)
    frame = np.column_stack((along, ROTATE @ along))
    v = frame.T @ squeeze
    matrix = galerkin_matrix(
        math.hypot(*position), math.atan2(v[1], v[0]), kappa
    )
    step = 1e-5
    by_position = np.column_stack(
        [
            (
                galerkin_force(position + step * unit, squeeze, kappa)
                - galerkin_force(position - step * unit, squeeze, kappa)
            )
            / (2 * step)
            for unit in np.eye(2)
        ]
    )
    return (
        frame @ matrix @ v,
        by_position,
        frame @ matrix @ frame.T,
    )


def thesis_coefficients(
    eccentricity: float, kappa: float, size: tuple[int, int]
) -> tuple[Array, Array]:
    """Return the coefficients of thesis eq. 4.28, one row per axial mode.

    The harmonics are those of theta, up to `order`, and the axial functions
    cos(beta z). The matrices are thesis eq. 4.31 with Psi = 0.
    """
    order, modes = size
    e = eccentricity
    n = np.arange(order + 1)
    film = np.zeros(2 * order + 4)
    film[:4] = 2 + 3 * e**2, 3 * e + 0.75 * e**3, 1.5 * e**2, 0.25 * e**3
    near = film[np.abs(n[:, None] - n)]
    far = film[n[:, None] + n]
    stiffness = np.outer(n, n)
    cosine, sine = np.zeros((2, modes, order + 1))
    for m in range(modes):
        beta = math.pi * (2 * m + 1)
        right = np.zeros(order + 1)
        right[1] = -16 * (-1) ** m / beta
        cosine[m] = np.linalg.solve(
            stiffness * (near - far) + (kappa * beta) ** 2 * (near + far),
            right,
        )
        sine[m, 1:] = np.linalg.solve(
            (stiffness * (near + far) + (kappa * beta) ** 2 * (near - far))[
                1:, 1:
            ],
            right[1:],
        )
    return cosine, sine


def thesis_force(
    eccentricity: float,
    alpha: float,
    kappa: float,
    size: tuple[int, int],
    sections: int | None = None,
) -> Array:
    """Return the force of the ansatz of the thesis at squeeze velocity 1.

    The components are those along and across the eccentricity. The pressure
    boundaries are the zeros of the mean pressure over the length, or with
    `sections` those of the pressure in this number of cross-sections.
    """
    cosine, sine = thesis_coefficients(eccentricity, kappa, size)
    cosine, sine = math.cos(alpha) * cosine, math.sin(alpha) * sine
    beta = math.pi * (2 * np.arange(size[1]) + 1)
    if sections is None:
        shapes = [(1.0, 2 * (-1) ** np.arange(size[1]) / beta)]
    else:
        x, weights = np.polynomial.legendre.leggauss(sections)
        shapes = [
            (w / 2, np.cos(beta * (node + 1) / 4))
            for node, w in zip(x, weights, strict=True)
        ]
    force = np.zeros(2)
    for weight, shape in shapes:
        c, s = shape @ cosine, shape @ sine
        integrals = harmonic_integrals(*positive_range(c, s), cosine.shape[-1])
        below, above = integrals[:-2], integrals[2:]
        force += weight * np.array(
            [
                c @ (above + below)[:, 0] + s @ (above + below)[:, 1],
                c @ (above - below)[:, 1] + s @ (below - above)[:, 0],
            ]
        )
    return 1.5 * force


CONTACT_FIT = {1.5: (3.851, 0.478, 1.123), 2.5: (23.375, 0.454, 1.563)}


def tilted_force(eccentricity: float, tilt: float) -> Array:
    """Return the force and the moment of a tilted journal at rest.

    The eccentricity ratio varies by `tilt` over the length of the bearing. The
    finite differences cover the whole length, for kappa = 1/2 and the speed 1.
    """
    around, along = 240, 48
    step = 2 * math.pi / around
    theta = np.linspace(0, 2 * math.pi, around, endpoint=False)[:, None]
    faces = np.linspace(-0.5, 0.5, along + 1)
    z = (faces[1:] + faces[:-1]) / 2

    def mobility(x: Array, y: Array) -> sparray:
        return diags_array(
            ((1 + (eccentricity + tilt * y) * np.cos(x)) ** 3).ravel()
        )

    # The gradients between the points: around the circle, and from end to end,
    # where the pressure is zero at half a step from the first and last point.
    turn = diags_array(
        (1.0, 1.0), offsets=(1, 1 - around), shape=(around, around)
    )
    by_theta = kron(turn - eye_array(around), eye_array(along)) / step
    by_z = diags_array((1.0, -1.0), offsets=(0, -1), shape=(along + 1, along))
    # With kappa = 1/2.
    by_z = kron(eye_array(around), by_z) * along / 2
    ends = np.ones(along + 1)
    ends[[0, -1]] = 2
    matrix = (
        by_theta.T @ mobility(theta + step / 2, z) @ by_theta
        + by_z.T
        @ mobility(theta, faces)
        @ diags_array(np.tile(ends, around))
        @ by_z
    )
    right = (eccentricity + tilt * z) * np.sin(theta)
    pressure = np.maximum(spsolve(matrix.tocsc(), right.ravel()), 0)
    line = 3 * step / along * pressure.reshape(around, along)
    directions = np.hstack((np.cos(theta), np.sin(theta)))
    return np.array([line.sum(1) @ directions, line @ z @ directions])


def height_integral(distance: float, power: float) -> float:
    """Return F_n of eq:contact-height-integral, by quadrature."""
    nodes, weights = np.polynomial.legendre.leggauss(200)
    # u = distance + x^2 removes the root at the lower end.
    end = math.sqrt(12 + abs(distance))
    x = end / 2 * (nodes + 1)
    heights = np.exp(-((distance + x**2) ** 2) / 2) / math.sqrt(2 * math.pi)
    return float(end / 2 * weights @ (2 * x ** (2 * power + 1) * heights))


def height_fit(distance: float, power: float) -> float:
    """Return eq:contact-fit."""
    c, slope, shift = CONTACT_FIT[power]
    return c * math.erfc(slope * distance + shift)


def contact_force(
    position: Array,
    stiffness: float,
    clearance: float,
    power: float = 1.5,
    points: int = 64,
) -> Array:
    """Return eq:contact-force with the quadrature eq:contact-quadrature."""
    c, slope, shift = CONTACT_FIT[power]
    phi = 2 * math.pi * np.arange(points) / points
    psi = phi - 0.7 * np.sin(phi)
    weights = 2 * math.pi / points * (1 - 0.7 * np.cos(phi)) * np.sin(psi) ** 2
    film = 1 - math.hypot(*position) * np.cos(psi)
    integral = weights @ np.exp(-((slope * clearance * film + shift) ** 2))
    factor = 6 / math.sqrt(math.pi) * c * slope * stiffness * clearance
    return -factor * float(integral) * position


def tilt_parameters(
    span: float, length: float, kappa: float
) -> tuple[float, float]:
    """Return g and gamma of eq:misaligned-rotor-cylinder."""
    inertia = 3 * kappa**2 + length**2
    return 3 * span**2 / inertia, 6 * kappa**2 / inertia


def rotor_hopf(
    load: float,
    partials: Partials,
    low: float,
    high: float,
    tilt: tuple[float, float] = (1.0, 0.0),
) -> tuple[float, float, float]:
    """Return speed, eccentricity and whirl frequency of a Hopf point.

    Works for each bearing: the steady state is found numerically. With g and
    gamma as `tilt` it is the point of the conical motion
    (eq:misaligned-rotor-conical), and otherwise that of the cylindrical one.
    """
    g, gamma = tilt

    def state(speed: float) -> tuple[Array, Array]:
        def fluid(e: float) -> Array:
            position = np.array([0.0, -e])
            return partials(position, -speed / 2 * ROTATE @ position)[0]

        e = brentq(
            lambda e: math.log(2 * math.hypot(*fluid(e)) / load),
            1e-4,
            1 - 1e-4,
            xtol=1e-14,
        )
        across, along = fluid(e)
        turn = math.atan2(across, along)
        position = e * np.array([math.sin(turn), -math.cos(turn)])
        _, f_e, f_v = partials(position, -speed / 2 * ROTATE @ position)
        matrix = np.block(
            [
                [np.zeros((2, 2)), np.eye(2)],
                [
                    2 * g / load * (f_e - speed / 2 * f_v @ ROTATE),
                    2 * g / load * f_v + gamma * speed * ROTATE,
                ],
            ]
        )
        return position, np.linalg.eigvals(matrix)

    def growth(speed: float) -> float:
        return max(v.real for v in state(speed)[1] if v.imag > 0)

    speed = brentq(growth, low, high, xtol=1e-11)
    position, values = state(speed)
    whirl = max((v for v in values if v.imag > 0), key=lambda v: v.real).imag
    return speed, math.hypot(*position), whirl
