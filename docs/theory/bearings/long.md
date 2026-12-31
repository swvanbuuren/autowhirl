# Long bearing

In a long bearing the axial pressure flow is negligible compared to the
circumferential flow. The [Reynolds equation](../reynolds.md#governing-equation)
then has a closed-form solution, the Sommerfeld solution. On its own it is a
poor model of most real bearings, but it is one of the two parts of the
[hybrid bearing](hybrid.md). This page derives its force and derivatives in the
same form as those of the [short bearing](short.md). The
[results](../../results/symmetric/long.md) show the motion of a rotor on such
bearings.

## Validity

The solution is commonly used for \(L/D \gtrsim 2\) (thesis sec. 4.2; van de
Vrande, 2001, p. 36) and for bearings that are sealed at the ends. Because the
side leakage is ignored, the force is too large. The table shows the load of the
long bearing divided by that of a finite-difference solution of the full
[Reynolds equation](../reynolds.md#governing-equation), for a journal at rest and
with the Gümbel condition in both:

| \(L/D\) | \(\varepsilon = 0.1\) | \(\varepsilon = 0.3\) | \(\varepsilon = 0.5\) | \(\varepsilon = 0.7\) | \(\varepsilon = 0.9\) |
|---|---|---|---|---|---|
| 1 | 4.17 | 3.84 | 3.25 | 2.50 | 1.64 |
| 2 | 1.93 | 1.86 | 1.72 | 1.53 | 1.28 |
| 4 | 1.34 | 1.32 | 1.28 | 1.22 | 1.14 |
| 8 | 1.15 | 1.15 | 1.13 | 1.11 | 1.08 |

At \(L/D = 2\) the load is thus still up to twice too large. In contrast to the
short bearing, the error decreases with the eccentricity.

## Pressure

Without the axial term the pressure depends on \(\theta\) only. Integrating the
Reynolds equation twice leaves two constants. One follows from the periodicity
of the pressure. The other is a uniform pressure, which the equation cannot
determine; it is set by the condition that the pressure is zero at two opposite
positions,

\begin{equation}
p^*(\theta_1) = p^*(\theta_1 + \pi) = 0 ,
\label{eq:long-bearing-condition}
\end{equation}

which Childs, Moes and van Leeuwen (1977, eqs. 10 to 12) credit to Gross. With
the [pure squeeze velocity](../reynolds.md#pure-squeeze-velocity)
\(\boldsymbol v\) the pressure becomes

\begin{equation}
p^*(\theta) = -(\boldsymbol w\cdot\mathbf m)\,\frac{1 + h}{h^2} ,
\label{eq:long-bearing-pressure}
\end{equation}

with the modified velocity

\begin{equation}
\boldsymbol w = \frac{2\boldsymbol v
+ (\boldsymbol\varepsilon\cdot\boldsymbol v)\,\boldsymbol\varepsilon}
{2 + \varepsilon^2} .
\label{eq:long-bearing-velocity}
\end{equation}

Its component along the eccentricity is that of \(\boldsymbol v\), and the one
perpendicular to it is smaller by the factor \(2/(2+\varepsilon^2)\). The
pressure is positive on the half of the circumference where
\(\boldsymbol w\cdot\mathbf m < 0\).

!!! note "Deviation from the thesis"
    Thesis eq. 4.23 has the opposite sign and, like eq. 4.22,
    \(\gamma' - \tfrac12\) instead of \(\gamma' - \tfrac12\Omega^*\). Its pressure
    boundaries belong to the form given here.

### Consequence of the pressure condition

Condition \(\eqref{eq:long-bearing-condition}\) is an assumption. In a very long
bearing with open ends, integrating the Reynolds equation over \(\theta\) shows
that \(\int_0^{2\pi} h^3 p^*\,\mathrm{d}\theta\) is linear in \(z^*\). It is zero
at both ends and therefore everywhere, which determines the uniform pressure
without an assumption. For a journal at rest both conditions agree. For a moving
journal they do not, so the solution does not converge to that of the full
Reynolds equation for \(L/D \to \infty\) (thesis sec. 4.2). At
\(\varepsilon = 0.5\) the force is 12% off if the journal moves straight towards
the wall, and more than twice as large as it should be if it moves straight away
from it, where the force itself is small.

## Force

The solution has the structure of the
[short bearing](short.md#force), with \(\boldsymbol w\) in place of
\(\boldsymbol v\). In the frame

\begin{equation}
\mathbf n = -\boldsymbol w/w, \qquad \mathbf t = \mathbf S\,\mathbf n, \qquad
\varepsilon_n = \boldsymbol\varepsilon\cdot\mathbf n, \qquad
\varepsilon_t = \boldsymbol\varepsilon\cdot\mathbf t ,
\label{eq:long-bearing-frame}
\end{equation}

the [bearing force](../reynolds.md#bearing-force) is

\begin{equation}
\boldsymbol F^* = 3w\bigl(H_{nn}\,\mathbf n + H_{nt}\,\mathbf t\bigr) .
\label{eq:long-bearing-force}
\end{equation}

The subscripts denote partial derivatives of the function

\begin{equation}
H(\varepsilon_n, \varepsilon_t) = \int_{-\pi/2}^{\pi/2}
(h - 1)\ln h \,\mathrm{d}\beta , \qquad
h = 1 + \varepsilon_n\cos\beta + \varepsilon_t\sin\beta ,
\label{eq:long-bearing-function}
\end{equation}

because \((h-1)\ln h\) has the second derivative \((1 + h)/h^2\). The function
itself is not needed: its derivatives from the second order on are elementary.
With \(I\), \(D = 1 - \varepsilon^2\) and \(B = 1 - \varepsilon_t^2\) of the
[short bearing](short.md#evaluation),

\begin{equation}
\begin{aligned}
H_{nn} &= (B I - 2\varepsilon_n)/D, \\
H_{nt} &= \varepsilon_t(\varepsilon_n I - 2)/D, \\
H_{tt} &= \bigl((1 - \varepsilon_n^2) I
  - 2\varepsilon_n\varepsilon_t^2/B\bigr)/D, \\
H_{nnn} &= \bigl(3\varepsilon_n B I
  - 2(2 + \varepsilon_n^2 - 2\varepsilon_t^2)\bigr)/D^2, \\
H_{nnt} &= \varepsilon_t\bigl((1 + 2\varepsilon_n^2 - \varepsilon_t^2) I
  - 6\varepsilon_n\bigr)/D^2, \\
H_{ntt} &= \bigl(\varepsilon_n(1 - \varepsilon_n^2 + 2\varepsilon_t^2) I \\
  &\qquad - 2(1 - \varepsilon_n^2 + 2\varepsilon_n^2\varepsilon_t^2
  - \varepsilon_t^4)/B\bigr)/D^2 .
\end{aligned}
\label{eq:long-bearing-integrals}
\end{equation}

This is equivalent to the solution of van de Vrande (2001, eq. 4.16), who uses
components along and perpendicular to the eccentricity. The slenderness
\(\kappa\) does not occur.

## Derivatives

As for the short bearing, the integrand vanishes at both limits, so that their
change does not contribute. For constant \(\boldsymbol\varepsilon\) and constant
\(\boldsymbol w\), with \(\mathbf Q = (\mathbf n \;\; \mathbf t)\),

\begin{equation}
\begin{aligned}
\mathbf F_w &= -3\,\mathbf Q
\begin{pmatrix} H_{nn} & H_{nt} \\ H_{nt} & H_{tt} \end{pmatrix}
\mathbf Q^{\mathsf T}, \\
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol\varepsilon}\Big|_{\boldsymbol w}
&= 3w\,\mathbf Q
\begin{pmatrix} H_{nnn} & H_{nnt} \\ H_{nnt} & H_{ntt} \end{pmatrix}
\mathbf Q^{\mathsf T} .
\end{aligned}
\label{eq:long-bearing-frame-partials}
\end{equation}

The derivatives for constant \(\boldsymbol v\) follow from those of
\(\boldsymbol w\):

\begin{equation}
\begin{aligned}
\mathbf F_v &= \mathbf F_w\,
\frac{2\,\mathbf 1 + \boldsymbol\varepsilon\boldsymbol\varepsilon^{\mathsf T}}
{2 + \varepsilon^2}, \\
\mathbf F_\varepsilon &=
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol\varepsilon}\Big|_{\boldsymbol w}
+ \mathbf F_w\,
\frac{(\boldsymbol\varepsilon\cdot\boldsymbol v)\,\mathbf 1
+ \boldsymbol\varepsilon\boldsymbol v^{\mathsf T}
- 2\boldsymbol w\boldsymbol\varepsilon^{\mathsf T}}{2 + \varepsilon^2} .
\end{aligned}
\label{eq:long-bearing-partials}
\end{equation}

The derivatives with respect to \(\boldsymbol\varepsilon\),
\(\boldsymbol\varepsilon'\) and \(\Omega^*\) then follow from the
[chain rule of the short bearing](short.md#derivatives); the one with respect to
\(\kappa\) is zero. The damping matrix \(-\mathbf F_v\) is not symmetric, in
contrast to that of the short bearing. This is a consequence of
\(\eqref{eq:long-bearing-condition}\) as well, and also appears in the
coefficients of van de Vrande (2001, app. B.2).

## Evaluation

For \(\varepsilon_n > 0\), where the film opens at the nearest wall, the
numerators in \(\eqref{eq:long-bearing-integrals}\) cancel for
\(\varepsilon \to 1\). With
\(s = D/\varepsilon_n^2\), \(q = 1 + s\), \(r = \varepsilon_t/\varepsilon_n\) and

\[
k(s) = -\sum_{j=0}^{\infty} \frac{(-s)^j}{2j+3} , \qquad
k_1 = \frac{\mathrm{d}k}{\mathrm{d}s} ,
\]

which is related to the [function \(g\)](short.md#squeeze-velocity-away-from-the-wall)
of the short bearing by \(g = 1 + s k\), they become

\begin{equation}
\begin{aligned}
H_{nn} &= \frac{2}{\varepsilon_n}(1 + q k), \\
H_{nt} &= \frac{2\varepsilon_t}{\varepsilon_n^2}\,k, \\
H_{tt} &= \frac{2}{\varepsilon_n}\bigl(1 + s k - 2r^2(k + s k_1)\bigr), \\
H_{nnn} &= -\frac{2}{\varepsilon_n^2}(1 + 3q k + 2q^2 k_1), \\
H_{nnt} &= -\frac{4\varepsilon_t}{\varepsilon_n^3}(k + q k_1), \\
H_{ntt} &= \frac{2}{\varepsilon_n^2}(k - 2r^2 k_1) .
\end{aligned}
\label{eq:long-bearing-series}
\end{equation}

As for the short bearing, 16 terms are used for \(s < 0.1\) and
\(\eqref{eq:long-bearing-integrals}\) elsewhere.

## Limits

**Centered journal.** For \(\varepsilon = 0\), \(\boldsymbol w = \boldsymbol v\),
\(H_{nn} = H_{tt} = \pi\), \(H_{nt} = H_{nnt} = 0\), \(H_{nnn} = -4\) and
\(H_{ntt} = -2\). The force is

\begin{equation}
\boldsymbol F^* = -3\pi\,\boldsymbol v .
\label{eq:long-bearing-center}
\end{equation}

**Zero pure squeeze velocity.** Force and \(\mathbf F_\varepsilon\) vanish, and
\(\mathbf F_v\) depends on the direction from which this state is approached. As
for the [short bearing](short.md#limits), the mean of two opposite directions is
the same for all directions and used as the value:

\begin{equation}
\mathbf F_v\big|_{\boldsymbol v = \mathbf 0} = -\frac{3\pi}{\sqrt D}
\Bigl(\mathbf 1
+ \frac{1}{D}\,\boldsymbol\varepsilon\boldsymbol\varepsilon^{\mathsf T}\Bigr)
\frac{2\,\mathbf 1 + \boldsymbol\varepsilon\boldsymbol\varepsilon^{\mathsf T}}
{2 + \varepsilon^2} .
\label{eq:long-bearing-zero-velocity}
\end{equation}

**Wall contact.** For \(\varepsilon \to 1\) and \(\varepsilon_n < 0\) the force
grows as \(D^{-3/2}\), more slowly than the \(D^{-5/2}\) of the short bearing.
For \(\varepsilon_n > 0\) it remains finite, with
\(H_{nn} \to 4/(3\varepsilon_n)\) and
\(H_{nt} \to -2\varepsilon_t/(3\varepsilon_n^2)\).

## Steady state

For a journal at rest the pressure is positive for \(0 < \theta < \pi\), and

\begin{equation}
F^*_\varepsilon = -\frac{6\Omega^*\varepsilon^2}
{(2+\varepsilon^2)(1-\varepsilon^2)}, \qquad
F^*_\gamma = \frac{3\pi\Omega^*\varepsilon}
{(2+\varepsilon^2)\sqrt{1-\varepsilon^2}} .
\label{eq:long-bearing-steady}
\end{equation}

The load and the attitude angle are (van de Vrande, 2001, p. 45)

\begin{equation}
W^* = \frac{3\Omega^*\varepsilon
\sqrt{4\varepsilon^2 + \pi^2(1-\varepsilon^2)}}
{(2+\varepsilon^2)(1-\varepsilon^2)}, \qquad
\tan\gamma = \frac{\pi\sqrt{1-\varepsilon^2}}{2\varepsilon} .
\label{eq:long-bearing-load}
\end{equation}

## Checks

The implementation is validated with:

- numerical integration of \(\eqref{eq:long-bearing-pressure}\) in extended
  precision for the force, for eccentricity ratios up to 0.9999 and all
  directions of \(\boldsymbol v\);
- numerical integration in extended precision for \(H_{nn}\) to \(H_{ntt}\), on
  both sides of the switch to \(\eqref{eq:long-bearing-series}\);
- [dual numbers](../../numerics/derivatives.md#dual-numbers) for \(\eqref{eq:long-bearing-partials}\);
- the limits \(\eqref{eq:long-bearing-center}\) and
  \(\eqref{eq:long-bearing-zero-velocity}\);
- the load and attitude angle \(\eqref{eq:long-bearing-load}\).

## References

- D. Childs, H. Moes and H. van Leeuwen, Journal bearing impedance descriptions
  for rotordynamic applications, *Journal of Lubrication Technology* 99,
  198-210, 1977, [doi](https://doi.org/10.1115/1.3453021).
- B.L. van de Vrande, *Nonlinear dynamics of elementary rotor systems with
  compliant plain journal bearings*, PhD thesis, TU Eindhoven, 2001,
  [TU Eindhoven](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla).
- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
