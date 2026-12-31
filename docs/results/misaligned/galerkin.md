# Misaligned rotor on Galerkin bearings

This page shows how the [misaligned rotor](../../theory/rotors/misaligned.md) moves on
[Galerkin bearings](../../theory/bearings/galerkin.md), for the same rotor, loads, unbalances
and phases as on [short bearings](short.md). The slenderness is \(\kappa = \tfrac12\), or
\(L/D = 1\). A branch begins at \(\Omega^* = 0.01\) and ends at 30, or where \(\varepsilon\)
reaches 0.99 in one of the bearings, and 0.995 with
[asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction).

[Results](../index.md) explains how to run the commands and
[how to read the diagrams](../index.md#two-journals), and
[Accuracy](../../numerics/accuracy.md) discusses the numerical settings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run mis:galerkin --show
    ```

    Takes about 3 seconds. Prints the speed, eccentricity ratio, whirl frequency and mode
    at both Hopf points of each load. The diagram is
    `build/mis-galerkin/plots/equilibria.png`.

![Eccentricity ratio against speed for three loads: each curve falls with increasing speed, becomes unstable at the Hopf point of the cylindrical motion at a speed near 2.5 and has a second Hopf point, of the conical motion, near 3.7](figures/galerkin-equilibria.png)

- **Order of the Hopf points.** The cylindrical motion becomes unstable at
  \(\Omega^* = 2.5395\), 2.5262 and 2.5001 for the three loads, and the conical one at
  3.6983, 3.6878 and 3.6577. As on the other bearings, the tilt does not lower the speed at
  which the rotor begins to whirl.
- **Comparison.** The values agree in all digits with the
  [tables](../../theory/rotors/misaligned.md#equilibrium-and-its-stability) on the theory
  pages, which were calculated without AUTO. Those of the [hybrid bearing](hybrid.md)
  differ from them by at most 3%.

## All loads, unbalances and phases

!!! example "Reproduce this result"

    ```sh
    mise run mis:galerkin --sweep --contact --integrate --show
    ```

    Takes about 29 minutes. Prints the special points of all 48 cases and the ranges of the
    integrated motions. The grids are
    `overview_load=0.5.png`, `overview_load=1.png` and `overview_load=2.png` in
    `build/mis-galerkin-contact/plots/`. A single case opens with `--load`, `--unbalance` and
    `--phase`.

![Grid of bifurcation diagrams for load 0.5 with contact, with a phase per row and an unbalance per column, colored by the conical share](figures/galerkin-contact-overview-0.5.png)

![The same grid for load 1](figures/galerkin-contact-overview-1.png)

![The same grid for load 2](figures/galerkin-contact-overview-2.png)

The table gives the speed at which the motion of period 1 that is reached from low speed
becomes unstable for the first time. Without a letter this is a period doubling; T is a torus
bifurcation and B a branch point:

| \(F_0^*,\ a^*\) | 0° | 22.5° | 45° | 90° | 180° |
|---|---|---|---|---|---|
| 0.5, 0.1 | 2.192 | 2.195 | 2.203 | 2.237 | 2.375 T |
| 1, 0.1 | 2.208 | 2.210 | 2.215 | 2.241 | 2.363 T |
| 2, 0.1 | 2.270 | 2.269 | 2.265 | 2.267 | 2.365 T |
| 0.5, 0.2 | 2.059 | 2.064 | 2.080 | 2.146 | 10.84 T |
| 1, 0.2 | 2.045 | 2.049 | 2.064 | 2.127 | 2.354 T |
| 2, 0.2 | 2.079 | 2.080 | 2.088 | 2.137 | 2.322 T |
| 0.5, 0.3 | 8.860 T | 8.706 T | 8.496 T | 10.76 T | 20.58 B |
| 1, 0.3 | 3.887 | 3.514 | 3.087 | 5.567 T | 10.30 B |
| 2, 0.3 | 2.024 | 2.032 | 2.119 | 2.264 | 5.198 B |

- **Equal unbalances.** At 0° both journals move alike, and all values are those of the
  [symmetric rotor](../symmetric/galerkin.md), which was calculated with other equations.
- **Small and moderate unbalance.** For \(a^* = 0.1\) and 0.2 the phase changes the critical
  speed by about 4% at most, up to 90°. The stable motion of period 2 is a cylindrical whirl with an
  eccentricity ratio of up to 0.986, so contact occurs.
- **Opposite unbalances** give the largest stable range in every row, but the gain depends
  strongly on the bearing. For \(a^* = 0.2\) the [hybrid bearing](hybrid.md) predicts a stable
  motion up to \(\Omega^* = 9.20\) and 4.81 for \(F_0^* = 1\) and 2. On Galerkin bearings it
  already becomes unstable at 2.354 and 2.322, close to the Hopf speed. For \(F_0^* = 1\) it is
  stable again from 2.592 to 5.543.
- **Unequal journals.** For \(a^* = 0.3\) and 180° the paths of the journals separate at a
  branch point, at \(\Omega^* = 20.58\), 10.30 and 5.198, which is 22% lower than on hybrid
  bearings. The unequal motion is stable up to a torus bifurcation at 27.83, 13.93 and 7.033.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** follows the last stable branch for every phase, as on the other
  bearings. For \(a^* = 0.1\) and up to 90° it is cylindrical, with a conical share of at most 0.05. For
  \(a^* = 0.3\) at 90° the share is 0.39 to 0.74.
- **Opposite unbalances of \(a^* = 0.1\)** lead to a cylindrical whirl of period 2 above the torus
  bifurcation, with an eccentricity ratio of up to 0.97. It becomes quasi-periodic between
  \(\Omega^* = 4.4\) and 7.2.
- **Opposite unbalances of \(a^* = 0.2\).** For \(F_0^* = 1\) the unstable range from 2.354 to 2.592 is
  harmless: the motion hardly grows there, with an eccentricity ratio of at most 0.36. The
  large whirl, with ratios of up to 0.94, only begins after the second loss of stability at 5.543.
- **Chaotic motion** is more common than on the other bearings, but it still requires
  \(a^* = 0.3\). At 180° it occurs for \(F_0^* = 1\) from \(\Omega^* = 21.6\) to 26.4, and for
  \(F_0^* = 2\) in several ranges from 8.8 to 27.1, with periodic windows between them. At 45° it occurs
  for \(F_0^* = 2\) from 14.9 to 17.3 and from 21.0 to 23.4, and for \(F_0^* = 1\) near 29.5.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run mis:galerkin --map 2 --phase 90 --contact --show
    ```

    Takes about 14 minutes. Prints the range of speed and unbalance of each curve. The
    diagrams are `map.png` and `onset.png` in
    `build/mis-galerkin-contact/map_load=2_phase=90_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 and phase 90 degrees on Galerkin bearings: one region of period doubling begins near speed 2.5 and extends beyond unbalance 0.3, and a second one begins near speed 3.7 and closes at unbalance 0.20](figures/galerkin-map.png)

![The same map near the onset of whirl: both regions of period doubling begin almost at the Hopf points, and fold curves of period 2 form narrow wedges beside them](figures/galerkin-onset.png)

The [map](../index.md#stability-maps) has the same two regions of period doubling as that for
[short](short.md#stability-map) and [hybrid bearings](hybrid.md#stability-map):

- **Cylindrical motion.** The region begins at \(a^* = 0.005\) and extends beyond the largest
  calculated unbalance. Its left curve lies between \(\Omega^* = 2.13\) and 2.51 and limits the
  motion of period 1 that is reached from low speed.
- **Conical motion.** The region begins at \(a^* = 0.006\) and closes at 0.201, near
  \(\Omega^* = 7.0\). A curve of torus bifurcations leaves it at \(a^* = 0.194\). The motion of
  period 1 is already unstable there.
- **End of period 2.** The upper of the two long fold curves ends the cylindrical motion of
  period 2, at \(\Omega^* = 17.0\) for \(a^* = 0.1\) and 6.86 for 0.2. The lower one belongs to the
  conical motion.
- **Difference to the other bearings.** Both regions begin almost at the Hopf points, because
  the whirl there has 0.502 times the rotor speed. On hybrid bearings an unbalance of 0.040 and
  0.025 is needed to lock the whirl to half the speed.
- **Incomplete curves.** Four fold curves of period 2 end within the map, because AUTO did not
  converge there; the command gives a warning for them.

## Tilt of the journals within their bearings

The sections above use the film of a journal that is parallel to its bearing. This section adds the
[tilt within a bearing](../../theory/rotors/misaligned.md#tilt-within-a-bearing), for a
distance between the bearings of \(\beta = 10\) times their length. The eccentricity ratio is
then the largest one at the [ends of the bearings](../../theory/rotors/misaligned.md#tilt-within-a-bearing),
where a tilted journal is closest to the wall, and no longer that in the middle. In a purely conical
motion it is 1.1 times as large.

!!! example "Reproduce this result"

    ```sh
    mise run mis:galerkin --sweep --contact --integrate --tilted-film --show
    ```

    Takes about 10 hours on four processor cores. The grids are `overview_load=0.5.png`,
    `overview_load=1.png` and `overview_load=2.png` in
    `build/mis-galerkin-tilted-contact/plots/`. A single case, such as `--load 2 --unbalance 0.3 --phase 180`
    instead of `--sweep`, takes about 3 minutes without `--integrate`.

![Grid of bifurcation diagrams with the tilted film for load 0.5, with a phase per row and an unbalance per column, colored by the conical share](figures/galerkin-tilted-overview-0.5.png)

![The same grid for load 1](figures/galerkin-tilted-overview-1.png)

![The same grid for load 2: for phases from 45 degrees and an unbalance of 0.3 the gray areas end where a journal reaches the wall](figures/galerkin-tilted-overview-2.png)

**Loss of stability.** The table gives the change of the speeds in the
[table above](#all-loads-unbalances-and-phases) due to the tilt, as the largest one for the three loads:

| \(a^*\) | 0° | 22.5° | 45° | 90° | 180° |
|---|---|---|---|---|---|
| 0.1 | 0.00% | 0.00% | 0.00% | 0.01% | 0.03% |
| 0.2 | 0.00% | 0.00% | 0.01% | −0.04% | 0.50% |
| 0.3 | 0.00% | −0.02% | −0.04% | −0.24% | −2.1% |

- **Equal unbalances** do not tilt the rotor, and both films give the same speeds, although
  they are calculated with different equations.
- **Up to 90°** the tilt has no practical influence, because the motion is small when it becomes
  unstable.
- **Opposite unbalances of \(a^* = 0.3\)** are the exception. The eccentricity ratio at the bearing ends
  is 0.79 to 0.81 where the paths of the journals separate, now at \(\Omega^* = 20.16\), 10.09 and 5.094. The
  torus bifurcation that ends the stable motion moves to 27.17, 13.60 and 6.870, which is 2.3 to 2.4% lower.

**Contact with the wall.** The film of a parallel journal depends on the position in the middle of the
bearing only. It does not prevent the ends of the journal from passing through the wall. Calculated from
the motions with the parallel film, the eccentricity ratio at the bearing ends reaches 1.07. With the tilted
film the force increases when an end approaches the wall. This changes the motion where the parallel film gives
an impossible one. The table gives the lowest speed at which the bearing ends reach 0.995:

| Motion | \(F_0^*\) | Parallel film, converted to the ends | Tilted film |
|---|---|---|---|
| Conical whirl, \(a^* = 0\) | 0.5 | 3.74 | 6.06 |
| | 1 | 3.79 | 5.18 |
| | 2 | 3.86 | 4.66 |
| \(a^* = 0.3\), 180°, equal journals | 1 | 25.5 | Not up to 30 |
| | 2 | 12.6 | 19.0 |

- **The tilted film keeps the journal away from the wall for longer.** The film between the wall and the end of
  the journal is thin and carries more than that of a parallel journal.
- **It does not prevent contact.** In 10 of the 45 cases with unbalance the integrated motion reaches the
  wall, and no motion is shown there. The parallel film gives quasi-periodic, chaotic or periodic motions
  in these cases, with ratios of 0.95 to 0.99 in the middle of the bearing. The table gives the lowest speed at
  which the wall is reached; the calculated speeds are 1 to 2.5 apart:

| \(F_0^*,\ a^*\) | 22.5° | 45° | 90° | 180° |
|---|---|---|---|---|
| 1, 0.3 | | 24 | 23 | |
| 2, 0.1 | | | 18, only for decreasing speed | |
| 2, 0.2 | | 24 | 17 | 22 |
| 2, 0.3 | 24 | 13 | 13 | 18 |

**Light load.** For \(F_0^* = 0.5\) no motion with unbalance reaches the wall. The integrated motions
agree with those of the parallel film: in each case the largest eccentricity ratios at
the bearing ends differ by at most 0.01.

**When the parallel film is sufficient.** Both films give practically the same results for motions that are nearly
cylindrical. If the eccentricity ratio at the bearing ends stays below about 0.6, the speeds at which the
stability changes differ by at most 0.5%. Both can be checked without a new calculation, from the conical share
and the [largest eccentricity](../../theory/rotors/misaligned.md#tilt-within-a-bearing) of the parallel motion.
For larger conical motions the tilt changes these speeds by a few percent, and close to the wall only the tilted
film gives a possible motion.

## Limitations

- **Tilt within a bearing.** All results but those of the [section on the tilt](#tilt-of-the-journals-within-their-bearings)
  use the film of a parallel journal. The stability map has not been calculated with the tilted film.
- **Close to the wall** the tilted film is less accurate: its
  [size](../../numerics/accuracy.md#size-of-the-galerkin-bearing-with-a-tilted-journal) gives the speed at which the
  conical whirl reaches the limit about 1% too low.
- A calculation stops at \(\varepsilon = 0.995\), because closer to the wall the
  [series is too short](../../numerics/accuracy.md#size-of-the-galerkin-bearing). With
  the parallel film only the whirl without unbalance reaches this value.
- The [limitations](short.md#limitations) that concern the rotor, the followed branches and
  the integrated motions apply here as well.
