# Comparison of the bearings

The [short](short.md), the [long](long.md) and the [hybrid bearing](hybrid.md) are
three approximations of the same bearing. This page compares what they predict for the
[symmetric rotor](../../theory/rotors/symmetric.md) at \(L/D = 1\), a length for which
neither the short nor the long bearing is accurate. The hybrid bearing is the
reference, because its load is at most about 30% too large.

## Onset of whirl

!!! example "Reproduce this result"

    ```sh
    mise run sym:short
    mise run sym:long
    mise run sym:hybrid
    ```

    Takes about 3 seconds each. Prints the speed at the Hopf point of each load. The
    diagrams are `plots/equilibria.png` in `build/sym-short/`, `build/sym-long/` and
    `build/sym-hybrid/`.

![Equilibria of the short bearing: eccentricity ratio against speed for nine loads, with a Hopf point on each curve](figures/short-equilibria.png)

![Equilibria of the long bearing: the curves fall more steeply, and the Hopf points lie at lower speeds](figures/long-equilibria.png)

![Equilibria of the hybrid bearing: the eccentricity ratio is larger than for both other bearings](figures/hybrid-equilibria.png)

These are the equilibria of the short, the long and the hybrid bearing, from top to bottom.

The table gives the speed \(\Omega^*\), and the eccentricity ratio in parentheses:

| Load \(F_0^*\) | Short | Long | Hybrid |
|---|---|---|---|
| 0.5 | 2.756 (0.057) | 1.956 (0.027) | 2.537 (0.083) |
| 1 | 2.735 (0.113) | 1.959 (0.054) | 2.508 (0.162) |
| 2 | 2.671 (0.214) | 1.974 (0.107) | 2.429 (0.300) |
| 4 | 2.564 (0.361) | 2.027 (0.207) | 2.332 (0.482) |
| 8 | 2.547 (0.509) | 2.188 (0.373) | 2.369 (0.645) |

- The short bearing gives a Hopf speed that is 8 to 10% above that of the hybrid bearing.
  The long bearing gives one that is 8 to 23% below it, with the largest difference for
  light loads.
- The two simple models therefore enclose the speed of the hybrid bearing, but
  not its eccentricity. Both carry more load than the hybrid bearing, so the journal rests
  at a smaller eccentricity in both.
- The type of the bifurcation differs: at \(F_0^* = 1\) it is subcritical for the short
  and the hybrid bearing, with whirl from 2.614 and 2.385, and supercritical for the
  long bearing.

## Unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --map 2 --contact --show     # also sym:long, sym:hybrid
    ```

    Takes about 1 minute for each bearing. Prints the range of speed and unbalance of
    each curve. The speeds for \(a^* = 0.1\) and 0.2 are those of the points `PD` and
    `LP` with `--load 2 --contact --unbalance`. The diagrams are
    `map_load=2_kappa=0.5/plots/map.png` in `build/sym-short-contact/`,
    `build/sym-long-contact/` and `build/sym-hybrid-contact/`.

![Stability map of the short bearing: a region of period doubling up to unbalance 0.39, and a wedge of two folds of period 1 above it](figures/short-map.png)

![Stability map of the long bearing: a small region of period doubling up to unbalance 0.34, and no wedge](figures/long-map.png)

![Stability map of the hybrid bearing: the same structure as for the short bearing, with a region of period doubling up to unbalance 0.48](figures/hybrid-map.png)

These are the maps of the short, the long and the hybrid bearing, from top to bottom.

The table lists the main features of the [stability maps](../index.md#reading-the-diagrams)
for \(F_0^* = 2\), with contact:

| Feature | Short | Long | Hybrid |
|---|---|---|---|
| Loss of stability of period 1, \(a^* = 0.2\) | 2.396 | 1.759 | 2.153 |
| Fold of the stable motion of period 2, \(a^* = 0.1\) | 15.65 | 16.05 | 18.27 |
| The same for \(a^* = 0.2\) | 13.80 | 9.07 | 11.86 |
| Largest unbalance with a period doubling of period 1 | 0.388 | 0.343 | 0.477 |
| Two motions of period 1: speed and unbalance at the cusp | 7.28, 0.440 | none up to 0.6 | 5.94, 0.541 |

- **Common to all.** A small unbalance makes the motion of period 1 unstable near the
  Hopf speed of the balanced rotor, and a motion of period 2 replaces it. A sufficiently large
  unbalance prevents the period doubling.
- **Different limits.** The unbalance that is needed for this differs by 40% between the long
  and the hybrid bearing. The short bearing agrees with the structure of the hybrid map, the
  long bearing does not: it has no cusp for unbalances up to 0.6.
- **Cascades** depend strongly on the model. They occur for loads from 4 with the hybrid
  bearing, from 6 with the short bearing and not at all with the long bearing.

For \(L/D = 1\), the short bearing is thus a useful qualitative model of the hybrid bearing, with a
Hopf speed that is up to 10% too high. The long bearing is not. The choice of the bearing has
more influence on these results than the asperity contact, which changes only motions close to
the wall.
