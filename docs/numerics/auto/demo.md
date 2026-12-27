# Demo model "ab"

The model `ab` checks the toolchain from C++ to Python; it is not part of the
rotor analysis. This demo of AUTO describes an exothermic reaction in a stirred tank:

\begin{equation}
\begin{aligned}
\dot u_1 &= -u_1 + D\,(1 - u_1)\,e^{u_2}, \\
\dot u_2 &= -u_2 + B D\,(1 - u_1)\,e^{u_2} - \beta u_2,
\end{aligned}
\label{eq:ab}
\end{equation}

with the Damköhler number \(D\) as continuation parameter. On the
steady-state branch of \(\eqref{eq:ab}\), parametrised by \(u_1\),

\[
u_2 = \frac{B u_1}{1 + \beta}, \qquad
D = \frac{u_1\, e^{-u_2}}{1 - u_1},
\]

and the Jacobian has trace and determinant

\[
\operatorname{tr} J = -2 - \beta - \frac{u_1}{1 - u_1} + B u_1, \qquad
\det J = -\frac{1}{1 - u_1}\,\bigl(B u_1 - 1 - \beta\bigr)
         + \frac{B u_1^2}{1 - u_1}.
\]

Folds lie where \(\det J = 0\), Hopf points where \(\operatorname{tr} J = 0\)
and \(\det J > 0\). For \(B = 14\), \(\beta = 1.5\) the test
`tests/test_ab_demo.py` checks that AUTO finds both folds and the single Hopf
point at these values, to a relative error of \(10^{-6}\):

| Point | \(D\) |
|---|---|
| Fold | 0.082394 |
| Fold | 0.044880 |
| Hopf | 0.058637 |

The second root of \(\operatorname{tr} J\) has \(\det J < 0\): a neutral
saddle, which AUTO correctly does not report as a Hopf point.

## Periodic orbits

A second run starts at the Hopf point and follows the periodic orbits that begin
there (`IPS = 2`, `ICP = [1, 11]`, `IRS` with the label of the Hopf point). Both
eigenvalues are imaginary at that point, so the first orbit has the period

\[
T = \frac{2\pi}{\sqrt{\det J}} = 1.764905 ,
\]

which the test compares with AUTO's value.

## Results

The bifurcation diagram shows the equilibria (blue) and, for the periodic orbits
(orange), the maximum of \(u_1\):

![Conversion against Damköhler number: an S-shaped curve of equilibria with two folds, and a short branch of periodic orbits from the Hopf point](figures/ab.png)

- **Equilibria.** The curve is S-shaped, so between the folds three equilibria
  exist for one value of \(D\). The middle part consists of saddles. The upper part
  is unstable between the fold and the Hopf point.
- **Orbits.** They exist only for \(D\) below the Hopf point, where the equilibrium
  they surround is unstable. They are stable: the bifurcation is supercritical.

The period of the orbits explains why their branch ends:

![Period against Damköhler number: the period rises steeply as D approaches 0.0567](figures/ab-period.png)

- **End of the branch.** The orbits grow until they nearly touch the saddle on the
  middle part of the equilibrium curve. They slow down there, and the period grows
  without bound while \(D\) approaches 0.0567053. The limit is a *homoclinic
  orbit*, which leaves the saddle and returns to it.
- **Where to stop.** Close to the limit \(D\) changes by less than the tolerances,
  and AUTO reports folds that are only numerical noise. The run therefore stops
  at a period of 8 (`UZSTOP = {11: 8}`).

## Running the demo

`mise run examples` repeats both runs and saves the diagrams in
`build/examples/plots/`. With `mise run examples --show` they also open in a
window:

| Action | Effect |
|---|---|
| Mouse wheel | Zoom at the pointer; on an axis, only in that direction |
| Drag with the left button | Move the plot |
| Drag with the right button | Stretch or shrink the axes |
| Button A in the lower left corner | Show everything again |
| Point at a marker | Type, AUTO label and coordinates of the special point |

Several diagrams share one window, each in its own tab. The program ends when
the window is closed.
