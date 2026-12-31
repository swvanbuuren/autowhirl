# Misaligned rotor

A rotor that tilts is misaligned with its bearings: its two journals no longer
make the same motion. This page extends the
[symmetric rotor](symmetric.md) with that tilt. It states the equations of motion
for two journals, splits them into a cylindrical and a conical motion, and derives
the autonomous form for AUTO-07p with its derivatives. The motion that follows
from the equations is shown in the results for
[short](../../results/misaligned/short.md), [long](../../results/misaligned/long.md),
[hybrid](../../results/misaligned/hybrid.md) and
[Galerkin bearings](../../results/misaligned/galerkin.md).

## Assumptions

- The rotor is rigid and has mass \(m\), diametral moment of inertia \(I_d\) and
  polar moment of inertia \(I_p\). Its center of mass lies midway between the
  bearings.
- The two bearings are identical, rigidly supported and at a distance \(\ell\) from
  each other. Their axes coincide: the misalignment is that of the moving rotor, not
  an error of the assembly.
- The tilt angles are small, because the clearance \(c\) is much smaller than
  \(\ell\). The displacement of each journal is therefore linear in the angles.
- Within one bearing the journal is treated as parallel to the bearing axis. The film
  force follows from the eccentricity in the middle of the bearing, and the moment of
  the film pressure is neglected. This is justified for \(\ell \gg L\) and a journal
  that is not close to the wall. For Galerkin bearings this assumption can be
  [dropped](#tilt-within-a-bearing).
- The unbalance consists of two equal parts, one in the plane of each bearing, with an
  angle \(\alpha\) between them.
- The load \(F_0\), including the weight, acts midway between the bearings in the
  negative \(y\)-direction, and the rotor speed \(\Omega\) is prescribed.

## Equations of motion

Let \(\boldsymbol\varepsilon_1\) and \(\boldsymbol\varepsilon_2\) be the eccentricity
vectors of the journals, and \(\boldsymbol F^*_1\) and \(\boldsymbol F^*_2\) the forces
that the bearings exert on them. Each depends only on the motion of its own journal,
for example as for the [short](../bearings/short.md#force), the
[long](../bearings/long.md#force), the [hybrid](../bearings/hybrid.md#force) or the
[Galerkin bearing](../bearings/galerkin.md#force),
with the force of the [asperity contact](../bearings/contact.md#force) added to it. The
motion of the rotor is the sum of two parts:

\begin{equation}
\boldsymbol e = \tfrac12(\boldsymbol\varepsilon_1 + \boldsymbol\varepsilon_2),
\qquad
\boldsymbol\delta = \tfrac12(\boldsymbol\varepsilon_1 - \boldsymbol\varepsilon_2) .
\label{eq:misaligned-rotor-modes}
\end{equation}

The displacement \(\boldsymbol e\) of the center of mass is the **cylindrical** motion,
in which both journals move together. The tilt \(\boldsymbol\delta\) is the
**conical** motion, in which they move in opposite directions and the axis of the
rotor describes a double cone.

With the [scaling](../scaling.md#reference-frequency-and-load) for which the load
becomes one, Newton's law for the center of mass gives

\begin{equation}
\boldsymbol e'' = \frac{\boldsymbol F^*_1 + \boldsymbol F^*_2}{F_0^*}
  - \hat{\boldsymbol y} + \boldsymbol u_1 + \boldsymbol u_2 ,
\label{eq:misaligned-rotor-cylindrical}
\end{equation}

where \(\hat{\boldsymbol y}\) is the unit vector in the \(y\)-direction. Euler's equations
for small angles give the tilt. For a rotor that spins with \(\Omega\) they contain the
gyroscopic moment \(I_p\Omega\) times the angular velocity of the tilt. After
multiplication with \(\ell/(2I_d c)\) they become

\begin{equation}
\boldsymbol\delta'' = g\Bigl(\frac{\boldsymbol F^*_1 - \boldsymbol F^*_2}{F_0^*}
  + \boldsymbol u_1 - \boldsymbol u_2\Bigr)
  + \gamma\Omega^*\boldsymbol S\boldsymbol\delta' ,
\qquad
\boldsymbol S = \begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix} .
\label{eq:misaligned-rotor-conical}
\end{equation}

The matrix \(\boldsymbol S\) turns a vector by a quarter in the direction of the
rotation. The two parameters are ratios of inertia:

\[
g = \frac{m\ell^2}{4I_d}, \qquad \gamma = \frac{I_p}{I_d} .
\]

The parameter \(g\) compares the inertia of the cylindrical motion with that of the
conical motion, as seen by the bearings: for \(g > 1\) the rotor is easier to tilt than
to displace. The parameter \(\gamma\) measures the gyroscopic effect. For a homogeneous
cylinder with the radius \(R_i\) of the journals and the length \(L_r\) they become

\begin{equation}
g = \frac{3\beta^2}{3\kappa^2 + \iota^2}, \qquad
\gamma = \frac{6\kappa^2}{3\kappa^2 + \iota^2}, \qquad
\beta = \frac{\ell}{L}, \quad \iota = \frac{L_r}{L} .
\label{eq:misaligned-rotor-cylinder}
\end{equation}

A slender rotor (\(\kappa \ll \iota\)) has \(g = 3(\ell/L_r)^2\). It lies between 0 and 3,
and is equal to 1 if the distance between the bearings is 58% of the length of the rotor.
The calculations use \(\beta = 10\), \(\iota = 12\) and \(\kappa = \tfrac12\), for which
\(g = 2.0725\) and \(\gamma = 0.01036\).

### Unbalance

Half of the unbalance \(a^*\) acts in the plane of each bearing:

\begin{equation}
\boldsymbol u_1 = \tfrac12\Omega^{*2}a^*
\begin{pmatrix} \cos\Omega^*\tau \\ \sin\Omega^*\tau \end{pmatrix}, \qquad
\boldsymbol u_2 = \tfrac12\Omega^{*2}a^*
\begin{pmatrix} \cos(\Omega^*\tau + \alpha) \\ \sin(\Omega^*\tau + \alpha) \end{pmatrix} .
\label{eq:misaligned-rotor-unbalance}
\end{equation}

The angle \(\alpha\) divides the unbalance between the two motions. The sum
\(\boldsymbol u_1 + \boldsymbol u_2\) has the magnitude
\(\Omega^{*2}a^*\cos(\alpha/2)\) and the difference
\(\boldsymbol u_1 - \boldsymbol u_2\) the magnitude \(\Omega^{*2}a^*\sin(\alpha/2)\).
There are two limits:

- **Static unbalance, \(\alpha = 0\).** Only the cylindrical motion is forced. If both
  journals begin with the same motion, \(\boldsymbol\delta\) remains zero and
  \(\eqref{eq:misaligned-rotor-cylindrical}\) becomes the equation of the
  [symmetric rotor](symmetric.md#equations-of-motion). Its motions are also motions of
  this rotor, but they can be unstable against tilting.
- **Dynamic unbalance, \(\alpha = \pi\).** Only the conical motion is forced. If the
  motion has the period \(2\pi/\Omega^*\) of the rotation and shares the symmetry of the
  equations, one journal follows the path of the other half a revolution later.
  Such a motion does not lose its stability by a period doubling (Swift and Wiesenfeld,
  1984). The motion over a revolution is the same step twice: half a revolution, after
  which the journals are exchanged. If \(\nu\) is a Floquet multiplier of this step, the
  multiplier of a revolution is \(\nu^2\). It is equal to \(-1\) only for
  \(\nu = \pm\mathrm i\), and then two multipliers pass \(-1\) together. In general
  they pass the unit circle as a complex pair near \(-1\), which is a torus bifurcation.
  For \(\nu = -1\) the multiplier of a revolution is \(1\): at such a branch point the
  symmetry breaks, and two motions begin in which the journals have different paths.

### Share of the conical motion

A periodic motion with the period \(T\) is in general a mixture. Its conical share is
defined here as

\begin{equation}
\chi = \frac{\int_0^T \lVert\boldsymbol\delta'\rVert^2\,\mathrm d\tau}
{\int_0^T \bigl(\lVert\boldsymbol e'\rVert^2 + \lVert\boldsymbol\delta'\rVert^2\bigr)
\,\mathrm d\tau}
= \frac{\int_0^T \lVert\boldsymbol\varepsilon_1' - \boldsymbol\varepsilon_2'\rVert^2
\,\mathrm d\tau}
{2\int_0^T \bigl(\lVert\boldsymbol\varepsilon_1'\rVert^2
+ \lVert\boldsymbol\varepsilon_2'\rVert^2\bigr)\,\mathrm d\tau} .
\label{eq:conical-share}
\end{equation}

It is 0 for a cylindrical and 1 for a conical motion. The velocities are used instead of
the displacements, because the constant deflection by the load then has no influence.
Both forms are equal, since \(\lVert\boldsymbol\varepsilon_1'\rVert^2 +
\lVert\boldsymbol\varepsilon_2'\rVert^2 = 2\lVert\boldsymbol e'\rVert^2 +
2\lVert\boldsymbol\delta'\rVert^2\).

If both journals begin with the same motion, a rotor without unbalance keeps
\(\chi = 0\). A conical motion of the loaded rotor is not pure in the same way: the
forces of the two bearings on \(\boldsymbol\delta\) and \(-\boldsymbol\delta\) do not
cancel, which leaves a cylindrical motion with twice the frequency. Its amplitude is of the
order \(\lVert\boldsymbol\delta\rVert^2\), so that \(\chi \to 1\) only for a small
motion.

### Tilt within a bearing

The journals of a rotor that tilts are not parallel to their bearings. Along the length of each
bearing the eccentricity changes by the difference between both journals, divided by \(\beta\):

\begin{equation}
\bar{\boldsymbol\varepsilon}_1 = \bar{\boldsymbol\varepsilon}_2
= \frac{\boldsymbol\varepsilon_1 - \boldsymbol\varepsilon_2}{\beta}
= \frac{2\boldsymbol\delta}{\beta} ,
\label{eq:misaligned-rotor-tilt}
\end{equation}

where the axial coordinate \(z^*\) of both bearings points from the second to the first. The
[Galerkin bearing with a tilted journal](../bearings/galerkin-tilted.md) gives the force
\(\boldsymbol F^*_i\) and the moment \(\boldsymbol M^*_i\) for this film. The work of the film on a small
rotation of the rotor contains both, so that \(\eqref{eq:misaligned-rotor-conical}\) becomes

\begin{equation}
\boldsymbol\delta'' = g\Bigl(\frac{\boldsymbol F^*_1 - \boldsymbol F^*_2
  + (2/\beta)(\boldsymbol M^*_1 + \boldsymbol M^*_2)}{F_0^*}
  + \boldsymbol u_1 - \boldsymbol u_2\Bigr)
  + \gamma\Omega^*\boldsymbol S\boldsymbol\delta' .
\label{eq:misaligned-rotor-tilted}
\end{equation}

The equation \(\eqref{eq:misaligned-rotor-cylindrical}\) of the cylindrical motion remains the same. Each
force now depends on the motion of both journals. For \(\beta \to \infty\) the rotor with parallel
journals is found again. The calculations on the results pages use parallel journals, except for the
[comparison of both films](../../results/misaligned/galerkin.md#tilt-of-the-journals-within-their-bearings).

The moments can be included in the forces. With

\begin{equation}
\boldsymbol P_1 = \boldsymbol F^*_1 + \frac{\boldsymbol M^*_1 + \boldsymbol M^*_2}{\beta} , \qquad
\boldsymbol P_2 = \boldsymbol F^*_2 - \frac{\boldsymbol M^*_1 + \boldsymbol M^*_2}{\beta} ,
\label{eq:misaligned-rotor-effective}
\end{equation}

the sum \(\boldsymbol P_1 + \boldsymbol P_2\) is that of the forces, and the difference
\(\boldsymbol P_1 - \boldsymbol P_2\) is the numerator in \(\eqref{eq:misaligned-rotor-tilted}\). The
equations of motion for parallel journals therefore remain valid if \(\boldsymbol P_i\) replaces
\(\boldsymbol F^*_i\).

**Largest eccentricity.** A journal is closest to the wall at one of the ends of its bearing. The
eccentricity ratio of bearing \(i\) in diagrams, and that at which a calculation stops, is therefore

\begin{equation}
\varepsilon_{\mathrm e,i} = \max\bigl(
\lVert\boldsymbol\varepsilon_i + \tfrac12\bar{\boldsymbol\varepsilon}_i\rVert,\;
\lVert\boldsymbol\varepsilon_i - \tfrac12\bar{\boldsymbol\varepsilon}_i\rVert\bigr) .
\label{eq:misaligned-rotor-end}
\end{equation}

**Size of the effect.** The table gives the change of
\(\boldsymbol F^* + 2\boldsymbol M^*/\beta\), the contribution of one bearing to
\(\eqref{eq:misaligned-rotor-tilted}\), with respect to the force of a parallel journal, relative to that
force. It holds for \(\beta = 10\), \(\kappa = \tfrac12\) and resting journals, which
are displaced along the same line by \(\varepsilon\) and \(\varepsilon - 2\delta\):

| Bearing 1, \(\varepsilon\) | \(\delta = 0.1\) | \(\delta = \varepsilon\) |
|---|---|---|
| 0.3 | 0.0006 | 0.0023 |
| 0.5 | 0.0007 | 0.0063 |
| 0.7 | 0.0012 | 0.024 |
| 0.8 | 0.0021 | 0.066 |
| 0.9 | 0.0059 | 0.58 |

The second column has journals with opposite displacements, as in a purely conical motion. The
force on a journal in a large conical motion is underestimated by more than
5% from \(\varepsilon \approx 0.8\), because one end of the journal comes closer to the wall
than its middle. The end reaches the wall when the middle still has a distance of
\(\varepsilon/\beta\), so that contact begins at a smaller eccentricity ratio.

**Small motions.** At the equilibrium without unbalance the journals are parallel, and a small tilt
changes the force only in second order. The equilibrium and the Hopf point of the cylindrical motion
are therefore exactly the same. For the conical motion, only the moments
contribute. In the linearized equation, the derivatives of the force are replaced by

\begin{equation}
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol\varepsilon}
+ \frac{4}{\beta^2}\frac{\partial\boldsymbol M^*}{\partial\bar{\boldsymbol\varepsilon}} , \qquad
\frac{\partial\boldsymbol F^*}{\partial\boldsymbol v}
+ \frac{4}{\beta^2}\frac{\partial\boldsymbol M^*}{\partial\bar{\boldsymbol v}} .
\label{eq:misaligned-rotor-tilted-stiffness}
\end{equation}

The Hopf points of the conical motion on Galerkin bearings, for the rotor of the
[table below](#equilibrium-and-its-stability), then increase by less than 0.1%:

| Tilted film, \(F_0^*\) | \(\Omega^*\) | \(\omega^*/\Omega^*\) |
|---|---|---|
| 0.5 | 3.7013 | 0.5002 |
| 2 | 3.6607 | 0.5021 |
| 8 | 3.8220 | 0.4649 |
| 20 | 5.0005 | 0.3516 |

## AUTO form

The states are the positions and velocities of the two journals and the two states of the
[oscillator](symmetric.md#auto-form) that generates the harmonic functions:

\[
\boldsymbol u = (\varepsilon_{x1}, \varepsilon_{x1}', \varepsilon_{y1},
\varepsilon_{y1}', \varepsilon_{x2}, \varepsilon_{x2}', \varepsilon_{y2},
\varepsilon_{y2}', \sin\Omega^*\tau, \cos\Omega^*\tau) .
\]

The accelerations follow from \(\boldsymbol\varepsilon_{1,2}'' =
\boldsymbol e'' \pm \boldsymbol\delta''\), with the upper sign for the first journal:

\begin{equation}
\begin{aligned}
\boldsymbol\varepsilon_{1,2}'' ={}&
\frac{(1 \pm g)\boldsymbol F^*_1 + (1 \mp g)\boldsymbol F^*_2}{F_0^*} - \hat{\boldsymbol y}
+ (1 \pm g)\boldsymbol u_1 + (1 \mp g)\boldsymbol u_2 \\
&\pm \tfrac12\gamma\Omega^*\boldsymbol S
(\boldsymbol\varepsilon_1' - \boldsymbol\varepsilon_2') .
\end{aligned}
\label{eq:misaligned-rotor-auto}
\end{equation}

The parameters 1 to 7 are those of the [symmetric rotor](symmetric.md#auto-form):

| AUTO | Symbol | Meaning |
|---|---|---|
| `PAR(1)` | \(\Omega^*\) | Speed |
| `PAR(2)` | \(F_0^*\) | Load |
| `PAR(3)` | \(a^*\) | Unbalance |
| `PAR(4)` | \(\kappa\) | Slenderness \(R_i/L\) |
| `PAR(5)` to `PAR(7)` | \(c_\mathrm{GW}\), \(\Lambda\), \(\mu_c\) | Contact; without effect in a model without contact |
| `PAR(8)` | \(\alpha\) | Angle between the two parts of the unbalance |
| `PAR(9)` | \(g\) | Inertia ratio |
| `PAR(10)` | \(\gamma\) | Gyroscopic ratio |
| `PAR(17)` | \(\beta\) | Distance between the bearings; only with the [tilted film](#tilt-within-a-bearing) |

The numbers 11 to 16 are those of the period and of other results of AUTO.

As for the symmetric rotor, a rotor without unbalance is calculated
[without the oscillator](symmetric.md#effect-of-the-oscillator-on-stability).

## Derivatives

Let \(s_{11} = s_{22} = 1 + g\) and \(s_{12} = s_{21} = 1 - g\), and let
\(\sigma_1 = 1\) and \(\sigma_2 = -1\). The acceleration of journal \(i\) depends on
the motion of journal \(j\) through

\begin{equation}
\frac{\partial\boldsymbol\varepsilon_i''}{\partial\boldsymbol\varepsilon_j} =
\frac{s_{ij}}{F_0^*}\frac{\partial\boldsymbol F^*_j}{\partial\boldsymbol\varepsilon_j},
\qquad
\frac{\partial\boldsymbol\varepsilon_i''}{\partial\boldsymbol\varepsilon_j'} =
\frac{s_{ij}}{F_0^*}\frac{\partial\boldsymbol F^*_j}{\partial\boldsymbol\varepsilon_j'}
+ \tfrac12\sigma_i\sigma_j\gamma\Omega^*\boldsymbol S ,
\label{eq:misaligned-rotor-dfdu}
\end{equation}

with the [derivatives of the bearing force](../bearings/short.md#derivatives). The
derivatives with respect to the oscillator states follow directly from
\(\eqref{eq:misaligned-rotor-unbalance}\), because \(\cos(\Omega^*\tau + \alpha)\) and
\(\sin(\Omega^*\tau + \alpha)\) are linear in these states. The rows of the oscillator are
those of the symmetric rotor. The derivatives with respect to the parameters are

\begin{equation}
\begin{aligned}
\frac{\partial\boldsymbol\varepsilon_i''}{\partial\Omega^*} &=
\sum_j s_{ij}\Bigl(\frac{\partial_\Omega\boldsymbol F^*_j}{F_0^*}
+ \frac{2\boldsymbol u_j}{\Omega^*}\Bigr) + \sigma_i\gamma\boldsymbol S\boldsymbol\delta' ,
&
\frac{\partial\boldsymbol\varepsilon_i''}{\partial F_0^*} &=
-\sum_j \frac{s_{ij}\boldsymbol F^*_j}{F_0^{*2}} , \\
\frac{\partial\boldsymbol\varepsilon_i''}{\partial a^*} &=
\sum_j \frac{s_{ij}\boldsymbol u_j}{a^*} ,
&
\frac{\partial\boldsymbol\varepsilon_i''}{\partial\alpha} &=
s_{i2}\boldsymbol S\boldsymbol u_2 , \\
\frac{\partial\boldsymbol\varepsilon_i''}{\partial g} &=
\sigma_i\Bigl(\frac{\boldsymbol F^*_1 - \boldsymbol F^*_2}{F_0^*}
+ \boldsymbol u_1 - \boldsymbol u_2\Bigr) ,
&
\frac{\partial\boldsymbol\varepsilon_i''}{\partial\gamma} &=
\sigma_i\Omega^*\boldsymbol S\boldsymbol\delta' .
\end{aligned}
\label{eq:misaligned-rotor-dfdp}
\end{equation}

where \(\partial_\Omega = \partial/\partial\Omega^*\). Those for \(\kappa\) and the contact parameters contain only the derivatives of
\(\boldsymbol F^*_j\), with the factor \(s_{ij}/F_0^*\).

With the [tilted film](#tilt-within-a-bearing), \(\boldsymbol P_k\) replaces \(\boldsymbol F^*_k\), and each
depends on both journals. The film force \(\boldsymbol F^*_k\) of bearing \(k\) changes with the motion of
journal \(j\) by

\begin{equation}
\frac{\mathrm d\boldsymbol F^*_k}{\mathrm d\boldsymbol\varepsilon_j} =
\delta_{jk}\frac{\partial\boldsymbol F^*_k}{\partial\boldsymbol\varepsilon}
+ \frac{\sigma_j}{\beta}\frac{\partial\boldsymbol F^*_k}{\partial\bar{\boldsymbol\varepsilon}} , \qquad
\frac{\mathrm d\boldsymbol F^*_k}{\mathrm d\beta} = -\frac1\beta\Bigl(
\frac{\partial\boldsymbol F^*_k}{\partial\bar{\boldsymbol\varepsilon}}\bar{\boldsymbol\varepsilon}
+ \frac{\partial\boldsymbol F^*_k}{\partial\bar{\boldsymbol\varepsilon}'}\bar{\boldsymbol\varepsilon}'
\Bigr) ,
\label{eq:misaligned-rotor-coupled}
\end{equation}

where \(\delta_{jk}\) is 1 for \(j = k\) and 0 otherwise. The same holds for the velocities and for the
moments. The factor \(1/\beta\) in \(\eqref{eq:misaligned-rotor-effective}\) adds
\(\mp(\boldsymbol M^*_1 + \boldsymbol M^*_2)/\beta^2\) to the derivative of \(\boldsymbol P_{1,2}\) with
respect to \(\beta\).

## Equilibrium and its stability

Without unbalance both journals rest in the same position, which is that of the
[symmetric rotor](symmetric.md#equilibrium-and-its-stability). Near this equilibrium the
two bearings have the same linearized force, so the cylindrical and the conical motion are
independent of each other. Each has its own Hopf point:

- **Cylindrical whirl** begins at the Hopf point of the symmetric rotor.
- **Conical whirl** follows from the same equations if \(2/F_0^*\) is replaced by
  \(2g/F_0^*\) and the gyroscopic term is added. At the Hopf points in the table below it is
  a forward whirl, in the direction of the rotation, at about half the speed.

Without gyroscopic effect the two problems differ only by their inertia. At the same
eccentricity ratio the Hopf speeds are then related by

\begin{equation}
\Omega^*_\mathrm{con} = \sqrt{g}\;\Omega^*_\mathrm{cyl}, \qquad \gamma = 0 .
\label{eq:conical-hopf}
\end{equation}

The inertia ratio thus decides which motion becomes unstable first. For \(g > 1\), with
the bearings near the ends of the rotor, it is the cylindrical one, and for \(g < 1\), with
a large overhang as in a turbocharger, it is usually the conical one. The speeds at the
same load differ from \(\eqref{eq:conical-hopf}\), because the eccentricity ratio decreases
with the speed.

The gyroscopic moment opposes a tilt that moves with the rotation. For a circular whirl with
the frequency \(\omega^*\) it reduces the inertia by the factor
\(1 - \gamma\Omega^*/\omega^*\) (Schiffmann and Spakovszky, 2012, eqs. 8 to 10), so \(g\)
in \(\eqref{eq:conical-hopf}\) is replaced by \(g/(1 - \gamma\Omega^*/\omega^*)\). With
\(\omega^* \approx \tfrac12\Omega^*\) this raises the Hopf speed of the calculated rotor by
1%. A disk-like rotor with \(\gamma > \tfrac12\) has no conical whirl at half the speed.

The table gives the Hopf points of the conical motion, from the eigenvalues of
\(\eqref{eq:misaligned-rotor-dfdu}\) without AUTO, for \(g = 2.0725\),
\(\gamma = 0.01036\) and \(\kappa = \tfrac12\):

| Conical, \(F_0^*\) | Short: \(\Omega^*\) | \(\omega^*/\Omega^*\) | Long: \(\Omega^*\) | \(\omega^*/\Omega^*\) | Hybrid: \(\Omega^*\) | \(\omega^*/\Omega^*\) | Galerkin: \(\Omega^*\) | \(\omega^*/\Omega^*\) |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 4.01560 | 0.5005 | 2.84412 | 0.4999 | 3.69936 | 0.5007 | 3.69833 | 0.5002 |
| 1 | 4.00012 | 0.5018 | 2.84671 | 0.4996 | 3.67732 | 0.5026 | 3.68778 | 0.5009 |
| 2 | 3.94630 | 0.5065 | 2.85696 | 0.4984 | 3.60560 | 0.5086 | 3.65774 | 0.5021 |
| 4 | 3.81504 | 0.5173 | 2.89616 | 0.4938 | 3.46235 | 0.5188 | 3.63607 | 0.4978 |
| 8 | 3.69766 | 0.5210 | 3.03025 | 0.4791 | 3.39533 | 0.5135 | 3.81888 | 0.4649 |
| 20 | 4.01214 | 0.4653 | 3.55879 | 0.4318 | 3.86935 | 0.4402 | 4.99608 | 0.3516 |

For every load in the table the [cylindrical motion](symmetric.md#equilibrium-and-its-stability)
becomes unstable first. The conical Hopf point then lies on an equilibrium that is
already unstable, and so is the whirl that begins there.

Boyaci (2011, sec. 5.2) finds the opposite order for a slender elastic rotor on short
bearings with \(\ell/L_r = 0.4\), for which \(g = 0.476\). His stability limits for light loads
(fig. 5.6, \(\sigma \ge 1\)) are about 1.9 for the conical and 2.75 for the cylindrical
motion. The equations of this page give 1.90 and 2.74 for \(\sigma = 1\), and 1.94 and 2.76
for \(\sigma = 10\), where \(\sigma = 1/(4\kappa^2F_0^*)\). For heavy loads the order
changes in both models. In his figure this happens at \(\sigma \approx 0.06\), and for the
rigid rotor at 0.039. His rotor bends under a heavy load and has external damping, which the
rigid rotor does not.

## Checks

The implementation is validated with:

- [dual numbers](../../numerics/derivatives.md#dual-numbers) for
  \(\eqref{eq:misaligned-rotor-dfdu}\) and \(\eqref{eq:misaligned-rotor-dfdp}\);
- the symmetric rotor, to which the equations reduce for \(\alpha = 0\) and equal motions;
- with the tilted film, the rotor with parallel journals for \(\beta \to \infty\), and the exchange
  of both bearings;
- the Hopf points of both motions;
- an [earlier calculation](../../results/misaligned/short.md#comparison-with-an-earlier-calculation)
  on short bearings of the balanced rotor and of the rotor with static unbalance.

## References

- A. Boyaci, *Zum Stabilitäts- und Bifurkationsverhalten hochtouriger Rotoren in
  Gleitlagern*, KIT Scientific Publishing, 2011,
  [link](https://publikationen.bibliothek.kit.edu/1000025224).
- J. Schiffmann, Z.S. Spakovszky, *Foil bearing design guidelines for improved
  stability*, ASME IDETC/CIE, 2012, DETC2012-70899,
  [link](http://hdl.handle.net/1721.1/116093).
- J.W. Swift, K. Wiesenfeld, *Suppression of period doubling in symmetric systems*,
  Physical Review Letters 52, 1984, pp. 705-708,
  [link](https://doi.org/10.1103/PhysRevLett.52.705).
