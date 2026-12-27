"""The equations of the theory pages, for checking them against the literature.

This is a plain transcription of `docs/theory/`, independent of the C++ models,
and only as accurate as double precision allows. `test_theory.py` compares it
with published values and with the tables on the pages.
"""

import math
from collections.abc import Callable
from typing import NamedTuple

import numpy as np
import numpy.typing as npt

type Array = npt.NDArray[np.float64]
type Force = Callable[[Array, Array, float, float], Array]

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


def finite_bearing_load(
    eccentricity: float, slenderness: float, *, reynolds: bool = False
) -> float:
    """Return the load of a finite bearing with L/D, at rest and speed 1.

    Negative pressure is set to zero after the solution (Guembel) or, with
    `reynolds`, during the solution.
    """
    around, along = 144, 10
    matrix = reynolds_operator(
        eccentricity, 1 / (2 * slenderness), around, along
    )
    theta = np.linspace(0, 2 * math.pi, around, endpoint=False)
    right = np.repeat(-eccentricity * np.sin(theta), along)
    if reynolds:
        pressure = reynolds_condition(matrix, right)
    else:
        pressure = np.linalg.solve(matrix, right)
    mean = np.full(along, 1 / along)
    mean[0] /= 2
    line = np.maximum(pressure, 0).reshape(around, along) @ mean
    scale = 3 * 2 * math.pi / around
    return scale * math.hypot(line @ np.cos(theta), line @ np.sin(theta))
