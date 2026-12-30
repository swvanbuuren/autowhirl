# Integration in time

AUTO follows periodic motions only. Beyond a torus bifurcation or inside a complete
cascade of period doublings the bifurcation diagrams therefore show no stable motion. The
rotor still moves there, and this page describes how that motion is found: the
equations of motion are integrated in time from a solution of AUTO, and the
result is classified as periodic, quasi-periodic or chaotic. The approach is that of
Boyaci (2011, sec. 3.3). The option `--integrate` applies it
([tasks](../tasks.md#options)).

## Where and from which state

The integration covers only the *gaps*, the ranges of speed in which none of the motions
of AUTO is stable. Elsewhere AUTO is faster and more accurate. In each gap the speeds are
equally spaced, 25 with rising and 25 with falling speed for a single case, and 10 of
each in a sweep. The falling ones lie between the rising ones.

- **Rising speed** starts from the solution of AUTO that loses its stability at the lower
  end of the gap.
- **Falling speed** starts from the solution at the upper end. If no motion is stable above
  the gap, it starts from the last motion with rising speed.
- **Each further speed** starts from the last state at the previous one, which
  lies close to the motion that is sought.

Where both directions give different motions, more than one stable motion exists.

Before each integration the first journal gets an additional velocity of \(10^{-3}\).
Otherwise a rotor that tilts, with equal unbalances and thus equal motions of both
journals, would keep this symmetry for ever, even if it is unstable.

A branch that ends because it reaches the largest eccentricity ratio is not
followed by a gap: its stable motion goes on closer to the wall, where the
bearing model is not used any more. This concerns the whirl of the balanced rotor.
If an integrated motion reaches this limit, the calculation stops there and
the motion is reported as `wall`.

## Integration method

The equations \(\boldsymbol u' = \boldsymbol f(\boldsymbol u)\) of the
[symmetric](../theory/rotors/symmetric.md#auto-form) or the
[misaligned rotor](../theory/rotors/misaligned.md#auto-form) are integrated with the method
of Dormand and Prince (1980), an explicit Runge-Kutta method of order 5. A step of size
\(h\) calculates

\begin{equation}
\boldsymbol k_i = \boldsymbol f\Bigl(\boldsymbol u_n
  + h\sum_{j<i} a_{ij}\boldsymbol k_j\Bigr), \qquad
\boldsymbol u_{n+1} = \boldsymbol u_n + h\sum_{i=1}^{6} b_i\boldsymbol k_i, \qquad
\boldsymbol d = h\sum_{i=1}^{7}\bigl(b_i - \hat b_i\bigr)\boldsymbol k_i ,
\label{eq:dormand-prince}
\end{equation}

where \(\boldsymbol d\) is the difference to a second result, of order 4. The last
stage \(\boldsymbol k_7 = \boldsymbol f(\boldsymbol u_{n+1})\) is the first one of the next
step, so a step costs six evaluations. The error of a step is measured as

\begin{equation}
e = \sqrt{\frac1N\sum_{m=1}^{N}\biggl(\frac{d_m}
  {\delta\,(1 + \max(\lvert u_{n,m}\rvert, \lvert u_{n+1,m}\rvert))}\biggr)^{\!2}} ,
\label{eq:step-error}
\end{equation}

with the tolerance \(\delta\) and the number of states \(N\). A step with
\(e \le 1\) is accepted; otherwise it is repeated. The next step has the size

\begin{equation}
h_\mathrm{new} = h\,\min\bigl(5, \max(0.2,\ 0.9\,e^{-1/5})\bigr) .
\label{eq:step-size}
\end{equation}

Three properties matter for journal bearings:

- **Wall.** If a stage lies outside the bearing, the force has no value and \(e\) is not
  a number. The step is then repeated with a fifth of its size.
- **Revolutions.** The last step in a revolution is shortened, so that it ends exactly at
  \(\tau = 2\pi/\Omega^*\). The two states of the oscillator are then set to 0 and 1, their exact
  values, so that the angle of the unbalance does not drift.
- **Stiffness.** Close to the wall the damping of the film is very large, and stability
  instead of accuracy limits the step. The method then needs about ten times as many steps.

## Sections and measures

After each revolution the state of the rotor is recorded. These states are a Poincaré
section at a fixed angle of the unbalance:

| Motion | Section |
|---|---|
| Periodic, repeating itself after \(p\) revolutions | \(p\) points |
| Quasi-periodic | Points on one or more closed curves |
| Chaotic | A scattered set |

The largest eccentricity ratio in each revolution, and for two journals the
[conical share](../theory/rotors/misaligned.md#share-of-the-conical-motion) over it, are
shown in the bifurcation diagram. A motion of period 2 thus gives two points per speed.
The upper one corresponds to the curve of AUTO, which shows the maximum of the whole period.
The largest value is taken at the ends of the steps.

### Areas in the diagrams

The values of a quasi-periodic or chaotic motion are drawn as an area. At each speed it
extends from the smallest to the largest value, and between two speeds its edges are straight
lines. No motion is calculated for the area, so it has these properties:

- **Type.** Where the type of the motion changes from one speed to the next, the area ends halfway
  between them. A range with another motion that lies between two speeds does not appear.
- **Bands.** Shortly after a cascade of period doublings a chaotic motion consists of separate bands,
  which it visits in turn. The space between them remains white. Bands are recognized if their
  number divides 24.
- **Density.** The area does not show how often a value occurs. The lower edge of a
  chaotic area is irregular, because the rotor reaches the smallest values only rarely.
- **Direction.** Rising and falling speeds have their own area. If both meet the same
  motion, the areas coincide.
- **Ends.** The area begins at the first calculated speed in the gap, not at the bifurcation before it.

## Lyapunov exponent

A small deviation \(\boldsymbol\delta\) of the rotor from its motion follows from

\begin{equation}
\boldsymbol\delta' =
\frac{\partial\boldsymbol f_r}{\partial\boldsymbol u_r}\,\boldsymbol\delta ,
\label{eq:variation}
\end{equation}

where \(\boldsymbol u_r\) are the states of the rotor without the two of the oscillator,
because the angle of the unbalance is prescribed. The matrix consists of the
analytical derivatives that AUTO uses as well. The equation is integrated together with the
motion. At the beginning of each revolution the deviation is scaled to the length 1, and its
length after revolution \(i\) gives the growth

\begin{equation}
g_i = \ln\lVert\boldsymbol\delta_i\rVert , \qquad
\lambda = \frac1n\sum_{i=1}^{n} g_i .
\label{eq:interval-growth}
\end{equation}

The deviation turns into the direction that grows fastest, so \(\lambda\) converges to the
largest Lyapunov exponent (Benettin et al., 1980), here per revolution. The first fifth of
the recorded revolutions is left out of the mean, because the deviation is still turning. The
exponent is negative for a periodic motion, zero for a quasi-periodic and positive for a
chaotic one. The additional exponent zero of an autonomous system does not occur, because
the oscillator is left out.

For a periodic motion with the period \(p\), the exponent follows from the Floquet multipliers
of the rotor:

\begin{equation}
\lambda = \frac1p\,\ln\max_i\lvert\mu_i\rvert .
\label{eq:exponent-multiplier}
\end{equation}

This connects the exponent with a result of AUTO and is used as a check below.

## Type of the motion

The type is determined in this order:

1. **Periodic,** if the states after \(p \le 32\) revolutions agree within \(10^{-3}\) in the
   second half of the recorded revolutions.
2. **Chaotic,** if \(\lambda > 0.02\).
3. **Periodic with an unknown period,** if \(\lambda < -0.02\).
4. **Quasi-periodic** otherwise.

## Settings

At each speed 300 revolutions are left out as the transient, and 300 are recorded. The
tolerance is \(10^{-6}\). The table compares other settings with a reference of 1000 and 1000
revolutions and a tolerance of \(10^{-8}\), for the gaps of four cases on short bearings:
\(F_0^* = 2\) with \(a^* = 0.2\), 1 with 0.3, and 6 and 8 with 0.4. As many revolutions are left
out as are recorded.

!!! example "Reproduce this result"

    ```sh
    mise run accuracy:integration
    ```

    Takes about 1 minute. Prints the table.

| Recorded revolutions | Tolerance | Speeds with another type | Largest \(\lvert\lambda\rvert\) of a quasi-periodic motion |
|---|---|---|---|
| 1000 (reference) | \(10^{-8}\) | 0 of 300 | 0.0038 |
| 100 | \(10^{-6}\) | 4 of 300 | 0.0181 |
| 200 | \(10^{-6}\) | 4 of 300 | 0.0090 |
| **300** | \(\mathbf{10^{-6}}\) | **0 of 300** | **0.0088** |
| 600 | \(10^{-6}\) | 1 of 300 | 0.0039 |
| 300 | \(10^{-5}\) | 0 of 300 | 0.0087 |
| 300 | \(10^{-7}\) | 0 of 300 | 0.0088 |

- **Revolutions.** The exponent of a quasi-periodic motion approaches zero only in
  proportion to \(1/n\). With 300 revolutions it remains well below the limit of 0.02, with 100
  hardly.
- **Tolerance.** It has no influence on the type of the motion.
- **Remaining differences** occur at the edges of the chaotic ranges, where the exponent passes
  through zero, and where a chaotic transient lasts for hundreds of revolutions. The single
  difference with 600 revolutions is of this kind.

## Checks

- **Coefficients and order.** For a harmonic oscillator the error after one period falls by
  \(10^4\) if the tolerance is reduced by \(10^4\).
- **Another integrator.** Two revolutions of the misaligned rotor agree within \(10^{-8}\) with
  the method DOP853 of SciPy.
- **Published exponent.** For the system of Lorenz the exponent agrees with the value 0.906 of
  Sprott within the scatter of the calculation, 0.006.
- **AUTO.** For \(F_0^* = 2\) and \(a^* = 0.2\) on short bearings, on both sides of the period
  doubling at \(\Omega^* = 2.396\), the integration arrives at the motion that is stable
  according to AUTO, with the same eccentricity ratio within \(10^{-3}\). The exponent agrees with
  \(\eqref{eq:exponent-multiplier}\) within 0.01.
- **Cascade.** For \(F_0^* = 6\) and \(a^* = 0.4\) the integration finds chaotic motion between the
  ends of the cascade that follow from the
  [period doublings of AUTO](../results/symmetric/short.md#cascade-of-period-doublings).
- **Wall.** A journal thrown at the wall stays inside the bearing.

`mise run test` repeats them.

## Limitations

- A chaotic transient can last longer than 300 revolutions. The motion is then
  reported as chaotic, although it would become periodic later.
- Close to a bifurcation a disturbance decays so slowly that a periodic motion can be reported as
  quasi-periodic. A cascade of period doublings also contains motions whose period is
  longer than 32 revolutions.
- Stable motions that exist next to a stable motion of AUTO are not searched for. In a gap only
  those are found that are reached from its ends.
- Quasi-periodic motions are not continued: an unstable one, or the bifurcation at which one
  begins or ends, is not calculated.

## References

- G. Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, *Lyapunov characteristic exponents
  for smooth dynamical systems and for Hamiltonian systems; a method for computing all of
  them. Part 1: Theory*, Meccanica 15, 1980, [doi](https://doi.org/10.1007/BF02128236).
- A. Boyaci, *Zum Stabilitäts- und Bifurkationsverhalten hochtouriger Rotoren in
  Gleitlagern*, KIT Scientific Publishing, 2011,
  [link](https://publikationen.bibliothek.kit.edu/1000025224): sections (3.3.1) and Lyapunov
  exponents (3.3.2, table 3.1).
- J.R. Dormand and P.J. Prince, *A family of embedded Runge-Kutta formulae*, Journal of
  Computational and Applied Mathematics 6(1), 1980,
  [doi](https://doi.org/10.1016/0771-050X(80)90013-3).
- J.C. Sprott, *Lyapunov exponent and dimension of the Lorenz attractor*, 1997, revised 2005,
  [link](https://sprott.physics.wisc.edu/chaos/lorenzle.htm).
