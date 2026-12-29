# Symmetric rotor on short bearings

This page shows how the [symmetric rotor](../../theory/rotors/symmetric.md) moves on
[short bearings](../../theory/bearings/short.md): first without unbalance, then with
unbalance for single cases, and finally for all loads and unbalances. The equilibria and
periodic motions were calculated with AUTO-07p, and the quasi-periodic and chaotic ones by
[integration in time](../../numerics/integration.md), for \(\kappa = \tfrac12\), or \(L/D = 1\), with loads from
\(F_0^* = 0.5\) to 8, unbalances from \(a^* = 0\) to 0.6 and speeds from
\(\Omega^* = 0.01\) to 30. A branch ends where \(\varepsilon\) reaches 0.99, or
0.999 with asperity contact.

[Results](../index.md) explains how to run the commands and read the diagrams,
and [Accuracy](../../numerics/accuracy.md) discusses the numerical settings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --show
    ```

    Takes about 3 seconds. Prints the speed, eccentricity ratio and whirl frequency
    at the Hopf point of each load. The diagram is
    `build/sym-short/plots/equilibria.png`.

![Eccentricity ratio against speed for nine loads: each curve falls with increasing speed and becomes unstable at a Hopf point, at a speed between 2.5 and 2.8](figures/short-equilibria.png)

- **Equilibrium.** The journal rests near the wall at low speed and approaches the
  bearing center with increasing speed, because the load capacity
  is proportional to the speed. A heavier load needs a larger eccentricity ratio.
- **Loss of stability.** Every equilibrium becomes unstable at one Hopf point and
  remains unstable up to the highest speed. Above
  \(\Omega^* \approx 2.76\) a rotor with any of these loads therefore whirls.
- **Small influence of the load.** The load increases by a factor 16, but the
  Hopf speed varies only between 2.53 and 2.76, with the minimum near
  \(F_0^* = 6\).
- **Comparison.** Speed, eccentricity ratio and whirl frequency at the Hopf points
  agree in all digits with the
  [table on the theory page](../../theory/rotors/symmetric.md#equilibrium-and-its-stability),
  which was calculated without AUTO.

## Whirl without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --load 1 --unbalance 0 --show
    mise run sym:short --unbalance 0 --show            # all nine loads
    ```

    Takes about 3 seconds for one load and 6 seconds for all. The Hopf point is
    `HB` on the branch `equilibria`, and the folds are `LP` on the branch `whirl`. The
    figures are `diagram.png`, `orbits.png` and `multipliers.png` in
    `build/sym-short/load=1_unbalance=0_kappa=0.5/plots/`. The nine loads are the first
    column of the [grid](#all-loads-and-unbalances) below.

![Eccentricity ratio against speed for load 1 without unbalance: at the Hopf point at speed 2.74 an unstable branch of whirl turns back to a fold at speed 2.61, and continues from there as stable whirl with a large eccentricity](figures/short-whirl-diagram.png)

For \(F_0^* = 1\) the Hopf bifurcation at \(\Omega^* = 2.7353\) is
[subcritical](../../theory/rotors/symmetric.md#onset-of-whirl). The whirl is
unstable between the Hopf point and the fold at \(\Omega^* = 2.6140\), where its
eccentricity ratio is already 0.69.
Between these speeds a disturbance decides whether the rotor whirls. Stable whirl
grows quickly with the speed and reaches \(\varepsilon = 0.99\) at
\(\Omega^* = 5.36\). Without unbalance nothing limits the whirl in this model
before the journal practically touches the wall.

![Path of the journal for load 1 without unbalance: a circle of radius 0.67 at the fold, and one that nearly touches the wall at the last calculated speed](figures/short-whirl-orbits.png)

![Floquet multipliers of the whirl with the unit circle: all are real, and one passes through plus one at the fold](figures/short-whirl-multipliers.png)

The path is almost a circle around the center of the bearing. One multiplier of every orbit
is equal to 1. Another one lies outside the unit circle between the Hopf point and the fold,
passes through 1 there, and remains inside.

For \(F_0^* = 2\) and 3 the bifurcation is supercritical, but the whirl passes two
folds shortly afterwards. For \(F_0^* = 2\) these lie at \(\Omega^* = 2.7096\) and
2.6773. The amplitude therefore jumps at these loads as well. Only from
\(F_0^* = 4\) does it grow without a jump.

## Unbalance and period doubling

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --load 2 --unbalance 0.2 --integrate --show
    ```

    Takes about 20 seconds. The period doublings are `PD` on the branch `rotation`,
    and the fold is the first `LP` on the branch `period-2`. The speeds of the
    quasi-periodic motion are at the end of the output. The figures are `diagram.png`,
    `orbits.png`, `multipliers.png` and `sections.png` in
    `build/sym-short/load=2_unbalance=0.2_kappa=0.5/plots/`.

![Eccentricity ratio against speed for load 2 and unbalance 0.2: the motion of period 1 becomes unstable at speed 2.40, where a stable branch of period 2 begins; it has a fold at speed 13.8 and returns as an unstable branch to the motion of period 1 at speed 3.96; from the fold on gray points show a quasi-periodic motion](figures/short-doubling-diagram.png)

Unbalance forces the rotor to move with the period of the rotation (period 1). For
\(F_0^* = 2\) and \(a^* = 0.2\) this motion becomes unstable at
\(\Omega^* = 2.3964\) by a period doubling, somewhat below the speed 2.6712 at which
the balanced rotor begins to whirl. The rotor then repeats its motion after two
revolutions. This is the counterpart of the half-speed whirl, locked to exactly
half the rotational speed. The motion of period 2 is stable up to a fold at
\(\Omega^* = 13.80\) and returns as an unstable branch to the second period
doubling at \(\Omega^* = 3.9599\).

![Path of the journal for load 2 and unbalance 0.2: a small ellipse below the center at both period doublings, a small circle at speed 30, and a large loop with a dent at the fold of the motion of period 2](figures/short-doubling-orbits.png)

![Floquet multipliers of the motions of period 1 and 2 with the unit circle: for period 1 a multiplier passes through minus one at each period doubling, for period 2 one passes through plus one at the fold](figures/short-doubling-multipliers.png)

The motion of period 1 remains small, while the path of period 2 surrounds the center of
the bearing at a much larger distance. The multipliers confirm the types of the
bifurcations: they pass through \(-1\) at the period doublings (stars) and through 1 at the
fold (circle).

**Above the fold** none of the periodic motions is stable. The rotor continues to whirl,
but the whirl is no longer locked to half the speed: the motion is
[quasi-periodic](../../numerics/integration.md#type-of-the-motion) at all calculated speeds
from 13.96 to 30. The eccentricity ratio varies between the revolutions, near the fold
from 0.79 to 0.82. Its largest value grows to 0.87 at the last speed. There is no jump at the
fold: the points continue where the branch of period 2 ends. With falling speed the
motion remains quasi-periodic down to the fold as well.

![Position of the journal once per revolution at speed 21.7: the points form a closed curve around the center of the bearing](figures/short-doubling-sections.png)

The positions after each revolution lie on a closed curve, the section of a torus. The
rotor thus never repeats its motion exactly.

## Cascade of period doublings

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --load 6 --unbalance 0.4 --integrate --show
    ```

    Takes about 20 seconds. The table below lists the points `PD` of the branches
    `rotation`, `period-2`, `period-4` and `period-8`. The ranges of the integrated motions
    are at the end of the output. The figures are
    `diagram.png`, `orbits.png`, `multipliers.png` and `sections.png` in
    `build/sym-short/load=6_unbalance=0.4_kappa=0.5/plots/`.

![Eccentricity ratio against speed for load 6 and unbalance 0.4: branches of period 2, 4 and 8, each beginning and ending at period doublings of the previous one, a cloud of gray points of a chaotic motion between speeds 4.4 and 6.0, and black points of a motion of period 1 with a larger eccentricity above speed 8.1](figures/short-cascade-diagram.png)

For heavy loads the motion of period 2 becomes unstable by a period doubling as
well, and so does the motion of period 4 that follows:

| Motion | First period doubling | Second period doubling |
|---|---|---|
| Period 1 | 3.1186 | 5.1354 |
| Period 2 | 3.9388 | 6.7721 |
| Period 4 | 4.2376 | 6.2243 |
| Period 8 | 4.3126 | 6.0985 |

The distances between successive doublings decrease by the factors 2.75 and 3.98
with increasing speed, and by 4.36 with decreasing speed from the other side. In
an infinite cascade the factor approaches the Feigenbaum constant 4.669. If that
is reached directly after the last calculated doubling, the cascades end near
\(\Omega^* = 4.33\) and 6.06. Between these speeds [chaotic motion](#chaotic-motion) is
therefore to be expected. Above \(\Omega^* = 6.7721\) the motion of
period 2 is stable again, up to its fold at 8.1326.

![Path of the journal inside the bearing circle at each bifurcation: one closed loop for period 1, and two, four and eight loops for the doubled periods](figures/short-cascade-orbits.png)

The paths of the journal show the doublings. The motion of period 2 consists of a
large and a small loop, which split up in every following doubling. No path
exceeds an eccentricity ratio of 0.78.

![Floquet multipliers of the four branches with the unit circle: at each period doubling a multiplier passes through minus one](figures/short-cascade-multipliers.png)

The Floquet multipliers of all points on each branch confirm the type of the
bifurcations: at each period doubling (star) one multiplier passes through
\(-1\). One multiplier of every orbit is equal to 1. The multipliers of the motion
of period 1 meet outside the unit circle after the second doubling and remain
there, so this motion does not become stable again.

### Chaotic motion

The integration in time confirms the estimate from the cascades:

| Speed \(\Omega^*\) | Motion |
|---|---|
| 4.330 | Period 32, the next steps of the cascade |
| 4.366 to 5.545 | Chaotic |
| 5.581 to 5.688 | Periodic, with period 4, 8 and 16 |
| 5.723 to 6.045 | Chaotic |
| 6.081 | Period 16, a step of the other cascade |

![Positions of the journal once per revolution at six speeds: 32 points in four groups at speed 4.33, a scattered set on folded curves at 4.97, four points at 5.62, sixteen points in four groups at 5.69, two short arcs at 5.90, and one point at 18.8](figures/short-cascade-sections.png)

- **Limits.** Chaos lies between the ends of the two cascades. The largest eccentricity ratio in
  a revolution then varies irregularly between about 0.5 and 0.8, so no two revolutions are
  alike. The motion remains farther from the wall than the motion of period 1
  described below.
- **Structure.** The sections fill folded curves instead of an area. At
  \(\Omega^* = 5.90\) the points lie in two separate pieces, which the journal visits
  alternately: the chaotic motion still has the rhythm of period 2, from which it arose.
- **Periodic window.** Near \(\Omega^* = 5.6\) the rotor moves periodically, with period 4.
  This motion doubles its period again with increasing speed. It is not one of the
  branches of AUTO, because it has another eccentricity.
- **A jump above the fold.** Behind the fold of period 2 at 8.1326 the rotor does not whirl
  quasi-periodically, as for \(F_0^* = 2\), but jumps to another motion of period 1. Its
  eccentricity ratio is 0.86 at first and 0.93 at \(\Omega^* = 30\). AUTO did not find
  this motion, because no branch leads there from low speed. The
  [stability map](#stability-map) shows such a second motion of period 1 for
  \(F_0^* = 2\).

## All loads and unbalances

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --sweep --integrate --show
    ```

    Takes about 2.5 minutes. Prints the special points of all 63 cases, in which `TR` is
    a torus bifurcation, and the ranges of the integrated motions. The grid is `build/sym-short/plots/overview.png`. A single
    case opens with `--load` and `--unbalance`, as above.

![Grid of 63 bifurcation diagrams, with a load per row and an unbalance per column: whirl without unbalance, branches of period 2 for unbalances up to 0.4, and only stable motion of period 1 for unbalances of 0.5 and 0.6; gray and black points show quasi-periodic, chaotic and other periodic motions at the speeds above the last stable branch](figures/short-overview.png)

- **Small unbalance, \(a^* = 0.1\).** The motion resembles that of the balanced
  rotor. The first of two period doublings lies near the speed at which whirl
  begins, and the motion of period 2 reaches eccentricity ratios above 0.9.
- **Moderate unbalance, \(a^* = 0.2\) to 0.4.** With increasing unbalance the
  first period doubling moves to higher speeds for light loads, and the motion of
  period 2 reaches smaller eccentricity ratios. For the lightest loads,
  \(F_0^* \le 1\) at \(a^* = 0.3\) and \(F_0^* = 1\) to 3 at \(a^* = 0.4\), the
  motion of period 1 loses its stability by a torus bifurcation instead, at speeds
  between 6.7 and 21. For \(F_0^* = 0.5\) and \(a^* = 0.4\) it remains stable.
- **Period 4 and longer** occurs only for \(F_0^* \ge 6\) with \(a^* = 0.3\) or 0.4.
- **Large unbalance, \(a^* \ge 0.5\).** The motion of period 1 that is reached from
  low speed is stable at all calculated speeds. The unbalance suppresses the
  whirl, but at the price of a large eccentricity ratio: at \(\Omega^* = 30\) it is
  between 0.7 and 0.95. The [stability map](#stability-map) shows that a second
  motion with a smaller eccentricity can exist.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** follows the loss of stability of period 2 for all loads at
  \(a^* \le 0.2\), and for most at \(a^* = 0.3\). It continues the whirl
  without a jump, up to the last speed. Its eccentricity ratio is largest for the
  smallest unbalance: at \(\Omega^* = 30\) it is between 0.92 and 0.96 for
  \(a^* = 0.1\).
- **Locked whirl.** At some speeds the whirl repeats after 3, 5, 7 or more
  revolutions. For \(a^* = 0.3\) and \(F_0^* \ge 6\) the period 3 even holds over a range of
  speeds, for \(F_0^* = 8\) from 20.3 to 22.6. The whirl frequency then is
  a fixed fraction of the speed.
- **Chaotic motion** occurs only for \(a^* = 0.4\). For \(F_0^* \ge 6\) it lies
  between the cascades. This range moves to lower speeds with increasing load, and for
  \(F_0^* = 8\) it begins at \(\Omega^* = 3.2\). For \(F_0^* = 3\) to 5 chaos was only found at
  single speeds.
- **Jump to period 1.** At \(a^* = 0.4\) and \(F_0^* \ge 3\) the rotor finally moves with
  period 1 and a large eccentricity, as for the larger unbalances. For \(F_0^* = 7\) and 8 this
  motion also occurs within the range of the cascades, so the state of the rotor depends on
  how it got there. The same holds for \(F_0^* = 3\) between
  \(\Omega^* \approx 13\) and 22, and for \(F_0^* = 4\) between 11 and 14: with falling speed
  the rotor keeps the motion of period 1, and with rising speed it whirls.

## Asperity contact

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --load 2 --unbalance 0.1 --contact --show
    mise run sym:short --sweep --contact --integrate --show  # all 63 cases
    mise run sym:short --load 2 --unbalance 0.1 --friction 0.15
    ```

    Takes about 15 seconds for one case and 3 minutes for all. The folds are `LP` on
    the branch `period-2`. The figures of the case are `diagram.png`,
    `orbits.png` and `multipliers.png` in
    `build/sym-short-contact/load=2_unbalance=0.1_kappa=0.5/plots/`, those with friction are
    in the directory with `_friction=0.15` behind this name, and the grid is
    `build/sym-short-contact/plots/overview.png`.

![Eccentricity ratio against speed for load 2 and unbalance 0.1 with contact: the stable branch of period 2 reaches a fold at speed 15.6 and returns as an unstable branch, with an eccentricity ratio of at most 0.97, to the motion of period 1](figures/short-contact-diagram.png)

Without contact, the motion of period 2 at \(a^* = 0.1\) runs against the wall for
every load. AUTO has to stop there, before it reaches the end of the branch. With
[asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\)) the surfaces carry a part of the load above
\(\varepsilon \approx 0.94\), and all nine branches close. For
\(F_0^* = 2\) the stable motion of period 2 ends at a fold at
\(\Omega^* = 15.65\), with \(\varepsilon = 0.923\). The unstable part passes
\(\varepsilon = 0.97\) and returns to the second period doubling.

![Path of the journal for load 2 and unbalance 0.1 with contact: small ellipses for period 1, and large circles close to the wall at the folds of period 2 at speeds 15.6 and 2.74](figures/short-contact-orbits.png)

![Floquet multipliers of the motions of period 1 and 2 with contact and the unit circle: period doublings at minus one, and folds and the branch point at plus one](figures/short-contact-multipliers.png)

![Grid of 63 bifurcation diagrams with contact, with a load per row and an unbalance per column: the branches of period 2 for unbalance 0.1 now return to the motion of period 1](figures/short-contact-overview.png)

- **Where contact matters.** The motions with \(a^* \ge 0.2\) stay below the
  onset of contact, except that of period 1 near the first speed and with a large
  unbalance. Their bifurcations agree within
  \(2\cdot10^{-5}\) of the speed with those without contact.
- **Whirl without unbalance.** Contact slows down the approach to the wall, but
  does not prevent it. The whirl reaches \(\varepsilon = 0.999\) at
  \(\Omega^* = 13.1\) for \(F_0^* = 1\) and at 10.0 for \(F_0^* = 8\). Without
  contact this happens at 9.5 for both; this value follows from a study file with
  `largest_eccentricity = 0.999`. The centrifugal force on the rotor grows with the load
  and the square of the speed, whereas the contact force at the wall is
  [limited](../../theory/bearings/contact.md#force). It therefore has less
  effect for a heavy rotor.
- **Integrated motions.** Contact does not change them noticeably: their types agree at
  nearly all speeds, and their largest eccentricity ratios within 0.004. Exceptions
  are three single speeds, with a long period or weak chaos.
- **Friction.** With \(\mu_c = 0.15\) the bifurcations at \(F_0^* = 2\) and
  \(a^* = 0.1\) hardly change: the upper fold moves from 15.649 to 15.645. The
  friction force is directed against the rotation, and thus also against the whirl,
  which has the same direction. It delays the approach to the wall: for
  \(F_0^* = 2\) without unbalance, \(\varepsilon = 0.999\) is reached at 16.2
  instead of 11.5. No backward whirl branches off from the motions that were
  calculated.

![Eccentricity ratio against speed for load 2 and unbalance 0.1 with contact and friction: the same branches as without friction, with the upper fold at speed 15.6](figures/short-friction-diagram.png)

![Path of the journal with contact and friction at the same special points as without friction](figures/short-friction-orbits.png)

![Floquet multipliers of the motions of period 1 and 2 with contact and friction](figures/short-friction-multipliers.png)

These figures with friction can hardly be distinguished from those without it.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --map 2 --contact --show
    ```

    Takes about 1 minute. Prints the range of speed and unbalance of each curve. The
    two diagrams are `map.png` and `onset.png` in
    `build/sym-short-contact/map_load=2_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2: period doublings enclose a region between unbalance 0.03 and 0.39; above it, torus bifurcations and a wedge of two folds of period 1 extend to high speed](figures/short-map.png)

For one load the map combines the diagrams of all unbalances:

- **Loss of stability.** With increasing speed the motion of period 1 becomes unstable
  at the left period-doubling curve, near \(\Omega^* = 2.4\) for unbalances up to
  about 0.23. For larger unbalances the critical speed increases. Between
  \(a^* = 0.346\) and 0.440 a torus bifurcation takes over. To the right
  of these curves the motion of period 1 that is reached from low speed does
  not become stable again. Above 0.440 it remains stable.
- **Period 2.** The left fold curve and the period-doubling curve nearly coincide, so
  the motion of period 2 appears almost together with the loss of stability. It
  disappears at the first fold to the right of it. The speed of this fold does not
  change steadily with the unbalance: it is 15.6 for \(a^* = 0.1\), 12.3 for
  0.13, 13.8 for 0.2 and 9.6 for 0.3. Between the last two fold curves on the right
  a narrow gap remains near \(a^* = 0.158\), in which the motion of period 2 exists
  up to \(\Omega^* = 29\).
- **Two motions of period 1.** Two fold curves of period 1 meet in a cusp at
  \(\Omega^* = 7.28\) and \(a^* = 0.440\). Between them three motions exist at the
  same speed and unbalance: one with a large eccentricity, which is stable, one with
  a small eccentricity, which is stable only above the torus curve, and an unstable
  one in between. At \(\Omega^* = 25\) the large motion exists from
  \(a^* = 0.377\) and the small one is stable from 0.539 to 0.563.
- **Consequence.** An unbalance of 0.5 keeps the motion stable if the speed
  increases from zero. A rotor with a smaller unbalance that has already lost
  its stability does not necessarily reach that motion, although it exists.

![The same map near the onset of whirl: a short curve of torus bifurcations connects the Hopf point at speed 2.67 with the period-doubling curve at unbalance 0.032](figures/short-onset.png)

Near the Hopf point of the balanced rotor the map shows how whirl changes into a
motion of period 2. For \(a^* < 0.0317\) the motion of period 1 becomes unstable by a
torus bifurcation: the rotor whirls with a frequency that has no fixed ratio to the
speed. Its curve begins at the Hopf point at \(\Omega^* = 2.6712\). It ends on
the period-doubling curve, where the whirl frequency is exactly half the speed. A
larger unbalance locks the whirl to this ratio.

## Comparison with an earlier calculation

!!! example "Reproduce this result"

    ```sh
    mise run test:sweep
    mise run sym:short --load 6 --unbalance 0.1   # the cases with new points
    mise run sym:short --load 8 --unbalance 0.3
    mise run sym:short --load 8 --unbalance 0.4
    ```

    The figures are `diagram.png`, `orbits.png` and `multipliers.png` in the directory of
    each case in `build/sym-short/`. The first command takes about 5 minutes. It calculates the 61 cases, and those of the
    [misaligned rotor](../misaligned/short.md#comparison-with-an-earlier-calculation), and fails if a
    bifurcation is missing, or if its speed or eccentricity ratio differs by more
    than the required 0.1 %. The others print the points that were missing in 2014.
    The number of bifurcations and the largest difference below come from a separate
    evaluation of the sweep; no task prints them.

The same 61 cases, all but \(F_0^* = 7\) and 8 with \(a^* = 0.6\), were calculated
in 2014 with AUTO and another implementation of the equations. All 174 Hopf
points, period doublings, folds and torus bifurcations of that calculation with
\(\varepsilon < 0.99\) were found again. Their speeds differ by at most
\(1.3\cdot10^{-5}\), relative to the speed.

The new calculation finds more in three cases.

**Load 6, unbalance 0.1.** The first period doubling at \(\Omega^* = 2.5334\) and its
branch of period 2 were missing. This branch carries the stable motion between 2.466 and
the fold at 13.695:

![Eccentricity ratio against speed for load 6 and unbalance 0.1: two branches of period 2 begin at the period doublings at speeds 2.53 and 2.75, the first one is stable up to a fold at 13.7](figures/short-load-6-0.1-diagram.png)

![Path of the journal at the special points for load 6 and unbalance 0.1: small ellipses for period 1 and large circles for both motions of period 2](figures/short-load-6-0.1-orbits.png)

![Floquet multipliers of the three branches for load 6 and unbalance 0.1: a complex pair of the second branch of period 2 passes the unit circle at a torus bifurcation](figures/short-load-6-0.1-multipliers.png)

**Load 8, unbalance 0.3.** The motion of period 4 has two further period doublings, at
3.4815 and 4.0824. Between them it is unstable, and a motion of period 8 is stable:

![Eccentricity ratio against speed for load 8 and unbalance 0.3: a branch of period 4 between speeds 2.87 and 5.37, which is replaced by period 8 between 3.48 and 4.08](figures/short-load-8-0.3-diagram.png)

![Path of the journal at the special points for load 8 and unbalance 0.3: one loop for period 1, two for period 2 and four for period 4; the loops of period 8 nearly coincide with those of period 4](figures/short-load-8-0.3-orbits.png)

![Floquet multipliers of the five branches for load 8 and unbalance 0.3: a multiplier of period 4 leaves the unit circle slightly at minus one and returns](figures/short-load-8-0.3-multipliers.png)

**Load 8, unbalance 0.4.** The second period doubling of the motion of period 8, at 6.8085,
was missing:

![Eccentricity ratio against speed for load 8 and unbalance 0.4: branches of period 2, 4 and 8, of which period 8 begins at speed 3.09 and ends at 6.85](figures/short-load-8-0.4-diagram.png)

![Path of the journal at the special points for load 8 and unbalance 0.4: two, four and eight loops for the doubled periods](figures/short-load-8-0.4-orbits.png)

![Floquet multipliers of the four branches for load 8 and unbalance 0.4: at each period doubling one passes through minus one](figures/short-load-8-0.4-multipliers.png)

## Limitations

- At \(L/D = 1\) the short bearing overestimates the load capacity, so the
  values are [qualitative](../../theory/bearings/short.md#validity).
- Without contact, results above \(\varepsilon \approx 0.94\) only show that the
  journal approaches the wall. With contact they depend on the values of
  \(c_\mathrm{GW}\) and \(\Lambda\), which were not varied.
- Without contact, one fold curve of period 2 in the map has a gap at a state
  [without pure squeeze velocity](../../numerics/accuracy.md#stability-maps).
- The [integration](../../numerics/integration.md#limitations) is only used where no calculated
  motion is stable, so quasi-periodic and chaotic motions next to a stable one are not
  shown. The grids have only 10 speeds per range and direction, between which other
  motions can occur.
- Branches that are not connected to the ones shown are only found by the integration,
  as single points.
