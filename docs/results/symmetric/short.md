# Symmetric rotor on short bearings

This page shows how the [symmetric rotor](../../theory/rotors/symmetric.md) moves on
[short bearings](../../theory/bearings/short.md): first without unbalance, then with
unbalance for single cases, and finally for all loads and unbalances. The motion
was calculated with AUTO-07p for \(\kappa = \tfrac12\), or \(L/D = 1\), with loads from
\(F_0^* = 0.5\) to 8, unbalances from \(a^* = 0\) to 0.6 and speeds from
\(\Omega^* = 0.01\) to 30. A branch ends where \(\varepsilon\) reaches 0.99.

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
    diagram is `diagram.png` in `build/sym-short/load=1_unbalance=0_kappa=0.5/plots/`.

![Eccentricity ratio against speed for load 1 without unbalance: at the Hopf point at speed 2.74 an unstable branch of whirl turns back to a fold at speed 2.61, and continues from there as stable whirl with a large eccentricity](figures/short-whirl.png)

For \(F_0^* = 1\) the Hopf bifurcation at \(\Omega^* = 2.7353\) is
[subcritical](../../theory/rotors/symmetric.md#onset-of-whirl). The whirl is
unstable between the Hopf point and the fold at \(\Omega^* = 2.6140\), where its
eccentricity ratio is already 0.69.
Between these speeds a disturbance decides whether the rotor whirls. Stable whirl
grows quickly with the speed and reaches \(\varepsilon = 0.99\) at
\(\Omega^* = 5.36\). Without unbalance nothing limits the whirl in this model
before the journal practically touches the wall.

For \(F_0^* = 2\) and 3 the bifurcation is supercritical, but the whirl passes two
folds shortly afterwards. For \(F_0^* = 2\) these lie at \(\Omega^* = 2.7096\) and
2.6773. The amplitude therefore jumps at these loads as well. Only from
\(F_0^* = 4\) does it grow without a jump.

## Unbalance and period doubling

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --load 2 --unbalance 0.2 --show
    ```

    Takes about 11 seconds. The period doublings are `PD` on the branch `rotation`,
    and the fold is the first `LP` on the branch `period-2`. The diagram is
    `diagram.png` in `build/sym-short/load=2_unbalance=0.2_kappa=0.5/plots/`.

![Eccentricity ratio against speed for load 2 and unbalance 0.2: the motion of period 1 becomes unstable at speed 2.40, where a stable branch of period 2 begins; it has a fold at speed 13.8 and returns as an unstable branch to the motion of period 1 at speed 3.96](figures/short-doubling.png)

Unbalance forces the rotor to move with the period of the rotation (period 1). For
\(F_0^* = 2\) and \(a^* = 0.2\) this motion becomes unstable at
\(\Omega^* = 2.3964\) by a period doubling, somewhat below the speed 2.6712 at which
the balanced rotor begins to whirl. The rotor then repeats its motion after two
revolutions. This is the counterpart of the half-speed whirl, locked to exactly
half the rotational speed. The motion of period 2 is stable up to a fold at
\(\Omega^* = 13.80\) and returns as an unstable branch to the second period
doubling at \(\Omega^* = 3.9599\). At higher speeds none of the calculated motions
is stable; the rotor can then perform a quasi-periodic or chaotic motion, which
AUTO does not follow.

## Cascade of period doublings

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --load 6 --unbalance 0.4 --show
    ```

    Takes about 15 seconds. The table below lists the points `PD` of the branches
    `rotation`, `period-2`, `period-4` and `period-8`. The three figures are
    `diagram.png`, `orbits.png` and `multipliers.png` in
    `build/sym-short/load=6_unbalance=0.4_kappa=0.5/plots/`.

![Eccentricity ratio against speed for load 6 and unbalance 0.4: branches of period 2, 4 and 8, each beginning and ending at period doublings of the previous one](figures/short-cascade-diagram.png)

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
\(\Omega^* = 4.33\) and 6.06. Between these speeds chaotic motion is therefore to
be expected, but AUTO cannot show it. Above \(\Omega^* = 6.7721\) the motion of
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

## All loads and unbalances

!!! example "Reproduce this result"

    ```sh
    mise run sym:short --sweep --show
    ```

    Takes about 2 minutes. Prints the special points of all 63 cases, in which `TR` is
    a torus bifurcation. The grid is `build/sym-short/plots/overview.png`. A single
    case opens with `--load` and `--unbalance`, as above.

![Grid of 63 bifurcation diagrams, with a load per row and an unbalance per column: whirl without unbalance, branches of period 2 for unbalances up to 0.4, and only stable motion of period 1 for unbalances of 0.5 and 0.6](figures/short-overview.png)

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
- **Large unbalance, \(a^* \ge 0.5\).** The motion of period 1 is stable at all
  calculated speeds. The unbalance suppresses the whirl, but at the
  price of a large eccentricity ratio: at \(\Omega^* = 30\) it is between 0.7 and
  0.95.

## Comparison with an earlier calculation

!!! example "Reproduce this result"

    ```sh
    mise run test:sweep
    mise run sym:short --load 6 --unbalance 0.1   # the cases with new points
    mise run sym:short --load 8 --unbalance 0.3
    mise run sym:short --load 8 --unbalance 0.4
    ```

    The first command takes about 2 minutes. It calculates the 61 cases and fails if a
    bifurcation is missing, or if its speed or eccentricity ratio differs by more
    than the required 0.1 %. The others print the points that were missing in 2014.
    The number of bifurcations and the largest difference below come from a separate
    evaluation of the sweep; no task prints them.

The same 61 cases, all but \(F_0^* = 7\) and 8 with \(a^* = 0.6\), were calculated
in 2014 with AUTO and another implementation of the equations. All 174 Hopf
points, period doublings, folds and torus bifurcations of that calculation with
\(\varepsilon < 0.99\) were found again. Their speeds differ by at most
\(1.3\cdot10^{-5}\), relative to the speed.

The new calculation finds more in three cases. For \(F_0^* = 6\) and \(a^* = 0.1\), the
first period doubling at \(\Omega^* = 2.5334\) and its branch of period 2 were
missing. For \(F_0^* = 8\) and \(a^* = 0.3\), the motion of period 4 has two
further period doublings, at 3.4815 and 4.0824. For \(F_0^* = 8\) and
\(a^* = 0.4\), the second period doubling of the motion of period 8, at 6.8085, was
missing.

## Limitations

- At \(L/D = 1\) the short bearing overestimates the load capacity, so the
  values are [qualitative](../../theory/bearings/short.md#validity).
- The surfaces do not touch in this model. In a real bearing the asperities
  carry a part of the load at large eccentricity ratios. Results above about 0.9,
  such as the whirl without unbalance and all motions of period 2 with
  \(a^* = 0.1\), therefore only show that the journal approaches the wall.
- Quasi-periodic and chaotic motions are not calculated, nor are branches that are
  not connected to the ones shown.
