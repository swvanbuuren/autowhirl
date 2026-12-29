# Symmetric rotor on hybrid bearings

This page shows how the [symmetric rotor](../../theory/rotors/symmetric.md) moves on
[hybrid bearings](../../theory/bearings/hybrid.md), the most accurate of the
analytical bearing models for \(L/D = 1\). The [Galerkin bearing](galerkin.md) is more accurate.
The loads and unbalances are the same as on [short bearings](short.md), with
\(\kappa = \tfrac12\). A branch begins at
\(\Omega^* = 0.1\) and ends at 30, or where \(\varepsilon\) reaches 0.99, and 0.999
with [asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction).

[Results](../index.md) explains how to run the commands and read the diagrams,
and [Accuracy](../../numerics/accuracy.md) discusses the numerical settings.
[Comparison of the bearings](comparison.md) compares the numbers with those of the
other bearings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:hybrid --show
    ```

    Takes about 3 seconds. Prints the speed, eccentricity ratio and whirl frequency
    at the Hopf point of each load. The diagram is
    `build/sym-hybrid/plots/equilibria.png`.

![Eccentricity ratio against speed for nine loads: each curve falls with increasing speed and becomes unstable at a Hopf point, at a speed between 2.32 and 2.54](figures/hybrid-equilibria.png)

- **Loss of stability.** Every equilibrium becomes unstable at one Hopf point, at a speed
  between 2.32 and 2.54. The minimum lies near \(F_0^* = 5\).
- **Larger eccentricity.** At the Hopf point \(\varepsilon\) is between 0.08 and 0.64,
  more than on short and on long bearings, because the hybrid bearing carries less load
  than both.
- **Comparison.** The values agree in all digits with the
  [table on the theory page](../../theory/rotors/symmetric.md#other-bearings),
  which was calculated without AUTO. For \(F_0^* = 1\) the speed 2.508 is within 1% of
  the value of the thesis for a finite bearing, 2.526.
- **Onset of whirl.** As on short bearings, the bifurcation is subcritical for
  \(F_0^* = 0.5\) and 1: the whirl has a fold at 2.339 and 2.385, below the Hopf
  point. For \(F_0^* = 2\) and 3 the amplitude jumps at a pair of folds shortly after
  the Hopf point.

## All loads and unbalances

!!! example "Reproduce this result"

    ```sh
    mise run sym:hybrid --sweep --contact --show
    mise run sym:hybrid --sweep --show                 # without contact
    ```

    Takes about 3 minutes each. Prints the special points of all 63 cases. The
    grids are `build/sym-hybrid-contact/plots/overview.png` and
    `build/sym-hybrid/plots/overview.png`. A single case opens with `--load` and
    `--unbalance`.

![Grid of 63 bifurcation diagrams with contact for the hybrid bearing: branches of period 2 for unbalances up to 0.5, cascades for heavy loads with unbalances of 0.4 and 0.5, and only stable motion of period 1 for unbalance 0.6](figures/hybrid-contact-overview.png)

- **Small and moderate unbalance.** The motion of period 1 becomes unstable by a period
  doubling between \(\Omega^* = 2.06\) and 2.34 in most cases with
  \(a^* \le 0.4\). For light loads the unbalance moves this speed upwards, as on short bearings.
  For \(F_0^* = 5\) and \(a^* = 0.1\) it is a torus bifurcation.
- **Cascades.** The motion of period 2 becomes unstable by a further period doubling
  for \(F_0^* = 8\) with \(a^* = 0.3\), for \(F_0^* \ge 4\) with \(a^* = 0.4\) and for
  \(F_0^* \ge 5\) with \(a^* = 0.5\). In most of these cases branches of period 8 follow.
  On short bearings this requires \(F_0^* \ge 6\).
- **Large unbalance.** At \(a^* = 0.5\) only the lightest rotor has a stable motion of
  period 1 at all speeds. At \(a^* = 0.6\) this holds for all loads, for the motion
  that is reached from low speed. Its eccentricity ratio at \(\Omega^* = 30\) is then
  between 0.89 and 0.995, so the unbalance practically presses the journal against the wall.
- **Influence of contact.** Without contact the motion of period 2 at \(a^* = 0.1\)
  runs against the wall for all loads. With contact these branches close, or
  for \(F_0^* = 0.5\) continue to the last speed, and \(\varepsilon\) stays
  below 0.992. The whirl without unbalance reaches 0.999 between
  \(\Omega^* = 7.2\) and 14.4, at the lowest speed for the heaviest load.

![The same grid without contact: the branches of period 2 for unbalance 0.1 end at the wall](figures/hybrid-overview.png)

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run sym:hybrid --map 2 --contact --show
    ```

    Takes about 1 minute. Prints the range of speed and unbalance of each
    curve. The diagrams are `map.png` and `onset.png` in
    `build/sym-hybrid-contact/map_load=2_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 on hybrid bearings: period doublings enclose a region between unbalance 0.03 and 0.48; above it, torus bifurcations and a wedge of two folds of period 1 extend to higher speed](figures/hybrid-map.png)

The map has the same structure as that for [short bearings](short.md#stability-map),
shifted to larger unbalances:

- **Loss of stability.** Up to \(a^* \approx 0.3\) the motion of period 1 becomes
  unstable at a period doubling near \(\Omega^* = 2.2\). Between 0.429 and 0.54 it is a torus
  bifurcation, and below 0.0427 a torus curve leads to the Hopf point at 2.429.
- **Period 2.** The motion of period 2 ends at a single fold curve on the right,
  at \(\Omega^* = 18.3\) for \(a^* = 0.1\), 11.9 for 0.2 and 8.45 for 0.45.
- **Two motions of period 1.** The fold curves of period 1 meet at \(\Omega^* = 5.94\) and
  \(a^* = 0.541\). At \(\Omega^* = 14.16\), for example, a stable motion with a large
  eccentricity exists from \(a^* = 0.464\), and one with a smaller
  eccentricity (\(\varepsilon \approx 0.7\)) is stable from 0.600. This is why the
  torus curve crosses \(a^* = 0.6\), although the motion that is reached from low speed is
  stable there.

![The same map near the onset of whirl: a short curve of torus bifurcations connects the Hopf point with the period-doubling curve](figures/hybrid-onset.png)

A fold curve of period 2 accompanies the left period-doubling curve below \(a^* = 0.22\):
the motion of period 2 already exists at a slightly lower speed than that at which the
motion of period 1 becomes unstable.

## Limitations

- The load of the hybrid bearing at rest is up to about 30% too large, and for a journal
  that moves away from the wall the [error](../../theory/bearings/hybrid.md#validity) of the
  force is larger. The [comparison](comparison.md) shows the effect on the results: the Hopf
  speed is up to 15% too low, and the motion of period 2 is stable up to a speed that is too high.
- Two fold curves in the map, on the right branch of period 2 near
  \(\Omega^* = 3\), are incomplete, and with contact AUTO stops on one of the two branches of
  period 4 for \(F_0^* = 8\) and \(a^* = 0.3\). In both cases the orbit passes a state
  [without pure squeeze velocity](../../numerics/accuracy.md#stability-maps). The
  other branch of period 4 covers the same motions.
- With contact, results above \(\varepsilon \approx 0.94\) depend on the values of
  \(c_\mathrm{GW}\) and \(\Lambda\), which were not varied.
- Quasi-periodic and chaotic motions are not calculated, nor are branches that are
  not connected to the ones shown.
