# Comparison of the bearings

The [short](short.md), the [long](long.md), the [hybrid](hybrid.md) and the
[Galerkin bearing](galerkin.md) are four models of the same bearing. This page compares what
they predict for the [symmetric rotor](../../theory/rotors/symmetric.md) at \(L/D = 1\), a
length for which neither the short nor the long bearing is accurate. The Galerkin bearing is
the reference, because it solves the Reynolds equation for a finite length.
[Load, stiffness and damping](../bearings.md) compares the bearings without a rotor.

## Onset of whirl

!!! example "Reproduce this result"

    ```sh
    mise run sym:short
    mise run sym:long
    mise run sym:hybrid
    mise run sym:galerkin
    ```

    Takes about 3 seconds each. Prints the speed at the Hopf point of each load. The
    diagrams are `plots/equilibria.png` in `build/sym-short/`, `build/sym-long/`,
    `build/sym-hybrid/` and `build/sym-galerkin/`.

![Equilibria of the short bearing: eccentricity ratio against speed for nine loads, with a Hopf point on each curve](figures/short-equilibria.png)

![Equilibria of the long bearing: the curves fall more steeply, and the Hopf points lie at lower speeds](figures/long-equilibria.png)

![Equilibria of the hybrid bearing: the eccentricity ratio is larger than for the short and the long bearing](figures/hybrid-equilibria.png)

![Equilibria of the Galerkin bearing: the curves are close to those of the hybrid bearing, and the Hopf points of heavy loads lie at higher speeds](figures/galerkin-equilibria.png)

These are the equilibria of the short, the long, the hybrid and the Galerkin bearing, from
top to bottom.

The table gives the speed \(\Omega^*\), and the eccentricity ratio in parentheses:

| Load \(F_0^*\) | Short | Long | Hybrid | Galerkin |
|---|---|---|---|---|
| 0.5 | 2.756 (0.057) | 1.956 (0.027) | 2.537 (0.083) | 2.540 (0.087) |
| 1 | 2.735 (0.113) | 1.959 (0.054) | 2.508 (0.162) | 2.526 (0.170) |
| 2 | 2.671 (0.214) | 1.974 (0.107) | 2.429 (0.300) | 2.500 (0.314) |
| 4 | 2.564 (0.361) | 2.027 (0.207) | 2.332 (0.482) | 2.530 (0.498) |
| 8 | 2.547 (0.509) | 2.188 (0.373) | 2.369 (0.645) | 2.790 (0.654) |

- **Hybrid bearing.** Its speed is within 3% of the reference for loads up to 2, but 8% too low
  for \(F_0^* = 4\) and 15% for 8. The eccentricity ratio is at most 5% too small.
- **Short bearing.** Its speed is up to 9% too high for light loads and 9% too low for
  \(F_0^* = 8\). The good agreement for \(F_0^* = 4\) is a coincidence: the eccentricity
  ratio is 28% too small.
- **Long bearing.** Its speed is 20 to 23% too low, and the eccentricity ratio is less than half
  the correct value for light loads.
- **Influence of the load.** The Hopf speed first falls with the load and then rises. With the
  Galerkin bearing it rises from \(F_0^* \approx 2\), with the hybrid bearing only from about 5
  and much more slowly.
- **Type of the bifurcation.** At \(F_0^* = 1\) it is subcritical for the short, the hybrid and
  the Galerkin bearing, with whirl from 2.614, 2.385 and 2.443, and supercritical for the
  long bearing.

## Unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --map 2 --contact --show  # also sym:long, sym:hybrid, sym:galerkin
    ```

    Takes 1 to 2 minutes for each bearing. Prints the range of speed and unbalance of
    each curve. The speeds for \(a^* = 0.1\) and 0.2 are those of the points `PD` and
    `LP` with `--load 2 --contact --unbalance`. The diagrams are
    `map_load=2_kappa=0.5/plots/map.png` in `build/sym-short-contact/`,
    `build/sym-long-contact/`, `build/sym-hybrid-contact/` and
    `build/sym-galerkin-contact/`.

![Stability map of the short bearing: a region of period doubling up to unbalance 0.39, and a wedge of two folds of period 1 above it](figures/short-map.png)

![Stability map of the long bearing: a small region of period doubling up to unbalance 0.34, and no wedge](figures/long-map.png)

![Stability map of the hybrid bearing: the same structure as for the short bearing, with a region of period doubling up to unbalance 0.48](figures/hybrid-map.png)

![Stability map of the Galerkin bearing: the same structure as for the hybrid bearing, with a narrower region of period doubling up to unbalance 0.44](figures/galerkin-map.png)

These are the maps of the short, the long, the hybrid and the Galerkin bearing, from top to
bottom.

The table lists the main features of the [stability maps](../index.md#reading-the-diagrams)
for \(F_0^* = 2\), with contact:

| Feature | Short | Long | Hybrid | Galerkin |
|---|---|---|---|---|
| Loss of stability of period 1, \(a^* = 0.2\) | 2.396 | 1.759 | 2.153 | 2.079 |
| Fold of the stable motion of period 2, \(a^* = 0.1\) | 15.65 | 16.05 | 18.27 | 16.26 |
| The same for \(a^* = 0.2\) | 13.80 | 9.07 | 11.86 | 8.69 |
| Largest unbalance with a period doubling of period 1 | 0.388 | 0.343 | 0.477 | 0.441 |
| Two motions of period 1: speed and unbalance at the cusp | 7.28, 0.440 | none up to 0.6 | 5.94, 0.541 | 4.32, 0.541 |

- **Common to all.** A small unbalance makes the motion of period 1 unstable near the
  Hopf speed of the balanced rotor, and a motion of period 2 replaces it. A sufficiently large
  unbalance prevents the period doubling.
- **Structure.** The maps of the short, the hybrid and the Galerkin bearing have the same
  structure. That of the long bearing does not: it has no cusp for unbalances up to 0.6.
- **Speeds.** The hybrid bearing gives the onset of whirl within 4% for \(a^* = 0.2\), but
  the whirl ends at a speed that is 36% too high. Near the wall its load is
  too large, and so is the range in which the motion of period 2 is stable.
- **Cascades** depend strongly on the model. With contact they occur for loads from 4 with the
  hybrid and the Galerkin bearing, from 6 with the short bearing and not at all with the long
  bearing.

## Quasi-periodic and chaotic motions

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --sweep --contact --integrate  # also sym:long, sym:hybrid, sym:galerkin
    ```

    Takes 3 to 14 minutes for each bearing. Prints the ranges of the integrated motions of all
    63 cases, from which the table is taken. The grids are `plots/overview.png` in
    `build/sym-short-contact/`, `build/sym-long-contact/`, `build/sym-hybrid-contact/` and
    `build/sym-galerkin-contact/`.

The table lists the speeds at which [integration in time](../../numerics/integration.md)
finds these motions, with contact. The first row holds for \(F_0^* = 2\) and the others for
\(a^* = 0.4\). Windows of periodic motion within a chaotic range are not listed:

| Motion | Short | Long | Hybrid | Galerkin |
|---|---|---|---|---|
| Quasi-periodic for \(a^* = 0.2\), from | 14.2 | 9.6 | 12.3 | 9.2 |
| Chaotic for \(F_0^* = 4\) | 11.6, 13.7 | none | 7.9 to 9.1 | 3.2 to 6.5 |
| Chaotic for \(F_0^* = 6\) | 4.5 to 6.1 | 6.6, 9.3 | 2.9 to 7.4 | 2.5 to 4.5 |
| Chaotic for \(F_0^* = 8\) | 3.2 to 4.7 | 4.5 | 2.6 to 5.7 | 2.4 to 3.3 |
| Period 1 with a large eccentricity for \(F_0^* = 8\), from | 4.9 | 8.4 | 5.9 | 3.5 |

- **Common to all.** Under a small unbalance the rotor whirls quasi-periodically above the fold
  of period 2. A heavy rotor with a large unbalance ends in a motion of period 1 with a large
  eccentricity instead.
- **Chaotic motion** depends strongly on the bearing, like the cascades. The hybrid bearing predicts it at
  nearly the right speed for heavy loads, but up to a speed that is too high. On short bearings it begins
  at higher speeds, and on long bearings it only occurs at single speeds.

## Choice of the bearing

For \(L/D = 1\), the hybrid bearing is thus a good model for the onset of whirl under light
loads and a useful qualitative one for the rest. The short bearing gives the right structure
with errors of up to 70% in the speeds with unbalance, and the long bearing is not suitable.
The Galerkin bearing costs about ten times as much per evaluation of the force, but a sweep
over all cases still takes minutes. It is therefore the model to use when numbers matter.
The choice of the bearing has more influence on these results than the asperity contact,
which changes only motions close to the wall.
