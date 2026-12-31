# Galerkin bearing

For a finite length the [Reynolds equation](../reynolds.md#governing-equation)
has no simple closed-form solution. Galerkin's method approximates the pressure
by a sum of ansatz functions and leads to small systems of linear equations
(thesis sec. 4.3). Unlike the [hybrid bearing](hybrid.md), the result converges to
the solution of the Reynolds equation. This page derives the method for a solid,
aligned bearing with the Gümbel condition: the ansatz functions, the solution of the
linear systems, the boundaries of the positive pressure, the force and its
derivatives. It also lists the [differences from the thesis](#differences-from-the-thesis). The [results](../../results/symmetric/galerkin.md) show the motion of a
rotor on such bearings.

## Weak form

The pressure is written in the frame of the eccentricity, with \(\theta\) from
\(\mathbf i_\varepsilon\). The components of the
[pure squeeze velocity](../reynolds.md#pure-squeeze-velocity) are
\(v_\varepsilon = \boldsymbol v\cdot\mathbf i_\varepsilon\) and
\(v_\gamma = \boldsymbol v\cdot\mathbf i_\gamma\). Multiplication of the Reynolds
equation with a test function \(\varphi\) that vanishes at both ends of the bearing,
and integration by parts, give

\begin{equation}
\begin{aligned}
\int_{-1/2}^{1/2}\!\int_0^{2\pi} & h^3 \Bigl(
\frac{\partial p^*}{\partial\theta}\frac{\partial\varphi}{\partial\theta}
+ \kappa^2 \frac{\partial p^*}{\partial z^*}\frac{\partial\varphi}{\partial z^*}
\Bigr)\,\mathrm d\theta\,\mathrm dz^* \\
&= -2 \int_{-1/2}^{1/2}\!\int_0^{2\pi}
(v_\varepsilon\cos\theta + v_\gamma\sin\theta)\,\varphi
\,\mathrm d\theta\,\mathrm dz^* .
\end{aligned}
\label{eq:galerkin-weak-form}
\end{equation}

This is thesis eq. 4.30 without the porous bush. In Galerkin's method the ansatz
functions are also the test functions. The matrix is then symmetric, and
positive definite for \(\varepsilon < 1\).

## Ansatz functions

The thesis (eq. 4.28) uses products of \(\sin n\theta\) or \(\cos n\theta\) and
\(\cos\bigl((2m-1)\pi z^*\bigr)\). Close to the wall the pressure is a narrow peak at
\(\theta = \pi\), which needs many harmonics. Two other choices of functions
converge faster, and lead to simpler matrices.

### Around the circumference

Sommerfeld's angle \(\vartheta\) is defined by

\begin{equation}
h = \frac{D}{g}, \qquad
g = 1 - \varepsilon\cos\vartheta, \qquad
D = 1 - \varepsilon^2,
\label{eq:galerkin-sommerfeld}
\end{equation}

so that

\[
\cos\theta = \frac{\cos\vartheta - \varepsilon}{g}, \qquad
\sin\theta = \frac{\sqrt D\,\sin\vartheta}{g}, \qquad
\frac{\mathrm d\theta}{\mathrm d\vartheta} = \frac{\sqrt D}{g} .
\]

This change of variable is known as the Sommerfeld substitution (Priest, Hart and
Dwyer-Joyce, 2026, eq. 7). Half of the angle already occurs in the integral that
Sommerfeld (1904, eq. 16) used for the long bearing, as
\(\tan\tfrac12\vartheta =
\sqrt{(1 - \varepsilon)/(1 + \varepsilon)}\,\tan\tfrac12\theta\).
It stretches the region of the thin film. The ansatz consists of harmonics in
this angle, divided by the square of the film thickness:

\begin{equation}
p^* = g^2 \sum_{m=1}^{M} Z_m(z^*) \Bigl(
\sum_{n=0}^{N} b_{nm}\cos n\vartheta
+ \sum_{n=1}^{N} a_{nm}\sin n\vartheta \Bigr) .
\label{eq:galerkin-ansatz}
\end{equation}

The factor \(g^2 = D^2/h^2\) removes all denominators. For
\(p^* = g^2 u\) and \(\varphi = g^2 w\) the two terms of
\(\eqref{eq:galerkin-weak-form}\) contain

\begin{equation}
\begin{aligned}
\int_0^{2\pi} h^3\,
\frac{\partial p^*}{\partial\theta}\frac{\partial\varphi}{\partial\theta}
\,\mathrm d\theta
&= D^{5/2} \int_0^{2\pi} (g u' + 2 g' u)(g w' + 2 g' w)
\,\mathrm d\vartheta , \\
\int_0^{2\pi} h^3\, p^* \varphi \,\mathrm d\theta
&= D^{7/2} \int_0^{2\pi} u\,w \,\mathrm d\vartheta ,
\end{aligned}
\label{eq:galerkin-operator}
\end{equation}

where a prime denotes the derivative with respect to \(\vartheta\). The first
integrand is a product of trigonometric polynomials, and in the second the harmonics are
orthogonal.

### Along the bearing

The axial functions \(Z_m\) are polynomials of the form
\((\tfrac14 - z^{*2})\,q(z^{*2})\), with \(q\) of degree \(M - 1\). They are
symmetric, vanish at both ends, and are chosen such that

\begin{equation}
\int_{-1/2}^{1/2} Z_i Z_j \,\mathrm dz^* = \delta_{ij} , \qquad
\int_{-1/2}^{1/2} Z_i' Z_j' \,\mathrm dz^* = \beta_i^2\,\delta_{ij} , \qquad
s_i = \int_{-1/2}^{1/2} Z_i \,\mathrm dz^* .
\label{eq:galerkin-axial}
\end{equation}

The axial functions are thus decoupled, as the cosines of the thesis are. Shen and Wang
(2007, sec. 2.1) construct such polynomials for boundary value problems in general, and
call them Fourier-like. Only the numbers
\(\beta_m^2\) and \(s_m^2\) enter the calculation. They follow from the
eigenvalue problem of two matrices of size \(M\):

| \(m\) | \(\beta_m^2\), \(M = 2\) | \(\beta_m^2\), \(M = 3\) | \(s_m^2\), \(M = 2\) | \(s_m^2\), \(M = 3\) |
|---|---|---|---|---|
| 1 | 9.869750 | 9.869604 | 0.810620 | 0.810569 |
| 2 | 102.130250 | 89.173624 | 0.122713 | 0.091752 |
| 3 | | 350.956772 | | 0.061964 |

The first eigenvalue approaches \(\pi^2\), that of the cosine. For \(M = 1\) the
values are 10 and \(\frac56\), and the only function is a parabola: the axial pressure
profile of the [short bearing](short.md).

## Linear systems

Substitution of \(\eqref{eq:galerkin-ansatz}\) in
\(\eqref{eq:galerkin-weak-form}\) gives for each axial function \(m\) one system for the
cosine and one for the sine coefficients. After division by \(\pi D^{5/2}\), the
matrix has for \(n \ge 2\) in both systems the elements

\begin{equation}
\begin{aligned}
t_{n,n} &= n^2 + \varepsilon^2\bigl(\tfrac12 n^2 + 2\bigr) + \lambda_m ,
\qquad \lambda_m = \kappa^2\beta_m^2 D , \\
t_{n,n+1} &= -\varepsilon\,(n^2 + n + 1) , \\
t_{n,n+2} &= \tfrac14\varepsilon^2\, n\,(n + 2) ,
\end{aligned}
\label{eq:galerkin-matrix}
\end{equation}

and is zero beyond the second diagonal. In the thesis there are three. The systems
differ only in the first element \(t_{1,1}\), to which \(\tfrac14\varepsilon^2\) is
added for the sines and subtracted for the cosines, and in the row of the constant
\(b_0\), which has \(t_{0,0} = 4\varepsilon^2 + 2\lambda_m\),
\(t_{0,1} = -2\varepsilon\) and \(t_{0,2} = 0\). The right-hand sides are zero for
\(n \ge 2\). With the common factor \(-2 s_m/D^2\) they are

\[
\sqrt D\,v_\gamma \ \text{for } a_1 , \qquad
v_\varepsilon \ \text{for } b_1 , \qquad
-2\varepsilon\,v_\varepsilon \ \text{for } b_0 .
\]

### Solution

The unknowns are eliminated from the highest harmonic downwards. The right-hand side
then stays zero until \(n = 1\), and the elimination is the same for both systems. For
\(n = N, \dots, 2\)

\begin{equation}
\begin{aligned}
\delta_n &= t_{n,n} - \delta_{n+1} l_{n+1}^2 - \delta_{n+2} k_{n+2}^2 , \\
l_n &= \bigl(t_{n-1,n} - \delta_{n+1} l_{n+1} k_{n+1}\bigr)/\delta_n , \\
k_n &= t_{n-2,n}/\delta_n ,
\end{aligned}
\label{eq:galerkin-elimination}
\end{equation}

where terms with an index above \(N\) are zero. This is the \(LDL^{\mathsf T}\) factorization
in reversed order. It exists for every positive definite matrix (Higham, 2009), so no
pivoting is needed. All
coefficients follow from the first one by the ratios

\begin{equation}
r_1 = 1 , \qquad r_n = -l_n r_{n-1} - k_n r_{n-2} , \qquad r_0 = 0 ,
\label{eq:galerkin-ratios}
\end{equation}

which decrease with \(\varepsilon^{n-1}\). What remains is one equation for \(a_1\) and
two for \(b_0\) and \(b_1\), with the solution

\begin{equation}
\begin{aligned}
\mu &= \lambda_m + \tfrac94\varepsilon^2 - \delta_2 l_2^2 - \delta_3 k_3^2 ,
\qquad
\Delta = 4\varepsilon^2\mu + 2\lambda_m (1 + \mu) , \\
\hat a &= \frac{1}{1 + \mu + \tfrac12\varepsilon^2} , \qquad
\hat b = \frac{2\lambda_m}{\Delta} , \qquad
\hat b_0 = -\frac{2\varepsilon\mu}{\Delta} .
\end{aligned}
\label{eq:galerkin-corner}
\end{equation}

A single elimination without square roots thus replaces the solution of two systems.

## Mean pressure and its boundaries

The force needs only the mean pressure over the length of the bearing. It is
\(g^2\,U(\vartheta)\) with

\begin{equation}
\begin{aligned}
U &= v_\varepsilon\,C(\vartheta) + v_\gamma\,S(\vartheta) , \\
C &= -\frac{2}{D^2}\sum_m s_m^2
\Bigl(\hat b_{0m} + \hat b_m \sum_{n=1}^{N} r_{nm}\cos n\vartheta\Bigr) , \\
S &= -\frac{2}{D^{3/2}}\sum_m s_m^2\,\hat a_m
\sum_{n=1}^{N} r_{nm}\sin n\vartheta .
\end{aligned}
\label{eq:galerkin-mean-pressure}
\end{equation}

The Gümbel condition keeps only the positive pressure. The positive range
\(\vartheta_1 < \vartheta < \vartheta_2\) is taken as that of the mean pressure, so it is
the same in all cross-sections. Since \(g^2 > 0\), its boundaries are the two zeros of
\(U\) in one turn: the pressure becomes positive at \(\vartheta_1\) and negative at
\(\vartheta_2\),

\begin{equation}
U(\vartheta_1) = U(\vartheta_2) = 0 , \qquad
U'(\vartheta_1) > 0 , \qquad U'(\vartheta_2) < 0 .
\label{eq:galerkin-boundaries}
\end{equation}

The angle \(\vartheta_2\) is the first zero after \(\vartheta_1\); a full turn is added
where needed. The coefficients of \(U\) are known from \(\eqref{eq:galerkin-ratios}\),
\(\eqref{eq:galerkin-corner}\) and the velocity, so each boundary is the solution of one scalar equation. This equation is a
trigonometric polynomial of degree \(N\), and no formula exists for its zeros. They are
therefore calculated [numerically](#direct-start-and-correction). That there are exactly
two holds within the [limits given below](#accuracy).

!!! note "Deviation from the thesis"
    According to the thesis (p. 53) the boundaries are independent of the axial
    coordinate for an aligned journal. This holds only for a journal at
    rest. For \(\varepsilon \le 0.9\) they shift by up to 5° between the middle and
    the ends of a bearing with \(L/D = 1\), and by up to 7° for \(L/D = 2\). The pressure vanishes at the boundary, so the effect of the shift on the
    force is of second order: compared with boundaries
    for each cross-section it is less than 0.2% for
    \(\kappa \ge \tfrac14\) and \(\varepsilon \le 0.95\), and less than 0.005% for
    \(\alpha \le 90^\circ\), where \(\alpha\) is the angle from the eccentricity to
    \(\boldsymbol v\) and thus \(90^\circ\) at rest. The zeros of the mean pressure
    are the boundaries for which the force has consistent
    [derivatives](#derivatives).

### Direct start and correction

The boundaries are calculated in two steps: those of the short bearing, for which a
formula exists, are the start, and Halley's method moves them to the zeros of \(U\).

**Start.** The pressure of the [short bearing](short.md#pressure) is positive where
\(\boldsymbol v\cdot\mathbf m = v_\varepsilon\cos\theta + v_\gamma\sin\theta < 0\). This
half of the circumference begins a quarter turn after the direction of
\(\boldsymbol v\) and ends a quarter turn before it. With
\(v = \lVert\boldsymbol v\rVert\) its boundaries are

\begin{equation}
\begin{aligned}
\cos\theta_1 &= -\frac{v_\gamma}{v} , &
\sin\theta_1 &= \frac{v_\varepsilon}{v} , \\
\cos\theta_2 &= \frac{v_\gamma}{v} , &
\sin\theta_2 &= -\frac{v_\varepsilon}{v} .
\end{aligned}
\label{eq:galerkin-short-boundaries}
\end{equation}

The inverse of the relations below \(\eqref{eq:galerkin-sommerfeld}\) converts both to
Sommerfeld's angle:

\begin{equation}
\cos\vartheta = \frac{\cos\theta + \varepsilon}{1 + \varepsilon\cos\theta} ,
\qquad
\sin\vartheta = \frac{\sqrt D\,\sin\theta}{1 + \varepsilon\cos\theta} .
\label{eq:galerkin-start}
\end{equation}

For a journal at rest \(v_\varepsilon = 0\) and \(v_\gamma < 0\), so the start is 0 and
\(\pi\). Because \(U\) then contains only sines, these are already the exact boundaries.

**Correction.** For \(\kappa \ge \tfrac14\) and \(\varepsilon \le 0.95\) the start is at
most 0.4 rad from the zero. Halley's method corrects each boundary separately,

\begin{equation}
\Delta\vartheta = -\frac{2\,U\,U'}{2\,U'^2 - U\,U''} ,
\label{eq:galerkin-halley}
\end{equation}

where \(U\) and its derivatives are evaluated at the present \(\vartheta\). The method is of
third order (Amat, Busquier and Gutiérrez, 2003, sec. 2): close to the zero, each step
triples the number of correct digits. With 24 harmonics the errors after one,
two and three steps are at most \(2\cdot10^{-2}\), \(2\cdot10^{-5}\) and
\(5\cdot10^{-14}\) rad. Three steps are therefore always used, without a test for
convergence. The derivatives need the same sines and cosines as \(U\). No angle is
calculated: the kernel turns the pair
\((\cos\vartheta, \sin\vartheta)\) by \(2\arctan(\tfrac12\Delta\vartheta)\), which is
a rational operation and equal to \(\Delta\vartheta\) up to its third power.

**Example.** For \(\varepsilon = 0.8\), \(\kappa = \tfrac12\) and a journal that approaches
the wall with \(v_\varepsilon/v = 0.6\) and \(v_\gamma/v = -0.8\),
\(\eqref{eq:galerkin-short-boundaries}\) gives \(\theta_1 = 36.87^\circ\) and
\(\theta_2 = 216.87^\circ\). The boundaries in Sommerfeld's angle are then, in degrees:

| Steps | \(\vartheta_1\) | \(\vartheta_2\) |
|---|---|---|
| 0 | 12.6804 | 270.0000 |
| 1 | 8.2249 | 289.0404 |
| 2 | 8.1766 | 289.2843 |
| 3 | 8.1766 | 289.2843 |

They correspond to \(\theta_1 = 24.20^\circ\) and \(\theta_2 = 230.33^\circ\): the positive
pressure extends over more than half of the circumference.

## Force

With \(\mathbf m\,\mathrm d\theta\) in Sommerfeld's angle, the
[bearing force](../reynolds.md#bearing-force) along \(\mathbf i_\varepsilon\) and
\(\mathbf i_\gamma\) is

\begin{equation}
\begin{pmatrix} F^*_\varepsilon \\ F^*_\gamma \end{pmatrix}
= \mathbf M \begin{pmatrix} v_\varepsilon \\ v_\gamma \end{pmatrix} , \qquad
\mathbf M = 3\sqrt D \int_{\vartheta_1}^{\vartheta_2}
\begin{pmatrix} \cos\vartheta - \varepsilon \\ \sqrt D\,\sin\vartheta \end{pmatrix}
\begin{pmatrix} C & S \end{pmatrix} \mathrm d\vartheta .
\label{eq:galerkin-force}
\end{equation}

The products of \(\cos n\vartheta\) and \(\sin n\vartheta\) with
\(\cos\vartheta\) and \(\sin\vartheta\) are sums of the harmonics \(n - 1\) and
\(n + 1\). The integrals are therefore known in closed form, and need only the sines and cosines
of \(n\vartheta_1\) and \(n\vartheta_2\).

The matrix \(\mathbf M\) depends on the direction of \(\boldsymbol v\) through the
boundaries, but not on its magnitude.

## Derivatives

The boundaries depend on position and velocity. By Leibniz's rule, the
derivative of the force with respect to a variable \(x\) is

\begin{equation}
\frac{\partial\boldsymbol F^*}{\partial x} =
\int_{\vartheta_1}^{\vartheta_2} \frac{\partial}{\partial x}
\bigl(U\,\mathbf f\bigr)\,\mathrm d\vartheta
+ U(\vartheta_2)\,\mathbf f(\vartheta_2)\,\frac{\partial\vartheta_2}{\partial x}
- U(\vartheta_1)\,\mathbf f(\vartheta_1)\,\frac{\partial\vartheta_1}{\partial x} ,
\label{eq:galerkin-leibniz}
\end{equation}

where \(\mathbf f\) is the vector in \(\eqref{eq:galerkin-force}\) with its factor. The
boundaries are not constant, but \(U\) is zero there for every value of \(x\)
\(\eqref{eq:galerkin-boundaries}\). Both last terms are
thus exactly zero, in contrast to those of boundaries that are chosen in another way, such
as at the zeros of the pressure in the middle of the bearing. This has two consequences.

**Velocity.** The coefficients do not depend on \(\boldsymbol v\), so the derivative is
the matrix of the force itself:

\begin{equation}
\mathbf F_v = \mathbf Q\,\mathbf M\,\mathbf Q^{\mathsf T} , \qquad
\mathbf Q = (\mathbf i_\varepsilon \;\; \mathbf i_\gamma) .
\label{eq:galerkin-velocity}
\end{equation}

**Position.** A change of \(\varepsilon\) changes the coefficients, and one across the
eccentricity turns the frame at a constant \(\boldsymbol v\):

\begin{equation}
\mathbf F_\varepsilon = \mathbf Q
\begin{pmatrix} \dfrac{\partial\mathbf M}{\partial\varepsilon}
\begin{pmatrix} v_\varepsilon \\ v_\gamma \end{pmatrix} , &
\dfrac{\mathbf S\mathbf M - \mathbf M\mathbf S}{\varepsilon}
\begin{pmatrix} v_\varepsilon \\ v_\gamma \end{pmatrix} \end{pmatrix}
\mathbf Q^{\mathsf T} .
\label{eq:galerkin-position}
\end{equation}

In \(\partial\mathbf M/\partial\varepsilon\) the limits of the integral are kept. The
derivatives with respect to \(\boldsymbol\varepsilon\) and \(\Omega^*\) at a constant
\(\boldsymbol\varepsilon'\) follow from the
[chain rule of the short bearing](short.md#derivatives).

### Derivatives of the coefficients

Let a dot denote the derivative with respect to \(\varepsilon\) or \(\kappa\), and
\(\dot t\) that of the elements \(\eqref{eq:galerkin-matrix}\). With
\(\dot\lambda = -2\varepsilon\lambda/D\) for \(\varepsilon\) and
\(\dot\lambda = 2\lambda/\kappa\) for \(\kappa\), differentiating the linear
system (thesis eq. 4.42) gives a system with the same matrix and the
right-hand side

\begin{equation}
f_n = \sum_{j=1}^{N} \dot t_{n,j}\, r_j , \qquad n \ge 2 .
\label{eq:galerkin-residual}
\end{equation}

The factors of \(\eqref{eq:galerkin-elimination}\) are used again: downwards
\(y_n = f_n - l_{n+1} y_{n+1} - k_{n+2} y_{n+2}\), and then upwards

\begin{equation}
\dot r_n = -\frac{y_n}{\delta_n} - l_n \dot r_{n-1} - k_n \dot r_{n-2} , \qquad
\dot r_0 = \dot r_1 = 0 .
\label{eq:galerkin-substitution}
\end{equation}

Because the matrix is symmetric, the derivative of \(\mu\) needs no
\(\dot r_n\):

\begin{equation}
\dot\mu = \sum_{n=1}^{N} \sum_{j=1}^{N} r_n\,\dot t_{n,j}\,r_j
- \tfrac12\varepsilon\,\dot\varepsilon .
\label{eq:galerkin-corner-derivative}
\end{equation}

Those of \(\hat a\), \(\hat b\) and \(\hat b_0\) follow from
\(\eqref{eq:galerkin-corner}\). Two substitutions per axial function, one for
\(\varepsilon\) and one for \(\kappa\), are all that the derivatives add to the
solution. The adjoint method would need one per force component and per system, thus
four.

## Limits

**Short bearing.** For \(\kappa \to \infty\) the solution of the
[short bearing](short.md) is
\(p^* \propto \boldsymbol v\cdot\mathbf m\,(\tfrac14 - z^{*2})/h^3\). It is contained in
the ansatz for \(N \ge 2\) and \(M \ge 1\), so this limit is exact.

**Long bearing.** For \(\kappa \to 0\) and a journal at rest, the force approaches that of
the [long bearing](long.md), multiplied by
\(\sum_m s_m^2 = 1 - 1/\bigl((M + 1)(2M + 1)\bigr)\), which is 0.978 for \(M = 4\). For a moving journal the limit is another one: the ends
of a finite bearing are open, whereas the long bearing uses the
[condition of Gross](long.md#pressure).

**Centered journal.** For \(\varepsilon = 0\) only the first harmonic remains:

\begin{equation}
\boldsymbol F^* = -3\pi\,\boldsymbol v \sum_{m=1}^{M}
\frac{s_m^2}{1 + \kappa^2\beta_m^2}
\;\to\; -3\pi\,\Bigl(1 - 2\kappa\tanh\frac{1}{2\kappa}\Bigr)\,\boldsymbol v ,
\label{eq:galerkin-center}
\end{equation}

where the limit holds for \(M \to \infty\). For \(L/D = 1\) the factor is
2.247, the value of the finite-difference solution of van de Vrande (2001,
fig. 4.4). The direction of the frame is arbitrary here, and the second column of
\(\eqref{eq:galerkin-position}\) is an indeterminate form with a finite limit. The kernel
evaluates the equations for \(\varepsilon \ge 10^{-8}\), which changes the force and its
derivatives for a centered journal by a relative error of that order.

**Zero pure squeeze velocity.** The force vanishes, and \(\mathbf M\) depends on the
direction from which the state is approached. As for the
[short bearing](short.md#limits), the mean of opposite directions is used. Both positive
ranges together cover the whole circumference, so \(\mathbf M\) is half of the
matrix of the full film,

\begin{equation}
\mathbf M\big|_{\boldsymbol v = \mathbf 0} =
-\frac{3\pi}{D^{3/2}} \sum_m s_m^2 \begin{pmatrix}
\hat b_m - 2\varepsilon\,\hat b_{0m} & 0 \\ 0 & D\,\hat a_m \end{pmatrix} .
\label{eq:galerkin-rest}
\end{equation}

**Wall contact.** For a constant pressure, \(u \propto 1/g^2\), which needs more harmonics
the closer \(\varepsilon\) is to 1. This pressure is negligible for a journal that
approaches the wall, but not for one that leaves it.

## Accuracy

The tables give the largest error of the force for \(L/D = 1\), relative to a solution with
\(N = 70\) harmonics and \(M = 8\) axial functions. The first one holds for a journal that
approaches the wall or is at rest, with \(1^\circ \le \alpha \le 90^\circ\), and the
second one for a journal that leaves it, with \(120^\circ \le \alpha \le 179^\circ\):

| Approach, \(\varepsilon\) | \(N = 12\) | \(N = 16\) | \(N = 20\) | \(N = 24\) | \(N = 32\) |
|---|---|---|---|---|---|
| 0.8 | 8e-06 | 3e-07 | 1e-08 | 6e-10 | 2e-12 |
| 0.9 | 2e-04 | 1e-05 | 1e-06 | 2e-07 | 2e-09 |
| 0.95 | 8e-04 | 2e-04 | 3e-05 | 6e-06 | 3e-07 |
| 0.98 | 3e-03 | 9e-04 | 3e-04 | 1e-04 | 1e-05 |

| Leaving, \(\varepsilon\) | \(N = 12\) | \(N = 16\) | \(N = 20\) | \(N = 24\) | \(N = 32\) |
|---|---|---|---|---|---|
| 0.8 | 2e-04 | 6e-06 | 4e-07 | 8e-09 | 4e-11 |
| 0.9 | 7e-03 | 4e-04 | 9e-05 | 1e-05 | 1e-07 |
| 0.95 | 1e-01 | 2e-02 | 3e-03 | 3e-04 | 4e-05 |
| 0.98 | 9e-01 | 4e-01 | 1e-01 | 4e-02 | 4e-03 |

The error of a journal that leaves the wall is large only relative to a small force: for
\(\varepsilon \ge 0.95\) this force is less than a thousandth of that during approach. With
too few harmonics for the eccentricity, \(U\) can lose its zeros or gain others. For
\(N = 24\) and \(\kappa \ge \tfrac14\) it has exactly two zeros in all directions up to
\(\varepsilon = 0.99\), and for \(\kappa \ge \tfrac12\) up to 0.995.

The last table shows the error for \(N = 70\) as a function of \(M\), as the maximum over
all these directions and \(\varepsilon = 0.1\), 0.5 and 0.9:

| Size, \(L/D\) | \(M = 1\) | \(M = 2\) | \(M = 3\) | \(M = 4\) |
|---|---|---|---|---|
| 0.5 | 1e-02 | 9e-05 | 7e-07 | 6e-09 |
| 1 | 3e-02 | 1e-03 | 3e-05 | 8e-07 |
| 2 | 8e-02 | 6e-03 | 5e-04 | 4e-05 |
| 5 | 1e-01 | 3e-02 | 6e-03 | 1e-03 |

The kernel uses \(N = 24\) and \(M = 4\), which were chosen by their
[effect on the bifurcation speeds](../../numerics/accuracy.md#size-of-the-galerkin-bearing).
With the ansatz functions of the thesis and \(M = 4\), the error for \(L/D = 1\) is at least
0.04% for any number of harmonics, because the cosines converge slowly, and
0.7% for 16 harmonics at \(\varepsilon = 0.9\).

## Differences from the thesis

The thesis and autowhirl solve the same
[weak form](#weak-form) with the Gümbel condition, use the ansatz functions as test
functions, and integrate the force in closed form. Both therefore converge to the same
force. They differ in the following points:

| | Thesis | autowhirl |
|---|---|---|
| Scope | Solid and porous bushes, misaligned journals, flow factors for rough surfaces (sec. 4.3) | Solid bearing without flow factors; [tilted journals](galerkin-tilted.md) on their own page |
| [Around the circumference](#around-the-circumference) | Harmonics of \(\theta\) (eq. 4.28) | Harmonics of Sommerfeld's angle \(\vartheta\), multiplied by \(g^2\) |
| [Along the bearing](#along-the-bearing) | \(\cos\bigl((2m-1)\pi z^*\bigr)\) | Polynomials that vanish at both ends |
| [Matrix](#linear-systems) | Three diagonals on each side of the main one (p. 52) | Two |
| [Solution](#solution) | Two systems for each axial function, for sine and cosine (eq. 4.31), by the Cholesky solver of LAPACK (p. 112) | One elimination for both, written out for fixed \(N\) and \(M\) at compile time |
| [Boundaries](#mean-pressure-and-its-boundaries) | Zeros of the pressure, taken as independent of \(z^*\) (p. 53), by Newton's method (p. 52) | Zeros of the mean pressure, by three steps of Halley's method from those of the short bearing |
| [Derivatives](#derivatives) | For each component of position and velocity: differentiated systems and terms of the moving boundaries (eqs. 4.40 to 4.42) | Differentiated systems only for \(\varepsilon\) and \(\kappa\); the boundary terms are zero, and \(\mathbf M\) gives the derivative with respect to the velocity |
| Size | \(N = 6\) to 25 and \(M = 4\) to 15 in table 5.1, up to \(N = 50\) and \(M = 25\) in fig. 5.1 | \(N = 24\), \(M = 4\) |

The other ansatz functions reduce the number of unknowns for the same
[accuracy](#accuracy), and the other choices the work for the force and its derivatives.
The price is the scope. The harmonics of \(\theta\) also solve the equation for the
pressure in a porous bush (eqs. 4.24 to 4.28), which those of \(\vartheta\) do not. In a
misaligned bearing the film thickness depends on \(z^*\), so that the axial functions are
coupled and the boundaries vary along the bearing (eqs. 4.32 to 4.35). The harmonics of
\(\vartheta\) remain suitable for that case, which is treated in
[Galerkin bearing with a tilted journal](galerkin-tilted.md).

## Checks

The implementation is validated with:

- table 5.1 of the thesis: its ansatz functions reproduce the loads
  11.1152, 11.4147, 11.4212 and 11.4216 within 0.0002, and those of this page
  converge to the same value;
- a finite-difference solution of the Reynolds equation;
- the load, stiffness and damping that van de Vrande (2001, figs. 4.7 to 4.9) calculated with
  finite differences for \(L/D = 1\): the [values here](../../results/bearings.md) agree with
  all nine curves within 1%, up to \(\varepsilon = 0.99\);
- the limits \(\eqref{eq:galerkin-center}\), \(\eqref{eq:galerkin-rest}\),
  \(\kappa \to \infty\) and \(\kappa \to 0\);
- the [Hopf points](../rotors/symmetric.md#other-bearings) of the
  thesis;
- [dual numbers](../../numerics/derivatives.md#dual-numbers) for the derivatives, which also
  differentiate the calculation of the boundaries.

## References

- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
- B.L. van de Vrande, *Nonlinear dynamics of elementary rotor systems with
  compliant plain journal bearings*, PhD thesis, TU Eindhoven, 2001,
  [TU Eindhoven](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla).
- A. Sommerfeld, Zur hydrodynamischen Theorie der Schmiermittelreibung,
  *Zeitschrift für Mathematik und Physik* 50, 97-155, 1904,
  [link](https://archive.org/details/zeitschriftfrma34runggoog).
- E. Priest, E. Hart and R.S. Dwyer-Joyce, A steady-state model for tilting pad
  journal bearings incorporating an analytical extension of the Sommerfeld
  solution, *Tribology International* 213, 111051, 2026,
  [doi](https://doi.org/10.1016/j.triboint.2025.111051).
- J. Shen and L.-L. Wang, Fourierization of the Legendre-Galerkin method and a new
  space-time spectral method, *Applied Numerical Mathematics* 57, 710-720, 2007,
  [doi](https://doi.org/10.1016/j.apnum.2006.07.012).
- N.J. Higham, Cholesky factorization, *WIREs Computational Statistics* 1, 251-254,
  2009, [doi](https://doi.org/10.1002/wics.18).
- S. Amat, S. Busquier and J.M. Gutiérrez, Geometric constructions of iterative
  functions to solve nonlinear equations, *Journal of Computational and Applied
  Mathematics* 157, 197-205, 2003,
  [doi](https://doi.org/10.1016/S0377-0427%2803%2900420-5).
