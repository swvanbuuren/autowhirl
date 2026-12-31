# Hybrid bearing

The [short bearing](short.md) is accurate for small eccentricity and small
\(L/D\), the [long bearing](long.md) for large eccentricity and large \(L/D\).
Each overestimates the force where the other one is better. Moes and Bosma (1981)
therefore combine both into an approximation for bearings of finite length, here
called the hybrid bearing. It remains a closed-form solution. This page states
the combination, the frame in which it is applied, and its derivatives. The
[results](../../results/symmetric/hybrid.md) show the motion of a rotor on such
bearings. The [Galerkin bearing](galerkin.md) is more accurate, but takes about ten times
as long to evaluate.

## Validity

The table shows the load of the hybrid bearing divided by that of a
finite-difference solution of the full
[Reynolds equation](../reynolds.md#governing-equation), for a journal at rest and
with the Gümbel condition in both:

| \(L/D\) | \(\varepsilon = 0.1\) | \(\varepsilon = 0.3\) | \(\varepsilon = 0.5\) | \(\varepsilon = 0.7\) | \(\varepsilon = 0.9\) |
|---|---|---|---|---|---|
| 0.25 | 1.01 | 1.02 | 1.03 | 1.08 | 1.20 |
| 0.5 | 1.02 | 1.04 | 1.09 | 1.18 | 1.31 |
| 1 | 1.06 | 1.09 | 1.16 | 1.25 | 1.30 |
| 2 | 1.11 | 1.14 | 1.18 | 1.22 | 1.19 |
| 4 | 1.13 | 1.14 | 1.15 | 1.15 | 1.12 |

The load is at most about 30% too large, for every length. At \(L/D = 1\) and
\(\varepsilon = 0.9\), the short bearing overestimates it by a factor 6.9.

For a moving journal the error also depends on the angle \(\alpha\) from
\(\boldsymbol v\) to the eccentricity. The next table gives the length of the
error vector of the force, relative to the force, for \(L/D = 1\):

| \(\alpha\) | \(\varepsilon = 0.1\) | \(\varepsilon = 0.5\) | \(\varepsilon = 0.8\) |
|---|---|---|---|
| 1 | 0.04 | 0.07 | 0.14 |
| 45 | 0.05 | 0.08 | 0.15 |
| 90 | 0.06 | 0.17 | 0.29 |
| 135 | 0.07 | 0.25 | 0.56 |
| 179 | 0.07 | 0.23 | 0.50 |

The angle is in degrees: 0 for a journal that approaches the wall, 90 at rest,
and 180 for one that moves away from it. The error is largest above 90, where the
force is small.

## Force

Both forces are proportional to \(v\), the magnitude of the
[pure squeeze velocity](../reynolds.md#pure-squeeze-velocity). In the
[frame of the short bearing](short.md#force), \(\mathbf n = -\boldsymbol v/v\) and
\(\mathbf t = \mathbf S\,\mathbf n\), the impedances of the short (S) and the
long bearing (L) are

\[
\begin{pmatrix} S_n \\ S_t \end{pmatrix}
= \frac1v\,\mathbf Q^{\mathsf T}\boldsymbol F^*_\mathrm{S} , \qquad
\begin{pmatrix} L_n \\ L_t \end{pmatrix}
= \frac1v\,\mathbf Q^{\mathsf T}\boldsymbol F^*_\mathrm{L} , \qquad
\mathbf Q = (\mathbf n \;\; \mathbf t) .
\]

The hybrid bearing adds their reciprocals per component,

\begin{equation}
\boldsymbol F^* = v\,(W_n\,\mathbf n + W_t\,\mathbf t) , \qquad
\frac{1}{W_i} = \frac{1}{S_i} + \frac{1}{L_i} , \qquad i \in \{n, t\} ,
\label{eq:hybrid-bearing-force}
\end{equation}

so that the smaller of the two impedances dominates.

This choice of the frame is an
[improvement on the definition in the literature](#improvement-on-van-de-vrande), whose
force becomes infinite for certain motions.

The components \(S_n\) and \(L_n\) are positive: the film always resists the
squeeze velocity. The components \(S_t\) and \(L_t\) are both proportional to
\(\varepsilon_t = \boldsymbol\varepsilon\cdot\mathbf t\), with negative factors.
They vanish together for \(\varepsilon_t = 0\). The kernel therefore evaluates

\begin{equation}
W_t = \varepsilon_t\,\frac{\hat S_t \hat L_t}{\hat S_t + \hat L_t} , \qquad
\hat S_t = \frac{S_t}{\varepsilon_t} , \qquad
\hat L_t = \frac{L_t}{\varepsilon_t} ,
\label{eq:hybrid-bearing-factor}
\end{equation}

in which nothing is divided by \(\varepsilon_t\) numerically:
\(\hat S_t\) follows from \(I_{nt}\) without its factor \(\varepsilon_t\). For
the long bearing, the [modified velocity](long.md#pressure)
\(\boldsymbol w\) is turned with respect to \(\boldsymbol v\). With

\[
q_n = 1 + \tfrac12\varepsilon_n^2 , \qquad
q_t = \tfrac12\varepsilon_n\varepsilon_t , \qquad
q^2 = q_n^2 + q_t^2 ,
\]

the eccentricity has the components
\(\varepsilon_n(1 + \tfrac12\varepsilon^2)/q\) and \(\varepsilon_t/q\) in the
[frame of the long bearing](long.md#force), in which \(H_{nn}\) and
\(H_{nt} = (\varepsilon_t/q)\,\hat H_{nt}\) are evaluated. Then

\begin{equation}
\begin{aligned}
L_n &= \frac{6}{2 + \varepsilon^2}\,
\bigl(q_n H_{nn} - q_t H_{nt}\bigr) , \\
\hat L_t &= \frac{6}{2 + \varepsilon^2}\,
\Bigl(\tfrac12\varepsilon_n H_{nn} + \frac{q_n}{q}\,\hat H_{nt}\Bigr) .
\end{aligned}
\label{eq:hybrid-bearing-long-components}
\end{equation}

## Improvement on van de Vrande

Van de Vrande (2001, eq. 4.17), after Moes and Bosma (1981), adds the reciprocals of the
components along and perpendicular to the eccentricity. Van Buuren (2013, p. 50) refers to this
approximation, but does not use it. The two definitions differ only in the frame:

| | Van de Vrande (2001) | autowhirl |
|---|---|---|
| Frame of the components | Eccentricity, \((\varepsilon, \gamma)\) | Pure squeeze velocity, \((\mathbf n, \mathbf t)\) |
| Force | Infinite at one angle \(\alpha\) for every \(\varepsilon\) | Finite in all states with \(\varepsilon < 1\) |

**Cause.** The components of both bearings along the eccentricity change their sign at some
angle above 90°, where a whirling journal moves inwards, but not at the same one. Between
these angles \(S_\varepsilon\) and \(L_\varepsilon\) have opposite signs, and where their sum passes
through zero, \(W_\varepsilon = S_\varepsilon L_\varepsilon/(S_\varepsilon + L_\varepsilon)\) becomes
infinite. In the frame of the pure squeeze velocity both components have the same sign in all
states, so the sum has no zero.

![Force against the angle between squeeze velocity and eccentricity, at eccentricity ratios 0.5 and 0.8, on a logarithmic scale: the hybrid bearing in the frame of the squeeze velocity follows the Galerkin bearing smoothly, whereas the definition of van de Vrande has a pole at 111 and 121 degrees](figures/hybrid-frames.png)

The diagram shows the force for a pure squeeze velocity of size \(v\) and \(L/D = 1\), with the
[Galerkin bearing](galerkin.md) as reference. Up to 90° the definitions differ by at most 1.5%. The table gives the
angle of the pole, and the error of the force as in the [table above](#validity):

| Inward motion, \(\varepsilon\) | Pole at \(\alpha\) (degrees) | Error at 135°, autowhirl | Error at 135°, van de Vrande | Largest error, autowhirl |
|---|---|---|---|---|
| 0.1 | 94.5 | 0.06 | 0.07 | 0.07 |
| 0.3 | 103.2 | 0.13 | 0.15 | 0.13 |
| 0.5 | 111.0 | 0.24 | 0.32 | 0.24 |
| 0.7 | 117.9 | 0.43 | 0.65 | 0.43 |
| 0.9 | 124.6 | 0.72 | 1.36 | 0.74 |

The largest error of van de Vrande's definition is unbounded. A calculation in time or with
AUTO can meet such a state whenever a journal moves inwards.

**Small motions.** For a journal at rest both definitions give the same force and stiffness. Their
damping differs, because it depends on how the force changes with the direction of the
velocity. The error of the damping matrix (Frobenius norm) is smaller here, above all at a small
eccentricity:

| At rest, \(\varepsilon\) | autowhirl | Van de Vrande |
|---|---|---|
| 0.1 | 0.054 | 0.131 |
| 0.3 | 0.079 | 0.145 |
| 0.5 | 0.106 | 0.160 |
| 0.7 | 0.139 | 0.171 |
| 0.9 | 0.161 | 0.165 |

This changes the speed at the Hopf point of the
[symmetric rotor](../rotors/symmetric.md#other-bearings):

| Load \(F_0^*\) | autowhirl | Van de Vrande | Galerkin |
|---|---|---|---|
| 0.5 | 2.537 | 2.620 | 2.540 |
| 1 | 2.508 | 2.592 | 2.526 |
| 2 | 2.429 | 2.513 | 2.500 |
| 4 | 2.332 | 2.405 | 2.530 |
| 8 | 2.369 | 2.412 | 2.790 |

For light loads up to 1 the definition here is closer to the reference. From \(F_0^* = 2\) that of van de Vrande
is closer, although its damping is less accurate: the errors of its stiffness and damping partly compensate each other. For
heavy loads neither is accurate, and the Galerkin bearing should be used.

## Derivatives

Differentiating \(\eqref{eq:hybrid-bearing-force}\) gives
\(\mathrm{d}W_i = (W_i/S_i)^2\,\mathrm{d}S_i + (W_i/L_i)^2\,\mathrm{d}L_i\). The
derivatives of the short and long bearing are thus combined with the weights

\[
\boldsymbol\Lambda_\mathrm{S} = \begin{pmatrix}
(W_n/S_n)^2 & 0 \\ 0 & (W_t/S_t)^2 \end{pmatrix} , \qquad
\boldsymbol\Lambda_\mathrm{L} = \begin{pmatrix}
(W_n/L_n)^2 & 0 \\ 0 & (W_t/L_t)^2 \end{pmatrix} ,
\]

in which \(W_t/S_t = \hat L_t/(\hat S_t + \hat L_t)\) and likewise for the long
bearing. A change of \(\boldsymbol v\) also turns the frame, by the angle
\(-\mathbf t\cdot\mathrm{d}\boldsymbol v/v\). With

\[
\mathbf T(\boldsymbol W) = \begin{pmatrix} 0 & -W_t \\ 0 & W_n \end{pmatrix}
\]

and the partial derivatives \(\mathbf F_\varepsilon\) and \(\mathbf F_v\) of the
[short](short.md#derivatives) and the [long bearing](long.md#derivatives), the
result is

\begin{equation}
\begin{aligned}
\mathbf F_\varepsilon &= \mathbf Q \sum_{X = \mathrm{S}, \mathrm{L}}
\boldsymbol\Lambda_X\,\mathbf Q^{\mathsf T}\,\mathbf F_{\varepsilon,X} , \\
\mathbf F_v &= \mathbf Q \Bigl[ \sum_{X = \mathrm{S}, \mathrm{L}}
\boldsymbol\Lambda_X \bigl(\mathbf Q^{\mathsf T}\,\mathbf F_{v,X}\,\mathbf Q
+ \mathbf T(\boldsymbol X)\bigr) - \mathbf T(\boldsymbol W) \Bigr]
\mathbf Q^{\mathsf T} , \\
\frac{\partial\boldsymbol F^*}{\partial\kappa} &=
-\frac{2}{\kappa}\,\mathbf Q\,\boldsymbol\Lambda_\mathrm{S}\,
\mathbf Q^{\mathsf T}\boldsymbol F^*_\mathrm{S} ,
\end{aligned}
\label{eq:hybrid-bearing-partials}
\end{equation}

where \(\boldsymbol X\) contains the components \((X_n, X_t)\). The derivatives
with respect to \(\boldsymbol\varepsilon\), \(\boldsymbol\varepsilon'\) and
\(\Omega^*\) follow from the
[chain rule of the short bearing](short.md#derivatives).

## Limits

**Short and long bearing.** \(S_i\) is proportional to \(1/\kappa^2\), and
\(L_i\) does not depend on \(\kappa\). The hybrid bearing therefore becomes the
short bearing for \(L/D \to 0\) and the long bearing for \(L/D \to \infty\).

**Centered journal.** With the limits of
[both](short.md#limits) [bearings](long.md#limits),

\begin{equation}
\boldsymbol F^* = -\frac{3\pi}{1 + 12\kappa^2}\,\boldsymbol v .
\label{eq:hybrid-bearing-center}
\end{equation}

At \(L/D = 1\) the factor is \(\tfrac34\pi = 2.356\). Van de Vrande (2001,
fig. 4.4) gives the same value, and 2.247 for a finite-difference solution.

**Zero pure squeeze velocity.** Force and \(\mathbf F_\varepsilon\) vanish. The
mean values \(\mathbf F_{v,\mathrm S}\) and \(\mathbf F_{v,\mathrm L}\) of
[both](short.md#limits) [bearings](long.md#limits) have the same principal axes,
along and perpendicular to the eccentricity. They are combined in these axes:

\begin{equation}
\mathbf F_v\big|_{\boldsymbol v = \mathbf 0} =
\bigl(\mathbf F_{v,\mathrm S}^{-1} + \mathbf F_{v,\mathrm L}^{-1}\bigr)^{-1} .
\label{eq:hybrid-bearing-zero-velocity}
\end{equation}

Written as
\(\mathbf F_{v,X} = -(a_X\,\mathbf 1
+ b_X\,\boldsymbol\varepsilon\boldsymbol\varepsilon^{\mathsf T})\),
this is the same form with

\begin{equation}
a = \frac{a_\mathrm{S} a_\mathrm{L}}{a_\mathrm{S} + a_\mathrm{L}} , \qquad
b = \frac{a_\mathrm{S}^2 b_\mathrm{L} + a_\mathrm{L}^2 b_\mathrm{S}
+ (a_\mathrm{S} + a_\mathrm{L})\,b_\mathrm{S} b_\mathrm{L}\varepsilon^2}
{(a_\mathrm{S} + a_\mathrm{L})
\bigl(a_\mathrm{S} + a_\mathrm{L}
+ (b_\mathrm{S} + b_\mathrm{L})\,\varepsilon^2\bigr)} ,
\label{eq:hybrid-bearing-damping}
\end{equation}

without a division by \(\varepsilon\). For a centered journal it equals the
derivative of \(\eqref{eq:hybrid-bearing-center}\).

**Wall contact.** For \(\varepsilon \to 1\) towards the wall the long bearing
dominates, because its force grows more slowly.

## Steady state

For a journal at rest, \(\boldsymbol v\) is perpendicular to the eccentricity.
The force components along \(\mathbf i_\varepsilon\) and \(\mathbf i_\gamma\)
are then combined directly: \(1/F^*_i\) is the sum of the reciprocal
components of the [short](short.md#steady-state) and the
[long bearing](long.md#steady-state), \(i \in \{\varepsilon, \gamma\}\). This is
the result of van de Vrande (2001, p. 46).

## Checks

The implementation is validated with:

- the force from \(\eqref{eq:hybrid-bearing-force}\) with the separately checked
  forces of the short and the long bearing;
- [dual numbers](../../numerics/derivatives.md#dual-numbers) for \(\eqref{eq:hybrid-bearing-partials}\), including
  \(\varepsilon_t \to 0\);
- the limits \(\eqref{eq:hybrid-bearing-center}\),
  \(\eqref{eq:hybrid-bearing-zero-velocity}\), \(L/D \to 0\) and
  \(L/D \to \infty\);
- the steady-state load;
- the poles and errors of both definitions, calculated without the C++ kernel.

## References

- H. Moes and R. Bosma, Mobility and impedance definitions for plain journal
  bearings, *Journal of Lubrication Technology* 103, 468-470, 1981,
  [doi](https://doi.org/10.1115/1.3251711); as cited by van de Vrande (2001).
- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
- B.L. van de Vrande, *Nonlinear dynamics of elementary rotor systems with
  compliant plain journal bearings*, PhD thesis, TU Eindhoven, 2001,
  [TU Eindhoven](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla).
