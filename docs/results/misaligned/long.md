# Misaligned rotor on long bearings

This page shows how the [misaligned rotor](../../theory/rotors/misaligned.md) moves on
[long bearings](../../theory/bearings/long.md), for the same rotor, loads, unbalances and
phases as on [short bearings](short.md). The slenderness of the bearings has no influence on them; that of the rotor is
\(\kappa = \tfrac12\). A branch begins at \(\Omega^* = 0.01\) and
ends at 30, or where \(\varepsilon\) reaches 0.99 in one of the bearings, and 0.999 with
[asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction).

[Results](../index.md) explains how to run the commands and
[how to read the diagrams](../index.md#two-journals), and
[Accuracy](../../numerics/accuracy.md) discusses the numerical settings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run mis:long --show
    ```

    Takes about 2 seconds. Prints the speed, eccentricity ratio, whirl frequency and mode
    at both Hopf points of each load. The diagram is
    `build/mis-long/plots/equilibria.png`.

![Eccentricity ratio against speed for three loads: each curve falls steeply with increasing speed, becomes unstable at the Hopf point of the cylindrical motion at a speed near 2.0 and has a second Hopf point, of the conical motion, near 2.8](figures/long-equilibria.png)

- **Order of the Hopf points.** The cylindrical motion becomes unstable at
  \(\Omega^* = 1.9557\), 1.9594 and 1.9740 for the three loads, and the conical one at
  2.8441, 2.8467 and 2.8570. As on short bearings, the tilt does not lower the speed at which
  the rotor begins to whirl.
- **Comparison.** The values agree in all digits with the
  [tables](../../theory/rotors/misaligned.md#equilibrium-and-its-stability) on the theory
  pages, which were calculated without AUTO.

## All loads, unbalances and phases

!!! example "Reproduce this result"

    ```sh
    mise run mis:long --sweep --contact --integrate --show
    ```

    Takes about 16 minutes. Prints the special points of all 48 cases and the ranges of the
    integrated motions. The grids are
    `overview_load=0.5.png`, `overview_load=1.png` and `overview_load=2.png` in
    `build/mis-long-contact/plots/`. A single case opens with `--load`, `--unbalance` and
    `--phase`.

![Grid of bifurcation diagrams for load 0.5 with contact, with a phase per row and an unbalance per column, colored by the conical share](figures/long-contact-overview-0.5.png)

![The same grid for load 1](figures/long-contact-overview-1.png)

![The same grid for load 2](figures/long-contact-overview-2.png)

The table gives the speed at which the motion of period 1 that is reached from low speed
becomes unstable for the first time. Without a letter this is a period doubling; T is a torus
bifurcation:

| \(F_0^*,\ a^*\) | 0° | 22.5° | 45° | 90° | 180° |
|---|---|---|---|---|---|
| 0.5, 0.1 | 1.818 | 1.820 | 1.825 | 1.846 | 1.932 T |
| 1, 0.1 | 1.822 | 1.824 | 1.829 | 1.851 | 1.935 T |
| 2, 0.1 | 1.837 | 1.839 | 1.844 | 1.868 | 1.946 T |
| 0.5, 0.2 | 1.754 | 1.756 | 1.763 | 1.793 | 1.926 T |
| 1, 0.2 | 1.754 | 1.757 | 1.764 | 1.795 | 1.926 T |
| 2, 0.2 | 1.759 | 1.762 | 1.769 | 1.801 | 1.929 T |
| 0.5, 0.3 | 1.781 | 1.785 | 1.800 | 1.879 | 24.82 T |
| 1, 0.3 | 1.775 | 1.780 | 1.795 | 1.870 | 12.42 T |
| 2, 0.3 | 1.762 | 1.767 | 1.783 | 1.855 | 6.283 T |

- **Early loss of stability.** Up to 90° the motion of period 1 always becomes unstable
  between 1.75 and 1.88, close to the Hopf point of the balanced rotor. The phase and the
  unbalance have little influence. The whirl that follows is cylindrical for
  \(a^* \le 0.2\), with eccentricity ratios above 0.9.
- **Return to a stable motion.** For \(a^* = 0.3\) the motion of period 2 forms a closed arc
  for \(F_0^* = 0.5\) and 1. It returns to the motion of period 1 between 2.9 and 3.7,
  which is then stable up to a torus bifurcation near 11 to 12 for \(F_0^* = 0.5\) and 5.6
  to 6.0 for \(F_0^* = 1\). This was not found for short bearings.
- **Opposite unbalances** again give the largest range up to the first loss of stability. For
  \(a^* \le 0.2\) the gain is less than 10%, but for \(a^* = 0.3\) the critical speed increases
  from 1.8 to between 6.3 and 24.8.
- **Unequal journals** occur only for \(F_0^* = 2\), \(a^* = 0.3\) and 180°, at
  \(\Omega^* = 19.51\). They are stable only between a fold at 18.61 and a torus
  bifurcation at 18.64.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** follows the fold of period 2 or the torus bifurcation for every phase and
  lasts up to the highest speed. For \(a^* \le 0.2\) it is almost cylindrical up to a phase of 45°,
  with a conical share of at most 0.11. At 90° and \(a^* = 0.3\) the share is 0.35 to 0.75.
- **Opposite unbalances** do not prevent a large whirl for \(a^* = 0.1\) and 0.2, although they only tilt
  the rotor. Above the torus bifurcation near 1.93 it whirls with period 2 and an eccentricity ratio
  above 0.7, and quasi-periodically at higher speeds. The conical share decreases to 0.05 or
  less near \(\Omega^* = 5.4\): the forced conical motion changes into a cylindrical one. Only for
  \(F_0^* = 2\) and \(a^* = 0.2\) it increases again, up to 0.4. On short bearings this only
  happens for \(a^* = 0.1\).
- **Two motions at one speed.** For \(F_0^* = 0.5\), \(a^* = 0.1\) and 180° the whirl of period 2
  is kept up to \(\Omega^* = 11\) with rising speed, while the quasi-periodic motion is kept down to
  6.8 with falling speed.
- **Chaotic motion** was only found for \(F_0^* = 2\), \(a^* = 0.3\) and 180°, from
  \(\Omega^* = 20.8\) to 21.9.

## Return to the motion of period 1

!!! example "Reproduce this result"

    ```sh
    mise run mis:long --load 0.5 --unbalance 0.3 --phase 22.5 --contact --show
    ```

    Takes about 30 seconds. The period doublings are `PD` and the torus bifurcation is `TR` on the
    branch `rotation`. The figures are `diagram.png`, `orbits.png` and `multipliers.png` in
    `build/mis-long-contact/load=0.5_unbalance=0.3_phase=22.5_kappa=0.5/plots/`.

![Eccentricity ratios of both bearings and conical share against speed for load 0.5, unbalance 0.3 and phase 22.5 degrees: a stable arc of period 2 connects the period doublings at speeds 1.79 and 3.37, and the motion of period 1 is stable from there to a torus bifurcation at 11.35](figures/long-return-diagram.png)

![Motion of the rotor at the special points: small, almost parallel motions of period 1 with a conical share of 0.04 to 0.07](figures/long-return-orbits.png)

![Floquet multipliers of the motions of period 1 and 2 with the unit circle: for period 1 a multiplier leaves the circle at minus one and returns, and later a complex pair leaves it near minus one; those of period 2 remain inside](figures/long-return-multipliers.png)

The rotor passes the range in which it whirls: the motion of period 2 begins at
\(\Omega^* = 1.7854\), reaches an eccentricity ratio of only 0.47 and ends at 3.3715. It is
almost purely cylindrical. The motion of period 1 is then stable again, up to the torus
bifurcation at 11.355.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run mis:long --map 2 --phase 90 --contact --show
    ```

    Takes about 5 minutes. Prints the range of speed and unbalance of each curve. The
    diagrams are `map.png` and `onset.png` in
    `build/mis-long-contact/map_load=2_phase=90_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 and phase 90 degrees on long bearings: a narrow region of period doubling near speed 2 extends beyond unbalance 0.3, and a second one between speeds 2.8 and 5.3 closes at unbalance 0.15](figures/long-map.png)

![The same map near the onset of whirl: a short curve of torus bifurcations leads from each of the two Hopf points to a region of period doubling](figures/long-onset.png)

The [map](../index.md#stability-maps) has the two regions that also occur for
[short bearings](short.md#stability-map), one for each motion:

- **Cylindrical motion.** Torus bifurcations lead from the Hopf point at 1.974 to the region at
  \(a^* = 0.050\). Its left curve lies between \(\Omega^* = 1.80\) and 1.97 for all
  unbalances up to 0.3 and limits the motion of period 1 that is reached from low speed.
- **Conical motion.** The second region begins at \(a^* = 0.019\) and closes at 0.149. A
  curve of torus bifurcations leaves its right end and reaches \(\Omega^* = 20.3\) for
  \(a^* = 0.3\).
- **No return for this load.** In contrast to the lighter rotors above, the motion of period 1 does not
  become stable to the right of the first region for \(a^* = 0.2\) and 0.3. The map shows
  where multipliers cross the unit circle, not how many are outside; the grid shows the
  stability.
- **Incomplete curves.** Two fold curves of period 2 end within the map, because AUTO did not
  converge there; the command gives a warning for them.

## Limitations

- At \(L/D = 1\) the long bearing overestimates the load capacity
  [at small eccentricity](../../theory/bearings/long.md#validity). The results of the
  [hybrid bearing](hybrid.md) are more realistic for this length.
- The [limitations](short.md#limitations) that concern the rotor, the followed branches and
  the integrated motions apply here as well.
