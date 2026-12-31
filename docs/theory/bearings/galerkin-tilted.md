# Galerkin bearing with a tilted journal

The axis of a rotor that tilts is not parallel to those of its bearings. The film thickness
then varies along each bearing, and the film exerts a moment as well as a force. This page
extends the [Galerkin bearing](galerkin.md) with this tilt: the film, the coupled
linear system, the boundaries of the positive pressure, the force, the moment and their
derivatives. The [misaligned rotor](../rotors/misaligned.md#tilt-within-a-bearing) uses both.

## Film

The assumptions are those of the [Reynolds equation](../reynolds.md) and of the aligned
Galerkin bearing: a solid bush, smooth surfaces and the Gümbel condition. In addition, the
angle of the tilt is small, because the clearance is much smaller than the length of the
bearing, and the axis of the journal remains straight within the bearing. The eccentricity and
the [pure squeeze velocity](../reynolds.md#pure-squeeze-velocity) are then linear in \(z^*\):

\begin{equation}
\boldsymbol\varepsilon(z^*) = \boldsymbol\varepsilon + z^*\bar{\boldsymbol\varepsilon} ,
\qquad
\boldsymbol v(z^*) = \boldsymbol v + z^*\bar{\boldsymbol v} , \qquad
\bar{\boldsymbol v} = \bar{\boldsymbol\varepsilon}'
- \tfrac12\Omega^*\boldsymbol S\bar{\boldsymbol\varepsilon} ,
\label{eq:tilted-motion}
\end{equation}

where \(\boldsymbol\varepsilon\) and \(\boldsymbol v\) belong to the middle of the bearing, and
\(\bar{\boldsymbol\varepsilon}\) is the difference between the eccentricities at both ends. Its
magnitude is the \(\bar\varepsilon\) of the thesis (eq. 4.2). The matrix \(\boldsymbol S\) turns a
vector by a quarter in the direction of the rotation. In the frame of the eccentricity in the
middle, with \(\bar\varepsilon_\varepsilon\) and \(\bar\varepsilon_\gamma\) the components of
\(\bar{\boldsymbol\varepsilon}\) along \(\mathbf i_\varepsilon\) and \(\mathbf i_\gamma\), the film
thickness is

\begin{equation}
h = 1 + \varepsilon\cos\theta
+ z^*\bigl(\bar\varepsilon_\varepsilon\cos\theta + \bar\varepsilon_\gamma\sin\theta\bigr) .
\label{eq:tilted-film}
\end{equation}

This is thesis eq. 4.2 and, with other signs of the angles, eq. 20 of Eling et al. (2016).
The [weak form](galerkin.md#weak-form) remains valid with this film and with
\(\boldsymbol v(z^*)\) on its right-hand side (thesis eq. 4.21).

## Ansatz functions

[Sommerfeld's angle](galerkin.md#around-the-circumference) \(\vartheta\) of the middle plane is
used in all cross-sections. With \(g = 1 - \varepsilon\cos\vartheta\) and
\(D = 1 - \varepsilon^2\), the film becomes

\begin{equation}
h = \frac{D + z^* r}{g} , \qquad
r = \bar{\boldsymbol\varepsilon}\cdot\boldsymbol d , \qquad
\boldsymbol d = \begin{pmatrix} \cos\vartheta - \varepsilon \\ \sqrt D\,\sin\vartheta
\end{pmatrix} .
\label{eq:tilted-sommerfeld}
\end{equation}

The denominator is that of the aligned film. Let \(\psi_i\) with \(i = 1, \dots, 2N + 1\) denote the
harmonics \(1, \cos\vartheta, \dots, \cos N\vartheta, \sin\vartheta, \dots, \sin N\vartheta\). The
ansatz

\begin{equation}
p^* = g^2 u , \qquad
u = \sum_{i=1}^{2N+1} \sum_{m=1}^{M} c_{im}\,\psi_i(\vartheta)\,Z_m(z^*)
\label{eq:tilted-ansatz}
\end{equation}

with the unknown coefficients \(c_{im}\) therefore removes all denominators here too, and every integral remains one of polynomials
and harmonics, which is known exactly.

The pressure is no longer symmetric in \(z^*\). The axial functions are

\begin{equation}
Z_m = \bigl(\tfrac14 - z^{*2}\bigr)\,q_m(z^*)
\label{eq:tilted-axial}
\end{equation}

with polynomials \(q_m\) of degree \(M - 1\) that contain even and odd powers. They are chosen
as for the [aligned bearing](galerkin.md#along-the-bearing), such that the functions and their
slopes are orthogonal. Half of them are even, and equal to those of the aligned bearing with
\(M/2\) functions. The thesis (eq. 4.32) uses \(\sin m\pi(z^* + \tfrac12)\) for the same reason.

## Linear system

The test functions are \(g^2\psi_i Z_m\). They give one equation for each pair \((i, m)\) of a
harmonic and an axial function:

\begin{equation}
\sum_{l=1}^{2N+1} \sum_{n=1}^{M} A_{im,ln}\,c_{ln} = f_{im} , \qquad
i = 1, \dots, 2N + 1 , \quad m = 1, \dots, M .
\label{eq:tilted-system}
\end{equation}

The element \(A_{im,ln}\) is the effect of the coefficient of \(\psi_l Z_n\) on the equation of
\(\psi_i Z_m\). The film enters it as \((D + z^* r)^3\). Each term of this power is a function of
\(\vartheta\) multiplied by a power of \(z^*\), so each element is a sum of four products of
two simple integrals, one around the circumference and one along the bearing:

\begin{equation}
\begin{aligned}
A_{im,ln} &= \sum_{j=0}^{3} \binom3j D^{3-j} \Bigl(
G^{(j)}_{il}\,Z^{(j)}_{mn} + \kappa^2 D\,W^{(j)}_{il}\,Y^{(j)}_{mn} \Bigr) , \\
f_{im} &= -2D \int_0^{2\pi} \psi_i\,\boldsymbol d \,\mathrm d\vartheta\cdot
\bigl( s_m\boldsymbol v + \bar s_m\bar{\boldsymbol v} \bigr) .
\end{aligned}
\label{eq:tilted-elements}
\end{equation}

The integrals around the circumference contain the operator
\(\mathcal G\psi = g\psi' + 2g'\psi\) of the
[aligned bearing](galerkin.md#around-the-circumference),

\begin{equation}
G^{(j)}_{il} = \int_0^{2\pi} r^j\,\mathcal G\psi_i\,\mathcal G\psi_l \,\mathrm d\vartheta ,
\qquad
W^{(j)}_{il} = \int_0^{2\pi} r^j\,\psi_i\,\psi_l \,\mathrm d\vartheta .
\label{eq:tilted-circumference}
\end{equation}

Those along the bearing are constants,

\begin{equation}
Z^{(j)}_{mn} = \int_{-1/2}^{1/2} z^{*j} Z_m Z_n \,\mathrm dz^* , \qquad
Y^{(j)}_{mn} = \int_{-1/2}^{1/2} z^{*j} Z_m' Z_n' \,\mathrm dz^* ,
\label{eq:tilted-axial-integrals}
\end{equation}

and \(s_m\) and \(\bar s_m\) are the integrals of \(Z_m\) and \(z^* Z_m\). The term \(j = 0\) is the
system of the aligned bearing: \(Z^{(0)}_{mn}\) and \(Y^{(0)}_{mn}\) are zero for \(m \ne n\), so
the axial functions are independent of each other. The other terms couple them.

If the pairs \((i, m)\) are numbered one after the other, \(\eqref{eq:tilted-system}\) is an
ordinary system \(\mathbf A\,\boldsymbol c = \boldsymbol f\) with \((2N + 1)M\) unknowns. The matrix
is symmetric, and positive definite as long as \(h > 0\) everywhere. If all
axial functions of one harmonic follow each other, it consists of blocks of size \(M\), one for each pair of
harmonics. Because \(r^3\) contains the harmonics up to 3 and
\(\mathcal G\) adds one on each side, a harmonic is coupled with five others on each side, and
all other blocks are zero. The
right-hand side contains only the harmonics 0 and 1. Sine and cosine
functions are independent of each other only if \(\bar\varepsilon_\gamma = 0\), that is, if the
journal tilts in the direction of its eccentricity. Then even and odd axial functions
are still coupled through \(j = 1\) and 3.

### Solution

The solution needs about half as many operations with complex harmonics
\(\mathrm e^{\mathrm i n\vartheta}\), \(n = -N, \dots, N\), which describe the same pressure. With
\(d = n - l\), the block of the harmonics \(l\) and \(n\) is

\begin{equation}
\begin{aligned}
\mathbf A_{l,n} &= l\,n\,\mathbf P_d + \mathbf Q_d , \qquad
\mathbf P_d = \sum_{j=0}^{3} \binom3j D^{3-j}\,\mathbf Z^{(j)}
\int_0^{2\pi} r^j g^2\,\mathrm e^{\mathrm i d\vartheta} \,\mathrm d\vartheta , \\
\mathbf Q_d &= \sum_{j=0}^{3} \binom3j D^{3-j} \int_0^{2\pi} r^j \bigl[
(4g'^2 + 2\mathrm i d\,g g')\,\mathbf Z^{(j)} + \kappa^2 D\,\mathbf Y^{(j)} \bigr]
\mathrm e^{\mathrm i d\vartheta} \,\mathrm d\vartheta .
\end{aligned}
\label{eq:tilted-complex}
\end{equation}

Only twelve matrices, \(\mathbf P_d\) and \(\mathbf Q_d\) for \(d = 0, \dots, 5\), thus contain the whole
system. It is Hermitian, and a Cholesky factorization solves it. Because
\(\mathbf A_{-l,-n}\) is the complex conjugate of \(\mathbf A_{l,n}\), the elimination that begins at
\(-N\) repeats the one that begins at \(N\), and only the latter is calculated. Both meet at the harmonics
\(-2\) to 2, which are eliminated together.

The pressure does not depend on the choice of the polynomials \(q_m\), only on their degree. The
implementation takes those for which the \(Z_m\) are orthogonal but their slopes are not, because they
follow from a simple recurrence.

## Boundaries of the positive pressure

The Gümbel condition keeps only the positive pressure, so the force and the moment are integrals over
the part of the film where \(p^* > 0\). Its boundaries are known only after the linear system is
solved. In the aligned bearing the zeros of the mean pressure serve as boundaries in all
cross-sections. For a tilted journal this is not sufficient for two reasons: the boundaries shift
considerably along the bearing, and the moment needs another weighted mean of the pressure than the
force. They are therefore determined separately in \(K\) cross-sections.

The first figure shows this for a journal whose velocity changes its direction along the bearing. On
the left is the unrolled film, with the positive pressure shaded and the boundaries as dots. On the right is
the cross-section \(z_k\) that is marked on the left, on the same axis of angles. The function
\(U_k\) defined below has the sign of the pressure.

![Left: the unrolled bearing with the length to the right and the angle upwards; a shaded band of positive pressure rises along the bearing, and eight vertical lines cross it, with a dot at both ends of each line. Right: the pressure in the sixth cross-section, which rises through zero at 83 degrees and falls through zero at 324 degrees](figures/positive-range.svg)

### Cross-sections

The cross-sections \(z_k\) are the nodes of Gauss's quadrature with the weights \(w_k\). In each of
them the ansatz \(\eqref{eq:tilted-ansatz}\) is a function of the angle only. The pressure is
\(g^2 U_k\) with

\begin{equation}
U_k(\vartheta) = \sum_{i=1}^{2N+1} C_{ik}\,\psi_i(\vartheta) , \qquad
C_{ik} = \sum_{m=1}^{M} c_{im}\,Z_m(z_k) .
\label{eq:tilted-section}
\end{equation}

Since \(g^2 > 0\), the pressure is positive where the Fourier series \(U_k\) is positive. A positive
range begins at a zero at which \(U_k\) rises, and ends at the next zero, at which it falls. No boundary is
needed between the cross-sections: the integral over \(\vartheta\) is a smooth function of
\(z^*\), which the quadrature integrates from its values at \(z_k\).

The thesis (fig. 4.3) divides the bearing into strips instead, and connects the zeros at both sides of
each strip by straight lines. The pressure is not exactly zero on these
lines, which would leave additional terms in the [derivatives](#derivatives).

### Search for the zeros

The search consists of a scan, a start and a correction, and is the same for every cross-section.

**Scan.** \(U_k\) is evaluated at 64 equally spaced angles, the black dots in the figure. Where the sign changes
from one angle to the next, there is a zero in between. The change also shows on which side of
it the pressure is positive. The scan thus gives the number of positive ranges, and for each
boundary an interval of \(5.6^\circ\).

**Start.** In each of these intervals, the straight line between both values of \(U_k\)
crosses zero at the start of the correction.

**Correction.** Near the start, \(U_k\) is replaced by the parabola with the same value, slope and
curvature. Its zero is the next approximation:

\begin{equation}
\Delta\vartheta = -\frac{2\,U_k}{U_k' \pm \sqrt{U_k'^2 - 2\,U_k U_k''}} ,
\label{eq:tilted-step}
\end{equation}

with the plus sign where \(U_k\) rises and the minus sign where it falls. A parabola has two zeros, one of
each kind, and the sign selects the right one. This matters when two boundaries are close to each
other, where Halley's method of the [aligned bearing](galerkin.md#direct-start-and-correction) can fail. A
negative radicand is replaced by zero. The error of the parabola is of third order, so each step triples the
number of correct digits. The step is always applied three times.

**Example.** The figure belongs to \(\boldsymbol\varepsilon = (0.4, 0)\),
\(\bar{\boldsymbol\varepsilon} = (0.2, 0.3)\), \(\boldsymbol v = (0.5, 0.1)\),
\(\bar{\boldsymbol v} = (-0.1, 1.4)\) and \(\kappa = \tfrac12\), with \(N = 16\) and \(M = K = 8\). In the
marked cross-section \(z_6 = 0.263\) the scan finds one change from negative to positive between
\(78.75^\circ\) and \(84.375^\circ\), and one from positive to negative between \(320.625^\circ\) and \(326.25^\circ\). The boundaries
are then, in degrees:

| Step | Rises | Falls |
|---|---|---|
| 0 | 82.6089 | 324.3038 |
| 1 | 82.6112 | 324.2727 |
| 2 | 82.6112 | 324.2727 |

The table gives the largest error of the boundaries in rad for \(\kappa = \tfrac12\),
\(N = 16\) and \(M = K = 8\). It is the maximum over nine motions with the same
eccentricity ratio \(\varepsilon_\mathrm{e}\) at the end of the bearing with the thinnest film. The journal tilts along,
across or against its eccentricity. The velocity is a unit vector at \(30^\circ\), \(90^\circ\) or
\(150^\circ\) from the eccentricity, and
\(\bar{\boldsymbol v} = \bar\varepsilon\,\boldsymbol S\boldsymbol v\):

| Boundaries, \(\bar\varepsilon\) | \(\varepsilon_\mathrm{e}\) | Start | 1 step | 2 steps | 3 steps |
|---|---|---|---|---|---|
| 0.2 | 0.5 | 6e-04 | 3e-11 | 2e-15 | 2e-15 |
| 0.2 | 0.95 | 2e-03 | 2e-08 | 3e-15 | 5e-15 |
| 0.5 | 0.95 | 4e-03 | 1e-07 | 1e-14 | 8e-15 |

### More than one positive range

A cross-section usually has one positive range. If the squeeze velocity in the middle
is small compared with \(\bar{\boldsymbol v}\), its direction changes quickly along the bearing, and a
cross-section can have two ranges or none. The second figure shows such a motion, with
\(\boldsymbol\varepsilon = (0.6, 0)\), \(\bar{\boldsymbol\varepsilon} = (0.194, 0.0485)\),
\(\boldsymbol v = (-0.0326, -0.0239)\) and \(\bar{\boldsymbol v} = (0.1585, 0.1219)\). At the left end
the range extends through \(0^\circ\). Towards the right end a second range appears on the
opposite side, so the last two cross-sections have four zeros.

![Left: the unrolled bearing with a shaded band of positive pressure through zero degrees along the whole length, and a second shaded area between about 100 and 300 degrees that begins near the right end. Right: the pressure in the seventh cross-section, with four zeros and two positive ranges](figures/four-zeros.svg)

The scan finds all ranges, and the integrals over them are added. If no sign changes, the
pressure is negative or positive in the whole cross-section, and the integral is zero or that over the
full turn. A new range begins as a double zero, where \(U_k\) and its slope vanish. For a distance
\(\Delta\) from this state it has a width of the order \(\Delta^{1/2}\) and a pressure
of the order \(\Delta\), so it contributes \(\Delta^{3/2}\) to the force. The force and its first
derivatives are thus continuous. The scan can miss a range, or a gap between two ranges, that is narrower than its spacing. For
a width \(b\) this changes the integral of \(U_k\) by only \(\tfrac1{12}\lvert U_k''\rvert b^3\), which is at most
\(8\cdot10^{-5}\,\lvert U_k''\rvert\).

In such a state the positive range changes abruptly along the
bearing, so the sum over the cross-sections converges slowly. The force is then small.

## Force and moment

With \(\mathbf m\,\mathrm d\theta = \sqrt D\,\boldsymbol d\,\mathrm d\vartheta/g^2\), the
[bearing force](../reynolds.md#bearing-force) and the moment in the frame of
the eccentricity are

\begin{equation}
\begin{aligned}
\boldsymbol F^* &= \sum_{k=1}^{K} w_k\,\boldsymbol F_k , \qquad
\boldsymbol M^* = \sum_{k=1}^{K} w_k\,z_k\,\boldsymbol F_k , \\
\boldsymbol F_k &= 3\sqrt D \int_{U_k > 0} U_k\,\boldsymbol d \,\mathrm d\vartheta .
\end{aligned}
\label{eq:tilted-force}
\end{equation}

Here \(\boldsymbol F_k\) is the force per length in the cross-section \(z_k\), and \(z_k\) its lever arm.
The integral has the same closed form as [that of the aligned bearing](galerkin.md#force).
The moment \(\boldsymbol M^*\) is the integral of \(3 z^* p^*\mathbf m\). It is scaled as the force and
the length \(L\), and its components have the direction of the pressure, not that of an axis of rotation:
the film moment about the \(y\)-axis is \(M^*_x\), and about the \(x\)-axis \(-M^*_y\). The
components of the thesis (eq. 4.35) are those about the axes.

## Derivatives

For fixed boundaries, force and moment are linear in the coefficients \(c_{im}\), which form the vector \(\boldsymbol c\):

\begin{equation}
\begin{pmatrix} \boldsymbol F^* \\ \boldsymbol M^* \end{pmatrix} = \mathbf L\,\boldsymbol c .
\label{eq:tilted-functional}
\end{equation}

The four rows of \(\mathbf L\) contain the integrals of the harmonics. The boundaries depend on the
motion, but as \(U_k\) is zero at each of them, their contribution to the derivatives vanishes
exactly, [as for the aligned bearing](galerkin.md#derivatives). This holds for the
moment too, because every cross-section has its own boundaries. For a parameter \(x\), let a dot
denote the derivative of a quantity that is written in \(\eqref{eq:tilted-elements}\) or
\(\eqref{eq:tilted-force}\). Then

\begin{equation}
\frac{\partial}{\partial x}
\begin{pmatrix} \boldsymbol F^* \\ \boldsymbol M^* \end{pmatrix}
= \boldsymbol\Lambda\bigl(\dot{\boldsymbol f} - \dot{\mathbf A}\,\boldsymbol c\bigr)
+ \dot{\mathbf L}\,\boldsymbol c , \qquad
\mathbf A\,\boldsymbol\Lambda^{\mathsf T} = \mathbf L^{\mathsf T} .
\label{eq:tilted-adjoint}
\end{equation}

This is the adjoint method. It needs four solutions with the factorized matrix, one for each component,
regardless of the number of parameters. There are nine: the components of
\(\boldsymbol\varepsilon\), \(\bar{\boldsymbol\varepsilon}\), \(\boldsymbol v\) and
\(\bar{\boldsymbol v}\), and \(\kappa\). In particular:

- The velocities occur only in \(\boldsymbol f\), and linearly.
- \(\bar\varepsilon_\varepsilon\) and \(\bar\varepsilon_\gamma\) occur only in \(r\), and
  \(\kappa\) only as a factor in \(\mathbf A\).
- Only \(\varepsilon\) occurs in all terms, and only it has a nonzero \(\dot{\mathbf L}\).

A displacement of the middle across the eccentricity turns the frame, while
\(\bar{\boldsymbol\varepsilon}\), \(\boldsymbol v\) and \(\bar{\boldsymbol v}\) keep their directions in
space. With the index \(\gamma\) for this direction, and all vectors in the frame of the eccentricity,

\begin{equation}
\frac{\partial\boldsymbol F^*}{\partial\varepsilon_\gamma} = \frac1\varepsilon \Bigl(
\boldsymbol S\boldsymbol F^*
- \frac{\partial\boldsymbol F^*}{\partial\bar{\boldsymbol\varepsilon}}
\boldsymbol S\bar{\boldsymbol\varepsilon}
- \frac{\partial\boldsymbol F^*}{\partial\boldsymbol v}\boldsymbol S\boldsymbol v
- \frac{\partial\boldsymbol F^*}{\partial\bar{\boldsymbol v}}\boldsymbol S\bar{\boldsymbol v}
\Bigr) ,
\label{eq:tilted-turn}
\end{equation}

and the same holds for the moment.

## Limits

**No tilt.** For \(\bar{\boldsymbol\varepsilon} = \bar{\boldsymbol v} = \mathbf 0\) the moment is
zero. The force of a journal at rest is that of the [aligned bearing](galerkin.md#force). For a moving journal the two
forces differ by less than 0.2%, because the aligned bearing uses the
[zeros of the mean pressure](galerkin.md#mean-pressure-and-its-boundaries).

**Small tilt.** Exchanging both ends of the bearing changes the signs of
\(\bar{\boldsymbol\varepsilon}\) and \(\bar{\boldsymbol v}\). The force remains the same, and the moment
changes its sign. A small tilt therefore changes the force only in second order, whereas the
moment is of first order.

**Centered journal.** As in the aligned bearing, the direction of the frame is arbitrary for
\(\varepsilon = 0\), and \(\eqref{eq:tilted-turn}\) is an indeterminate form with a finite limit.

**No squeeze velocity.** For \(\boldsymbol v = \bar{\boldsymbol v} = \mathbf 0\) the pressure is zero
everywhere, and the derivative with respect to the velocities depends on the direction from which
the state is approached. The mean of opposite directions is half of the matrix of the full film.

### Contact at one end

The film thickness is first zero at one point, at the end of the bearing. The force
and the moment remain finite there, in contrast to those of an aligned journal. The reason is the drain
at the end. Let \(\delta\) be the smallest film thickness, \(s\) the distance from the end and
\(\theta\) the angle from the thinnest film, so that nearby
\(h \approx \delta + \bar\varepsilon s + \tfrac12\theta^2\). The gap is of the order \(\delta\) over a
length \(s \sim \delta\) and a width \(\theta \sim \delta^{1/2}\). For small \(\delta\) the length is the
smaller of both, so the lubricant leaves through the end, and
\(p^* \sim (\boldsymbol v\cdot\mathbf m)\,s^2/h^3\). For a journal that approaches the wall this pressure
is of the order \(\delta^{-1}\), and for one at rest, where \(\boldsymbol v\cdot\mathbf m\) is itself of
the order \(\delta^{1/2}\), it is \(\delta^{-1/2}\). The pressure is thus unbounded, but
it acts on an area of the order \(\delta^{3/2}\), and its contribution to the force vanishes with
\(\delta^{1/2}\) and \(\delta\), respectively.

The table confirms this with a finite-difference solution, whose points concentrate at the
thinnest film. It gives the magnitude of the force for \(\kappa = \tfrac12\), \(\Omega^* = 1\) and a tilt
along the eccentricity, for a journal at rest and for one that approaches the wall with
\(\boldsymbol v = \mathbf i_\varepsilon\) and \(\bar{\boldsymbol v} = \mathbf 0\):

| \(\delta\) | Rest, \(\bar\varepsilon = 0.1\) | Rest, \(\bar\varepsilon = 0.5\) | Approach, \(\bar\varepsilon = 0.1\) | Approach, \(\bar\varepsilon = 0.5\) |
|---|---|---|---|---|
| 1e-02 | 17.4 | 3.58 | 669 | 84.1 |
| 1e-03 | 30.4 | 4.42 | 1990 | 138 |
| 1e-04 | 37.2 | 4.64 | 3520 | 166 |
| 1e-05 | 39.3 | 4.68 | 4470 | 177 |

The consequence is important for the rotor: the film alone does not prevent contact at the end of a bearing.
This requires the [asperity contact](#asperity-contact).

!!! note "Deviation from the thesis"
    According to the thesis (p. 64 and sec. 5.5), force and moment approach infinity at
    contact. It refers to Boedo and Booker (2004), who found this with finite elements for
    both journals at rest and journals that approach the wall. They also mention earlier studies
    that found finite values. The estimate and the table above show finite values.

## Asperity contact

The [contact force](contact.md#force) follows from the film thickness in each cross-section.
With \(\boldsymbol F^*_\mathrm c(\boldsymbol\varepsilon)\) the force of an aligned journal,

\begin{equation}
\begin{aligned}
\boldsymbol F^*_\mathrm{c,tilted} &= \sum_{k=1}^{K} w_k\,\boldsymbol F_{\mathrm c,k} , \qquad
\boldsymbol M^*_\mathrm{c,tilted} = \sum_{k=1}^{K} w_k\,z_k\,\boldsymbol F_{\mathrm c,k} , \\
\boldsymbol F_{\mathrm c,k} &= \boldsymbol F^*_\mathrm c(\boldsymbol\varepsilon
+ z_k\bar{\boldsymbol\varepsilon}) .
\end{aligned}
\label{eq:tilted-contact}
\end{equation}

The derivatives with respect to \(\boldsymbol\varepsilon\) and \(\bar{\boldsymbol\varepsilon}\) are the same sums
over those of the [aligned journal](contact.md#derivatives), with \(1\), \(z_k\) or \(z_k^2\) as an additional
factor. Coulomb friction adds the same sum of the friction force. The contact concentrates at one end if the tilt is
large. The table gives the largest error of force and moment, relative to the force, for \(\Lambda = 50\) and an
eccentricity ratio of 0.995 at the end:

| \(\bar\varepsilon\) | \(K = 4\) | \(K = 6\) | \(K = 8\) | \(K = 10\) |
|---|---|---|---|---|
| 0.1 | 1e-03 | 4e-06 | 8e-09 | 5e-12 |
| 0.2 | 5e-02 | 1e-03 | 2e-05 | 2e-07 |
| 0.5 | 7e-01 | 1e-01 | 6e-03 | 8e-04 |

## Accuracy

The table gives the largest error of the force and the moment, relative to the force, for
\(\bar\varepsilon = 0.2\) and the nine motions described [above](#search-for-the-zeros). The
reference has \(N = 44\), \(M = 14\) and \(K = 16\). For the first three columns \(N = 32\) and \(K = 12\), for
the others \(M = K = 12\):

| Tilted, \(\varepsilon_\mathrm{e}\) | \(M = 4\) | \(M = 6\) | \(M = 8\) | \(N = 12\) | \(N = 16\) | \(N = 24\) |
|---|---|---|---|---|---|---|
| 0.8 | 8e-04 | 1e-05 | 2e-07 | 7e-05 | 3e-06 | 5e-09 |
| 0.9 | 7e-03 | 3e-04 | 1e-05 | 4e-03 | 2e-04 | 3e-06 |
| 0.95 | 4e-02 | 4e-03 | 4e-04 | 6e-02 | 9e-03 | 2e-04 |

A tilted journal needs more axial functions than an aligned one, because the pressure concentrates at one end.
Closer to the wall the error grows quickly: at \(\varepsilon_\mathrm{e} = 0.98\) it is about 1% for
\(N = 24\) and \(M = 8\).

## Checks

The implementation is validated with:

- a finite-difference solution of the Reynolds equation, for tilts in any direction and moving journals;
- the thesis (figs. 5.2 and 5.3) for \(\bar\varepsilon = 0.1\) and 0.5: force and moment agree within
  1% up to \(\varepsilon_\mathrm{e} = 0.95\), which is the accuracy of reading the figures;
- the color maps of the thesis for tilts along and across the eccentricity: the force agrees with fig. 5.29
  within one color step (17%). The moment in fig. 5.30 has the same distribution, but its color scale reads
  20 to 50% more than fig. 5.3 of the thesis at the same points, so it is not used;
- the aligned bearing, and the symmetry between both ends;
- [dual numbers](../../numerics/derivatives.md#dual-numbers) for the derivatives, also in states whose
  cross-sections have four zeros.

## References

- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
- S. Boedo and J.F. Booker, Classical bearing misalignment and edge loading: a numerical study of
  limiting cases, *Journal of Tribology* 126, 535-541, 2004,
  [doi](https://doi.org/10.1115/1.1739241).
- R. Eling, M. te Wierik, R. van Ostayen and D. Rixen, Towards accurate prediction of unbalance
  response, oil whirl and oil whip of flexible rotors supported by hydrodynamic bearings,
  *Lubricants* 4, 33, 2016, [doi](https://doi.org/10.3390/lubricants4030033).
