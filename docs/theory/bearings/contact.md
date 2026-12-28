# Asperity contact

When the film becomes as thin as the surfaces are rough, the highest asperities
touch and carry a part of the load. This page adds this contact force to the
force of any bearing model, with the statistical model of Greenwood and
Williamson. Its purpose here is to keep the journal inside the bearing in motions
that would otherwise run against the wall. The
[results for short bearings](../../results/symmetric/short.md#asperity-contact) show its
influence.

## Assumptions

- The surfaces are nominally flat over the size of a contact. The asperities are
  paraboloids with the same radius of curvature \(\hat\beta\) and the density
  \(\hat\eta\) per area. Their heights have a Gaussian distribution with the
  standard deviation \(\sigma_e\).
- The asperities deform elastically and independently of each other
  (Hertzian contact).
- The mean surface distance equals the film thickness \(h\) of the smooth
  surfaces.
- The roughness does not influence the hydrodynamic pressure, so that both
  forces are added.
- The journal is aligned with the bearing.

## Contact pressure

The contact pressure depends only on the film thickness. In the
[scaling](../scaling.md#quantities) used here it is (thesis sec. 4.1.1)

\begin{equation}
p_e^*(\theta) = c_\mathrm{GW}\,F_n(\Lambda h) , \qquad
\Lambda = \frac{c}{\sigma_e} ,
\label{eq:contact-pressure}
\end{equation}

where \(\Lambda\) is the ratio of clearance and roughness, \(c_\mathrm{GW}\) the
contact coefficient, and

\begin{equation}
F_n(d) = \frac{1}{\sqrt{2\pi}}\int_d^\infty (u - d)^n\,
\mathrm{e}^{-u^2/2}\,\mathrm{d}u
\label{eq:contact-height-integral}
\end{equation}

the integral over all asperities higher than \(d\) standard deviations. The
exponent is \(n = \tfrac32\) if one surface is rough and \(n = \tfrac52\) if both
are. The latter case is the extension by Greenwood and Tripp, in which the
asperities also meet off their summits.

With the composite elastic modulus \(E\) of both surfaces, the contact
coefficient is

\begin{equation}
c_\mathrm{GW} = \frac{E}{\eta\Omega_0}\Bigl(\frac{c}{R_i}\Bigr)^2
\sqrt{\frac{\sigma_e}{\hat\beta}} \cdot
\begin{cases}
\tfrac29\,\hat\eta\hat\beta\sigma_e & \text{one rough surface,} \\
\tfrac{8\sqrt2}{45}\,\pi(\hat\eta\hat\beta\sigma_e)^2 &
\text{two rough surfaces.}
\end{cases}
\label{eq:contact-coefficient}
\end{equation}

!!! note "Deviation from the thesis"
    For one rough surface, thesis eqs. 2.13 and 4.12 have a prefactor that is
    smaller by \(\sqrt2\). They use the load of two asperities in contact with
    each other, with the effective radius \(\hat\beta/2\) (eq. 2.12). For an
    asperity on a smooth surface the effective radius is \(\hat\beta\). This
    matters only for calculating \(c_\mathrm{GW}\) from measured roughness.

The reference frequency \(\Omega_0\) depends on the
[load](../scaling.md#reference-frequency-and-load), so for a given machine
\(c_\mathrm{GW}\) is not constant if the load changes: the product
\(c_\mathrm{GW} F_0^*\) is. Both are constant if only the speed or the unbalance
changes.

### Approximation

The integral \(\eqref{eq:contact-height-integral}\) is approximated with the
error function (thesis eq. 2.16),

\begin{equation}
F_n(d) \approx c_0\bigl(1 - \operatorname{erf}(\lambda_1 d + \lambda_2)\bigr) ,
\label{eq:contact-fit}
\end{equation}

| \(n\) | \(c_0\) | \(\lambda_1\) | \(\lambda_2\) |
|---|---|---|---|
| 1.5 | 3.851 | 0.478 | 1.123 |
| 2.5 | 23.375 | 0.454 | 1.563 |

It is smooth for every film thickness, so that a continuation passes the onset of
contact without a switch. The table shows the approximation divided by the
integral:

| \(d\) | \(n = \tfrac32\) | \(n = \tfrac52\) |
|---|---|---|
| 0 | 1.01 | 1.03 |
| 1 | 1.20 | 1.26 |
| 2 | 1.90 | 2.05 |
| 3 | 4.36 | 4.82 |
| 4 | 15.35 | 17.53 |

The approximation is accurate where the contact pressure is large, and
overestimates the small pressure at the onset. Contact thus sets in
slightly too early.

The models use \(n = \tfrac32\), one rough surface, as in the example below.

## Force

Integrating the pressure over the circumference (thesis eq. 4.11) gives a force
along the eccentricity, because the pressure is symmetric about the smallest film
thickness. Integration by parts removes the error function and
makes the expression regular for a centered journal:

\begin{equation}
\begin{aligned}
\boldsymbol F^*_e &= 3\int_0^{2\pi} p_e^*\,\mathbf m\,\mathrm{d}\theta
= -3\,c_\mathrm{GW}\,K\,\boldsymbol\varepsilon , \\
K &= \frac{2 c_0\lambda_1\Lambda}{\sqrt\pi}\int_0^{2\pi}
\mathrm{e}^{-x^2}\sin^2\theta\,\mathrm{d}\theta , \qquad
x = \lambda_1\Lambda h + \lambda_2 .
\end{aligned}
\label{eq:contact-force}
\end{equation}

For \(c_\mathrm{GW} = 30\), \(\Lambda = 50\) and \(n = \tfrac32\), the values of
the thesis (sec. 5.4.2), the force is:

| \(\varepsilon\) | \(\lVert\boldsymbol F^*_e\rVert\) |
|---|---|
| 0.90 | 0.00005 |
| 0.94 | 0.023 |
| 0.96 | 0.27 |
| 0.98 | 2.11 |
| 0.99 | 5.07 |
| 1.00 | 11.07 |

Contact is noticeable from \(\varepsilon \approx 0.94\), where the smallest film
thickness is three standard deviations. The force is finite at the wall. Contact
alone therefore carries a rotor only if the load per bearing is below this value;
above it the model is outside its range.

### Quadrature

The integral \(K\) has no closed form. The integrand is periodic, and
concentrated around the smallest film thickness at \(\theta = \pi\). The
substitution \(\theta = \pi + \varphi - 0.7\sin\varphi\) spreads this region, and
the trapezoidal rule with \(N\) equal intervals in \(\varphi\) converges
exponentially:

\begin{equation}
\int_0^{2\pi} f\,\mathrm{d}\theta \approx \frac{2\pi}{N}\sum_{j=0}^{N-1}
(1 - 0.7\cos\varphi_j)\,f(\theta(\varphi_j)) , \qquad
\varphi_j = \frac{2\pi j}{N} .
\label{eq:contact-quadrature}
\end{equation}

With \(N = 64\) and \(\varepsilon \le 1\) the relative error of the force is below \(10^{-6}\) for
\(\Lambda \le 200\) and below \(10^{-4}\) for \(\Lambda \le 500\), wherever the
force exceeds \(10^{-6}\) of its value at the wall. By symmetry 31 nodes remain.
Their sines and cosines do not depend on the state.

## Friction

The journal slides over the asperities, which causes a friction force. With the
Coulomb friction coefficient \(\mu_c\), it is opposite to the sliding velocity at
each point of the surface. This velocity is \(R_i\Omega\) from the rotation plus
a contribution from the motion of the journal center, of the order
\(c\,\Omega_0\). The second is smaller by the factor \(c/R_i\), and is neglected
like the other terms of this order in the
[film thickness](../reynolds.md#geometry). The sliding direction is then that of
the rotation, everywhere on the circumference. For \(\Omega^* > 0\) the
total contact force becomes

\begin{equation}
\boldsymbol F^*_c = (\mathbf 1 + \mu_c\,\mathbf S)\,\boldsymbol F^*_e ,
\label{eq:contact-friction}
\end{equation}

with the [quarter turn \(\mathbf S\)](../reynolds.md#pure-squeeze-velocity). The
friction force points against the direction of rotation at the point of contact
and can thus drive a backward whirl. The model does not hold for a rotor
that hardly rotates, \(\Omega^* \lesssim c/R_i\), nor for a backward whirl so
fast that the journal rolls in the bearing. The friction moment on the
rotor does not matter, because the speed is prescribed.

The thesis uses \(\mu_c = 0.15\) for lubricated steel surfaces (sec. 5.2).
\(\mu_c = 0\) gives contact without friction.

## Derivatives

With the derivatives of the integral \(K\),

\begin{equation}
\begin{aligned}
\frac{\partial K}{\partial\varepsilon} &=
-\frac{4 c_0\lambda_1^2\Lambda^2}{\sqrt\pi}\int_0^{2\pi}
x\,\mathrm{e}^{-x^2}\cos\theta\sin^2\theta\,\mathrm{d}\theta , \\
\frac{\partial K}{\partial\Lambda} &= \frac{K}{\Lambda}
-\frac{4 c_0\lambda_1^2\Lambda}{\sqrt\pi}\int_0^{2\pi}
x\,h\,\mathrm{e}^{-x^2}\sin^2\theta\,\mathrm{d}\theta ,
\end{aligned}
\label{eq:contact-integral-derivatives}
\end{equation}

the derivatives of the force are

\begin{equation}
\begin{aligned}
\frac{\partial\boldsymbol F^*_e}{\partial\boldsymbol\varepsilon} &=
-3\,c_\mathrm{GW}\Bigl(K\,\mathbf 1 + \frac1\varepsilon
\frac{\partial K}{\partial\varepsilon}\,
\boldsymbol\varepsilon\boldsymbol\varepsilon^{\mathsf T}\Bigr) , \\
\frac{\partial\boldsymbol F^*_e}{\partial c_\mathrm{GW}} &=
\frac{\boldsymbol F^*_e}{c_\mathrm{GW}} , \qquad
\frac{\partial\boldsymbol F^*_e}{\partial\Lambda} =
-3\,c_\mathrm{GW}\,\frac{\partial K}{\partial\Lambda}\,
\boldsymbol\varepsilon .
\end{aligned}
\label{eq:contact-derivatives}
\end{equation}

Friction multiplies them with \(\mathbf 1 + \mu_c\mathbf S\), and
\(\partial\boldsymbol F^*_c/\partial\mu_c = \mathbf S\,\boldsymbol F^*_e\). The
force depends neither on the velocity nor on the speed. The integrals use
the same nodes as the force, so that these are the exact derivatives of the
quadrature.

## Limits

**Centered journal.** The force vanishes and its derivative is
\(-3c_\mathrm{GW}K\,\mathbf 1\). The second term of the derivative vanishes with
\(\varepsilon\) and is left out there.

**No contact.** For large \(\Lambda h\) the force decreases faster than
exponentially. It underflows to zero without a special case.

**Beyond the wall.** The expressions remain finite for \(\varepsilon \ge 1\), in
contrast to those of the lubricant film, which do not exist there.

## Checks

The implementation is validated with:

- numerical integration of \(\eqref{eq:contact-pressure}\) with
  \(\eqref{eq:contact-fit}\) in extended precision for the force;
- [dual numbers](../../numerics/derivatives.md#dual-numbers) for \(\eqref{eq:contact-derivatives}\);
- the limit of a centered journal.

## References

- J.A. Greenwood and J.B.P. Williamson, Contact of nominally flat surfaces,
  *Proceedings of the Royal Society A* 295, 300-319, 1966,
  [doi](https://doi.org/10.1098/rspa.1966.0242); as cited in the thesis.
- J.A. Greenwood and J.H. Tripp, The contact of two nominally flat rough surfaces,
  *Proceedings of the Institution of Mechanical Engineers* 185, 625-633, 1970,
  [doi](https://doi.org/10.1243/pime_proc_1970_185_069_02); as cited in the
  thesis.
- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
