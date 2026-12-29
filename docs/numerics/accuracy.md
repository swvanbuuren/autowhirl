# Accuracy

The accuracy of a bifurcation speed depends on the settings of AUTO. This page
shows how the settings for periodic orbits were chosen, and how a study
recognizes that AUTO missed a point.

## Settings

A periodic orbit is represented by polynomials of degree 4 on a number of mesh
intervals. The settings were varied one at a time in five cases: whirl without
unbalance, a pair of period doublings, orbits close to the wall and two cases
with further doublings. The table compares all 20 period doublings, folds and
torus bifurcations on their branches of period 1 and 2 with a reference with 240
intervals and a tolerance of \(10^{-8}\). `mise run accuracy` repeats the
comparison in about two minutes.

| Intervals per revolution | Tolerance | Largest step | Largest relative change of a speed | Missed points | Time (s) |
|---|---|---|---|---|---|
| 20 | \(10^{-7}\) | 0.05 | \(1.9\cdot10^{-3}\) | 0 | 16 |
| 40 | \(10^{-7}\) | 0.05 | \(1.6\cdot10^{-4}\) | 0 | 20 |
| **80** | \(\mathbf{10^{-7}}\) | **0.05** | \(\mathbf{1.4\cdot10^{-5}}\) | **0** | **34** |
| 160 | \(10^{-7}\) | 0.05 | \(3.8\cdot10^{-6}\) | 0 | 67 |
| 80 | \(10^{-5}\) | 0.05 | \(2.7\cdot10^{-4}\) | 0 | 54 |
| 80 | \(10^{-6}\) | 0.05 | \(1.5\cdot10^{-5}\) | 0 | 37 |
| 80 | \(10^{-8}\) | 0.05 | \(2.5\cdot10^{-5}\) | 0 | 44 |
| 80 | \(10^{-7}\) | 0.2 | \(3.7\cdot10^{-5}\) | 0 | 24 |
| 80 | \(10^{-7}\) | 0.1 | \(4.3\cdot10^{-5}\) | 0 | 26 |
| 80 | \(10^{-7}\) | 0.025 | \(2.7\cdot10^{-5}\) | 0 | 69 |

The required accuracy is 0.1 %, or \(10^{-3}\). The row in bold is used by all
studies.

- **Mesh.** With 20 intervals the error exceeds the requirement. With 80 it is
  almost a hundred times smaller than required.
- **Tolerance.** Below \(10^{-6}\) a smaller tolerance gives no improvement. The
  remaining changes, of about \(3\cdot10^{-5}\), are the accuracy with which AUTO
  locates a point on the branch.
- **Step.** The step does not influence the accuracy, because each point is
  corrected to the same tolerance. With a step of 0.2, however, the correction can
  lead to a journal outside the bearing, where the model has no value. The
  equations then return a very large rate, so that AUTO repeats the step with half
  the size; without this measure it missed 6 of the 20 points. The step of 0.05
  leaves a margin.

A branch of period 2 has 160 intervals, and one of period 4 or 8 has 320. Its
largest step is 0.02 or 0.01, because a larger step can jump to another branch.
Equilibria need no mesh; they are followed with a tolerance of \(10^{-10}\) and
agree with the values calculated without AUTO
[in all digits](../results/symmetric/short.md#equilibria-without-unbalance).

## Points that AUTO misses

AUTO finds a bifurcation by the change of sign of a test function between two
steps. In the first three situations below there is no such change, and AUTO reports
nothing; in the last one it goes on in the wrong direction. A study looks for all of them.
If it finds one, it repeats the run up to six times, each time with a step that is smaller
by the factor 0.618, and gives a warning if that does not help. Half the step would meet
the same points of the branch again.

- **Period doubling directly after a collision of multipliers.** AUTO only tests
  the multiplier closest to the unit circle. If two multipliers meet on the
  negative real axis just inside the circle, and one of them leaves it within
  the same step, the other one can be closer, and it is still inside. The number
  of stable multipliers then changes without a special point. This happens for
  \(a^* = 0.1\) and \(F_0^* = 5\), 7 and 8.
- **Step onto the unit circle.** AUTO counts a multiplier up to \(1 + 10^{-5}\) as stable.
  If a step ends in this range, the test function has changed its sign, but the number of
  stable multipliers has not. AUTO then rejects the bifurcation, and in the next step there
  is no change of sign any more. This is likely where the multiplier changes slowly along the
  branch.
- **End of a branch of doubled period.** Such a branch ends where it returns to
  the branch from which it came. Its end is a branch point and a fold in the same
  place. If AUTO locates the fold first, it can set the test function of the
  branch point to zero, and in the next step it does not see a change of sign
  either. It then follows the same branch again. The study recognizes the end during
  the run, by a fold with the speed and the norm of a period doubling on the first
  branch, and repeats the run up to this fold. On branches of period 4 and 8 AUTO does not
  look for folds, which avoids the problem.

- **Turning back.** At a branch point AUTO can reverse its direction and follow the same
  branch back to low speed. The study recognizes this because the speed changes direction
  without a fold. It happens for the misaligned rotor on short bearings with contact, for
  \(F_0^* = 2\), \(a^* = 0.3\) and \(\alpha = 180°\).

In two other situations AUTO reports a point that needs an interpretation:

- **Crossing branches.** A branch of doubled period can have a branch point where another
  branch of the same period crosses it. AUTO can continue on either of them. The study
  therefore ends the branch at this point. Since it starts at both period doublings
  that such a branch connects, only the part between two of these points is missing.
- **Period doubling or torus bifurcation.** At a period doubling one real multiplier
  passes \(-1\), and at a torus bifurcation a complex pair passes the unit circle. AUTO
  ignores an imaginary part that is smaller than the square root of its tolerance
  `EPSS`, here 0.003. If a pair passes close to \(-1\), it reports a period doubling. The
  study corrects the type if the imaginary part is not zero. This occurs for the
  [misaligned rotor](../theory/rotors/misaligned.md#unbalance) with opposite unbalances.

## Stability maps

For a [stability map](../results/index.md#reading-the-diagrams), AUTO follows each
bifurcation with the speed and the unbalance as free parameters. This needs an
extended system with two or three times as many equations, so the curves use 40
intervals per revolution and a tolerance of \(10^{-6}\). In the maps for \(F_0^* = 2\) on
short bearings, the curves pass the bifurcations that were found for single
unbalances with 80 intervals within \(6.3\cdot10^{-4}\) of the speed, and mostly
within \(5\cdot10^{-5}\). The first number occurs at the sharpest bend of a
curve, between two of its points.

A curve can begin at any bifurcation of the motions of period 1 and 2 that the
study finds for its unbalances. Two motions of period 1 can exist at the same speed
and unbalance, and AUTO reaches only one of them from low speed. The map
therefore also begins at the bifurcations that AUTO finds at the last speed when it
decreases the unbalance from the largest value. Bifurcations on curves that cross
none of these lines, and those of longer periods, are not in the map.

**States without pure squeeze velocity.** The force of the lubricant film is
proportional to the magnitude of the
[pure squeeze velocity](../theory/reynolds.md#pure-squeeze-velocity)
\(\boldsymbol v\). It is continuous at \(\boldsymbol v = \mathbf 0\), but its
derivative depends on the direction of \(\boldsymbol v\) and its second derivative
grows without bound. A periodic orbit is not affected. The system for a
bifurcation contains the second derivatives, and AUTO may not converge if the orbit
passes such a state. For \(F_0^* = 2\) the fold at \(a^* = 0.2\) and
\(\Omega^* = 13.80\) is an example: along its orbit the magnitude of
\(\boldsymbol v\) falls to 0.001. No curve can begin there. Fold curves therefore
use a larger step than the others (0.1 instead of 0.05), with which they usually
pass over such a state. If a curve ends there nevertheless, the study
gives a warning, and the map shows a gap.

## Size of the Galerkin bearing

The [Galerkin bearing](../theory/bearings/galerkin.md#ansatz-functions) has \(N\) harmonics
around the circumference and \(M\) axial functions. More of them make the force more
accurate and slower. The size was chosen with the same five cases as the settings above. The
table compares all 22 bifurcations on the branches of period 1 and 2 with those of a bearing
with \(N = 32\) and \(M = 6\).

!!! example "Reproduce this result"

    ```sh
    mise run accuracy:galerkin
    ```

    Takes about 3 minutes, and another one for the first build of the executables. Prints the
    table.

| \(N\) | \(M\) | Largest relative change of a speed | The same below \(\varepsilon = 0.95\) |
|---|---|---|---|
| 12 | 4 | \(2.1\cdot10^{-2}\) | \(6.8\cdot10^{-4}\) |
| 16 | 4 | \(7.3\cdot10^{-3}\) | \(7.8\cdot10^{-5}\) |
| 20 | 4 | \(2.3\cdot10^{-3}\) | \(9.5\cdot10^{-6}\) |
| 24 | 2 | \(2.6\cdot10^{-3}\) | \(4.4\cdot10^{-4}\) |
| 24 | 3 | \(5.5\cdot10^{-4}\) | \(2.8\cdot10^{-5}\) |
| **24** | **4** | \(6.1\cdot10^{-4}\) | \(6.2\cdot10^{-7}\) |

The required accuracy is again \(10^{-3}\). The row in bold is used by all studies.

- **Harmonics.** The largest change always occurs at the same point, a fold at
  \(\varepsilon = 0.98\) for \(F_0^* = 2\) and \(a^* = 0.1\). Close to the wall the pressure
  peak is narrow, and the [error of the force](../theory/bearings/galerkin.md#accuracy) falls
  slowly with \(N\). Below \(\varepsilon = 0.95\) the change is negligible from 20 harmonics.
- **Axial functions.** For \(L/D = 1\) three are sufficient. The fourth is used because it costs
  almost no time, as the processor calculates the functions in pairs, and because it reduces the
  [error for longer bearings](../theory/bearings/galerkin.md#accuracy) by a factor of about 10.
- **Largest eccentricity.** With too few harmonics the pressure can lose its two zeros, and the
  model has no meaning any more. For \(\kappa = \tfrac12\) this begins just above
  \(\varepsilon = 0.995\). A calculation with Galerkin bearings therefore ends at this value,
  also with contact.

## Independent check of the stability

For \(F_0^* = 2\) and \(a^* = 0.2\), the Floquet multipliers of AUTO were compared
with a time integration of the equations of motion and their linearization over
one period, with SciPy. At \(\Omega^* = 2.3\) and 2.5, on both sides of the period
doubling at 2.396, their absolute values agree within \(10^{-5}\). The orbit is
stable at the first speed and unstable at the second. `mise run test` repeats
the comparison.
