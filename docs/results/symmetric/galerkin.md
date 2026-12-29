# Symmetric rotor on Galerkin bearings

This page shows how the [symmetric rotor](../../theory/rotors/symmetric.md) moves on
[Galerkin bearings](../../theory/bearings/galerkin.md), the only bearing model here that
solves the Reynolds equation for a finite length. The loads and unbalances are the same as
on [short bearings](short.md), with \(\kappa = \tfrac12\), or \(L/D = 1\). A branch begins at
\(\Omega^* = 0.1\) and ends at 30, or where \(\varepsilon\) reaches 0.99, and 0.995
with [asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction). The bearing has 24 harmonics and 4 axial functions.

[Results](../index.md) explains how to run the commands and read the diagrams,
and [Accuracy](../../numerics/accuracy.md) discusses the numerical settings and the
[size of the bearing model](../../numerics/accuracy.md#size-of-the-galerkin-bearing).
[Comparison of the bearings](comparison.md) compares the numbers with those of the
other bearings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:galerkin --show
    ```

    Takes about 3 seconds. Prints the speed, eccentricity ratio and whirl frequency
    at the Hopf point of each load. The diagram is
    `build/sym-galerkin/plots/equilibria.png`.

![Eccentricity ratio against speed for nine loads: each curve falls with increasing speed and becomes unstable at a Hopf point, at a speed between 2.50 and 2.79](figures/galerkin-equilibria.png)

- **Loss of stability.** Every equilibrium becomes unstable at one Hopf point, at a speed
  between 2.50 and 2.79. The speed changes by only 2% up to \(F_0^* = 4\) and rises for heavier
  loads.
- **Comparison.** The values agree in all digits with the
  [table on the theory page](../../theory/rotors/symmetric.md#other-bearings),
  which was calculated without AUTO. They are also those of the thesis (sec. 6.1.2):
  2.526 for \(F_0^* = 1\), and 2.5 at \(\varepsilon = 0.31\) for \(F_0^* = 2\).
- **Onset of whirl.** For \(F_0^* = 0.5\) and 1 stable whirl with a large amplitude already
  exists below the Hopf point, from a fold at 2.369 and 2.443. The same holds for
  \(F_0^* = 7\) and 8, from 2.707 and 2.746, where \(\varepsilon\) is 0.84 and 0.88. For
  \(F_0^* = 2\) the amplitude jumps at a pair of folds shortly after the Hopf point, and for
  the loads from 3 to 6 it grows without a jump.

## All loads and unbalances

!!! example "Reproduce this result"

    ```sh
    mise run sym:galerkin --sweep --contact --integrate --show
    mise run sym:galerkin --sweep --integrate --show       # without contact
    ```

    Takes about 14 minutes with and 11 minutes without contact. Prints the special points of
    all 63 cases and the ranges of the integrated motions. The
    grids are `build/sym-galerkin-contact/plots/overview.png` and
    `build/sym-galerkin/plots/overview.png`. A single case opens with `--load` and
    `--unbalance`.

![Grid of 63 bifurcation diagrams with contact for the Galerkin bearing: branches of period 2 for unbalances up to 0.5, cascades for heavy loads with unbalances from 0.3, and only stable motion of period 1 for unbalance 0.6; gray points show quasi-periodic motions above the folds and chaotic ones in the cascades, and black points a motion of period 1 with a large eccentricity](figures/galerkin-contact-overview.png)

- **Small and moderate unbalance.** For \(F_0^* \ge 3\) and \(0.1 \le a^* \le 0.4\) the motion of
  period 1 becomes unstable by a period doubling between \(\Omega^* = 2.04\) and 2.34.
  Under lighter loads a sufficient unbalance (0.4 for \(F_0^* = 2\), 0.3 below) moves this
  speed upwards, up to a torus bifurcation at 14.1 for \(F_0^* = 0.5\) and \(a^* = 0.4\).
- **Heavy load, small unbalance.** For \(F_0^* = 7\) and 8 with \(a^* = 0.1\) the motion of
  period 2 is only a small closed loop, between \(\Omega^* = 2.31\) and 2.42, and 2.29 and
  2.40. The motion of period 1 is then stable again, until a torus bifurcation at 2.56
  and 2.60.
- **Cascades.** The motion of period 2 becomes unstable by a further period doubling for
  \(F_0^* \ge 6\) with \(a^* = 0.3\), for \(F_0^* \ge 4\) with 0.4 and for
  \(F_0^* \ge 5\) with 0.5. In all of these cases except \(F_0^* = 6\), \(a^* = 0.3\), branches
  of period 8 follow. On hybrid bearings an unbalance of 0.3 leads to a cascade only for
  \(F_0^* = 8\).
- **Large unbalance.** At \(a^* = 0.5\) the motion of period 1 loses its stability for
  every load, at a speed between 2.31 for the heaviest and 22.0 for the lightest rotor. At
  \(a^* = 0.6\) the motion that is reached from low speed is stable at all speeds, but its
  eccentricity ratio at \(\Omega^* = 30\) is between 0.92 and 0.995.
- **Influence of contact.** Without contact the motion of period 2 at \(a^* = 0.1\) runs against
  the wall for \(F_0^* \le 6\). With contact these branches turn around at a fold, between
  \(\Omega^* = 25.8\) for \(F_0^* = 1\) and 10.2 for 6, or continue to the last speed for
  \(F_0^* = 0.5\), and \(\varepsilon\) stays below 0.985.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** follows the fold of period 2 for \(a^* = 0.1\) and 0.2, and for light
  loads also at larger unbalances. For \(a^* = 0.2\) it lasts up to the highest speed for all
  loads.
- **Heavy load, small unbalance.** For \(F_0^* = 7\) and 8 with \(a^* = 0.1\) no branch of AUTO
  is stable above the torus bifurcation. The rotor whirls with period 2 there, up to
  \(\Omega^* \approx 8.7\), with an eccentricity ratio close to that of the lighter rotors, and
  quasi-periodically above. It reaches the limit of 0.995 at 29.3 and 25.2.
- **Chaos in the cascades** occurs for \(a^* = 0.4\) and \(F_0^* \ge 4\). It begins at
  \(\Omega^* = 3.20\) for \(F_0^* = 4\) and at 2.41 for 8. Except for \(F_0^* = 8\), a window
  of period 3 or 6 interrupts it, for \(F_0^* = 4\) from 3.67 to 4.30. For \(a^* = 0.3\) only
  the heaviest rotor moves chaotically in the cascade, from 2.80 to 4.14. Elsewhere chaos was
  found at one to three speeds per case.
- **Jump to period 1.** Chaos ends when the rotor jumps to a motion of period 1 with
  an eccentricity ratio above 0.9, which then exists up to the highest speed: at 7.67 for
  \(F_0^* = 4\), but already at 3.46 for 8. For \(a^* = 0.5\) and \(F_0^* \ge 5\) the jump follows
  directly after the first stable cascade, and no chaotic motion was found at all, although AUTO finds
  branches up to period 8. The doubling of the period thus announces a jump here rather than chaos.

![The same grid without contact: the branches of period 2 for unbalance 0.1 end at the wall](figures/galerkin-overview.png)

Without contact many of the integrated motions of heavy rotors reach \(\varepsilon = 0.99\), where the
integration stops. The remaining ones agree with those above, apart from single speeds.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run sym:galerkin --map 2 --contact --show
    ```

    Takes about 2 minutes. Prints the range of speed and unbalance of each
    curve. The diagrams are `map.png` and `onset.png` in
    `build/sym-galerkin-contact/map_load=2_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 on Galerkin bearings: period doublings enclose a region up to unbalance 0.44; above it, torus bifurcations and a wedge of two folds of period 1 extend to higher speed](figures/galerkin-map.png)

- **Loss of stability.** The region of period doubling begins almost at the Hopf point, at
  \(a^* = 0.004\), because the whirl of the balanced rotor has nearly half the speed of the
  rotation there (\(\omega^*/\Omega^* = 0.502\)). Up to \(a^* \approx 0.33\) the motion of
  period 1 becomes unstable between \(\Omega^* = 2.0\) and 2.5. From \(a^* = 0.414\) it is a
  torus bifurcation instead of a period doubling.
- **Period 2.** The motion of period 2 ends at a fold curve on the right, at
  \(\Omega^* = 16.3\) for \(a^* = 0.1\), 8.69 for 0.2 and 6.65 for 0.3. Between
  \(a^* = 0.390\) and 0.414 it becomes unstable at a torus bifurcation before this fold.
- **Two motions of period 1.** The fold curves of period 1 meet at \(\Omega^* = 4.32\) and
  \(a^* = 0.541\). To the right of the lower one, for example above \(\Omega^* = 9.4\) at
  \(a^* = 0.45\), a motion with a large eccentricity exists next to the one that is reached
  from low speed.
- **Small unbalance.** A third fold curve limits the motion of period 2 with a large
  eccentricity at small unbalances. It falls with the speed, from \(a^* = 0.056\) near
  the Hopf point to 0.008 at \(\Omega^* = 5\).

![The same map near the onset of whirl: the period-doubling curve begins at the Hopf point, and fold curves of period 2 follow both of its sides](figures/galerkin-onset.png)

Fold curves of period 2 accompany the left period-doubling curve below \(a^* = 0.19\):
the motion of period 2 already exists at a slightly lower speed than that at which the
motion of period 1 becomes unstable.

## Limitations

- The film model has the usual assumptions of the
  [Reynolds equation](../../theory/reynolds.md): constant viscosity, no oil supply holes, and
  the Gümbel condition for cavitation.
- The calculation stops at \(\varepsilon = 0.995\), because closer to the wall the
  [series is too short](../../numerics/accuracy.md#size-of-the-galerkin-bearing). With contact,
  the whirl without unbalance reaches this limit between \(\Omega^* = 5.3\) for the heaviest
  and 12.0 for the lightest rotor, and the calculated motion of period 1 only for \(F_0^* = 8\) with
  \(a^* = 0.6\), at 29.2.
- For \(F_0^* = 5\) and \(a^* = 0.5\) AUTO warns of a missed bifurcation: the second period
  doubling of period 4 is not marked, but follows from the end of the branch of period 8 at
  \(\Omega^* = 5.33\).
- One fold curve in the map, on the right branch of period 2 near \(\Omega^* = 2.9\), is
  incomplete, because the orbit passes a state
  [without pure squeeze velocity](../../numerics/accuracy.md#stability-maps).
- With contact, results above \(\varepsilon \approx 0.94\) depend on the values of
  \(c_\mathrm{GW}\) and \(\Lambda\), which were not varied.
- The [integration](../../numerics/integration.md#limitations) is only used where no calculated
  motion is stable, so quasi-periodic and chaotic motions next to a stable one are not
  shown. The grids have only 10 speeds per range and direction, between which other
  motions can occur.
- Branches that are not connected to the ones shown are only found by the integration,
  as single points.
