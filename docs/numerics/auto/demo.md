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
