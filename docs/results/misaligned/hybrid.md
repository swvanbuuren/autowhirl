# Misaligned rotor on hybrid bearings

This page shows how the [misaligned rotor](../../theory/rotors/misaligned.md) moves on
[hybrid bearings](../../theory/bearings/hybrid.md), for the same rotor, loads, unbalances and
phases as on [short bearings](short.md). The slenderness is \(\kappa = \tfrac12\), or \(L/D = 1\). A branch begins at \(\Omega^* = 0.01\) and
ends at 30, or where \(\varepsilon\) reaches 0.99 in one of the bearings, and 0.999 with
[asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction).

[Results](../index.md) explains how to run the commands and
[how to read the diagrams](../index.md#two-journals), and
[Accuracy](../../numerics/accuracy.md) discusses the numerical settings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run mis:hybrid --show
    ```

    Takes about 2 seconds. Prints the speed, eccentricity ratio, whirl frequency and mode
    at both Hopf points of each load. The diagram is
    `build/mis-hybrid/plots/equilibria.png`.

![Eccentricity ratio against speed for three loads: each curve falls with increasing speed, becomes unstable at the Hopf point of the cylindrical motion at a speed near 2.5 and has a second Hopf point, of the conical motion, near 3.7](figures/hybrid-equilibria.png)

- **Order of the Hopf points.** The cylindrical motion becomes unstable at
  \(\Omega^* = 2.5373\), 2.5079 and 2.4290 for the three loads, and the conical one at
  3.6994, 3.6773 and 3.6056. As on short bearings, the tilt does not lower the speed at which
  the rotor begins to whirl.
- **Comparison.** The values agree in all digits with the
  [tables](../../theory/rotors/misaligned.md#equilibrium-and-its-stability) on the theory
  pages, which were calculated without AUTO.

## All loads, unbalances and phases

!!! example "Reproduce this result"

    ```sh
    mise run mis:hybrid --sweep --contact --integrate --show
    ```

    Takes about 24 minutes. Prints the special points of all 48 cases and the ranges of the
    integrated motions. The grids are
    `overview_load=0.5.png`, `overview_load=1.png` and `overview_load=2.png` in
    `build/mis-hybrid-contact/plots/`. A single case opens with `--load`, `--unbalance` and
    `--phase`.

![Grid of bifurcation diagrams for load 0.5 with contact, with a phase per row and an unbalance per column, colored by the conical share](figures/hybrid-contact-overview-0.5.png)

![The same grid for load 1](figures/hybrid-contact-overview-1.png)

![The same grid for load 2](figures/hybrid-contact-overview-2.png)

The table gives the speed at which the motion of period 1 that is reached from low speed
becomes unstable for the first time. Without a letter this is a period doubling; T is a torus
bifurcation and B a branch point:

| \(F_0^*,\ a^*\) | 0° | 22.5° | 45° | 90° | 180° |
|---|---|---|---|---|---|
| 0.5, 0.1 | 2.263 | 2.266 | 2.275 | 2.311 | 2.452 T |
| 1, 0.1 | 2.269 | 2.272 | 2.279 | 2.312 | 2.431 T |
| 2, 0.1 | 2.303 | 2.303 | 2.304 | 2.316 | 2.404 T |
| 0.5, 0.2 | 2.224 | 2.233 | 2.267 | 2.398 | 18.33 T |
| 1, 0.2 | 2.169 | 2.176 | 2.201 | 2.318 | 9.202 T |
| 2, 0.2 | 2.153 | 2.158 | 2.177 | 2.248 | 4.812 T |
| 0.5, 0.3 | 10.81 T | 10.42 T | 9.655 | 12.59 T | 26.40 B |
| 1, 0.3 | 4.889 | 4.536 | 4.111 | 5.599 | 13.21 B |
| 2, 0.3 | 2.151 | 2.198 | 2.291 | 2.431 | 6.636 B |

- **Small unbalance, \(a^* = 0.1\).** The phase changes the critical speed by at most 3%
  up to 90°. The stable motion of period 2 is a cylindrical whirl with an eccentricity ratio
  of up to 0.99, so contact occurs.
- **\(a^* = 0.2\).** Whirl begins between 2.1 and 2.4 for all loads and all phases up to 90°.
  On short bearings a rotor with \(F_0^* = 0.5\) remains stable up to 8.0 at these phases:
  for light loads the short bearing overestimates the stable range.
- **Opposite unbalances** give the largest stable range in every row, as on short
  bearings.
- **Unequal journals.** For \(a^* = 0.3\) and 180° the paths of the journals separate at a
  branch point, at \(\Omega^* = 26.40\), 13.21 and 6.636. The unequal motion is stable up to
  the last speed for \(F_0^* = 0.5\) and up to 20.59 for \(F_0^* = 1\). For
  \(F_0^* = 2\) it is stable up to a torus bifurcation at 10.32, where the eccentricity ratios are 0.59 and
  0.88.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** follows the last stable branch for every phase, as on
  [short bearings](short.md#all-loads-unbalances-and-phases). For \(a^* = 0.1\) it is cylindrical.
  The conical share increases with the unbalance and the phase, up to 0.75 for \(a^* = 0.3\) at 90°.
- **Opposite unbalances.** For \(a^* = 0.1\) a cylindrical whirl of period 2 replaces the conical
  motion, with an eccentricity ratio of up to 0.97, and becomes quasi-periodic later. For
  \(a^* = 0.2\) the whirl is quasi-periodic from the beginning. It is conical at first and then
  partly cylindrical: the share falls to 0.4 or less, and increases again with the speed.
- **Locked whirl.** For \(F_0^* = 0.5\), \(a^* = 0.3\) and 22.5° the whirl keeps to period 2 from
  \(\Omega^* = 11.9\) to 24.6.
- **Chaotic motion** occurs only for \(F_0^* = 2\) and \(a^* = 0.3\): at 45° from
  \(\Omega^* = 25.3\), and at 180° in several ranges from 14.8, between which the motion has a
  period of 3 or 7. On short bearings it occurs in the first case as well, but not
  in the second.

## Opposite unbalances

!!! example "Reproduce this result"

    ```sh
    mise run mis:hybrid --load 2 --unbalance 0.3 --phase 180 --contact --show
    ```

    Takes about 35 seconds. The point where the motions separate is `BP` on the
    branch `rotation`. Here AUTO continues this branch with the unequal motion, and the
    symmetric one is `rotation-no2`. The figures are
    `diagram.png`, `orbits.png` and `multipliers.png` in
    `build/mis-hybrid-contact/load=2_unbalance=0.3_phase=180_kappa=0.5/plots/`.

![Eccentricity ratios of both bearings and conical share against speed for load 2, unbalance 0.3 and opposite phase: from the branch point at speed 6.64 the stable motion has a decreasing eccentricity in bearing 1 and an increasing one in bearing 2, up to a torus bifurcation at 10.3](figures/hybrid-opposite-diagram.png)

![Motion of the rotor at the special points: two equal circles for the symmetric motion, and a small and a large circle for the unequal one](figures/hybrid-opposite-orbits.png)

![Floquet multipliers with the unit circle: on the first branch a complex pair passes near minus one at the torus bifurcation, and the symmetric motion has a multiplier above one after the branch point](figures/hybrid-opposite-multipliers.png)

The rotor behaves as on [short bearings](short.md#opposite-unbalances). The two paths separate
at a lower speed, 6.636 instead of 7.279, and the eccentricity ratios are larger. At
\(\Omega^* = 30\) that of the second journal is 0.96, above the onset of contact, but this
motion is unstable.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run mis:hybrid --map 2 --phase 90 --contact --show
    ```

    Takes about 7 minutes. Prints the range of speed and unbalance of each curve. The
    diagrams are `map.png` and `onset.png` in
    `build/mis-hybrid-contact/map_load=2_phase=90_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 and phase 90 degrees on hybrid bearings: one region of period doubling begins near speed 2.5 and extends beyond unbalance 0.3, and a second one begins near speed 3.7 and closes at unbalance 0.23](figures/hybrid-map.png)

![The same map near the onset of whirl: a short curve of torus bifurcations leads from each of the two Hopf points to a region of period doubling](figures/hybrid-onset.png)

The [map](../index.md#stability-maps) has the same structure as that for
[short bearings](short.md#stability-map), with one region of period doubling for each motion:

- **Cylindrical motion.** The region begins at \(a^* = 0.040\) and extends beyond the largest
  calculated unbalance. Its left curve lies between \(\Omega^* = 2.24\) and 2.5 and limits the
  motion of period 1 that is reached from low speed.
- **Conical motion.** The region begins at \(a^* = 0.025\) and closes at 0.228, near
  \(\Omega^* = 10\). A curve of torus bifurcations leaves it at \(a^* = 0.21\). The motion of
  period 1 is already unstable there.
- **Incomplete curves.** Four fold curves of period 2 end within the map, because AUTO did not
  converge there; the command gives a warning for them.

## Limitations

- The hybrid bearing is an [approximation](../../theory/bearings/hybrid.md) of a finite bearing; the
  [Galerkin bearing](galerkin.md) is more accurate. The largest difference concerns opposite
  unbalances with \(a^* = 0.2\) and \(F_0^* \ge 1\), whose stable range is much smaller there.
- The [limitations](short.md#limitations) that concern the rotor, the followed branches and
  the integrated motions apply here as well.
