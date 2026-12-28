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
| 20 | \(10^{-7}\) | 0.05 | \(1.1\cdot10^{-3}\) | 0 | 15 |
| 40 | \(10^{-7}\) | 0.05 | \(1.6\cdot10^{-4}\) | 0 | 18 |
| **80** | \(\mathbf{10^{-7}}\) | **0.05** | \(\mathbf{1.5\cdot10^{-5}}\) | **0** | **33** |
| 160 | \(10^{-7}\) | 0.05 | \(3.8\cdot10^{-6}\) | 0 | 61 |
| 80 | \(10^{-5}\) | 0.05 | \(2.7\cdot10^{-4}\) | 0 | 46 |
| 80 | \(10^{-6}\) | 0.05 | \(1.5\cdot10^{-5}\) | 0 | 30 |
| 80 | \(10^{-8}\) | 0.05 | \(2.5\cdot10^{-5}\) | 0 | 34 |
| 80 | \(10^{-7}\) | 0.2 | \(3.7\cdot10^{-5}\) | 6 | 12 |
| 80 | \(10^{-7}\) | 0.1 | \(4.3\cdot10^{-5}\) | 0 | 20 |
| 80 | \(10^{-7}\) | 0.025 | \(2.8\cdot10^{-5}\) | 0 | 56 |

The required accuracy is 0.1 %, or \(10^{-3}\). The row in bold is used by all
studies.

- **Mesh.** With 20 intervals the error exceeds the requirement. With 80 it is
  almost a hundred times smaller than required.
- **Tolerance.** Below \(10^{-6}\) a smaller tolerance gives no improvement. The
  remaining changes, of about \(3\cdot10^{-5}\), are the accuracy with which AUTO
  locates a point on the branch.
- **Step.** The step does not influence the accuracy, because each point is
  corrected to the same tolerance. It determines whether AUTO finds the points
  at all.

A branch of period 2 has 160 intervals, and one of period 4 or 8 has 320. Its
largest step is 0.02 or 0.01, because a larger step can jump to another branch.
Equilibria need no mesh; they are followed with a tolerance of \(10^{-10}\) and
agree with the values calculated without AUTO
[in all digits](../results/symmetric/short.md#equilibria-without-unbalance).

## Points that AUTO misses

AUTO finds a bifurcation by the change of sign of a test function between two
steps. In two situations there is no such change, and AUTO reports nothing. After
every run a study looks for both. It repeats the run with half the step, up
to three times, and gives a warning if that does not help.

- **Period doubling directly after a collision of multipliers.** AUTO only tests
  the multiplier closest to the unit circle. If two multipliers meet on the
  negative real axis just inside the circle, and one of them leaves it within
  the same step, the other one can be closer, and it is still inside. The number
  of stable multipliers then changes without a special point. This happens for
  \(a^* = 0.1\) and \(F_0^* = 5\), 7 and 8.
- **End of a branch of doubled period.** Such a branch ends where it returns to
  the branch from which it came. Its end is a branch point and a fold in the same
  place. If AUTO locates the fold first, it can set the test function of the
  branch point to zero, and in the next step it does not see a change of sign
  either. It then follows the same branch again. The study recognizes this
  by a bifurcation that occurs twice. On branches of period 4 and 8 AUTO does not
  look for folds, which avoids the problem.

## Independent check of the stability

For \(F_0^* = 2\) and \(a^* = 0.2\), the Floquet multipliers of AUTO were compared
with a time integration of the equations of motion and their linearization over
one period, with SciPy. At \(\Omega^* = 2.3\) and 2.5, on both sides of the period
doubling at 2.396, their absolute values agree within \(10^{-5}\). The orbit is
stable at the first speed and unstable at the second. `mise run test` repeats
the comparison.
