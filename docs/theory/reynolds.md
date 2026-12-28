# Reynolds equation

The pressure in the lubricant film follows from the Reynolds equation. This
page states it for a solid, aligned journal bearing, together with the film
thickness, the boundary conditions and the resulting bearing force. All
bearing models start from these equations. Symbols and scales are defined under
[Scaling](scaling.md).

## Geometry

![Cross-section of a journal bearing](figures/journal-bearing.svg)

The journal center has the eccentricity vector \(\boldsymbol e\) with respect to
the bearing center. The attitude angle \(\gamma\) is measured from the
negative \(y\)-axis, which is the direction of the load, in the direction of
rotation. The unit vectors along and perpendicular to the eccentricity are

\begin{equation}
\mathbf i_\varepsilon = (\sin\gamma, -\cos\gamma), \qquad
\mathbf i_\gamma = (\cos\gamma, \sin\gamma),
\label{eq:unit-vectors}
\end{equation}

so that \(\varepsilon_x = \varepsilon\sin\gamma\) and
\(\varepsilon_y = -\varepsilon\cos\gamma\). The circumferential angle
\(\theta\) starts at the largest film thickness, opposite to the
eccentricity. Because the clearance is much smaller than the radius, terms of
second order in \(c/R_i\) are neglected and the film thickness is
(thesis eq. 4.2 without misalignment)

\begin{equation}
h(\theta) = 1 + \varepsilon\cos\theta .
\label{eq:film-thickness}
\end{equation}

## Assumptions

- The lubricant is a Newtonian fluid with constant density and viscosity.
- The film is thin: its curvature and the pressure variation across it are
  neglected.
- The flow is laminar, and fluid inertia is neglected.
- The lubricant sticks to both surfaces, which are smooth, rigid and
  impermeable.
- The journal is aligned with the bearing and does not move axially.

## Governing equation

Under these assumptions the pressure satisfies

\begin{equation}
\frac{\partial}{\partial\theta}\Bigl(h^3\frac{\partial p^*}{\partial\theta}\Bigr)
+ \kappa^2 \frac{\partial}{\partial z^*}
  \Bigl(h^3\frac{\partial p^*}{\partial z^*}\Bigr)
= \Omega^*\frac{\partial h}{\partial\theta} + 2\frac{\partial h}{\partial\tau},
\label{eq:reynolds}
\end{equation}

which is thesis eq. 4.5 without the term for a porous bush. The first
term on the right is the wedge effect of the rotating surfaces, the second the
squeeze effect of a changing film thickness.

The time derivative is taken at a fixed position on the bearing. There,
\(\theta\) decreases at the rate \(\gamma'\), so with
\(\eqref{eq:film-thickness}\) the right-hand side becomes (thesis eq. 4.19)

\begin{equation}
\Omega^*\frac{\partial h}{\partial\theta} + 2\frac{\partial h}{\partial\tau}
= 2\bigl(\varepsilon'\cos\theta
+ \varepsilon(\gamma' - \tfrac12\Omega^*)\sin\theta\bigr) .
\label{eq:reynolds-rhs}
\end{equation}

## Pure squeeze velocity

The two terms in \(\eqref{eq:reynolds-rhs}\) are the components of one vector,
the pure squeeze velocity (thesis eq. 4.18)

\begin{equation}
\boldsymbol v = \boldsymbol\varepsilon'
- \tfrac12\Omega^*\,\mathbf S\,\boldsymbol\varepsilon,
\qquad
\mathbf S = \begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix},
\label{eq:pure-squeeze-velocity}
\end{equation}

where \(\mathbf S\) rotates a vector by a quarter turn in the direction of
rotation. In components, \(\boldsymbol v = \varepsilon'\,\mathbf i_\varepsilon +
\varepsilon(\gamma' - \tfrac12\Omega^*)\,\mathbf i_\gamma\). It is the velocity
of the journal center as seen in a frame that rotates at half the speed
\(\Omega^*\); in this frame the journal only squeezes the film (Childs, Moes and
van Leeuwen, 1977).

With the unit vector

\begin{equation}
\mathbf m(\theta) = \cos\theta\,\mathbf i_\varepsilon
+ \sin\theta\,\mathbf i_\gamma ,
\label{eq:pressure-direction}
\end{equation}

which points from the film at \(\theta\) towards the bearing center, film
thickness and right-hand side take a form that needs no angles:

\begin{equation}
h = 1 + \boldsymbol\varepsilon\cdot\mathbf m, \qquad
\Omega^*\frac{\partial h}{\partial\theta} + 2\frac{\partial h}{\partial\tau}
= 2\,\boldsymbol v\cdot\mathbf m .
\label{eq:vector-form}
\end{equation}

The attitude angle is undefined for a centered journal, whereas
\(\eqref{eq:vector-form}\) remains regular there.

Because \(\eqref{eq:reynolds}\) is linear in the pressure, the pressure is
proportional to \(v = \lVert\boldsymbol v\rVert\). The position of its zeros
does not depend on \(v\), only on the direction of \(\boldsymbol v\), the
eccentricity and \(\kappa\). The force divided by \(-v\) is known as the
impedance.

## Boundary conditions

The pressure is measured relative to the ambient pressure. It vanishes at both
ends of the bearing and is periodic in the circumferential direction
(thesis eq. 4.7):

\begin{equation}
p^*(\theta, \pm\tfrac12) = 0, \qquad p^*(0, z^*) = p^*(2\pi, z^*) .
\label{eq:pressure-boundaries}
\end{equation}

## Cavitation

The solution contains a region of negative pressure, in which a real film
ruptures. The Gümbel condition sets the pressure to zero there. The
force then follows from the positive part of the pressure only,
\(\theta_1 < \theta < \theta_2\). In general both boundaries depend on
\(z^*\). They are constant only for the short and the long bearing, and for a
journal at rest, where they are \(0\) and \(\pi\). For a moving journal they
turn with the direction of \(\boldsymbol v\). Some authors keep them at \(0\)
and \(\pi\) for a moving journal as well, which is a different model
([consequence](rotors/symmetric.md#onset-of-whirl)).

This condition is simple enough for closed-form solutions, and for typical
journal bearings its results are close to those of the more accurate Reynolds
condition (thesis sec. 2.1.1), in which the pressure gradient vanishes where the
film ruptures. For a journal at rest the Gümbel condition gives the lower load.
Between \(\varepsilon = 0.1\) and \(0.9\) the difference increases from 1% to 15%
at \(L/D = \tfrac12\) and from 7% to 17% at \(L/D = 1\), according to
finite-difference solutions of \(\eqref{eq:reynolds}\) with both conditions.
The Gümbel condition does not conserve mass at the edges of the
cavitated region. Moreover, it assumes that the film reforms instantly
when the pressure becomes positive again.

## Bearing force

The pressure at \(\theta\) pushes the journal in the direction
\(\mathbf m(\theta)\). With the
[force scale](scaling.md#force-and-pressure), the force on the journal is

\begin{equation}
\boldsymbol F^* = 3 \int_{-1/2}^{1/2} \int_{\theta_1}^{\theta_2}
p^*\, \mathbf m \, \mathrm{d}\theta\, \mathrm{d}z^* .
\label{eq:bearing-force}
\end{equation}

Its components along \(\mathbf i_\varepsilon\) and \(\mathbf i_\gamma\) are those
of thesis eq. 4.10, and those along \(x\) and \(y\) follow from thesis eq. 4.15:

\begin{equation}
F^*_x = F^*_\varepsilon\sin\gamma + F^*_\gamma\cos\gamma, \qquad
F^*_y = -F^*_\varepsilon\cos\gamma + F^*_\gamma\sin\gamma .
\label{eq:force-components}
\end{equation}

The friction of the lubricant on the journal is neglected in the force: it is
smaller than the pressure force by a factor of the order \(c/R_i\).

## References

- S.W. van Buuren, *Modeling and simulation of porous journal bearings in
  multibody systems*, KIT Scientific Publishing, 2013,
  [link](https://publikationen.bibliothek.kit.edu/en/1000036099).
- D. Childs, H. Moes and H. van Leeuwen, Journal bearing impedance descriptions
  for rotordynamic applications, *Journal of Lubrication Technology* 99,
  198-210, 1977, [doi](https://doi.org/10.1115/1.3453021).
