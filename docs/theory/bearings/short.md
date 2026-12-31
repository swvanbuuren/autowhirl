# Short bearing

In a short bearing the lubricant escapes mainly in the axial direction. The
circumferential pressure flow can then be neglected, which gives a closed-form
solution of the [Reynolds equation](../reynolds.md#governing-equation), also
known as the Ocvirk solution. This page derives the bearing force and its
derivatives in a form that is regular for a centered journal. The
[results](../../results/symmetric/short.md) show the motion of a rotor on such
bearings.

## Validity

The solution converges to that of the full Reynolds equation for
\(L/D \to 0\) and is commonly used up to \(L/D \approx \tfrac12\) (thesis sec. 4.2).
The eccentricity matters as much as the length. Because the circumferential
flow is ignored, the force is too large, and the error increases sharply at
high eccentricity, even for \(L/D < \tfrac12\) (Childs, Moes and van Leeuwen,
1977). The table shows the load of the short bearing divided by that of a
finite-difference solution of the full
[Reynolds equation](../reynolds.md#governing-equation), for a journal at rest and
with the Gümbel condition in both:

| \(L/D\) | \(\varepsilon = 0.1\) | \(\varepsilon = 0.3\) | \(\varepsilon = 0.5\) | \(\varepsilon = 0.7\) | \(\varepsilon = 0.9\) |
|---|---|---|---|---|---|
| 0.25 | 1.03 | 1.04 | 1.08 | 1.16 | 1.53 |
| 0.5 | 1.11 | 1.15 | 1.27 | 1.54 | 2.77 |
| 1 | 1.41 | 1.55 | 1.89 | 2.75 | 6.86 |

At \(L/D = 1\) (\(\kappa = \tfrac12\)) the results are therefore qualitative; the
[hybrid bearing](hybrid.md) corrects most of this error. The
assumptions of the Reynolds equation and the Gümbel condition apply as well.

## Pressure

Without the first term, the Reynolds equation contains only derivatives in the
axial direction. Integrating twice with \(p^* = 0\) at
\(z^* = \pm\tfrac12\) gives, in the
[vector form](../reynolds.md#pure-squeeze-velocity),

\begin{equation}
\begin{aligned}
p^*(\theta, z^*) &= \bigl(z^{*2} - \tfrac14\bigr)
\frac{\boldsymbol v\cdot\mathbf m}{\kappa^2 h^3} \\
&= \bigl(z^{*2} - \tfrac14\bigr)
\frac{\varepsilon'\cos\theta
+ \varepsilon(\gamma' - \tfrac12\Omega^*)\sin\theta}{\kappa^2 h^3} .
\end{aligned}
\label{eq:short-bearing-pressure}
\end{equation}

The pressure is positive where \(\boldsymbol v\cdot\mathbf m < 0\): on the half of
the circumference that the pure squeeze velocity moves towards.

!!! note "Deviations from the thesis"
    Thesis eq. 4.22 has \(\gamma' - \tfrac12\) instead of
    \(\gamma' - \tfrac12\Omega^*\), which holds only for \(\Omega^* = 1\).
    The lower pressure boundary given there,
    \(\theta_1 = \tfrac12\pi + \tan^{-1}\bigl(\varepsilon(\gamma' -
    \tfrac12\Omega^*)/\varepsilon'\bigr)\), holds only for
    \(\varepsilon' > 0\); for \(\varepsilon' < 0\) it is the upper boundary.

## Force

Inserting \(\eqref{eq:short-bearing-pressure}\) in the
[bearing force](../reynolds.md#bearing-force) and integrating over
\(z^*\) gives

\begin{equation}
\boldsymbol F^* = -\frac{1}{2\kappa^2}
\int_{\boldsymbol v\cdot\mathbf m < 0}
\frac{(\boldsymbol v\cdot\mathbf m)\,\mathbf m}{h^3}\,\mathrm{d}\theta .
\label{eq:short-bearing-integral}
\end{equation}

The integration range is a half circle around \(-\boldsymbol v\). It becomes
constant in a frame aligned with the pure squeeze velocity,

\begin{equation}
\mathbf n = -\boldsymbol v/v, \qquad \mathbf t = \mathbf S\,\mathbf n, \qquad
\varepsilon_n = \boldsymbol\varepsilon\cdot\mathbf n, \qquad
\varepsilon_t = \boldsymbol\varepsilon\cdot\mathbf t .
\label{eq:squeeze-frame}
\end{equation}

With \(\mathbf m = \cos\beta\,\mathbf n + \sin\beta\,\mathbf t\) the film
thickness is \(h = 1 + \varepsilon_n\cos\beta + \varepsilon_t\sin\beta\), and the
pressure is positive for \(-\tfrac12\pi < \beta < \tfrac12\pi\). All
integrals that occur are derivatives of the single function

\begin{equation}
\begin{aligned}
I(\varepsilon_n, \varepsilon_t) &= \int_{-\pi/2}^{\pi/2} \frac{\mathrm{d}\beta}
{1 + \varepsilon_n\cos\beta + \varepsilon_t\sin\beta} \\
&= \frac{2}{\sqrt{D}}\Bigl(\frac{\pi}{2}
- \tan^{-1}\frac{\varepsilon_n}{\sqrt{D}}\Bigr),
\qquad D = 1 - \varepsilon^2 ,
\end{aligned}
\label{eq:short-bearing-function}
\end{equation}

where \(\varepsilon^2 = \varepsilon_n^2 + \varepsilon_t^2\). On this page \(D\) is
this quantity and not the bearing diameter. Differentiating the integral
twice yields the
factor \(2/h^3\) with products of \(\cos\beta\) and \(\sin\beta\), so that the force
becomes

\begin{equation}
\boldsymbol F^* = \frac{v}{4\kappa^2}
\bigl(I_{nn}\,\mathbf n + I_{nt}\,\mathbf t\bigr) ,
\label{eq:short-bearing-force}
\end{equation}

where a subscript \(n\) or \(t\) denotes the partial derivative with respect to
\(\varepsilon_n\) or \(\varepsilon_t\).

Childs, Moes and van Leeuwen (1977) and van de Vrande (2001) give the solution
in terms of \(\varepsilon\) and the angle \(\alpha\) from \(\boldsymbol v\) to
the eccentricity, positive in the direction of rotation. In that notation
\(\varepsilon_n = -\varepsilon\cos\alpha\),
\(\varepsilon_t = -\varepsilon\sin\alpha\), and \(I\) is the journal-bearing
integral \(I_1^{00}\).

## Derivatives

The equations of motion need the derivatives of the force with respect to
\(\boldsymbol\varepsilon\), \(\boldsymbol\varepsilon'\) and the parameters. In
\(\eqref{eq:short-bearing-integral}\) the integrand vanishes at both limits, so
the change of the limits with \(\boldsymbol v\) does not contribute. With the
matrix \(\mathbf Q = (\mathbf n \;\; \mathbf t)\), the derivatives for
constant \(\boldsymbol\varepsilon\) and constant \(\boldsymbol v\) are

\begin{equation}
\begin{aligned}
\mathbf F_v = \frac{\partial\boldsymbol F^*}{\partial\boldsymbol v}
&= -\frac{1}{4\kappa^2}\,\mathbf Q
\begin{pmatrix} I_{nn} & I_{nt} \\ I_{nt} & I_{tt} \end{pmatrix}
\mathbf Q^{\mathsf T}, \\
\mathbf F_\varepsilon =
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol\varepsilon}\Big|_{\boldsymbol v}
&= \frac{v}{4\kappa^2}\,\mathbf Q
\begin{pmatrix} I_{nnn} & I_{nnt} \\ I_{nnt} & I_{ntt} \end{pmatrix}
\mathbf Q^{\mathsf T} .
\end{aligned}
\label{eq:short-bearing-partials}
\end{equation}

The [pure squeeze velocity](../reynolds.md#pure-squeeze-velocity) itself
depends on \(\boldsymbol\varepsilon\), \(\boldsymbol\varepsilon'\) and
\(\Omega^*\). The chain rule gives the derivatives that the
rotor models use:

\begin{equation}
\begin{aligned}
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol\varepsilon}
&= \mathbf F_\varepsilon - \tfrac12\Omega^*\,\mathbf F_v\mathbf S, &
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol\varepsilon'}
&= \mathbf F_v, \\
\frac{\partial\boldsymbol F^*}{\partial\Omega^*}
&= -\tfrac12\,\mathbf F_v\mathbf S\,\boldsymbol\varepsilon, &
\frac{\partial\boldsymbol F^*}{\partial\kappa}
&= -\frac{2}{\kappa}\,\boldsymbol F^* .
\end{aligned}
\label{eq:short-bearing-derivatives}
\end{equation}

The matrices \(-\partial\boldsymbol F^*/\partial\boldsymbol\varepsilon\) and
\(-\mathbf F_v\) contain the stiffness and damping coefficients. The damping
matrix is symmetric and positive definite.

## Evaluation

The derivatives of \(I\) follow from each other. With
\(B = 1 - \varepsilon_t^2\) and \(C = 2\varepsilon_n/B\),

\begin{equation}
\begin{aligned}
I_n &= (\varepsilon_n I - 2)/D, \\
I_t &= \varepsilon_t (I - C)/D, \\
I_{nn} &= (I + 3\varepsilon_n I_n)/D, \\
I_{nt} &= (\varepsilon_n I_t + 2\varepsilon_t I_n)/D, \\
I_{tt} &= (I - C + 3\varepsilon_t I_t - 2\varepsilon_t^2 C/B)/D, \\
I_{nnn} &= (4I_n + 5\varepsilon_n I_{nn})/D, \\
I_{nnt} &= (I_t + 3\varepsilon_n I_{nt} + 2\varepsilon_t I_{nn})/D, \\
I_{ntt} &= (2I_n + \varepsilon_n I_{tt} + 4\varepsilon_t I_{nt})/D .
\end{aligned}
\label{eq:short-bearing-recurrence}
\end{equation}

The factors are evaluated as \(D = (1 - \varepsilon)(1 + \varepsilon)\), which
avoids the subtraction of nearly equal squares close to the wall, and
\(B = D + \varepsilon_n^2\). The rounding error of \(D\) is then also in \(B\),
as if the eccentricity were slightly different. With an independent error in
\(B\) the numerators below no longer cancel, and the error of the derivatives
at \(\varepsilon = 0.9999\) is up to 400 times larger.

### Squeeze velocity away from the wall

For \(\varepsilon_n > 0\) the pure squeeze velocity points away from the nearest
wall. This need not hold for the velocity \(\boldsymbol\varepsilon'\) itself.
The derivatives of \(I\) then remain finite for \(\varepsilon \to 1\), although
\(\eqref{eq:short-bearing-recurrence}\) divides by \(D\) up to three times. The
numerators cancel, and with \(s = D/\varepsilon_n^2\) the relative
rounding error grows as \(s^{-3}\). For small \(s\) the function is
therefore written, with
\(\tfrac12\pi - \tan^{-1}(1/\sqrt s) = \tan^{-1}\sqrt s\), as

\[
I = \frac{2}{\varepsilon_n}\, g(s), \qquad
g(s) = \frac{\tan^{-1}\sqrt s}{\sqrt s}
= \sum_{k=0}^{\infty} \frac{(-s)^k}{2k+1} ,
\]

and with \(q = 1 + s\) and the derivatives \(g_j = \mathrm{d}^j g/\mathrm{d}s^j\),
which follow from the series term by term,

\begin{equation}
\begin{aligned}
I_{nn} &= \frac{4}{\varepsilon_n^3}\bigl(g + 5q g_1 + 2q^2 g_2\bigr), \\
I_{nt} &= \frac{4\varepsilon_t}{\varepsilon_n^4}\bigl(3g_1 + 2q g_2\bigr), \\
I_{tt} &= -\frac{4}{\varepsilon_n^3}
  \Bigl(g_1 - \frac{2\varepsilon_t^2}{\varepsilon_n^2}\, g_2\Bigr), \\
I_{nnn} &= -\frac{4}{\varepsilon_n^4}
  \bigl(3g + 27q g_1 + 24q^2 g_2 + 4q^3 g_3\bigr), \\
I_{nnt} &= -\frac{8\varepsilon_t}{\varepsilon_n^5}
  \bigl(6g_1 + 9q g_2 + 2q^2 g_3\bigr), \\
I_{ntt} &= \frac{4}{\varepsilon_n^4}
  \Bigl(3g_1 + 2q g_2 - \frac{2\varepsilon_t^2}{\varepsilon_n^2}
  \bigl(5g_2 + 2q g_3\bigr)\Bigr) .
\end{aligned}
\label{eq:short-bearing-series}
\end{equation}

These expressions contain no division by \(D\). With 16 terms of the series for
\(s < 0.1\) and \(\eqref{eq:short-bearing-recurrence}\) elsewhere, the relative
error of the force and its derivatives in double precision is below
\(10^{-11}\) for \(\varepsilon \le 0.9999\), compared with a calculation in
extended precision for \(2\cdot10^5\) random motions at each of four
eccentricity ratios.

## Limits

**Centered journal.** For \(\varepsilon = 0\) all functions are regular:
\(I_{nn} = I_{tt} = \pi\), \(I_{nt} = I_{nnt} = 0\), \(I_{nnn} = -8\) and
\(I_{ntt} = -4\). The force is

\begin{equation}
\boldsymbol F^* = -\frac{\pi}{4\kappa^2}\,\boldsymbol v .
\label{eq:short-bearing-center}
\end{equation}

**Zero pure squeeze velocity.** This state occurs when the journal center
whirls with half the speed \(\Omega^*\) on a circle around the bearing center, or
rests in that center. The force vanishes, as does
\(\mathbf F_\varepsilon\). The direction \(\mathbf n\) is
undefined, and \(\mathbf F_v\) is discontinuous: its limit depends on the direction
from which \(\boldsymbol v = \mathbf 0\) is approached. The mean of the limits
from two opposite directions is the same for every direction, because the two
half circles together form the full circle. This mean is used as the value:

\begin{equation}
\mathbf F_v\big|_{\boldsymbol v = \mathbf 0} = -\frac{\pi}{4\kappa^2 D^{3/2}}
\Bigl(\mathbf 1 + \frac{3}{D}\,
\boldsymbol\varepsilon\boldsymbol\varepsilon^{\mathsf T}\Bigr) ,
\label{eq:short-bearing-zero-velocity}
\end{equation}

with the unit matrix \(\mathbf 1\). For a centered journal it equals the
derivative of \(\eqref{eq:short-bearing-center}\), and there is no discontinuity.

**Wall contact.** For \(\varepsilon \to 1\) and \(\varepsilon_n < 0\) the
force grows without bound, as \(D^{-5/2}\). In the opposite direction,
\(\varepsilon_n > 0\), it remains finite, with
\(I_{nn} \to 8/(15\varepsilon_n^3)\) and
\(I_{nt} \to -4\varepsilon_t/(5\varepsilon_n^4)\). The solution does not exist for
\(\varepsilon \ge 1\).

## Steady state

For a journal at rest, \(\boldsymbol\varepsilon' = \mathbf 0\), the pressure is positive for
\(0 < \theta < \pi\), and the force components become

\begin{equation}
F^*_\varepsilon = -\frac{\Omega^*}{2\kappa^2}\,
\frac{\varepsilon^2}{(1-\varepsilon^2)^2}, \qquad
F^*_\gamma = \frac{\Omega^*}{8\kappa^2}\,
\frac{\pi\varepsilon}{(1-\varepsilon^2)^{3/2}} .
\label{eq:short-bearing-steady}
\end{equation}

The bearing then carries a load \(W^*\) in the negative \(y\)-direction with

\begin{equation}
W^* = \frac{\Omega^*\varepsilon}{8\kappa^2(1-\varepsilon^2)^2}
\sqrt{16\varepsilon^2 + \pi^2(1-\varepsilon^2)}, \qquad
\tan\gamma = \frac{\pi\sqrt{1-\varepsilon^2}}{4\varepsilon} .
\label{eq:short-bearing-load}
\end{equation}

A lightly loaded journal thus moves perpendicular to the load
(\(\gamma \to \tfrac12\pi\)), and a heavily loaded one in the direction of the
load.

## Checks

The implementation is validated with:

- numerical integration of \(\eqref{eq:short-bearing-integral}\) in extended
  precision for the force, for eccentricity ratios up to 0.9999 and all
  directions of \(\boldsymbol v\);
- numerical integration in extended precision for the functions \(I_{nn}\) to
  \(I_{ntt}\), on both sides of the switch to
  \(\eqref{eq:short-bearing-series}\);
- [dual numbers](../../numerics/derivatives.md#dual-numbers) and numerical integration in extended precision for
  \(\eqref{eq:short-bearing-derivatives}\);
- the limits \(\eqref{eq:short-bearing-center}\) and
  \(\eqref{eq:short-bearing-zero-velocity}\);
- the load and attitude angle \(\eqref{eq:short-bearing-load}\).

## References

- F.W. Ocvirk, *Short-bearing approximation for full journal bearings*,
  NACA TN 2808, 1952, [link](https://ntrs.nasa.gov/citations/19930083541).
- D. Childs, H. Moes and H. van Leeuwen, Journal bearing impedance descriptions
  for rotordynamic applications, *Journal of Lubrication Technology* 99,
  198-210, 1977, [doi](https://doi.org/10.1115/1.3453021).
- B.L. van de Vrande, *Nonlinear dynamics of elementary rotor systems with
  compliant plain journal bearings*, PhD thesis, TU Eindhoven, 2001,
  [TU Eindhoven](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla).
- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
