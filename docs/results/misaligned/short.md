# Misaligned rotor on short bearings

This page shows how the [misaligned rotor](../../theory/rotors/misaligned.md) moves on
[short bearings](../../theory/bearings/short.md), and what its second journal adds to
the behavior of the [symmetric rotor](../symmetric/short.md). The equilibria and periodic
motions were calculated with AUTO-07p, and the quasi-periodic and chaotic ones by
[integration in time](../../numerics/integration.md), for \(\kappa = \tfrac12\), or \(L/D = 1\), loads of \(F_0^* = 0.5\), 1
and 2, unbalances from \(a^* = 0\) to 0.3 and speeds from \(\Omega^* = 0.01\) to 30.
The phase \(\alpha\) between the unbalances at the two bearings is 0, 22.5, 45, 90 or
180°. The rotor is a homogeneous cylinder with a length of \(12L\) and bearings at a
distance of \(10L\), so that \(g = 2.0725\) and \(\gamma = 0.01036\). A branch ends where
\(\varepsilon\) reaches 0.99 in one of the bearings, or 0.999 with asperity contact.

[Results](../index.md) explains how to run the commands and
[how to read the diagrams](../index.md#two-journals), and
[Accuracy](../../numerics/accuracy.md) discusses the numerical settings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --show
    ```

    Takes about 2 seconds. Prints the speed, eccentricity ratio, whirl
    frequency and mode at both Hopf points of each load. The diagram is
    `build/mis-short/plots/equilibria.png`.

![Eccentricity ratio against speed for three loads: each curve falls with increasing speed, becomes unstable at the Hopf point of the cylindrical motion at a speed near 2.7 and has a second Hopf point, of the conical motion, near 4.0](figures/short-equilibria.png)

- **Equilibrium.** Both journals rest in the same position, which is that of the
  symmetric rotor.
- **Two Hopf points.** The cylindrical motion becomes unstable at
  \(\Omega^* = 2.7563\), 2.7353 and 2.6712 for the three loads, as for the
  [symmetric rotor](../symmetric/short.md#equilibria-without-unbalance). The conical
  motion follows at 4.0156, 4.0001 and 3.9463.
- **Consequence.** The tilt does not lower the speed at which this rotor begins to
  whirl. Its bearings are near its ends, so the rotor is easier to tilt than to displace
  (\(g > 1\)), which [delays the conical
  whirl](../../theory/rotors/misaligned.md#equilibrium-and-its-stability).
- **Comparison.** Speed, whirl frequency and mode agree in all digits with the table on
  the theory page, which was calculated without AUTO.

## Whirl without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --load 1 --unbalance 0 --show
    ```

    Takes about 5 seconds. The Hopf points are `HB` on the branch `equilibria`.
    The cylindrical whirl is the branch `whirl` and the conical one `whirl-no2`. The
    figures are `diagram.png`, `orbits.png` and `multipliers.png` in
    `build/mis-short/load=1_unbalance=0_kappa=0.5/plots/`.

![Eccentricity ratios of both bearings and conical share against speed for load 1 without unbalance: the cylindrical whirl begins at speed 2.74 and is stable after its fold; the conical whirl begins at speed 4.00 and is unstable throughout](figures/short-whirl-diagram.png)

![Motion of the rotor at the special points: parallel positions of the axis for the cylindrical whirl, and positions that cross in the middle for the conical whirl](figures/short-whirl-orbits.png)

![Floquet multipliers of both whirls with the unit circle: those of the cylindrical whirl are inside after the fold, while the conical whirl always has one outside](figures/short-whirl-multipliers.png)

- **Two almost pure motions.** The conical share is 0 along the first branch and above
  0.998 along the second, where the load adds a small cylindrical motion
  ([theory](../../theory/rotors/misaligned.md#share-of-the-conical-motion)). The balanced
  rotor whirls either parallel to itself or nearly as a double cone.
- **Same shape.** Both bifurcations are subcritical, with a fold at
  \(\Omega^* = 2.6140\) and 3.8363. The whirl reaches \(\varepsilon = 0.99\) at 5.358 and
  7.80. The ratio of these speeds is 1.455, which is the value of
  \(\sqrt{g/(1 - 2\gamma)}\) that the
  [theory](../../theory/rotors/misaligned.md#equilibrium-and-its-stability) gives for a
  whirl with half the speed, if the load has no influence.
- **Stability.** Only the cylindrical whirl is stable. The conical whirl branches off
  from an equilibrium that is already unstable against the cylindrical motion, and
  it does not become stable at a higher speed. The balanced rotor will therefore not
  settle into a conical whirl.

## Unbalances with a phase between them

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --load 0.5 --unbalance 0.1 --phase 22.5 --show
    ```

    Takes about 80 seconds. The period doublings are `PD` on the branch
    `rotation`. The figures are `diagram.png`, `orbits.png` and `multipliers.png` in
    `build/mis-short/load=0.5_unbalance=0.1_phase=22.5_kappa=0.5/plots/`.

![Eccentricity ratios of both bearings and conical share against speed for load 0.5, unbalance 0.1 and phase 22.5 degrees: a stable branch of period 2 with a conical share near zero begins at speed 2.48, and an unstable branch with a share up to 0.92 at speed 7.66](figures/short-phase-diagram.png)

![Motion of the rotor at the special points: small circles for period 1, large parallel motion for the first branch of period 2, and a conical motion for the second one](figures/short-phase-orbits.png)

![Floquet multipliers of the motions of period 1 and of both motions of period 2 with the unit circle: those of period 1 pass through minus one at the period doublings](figures/short-phase-multipliers.png)

A phase between the unbalances forces both motions at the same time. For a phase of
22.5° the conical part is small: the conical share of the motion of period 1 is 0.04 at low
speed and 0.14 at \(\Omega^* = 30\). It increases because the rotor tilts more easily
than it moves sideways once inertia determines the amplitude.

The motion of period 1 now has two pairs of period doublings:

- **The first pair,** at \(\Omega^* = 2.4774\) and 3.6801, belongs to the cylindrical
  whirl. The motion of period 2 that begins there is stable up to a fold at 22.44. Its
  conical share decreases to 0.00, although the unbalance keeps tilting the rotor: the
  whirl is much larger than the forced motion.
- **The second pair,** at 7.6646 and 10.1435, belongs to the conical whirl. Its share
  increases to 0.92 at the fold at 18.01. This motion is unstable, because it branches
  off from a motion that is already unstable.

The largest eccentricity ratio alone does not show this difference: only the third panel
and the drawing of the motion do.

## Opposite unbalances

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --load 2 --unbalance 0.3 --phase 180 --integrate --show
    ```

    Takes about 25 seconds. The point where the motions separate is `BP` on the
    branch `rotation`, and the unequal motion is the branch `rotation-no2`. The ranges of the
    integrated motions are at the end of the output. The figures are
    `diagram.png`, `orbits.png`, `multipliers.png` and `sections.png` in
    `build/mis-short/load=2_unbalance=0.3_phase=180_kappa=0.5/plots/`.

![Eccentricity ratios of both bearings and conical share against speed for load 2, unbalance 0.3 and opposite phase: from the branch point at speed 7.28 the stable motion has a decreasing eccentricity in bearing 1 and an increasing one in bearing 2; from speed 13.1 on gray points of a quasi-periodic motion vary strongly in bearing 1 and little in bearing 2](figures/short-opposite-diagram.png)

![Motion of the rotor at the special points: before the branch point both journals describe the same circle in opposite positions, and after it a small and a large circle](figures/short-opposite-orbits.png)

![Floquet multipliers of the equal and the unequal motion with the unit circle: one passes through plus one at the branch point, and a complex pair passes near minus one at the torus bifurcation](figures/short-opposite-multipliers.png)

With a phase of 180° the unbalance only tilts the rotor. Both journals then describe the
same path, half a revolution after each other, and the conical share is close to 1. This
[symmetry](../../theory/rotors/misaligned.md#unbalance) has two consequences:

- **No direct period doubling.** The motion of period 1 becomes unstable in another way:
  by a torus bifurcation for \(a^* = 0.1\), and by a branch point for \(a^* = 0.3\).
- **Unequal journals.** At the branch point, here at \(\Omega^* = 7.2793\), the
  symmetric motion loses its stability to a motion in which the two journals have
  different paths. At \(\Omega^* = 13.06\) the eccentricity ratios are 0.48 and 0.78,
  although rotor, bearings and load are symmetric. There this motion becomes unstable
  as well, by a torus bifurcation. Because the bearings are identical, a second motion
  exists with the journals exchanged; a disturbance decides which one occurs.

A measurement at one bearing can thus show a decreasing amplitude, while the other journal
approaches the wall.

![Positions of both journals once per revolution at three speeds: a closed curve in bearing 1 and a short, narrow one in bearing 2 at speeds 17.3 and 26.1, and five points in each bearing at 22.0](figures/short-opposite-sections.png)

Above the torus bifurcation the motion is quasi-periodic. It begins with a small variation
around the unequal motion, which grows with the speed. The two journals take part in it very
differently: at \(\Omega^* = 17.3\) the journal in bearing 1 whirls on a wide closed curve, while the one in
bearing 2, which is pressed towards the wall by the unbalance, hardly deviates from its path.
The rotor thus whirls at one end only. Near \(\Omega^* = 22\) the whirl locks to the rotation, and the motion
repeats after five revolutions.

## All loads, unbalances and phases

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --sweep --integrate --show
    ```

    Takes about 15 minutes. Prints the special points of all 48 cases and the ranges of the
    integrated motions. The grids are
    `overview_load=0.5.png`, `overview_load=1.png` and `overview_load=2.png` in
    `build/mis-short/plots/`. A single case opens with `--load`, `--unbalance` and
    `--phase`, as above.

![Grid of bifurcation diagrams for load 0.5, with a phase per row and an unbalance per column, colored by the conical share](figures/short-overview-0.5.png)

![The same grid for load 1](figures/short-overview-1.png)

![The same grid for load 2](figures/short-overview-2.png)

The table gives the speed at which the motion of period 1 that is reached from low speed
becomes unstable. It does not become stable again at a higher speed. Without a letter this
is a period doubling; T is a torus bifurcation and B a branch point:

| \(F_0^*,\ a^*\) | 0° | 22.5° | 45° | 90° | 180° |
|---|---|---|---|---|---|
| 0.5, 0.1 | 2.474 | 2.477 | 2.489 | 2.533 | 2.711 T |
| 1, 0.1 | 2.469 | 2.473 | 2.484 | 2.530 | 2.688 T |
| 2, 0.1 | 2.485 | 2.487 | 2.494 | 2.526 | 2.654 T |
| 0.5, 0.2 | 8.882 | 8.506 | 8.008 | 9.957 | above 30 |
| 1, 0.2 | 2.874 | 2.879 | 2.900 | 3.373 | 28.76 T |
| 2, 0.2 | 2.396 | 2.410 | 2.454 | 2.649 | 14.40 T |
| 0.5, 0.3 | 20.72 T | 19.36 T | 17.43 T | 18.20 T | 29.05 B |
| 1, 0.3 | 10.39 T | 9.719 T | 8.471 | 8.885 | 14.53 B |
| 2, 0.3 | 4.695 | 4.228 | 3.708 | 3.828 | 7.279 B |

- **Equal phases.** The motion of period 1 and the first branch of period 2 are those of
  the [symmetric rotor](../symmetric/short.md#all-loads-and-unbalances), with the same
  stable ranges. For these cases the freedom to tilt does not destabilize a motion that is
  stable in the symmetric rotor. It only adds unstable motions with a conical part.
- **Small unbalance, \(a^* = 0.1\).** The phase hardly matters. The motion becomes
  unstable close to the Hopf point of the cylindrical motion, and the motion of period 2
  that follows is a cylindrical whirl for every phase below 180°, with eccentricity ratios
  above 0.9. The symmetric rotor is then a good approximation.
- **Larger unbalance.** Phases up to 45° lower the critical speed by up to 10% for
  \(a^* = 0.2\) and up to 21% for \(a^* = 0.3\). The symmetric rotor then
  overestimates the stable range.
- **Opposite unbalances** give the largest stable range in every row. For
  \(a^* = 0.2\) it is three to ten times as large as with equal phases. The
  [tilt responds \(g\) times as strongly](../../theory/rotors/misaligned.md#equations-of-motion)
  to the unbalance as the displacement, so the forced motion has a larger eccentricity
  ratio: 0.50 instead of 0.21 for \(F_0^* = 0.5\) at \(\Omega^* = 30\). As for the
  symmetric rotor, a large forced motion suppresses the whirl.
- **Type of the motion of period 2.** For \(a^* \ge 0.2\) and a phase between the
  unbalances the stable motion of period 2 is neither cylindrical nor conical: its
  conical share reaches 0.5 for \(a^* = 0.3\) at 90°. No stable motion of period 2 with a
  share above 0.66 was found.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** is the usual motion above the last stable speed, for all phases. It
  begins without a jump at the fold of period 2 or at the torus bifurcation in nearly every
  case. For equal phases it is the motion of the
  [symmetric rotor](../symmetric/short.md#all-loads-and-unbalances), without any tilt.
- **Conical share.** The share of the whirl increases with the unbalance and the phase. For \(a^* = 0.1\) the whirl is cylindrical for every phase, with a share of at
  most 0.01 below 180°. For \(a^* = 0.2\) the share is 0.1, 0.2 and 0.35 to 0.56 at 22.5, 45 and
  90°, and for \(a^* = 0.3\) it is about 0.5 at 90°.
- **Opposite, small unbalances.** For \(a^* = 0.1\) and 180° AUTO only finds the torus
  bifurcation near \(\Omega^* = 2.7\). The integration shows what follows: a motion of period 2
  with eccentricity ratios above 0.7, which becomes quasi-periodic between
  \(\Omega^* = 5\) and 9. The conical share falls from 0.1 to 0. The rotor changes from a
  small conical to a large cylindrical motion.
- **Opposite, moderate unbalances.** For \(a^* = 0.2\) the motion remains conical, with a share above
  0.92. The unbalance does not force any cylindrical motion then, and suppresses the
  cylindrical whirl.
- **Chaotic motion** occurs only for \(F_0^* = 2\): for \(a^* = 0.3\) and 45° from
  \(\Omega^* = 26.7\), and for \(a^* = 0.2\) and 180° at single speeds above 21. No
  cascade precedes it in the calculated branches.
- **Locked whirl.** For \(F_0^* = 0.5\) and \(a^* = 0.3\) the whirl locks to a period of 2 at 45°,
  between 20.3 and 24.0, and at 90°, from 20.9.

## Asperity contact

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --sweep --contact --integrate --show
    ```

    Takes about 17 minutes. Prints the special points of all 48 cases and the ranges of the
    integrated motions. The grids are
    `overview_load=0.5.png`, `overview_load=1.png` and `overview_load=2.png` in
    `build/mis-short-contact/plots/`.

![Grid of bifurcation diagrams for load 0.5 with contact, with a phase per row and an unbalance per column, colored by the conical share](figures/short-contact-overview-0.5.png)

![The same grid for load 1](figures/short-contact-overview-1.png)

![The same grid for load 2](figures/short-contact-overview-2.png)

[Asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction) acts on each journal separately. It changes little for this
rotor:

- **Stable ranges.** All stable ranges of the motions with unbalance agree within 0.02% of
  the speed with those without contact. The stable motions stay below the onset of contact at
  \(\varepsilon \approx 0.94\), except near the first speed.
- **Integrated motions.** Their types agree at all 860 speeds with those without contact, and their
  largest eccentricity ratios within 0.002.
- **Unstable branches.** For \(a^* = 0.1\) and equal phases the first branch of period 2 no
  longer runs against the wall. It continues to a point where another branch crosses.
- **Whirl without unbalance.** Contact delays the approach to the wall, but does not prevent
  it. For \(F_0^* = 1\), \(\varepsilon = 0.999\) is reached at \(\Omega^* = 13.14\) by the
  cylindrical and at 19.12 by the conical whirl. The ratio is again 1.455.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run mis:short --map 2 --phase 90 --show
    ```

    Takes about 6 minutes. Prints the range of speed and unbalance of each curve. The
    diagrams are `map.png` and `onset.png` in
    `build/mis-short/map_load=2_phase=90_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 and phase 90 degrees: one region of period doubling begins near speed 2.7 and extends beyond unbalance 0.3, and a second one begins near speed 4.0 and closes at unbalance 0.19](figures/short-map.png)

For one load and one phase the [map](../index.md#stability-maps) combines the diagrams of all
unbalances:

- **Two regions of period doubling.** Each motion has its own, and each is connected by a
  short curve of torus bifurcations with the Hopf point of that motion. The region of the
  cylindrical whirl begins at \(a^* = 0.032\) and extends beyond the largest calculated
  unbalance. That of the conical whirl begins at 0.018 and closes at \(a^* = 0.188\), near
  \(\Omega^* = 12.7\).
- **Consequence.** The cylindrical region limits the stable motion of period 1 on the left
  side of the map for all unbalances. The conical region lies completely within the range in
  which this motion is already unstable.
- **Incomplete curves.** Some fold curves of period 2 end within the map, because AUTO did
  not converge there; the command gives a warning for them.

![The same map near the onset of whirl: a short curve of torus bifurcations leads from each of the two Hopf points to a region of period doubling](figures/short-onset.png)

Near the onset the map shows both Hopf points on the axis \(a^* = 0\), at
\(\Omega^* = 2.67\) for the cylindrical and 3.95 for the conical motion. A torus curve
leads from each of them to the lowest point of its region, where the unbalance locks the
whirl to half the speed.

## Comparison with an earlier calculation

!!! example "Reproduce this result"

    ```sh
    mise run test:sweep
    ```

    Takes about 5 minutes for both rotors. It calculates the 12 cases and fails if a
    bifurcation is missing other than the one named below, or if its speed or eccentricity
    differs by more than the required 0.1 %.

The cases without a phase between the unbalances were calculated in 2014 with AUTO and
another implementation of the equations. Of the 61 bifurcations of that calculation
with \(\varepsilon < 0.99\), 60 were found again. The fold at \(\Omega^* = 18.544\) for
\(F_0^* = 1\) and \(a^* = 0.1\) is missing: it lies on an unstable branch of period 2
behind a point where another branch crosses, and the calculation
[ends there](../../numerics/accuracy.md#points-that-auto-misses).

The cases of 2014 with a phase between the unbalances cannot be compared. In that
implementation the sine and the cosine of the conical part of the unbalance were
exchanged, so that this part turned against the rotation. After correction of this
error its equations agree with the ones used here.

## Limitations

- At \(L/D = 1\) the short bearing overestimates the load capacity, so the values are
  [qualitative](../../theory/bearings/short.md#validity). The tilt of the journal within
  one bearing is [neglected](../../theory/rotors/misaligned.md#assumptions).
- The results hold for one rotor. With bearings far from its ends (\(g < 1\)) the conical
  motion becomes unstable first, and the order of the results can change.
- Only the first period doubling of each motion is followed, so motions of period 4 are
  not shown. Some unstable branches end where another branch crosses them.
- The [integration](../../numerics/integration.md#limitations) is only used where no calculated
  motion is stable, so quasi-periodic and chaotic motions next to a stable one are not
  shown. The grids have only 10 speeds per range and direction, between which other
  motions can occur.
