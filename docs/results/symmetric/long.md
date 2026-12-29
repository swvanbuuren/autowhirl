# Symmetric rotor on long bearings

This page shows how the [symmetric rotor](../../theory/rotors/symmetric.md) moves on
[long bearings](../../theory/bearings/long.md), for the same loads and unbalances as
on [short bearings](short.md). The slenderness \(\kappa\) has no influence. A branch
begins at \(\Omega^* = 0.1\) and ends at 30, or where \(\varepsilon\) reaches
0.99, and 0.999 with
[asperity contact](../../theory/bearings/contact.md) (\(c_\mathrm{GW} = 30\),
\(\Lambda = 50\), no friction).

[Results](../index.md) explains how to run the commands and read the diagrams,
and [Accuracy](../../numerics/accuracy.md) discusses the numerical settings.
[Comparison of the bearings](comparison.md) compares the numbers with those of the
other bearings.

## Equilibria without unbalance

!!! example "Reproduce this result"

    ```sh
    mise run sym:long --show
    ```

    Takes about 3 seconds. Prints the speed, eccentricity ratio and whirl frequency
    at the Hopf point of each load. The diagram is
    `build/sym-long/plots/equilibria.png`.

![Eccentricity ratio against speed for nine loads: each curve falls with increasing speed and becomes unstable at a Hopf point, at a speed between 1.95 and 2.19](figures/long-equilibria.png)

- **Loss of stability.** Every equilibrium becomes unstable at one Hopf point. Its speed
  increases with the load, from 1.956 for \(F_0^* = 0.5\) to 2.188 for 8. There is no
  minimum in between, unlike on short bearings.
- **Small eccentricity.** At the Hopf point \(\varepsilon\) is between 0.03 and
  0.37. The long bearing carries more load at small eccentricity than the short one.
- **Comparison.** The values agree in all digits with the
  [table on the theory page](../../theory/rotors/symmetric.md#other-bearings),
  which was calculated without AUTO.
- **Supercritical onset.** The whirl that begins at the Hopf point has no fold for any
  of the loads. Its amplitude grows without a jump, but quickly: the branch
  reaches \(\varepsilon = 0.99\) between \(\Omega^* = 3.59\) and 3.73.

## All loads and unbalances

!!! example "Reproduce this result"

    ```sh
    mise run sym:long --sweep --contact --integrate --show
    mise run sym:long --sweep --integrate --show           # without contact
    ```

    Takes about 4 minutes with and 2.5 minutes without contact. Prints the special points of all
    63 cases and the ranges of the integrated motions. The
    grids are `build/sym-long-contact/plots/overview.png` and
    `build/sym-long/plots/overview.png`. A single case opens with `--load` and
    `--unbalance`.

![Grid of 63 bifurcation diagrams with contact for the long bearing: branches of period 2 for unbalances up to 0.4 and torus bifurcations for larger unbalances, followed by gray points of quasi-periodic motions, and for heavy loads by black points of a motion of period 1](figures/long-contact-overview.png)

- **Small unbalance, \(a^* = 0.1\).** Up to \(F_0^* = 5\) a pair of period doublings
  lies near the speed at which whirl begins. For \(F_0^* \ge 6\) the motion of period 1
  becomes unstable by a torus bifurcation instead, close to the Hopf speed of the
  balanced rotor.
- **Moderate unbalance, \(a^* = 0.2\) and 0.3.** The motion of period 1 becomes
  unstable by a period doubling between \(\Omega^* = 1.75\) and 1.90 for every load, below the
  speed at which the balanced rotor begins to whirl.
- **Large unbalance, \(a^* \ge 0.4\).** Torus bifurcations replace the period
  doublings, except for \(a^* = 0.4\) with \(F_0^* \ge 5\). For light loads,
  \(F_0^* = 0.5\) at \(a^* = 0.5\) and up to 1 at 0.6, the motion remains stable. The bifurcations move to
  lower speeds with increasing load: for \(a^* = 0.6\) from 15.5 for
  \(F_0^* = 2\) to 4.16 for 8.
- **No cascade.** AUTO found no branch of period 4.
- **Influence of contact.** Without contact the motion of period 2 at
  \(a^* = 0.1\) runs against the wall for all loads up to 5. With contact these branches
  close, or for \(F_0^* = 0.5\) continue to the last speed, with an eccentricity
  ratio of at most 0.988. The whirl without unbalance reaches 0.999 between
  \(\Omega^* = 7.2\) and 14.4, at the lowest speed for the heaviest load.

The points show how the rotor moves where no branch is stable:

- **Quasi-periodic whirl** is the usual motion for \(a^* \le 0.3\). It begins at the fold of period 2
  or at the torus bifurcation of period 1 and in most cases lasts up to the highest speed. For
  \(a^* = 0.1\) the journal then moves close to the wall, with an eccentricity ratio of up to 0.996.
- **Whirl of period 2 without a branch.** For \(F_0^* \ge 6\) and \(a^* = 0.1\), where AUTO only
  finds a torus bifurcation, the rotor whirls with period 2 between
  \(\Omega^* \approx 2.8\) and 8.4, and quasi-periodically above that. The eccentricity ratio is
  already 0.94 or more at the lowest of these speeds, so the loss of stability is a jump.
- **Jump to period 1.** With a large unbalance the quasi-periodic range is short. The rotor
  then moves with period 1 at an eccentricity ratio between 0.95 and 0.995. This happens for
  \(F_0^* \ge 5\) at \(a^* = 0.3\), for \(F_0^* \ge 3\) at 0.4 and for \(F_0^* \ge 2\) from
  0.5. For \(F_0^* \ge 6\) and \(a^* = 0.6\) it follows directly after the torus bifurcation.
- **Chaotic motion** was found at only one or two speeds per case, for \(F_0^* \ge 3\) and
  \(a^* \ge 0.3\), between \(\Omega^* = 3.6\) and 20.3. It does not follow a cascade, but occurs among
  quasi-periodic motions and motions of period 3 to 13, before the rotor changes to period 1.

![The same grid without contact: the branches of period 2 for unbalance 0.1 end at the wall](figures/long-overview.png)

Without contact many of the integrated motions of heavy rotors reach \(\varepsilon = 0.99\), where the
integration stops. The remaining ones agree with those above, apart from single speeds.

## Stability map

!!! example "Reproduce this result"

    ```sh
    mise run sym:long --map 2 --contact --show
    ```

    Takes about 40 seconds. Prints the range of speed and unbalance of each
    curve. The diagrams are `map.png` and `onset.png` in
    `build/sym-long-contact/map_load=2_kappa=0.5/plots/`.

![Curves of bifurcations in the plane of speed and unbalance for load 2 on long bearings: period doublings enclose a small region between unbalance 0.04 and 0.34, from which a torus curve rises and a fold curve of period 2 falls to high speed](figures/long-map.png)

The period doublings enclose a small region, between \(\Omega^* = 1.75\) and 3.82 and
up to \(a^* = 0.343\). Below \(a^* = 0.0355\) a torus curve connects it with the
Hopf point at 1.974. Another torus curve begins at
\(a^* = 0.313\) and limits the stable motion of period 1 for larger
unbalances, up to \(\Omega^* = 15.5\) for \(a^* = 0.6\). A single fold curve
limits the motion of period 2. It moves to lower speeds with increasing
unbalance, from 16.0 for \(a^* = 0.1\) to 4.1 for 0.3. No second motion of period 1 was
found for unbalances up to 0.6.

![The same map near the onset of whirl: a short curve of torus bifurcations connects the Hopf point with the period-doubling curve](figures/long-onset.png)

The curves of period doubling, which form the closed region of the first map, come down to
\(a^* = 0.0355\) here. The torus curve goes on from there to the Hopf point.

## Limitations

- At \(L/D = 1\) the long bearing overestimates the load capacity
  at small eccentricity. The results show the limit of a long bearing; those of the
  [hybrid bearing](hybrid.md) are more realistic for this length.
- With contact, results above \(\varepsilon \approx 0.94\) depend on the values of
  \(c_\mathrm{GW}\) and \(\Lambda\), which were not varied.
- The [integration](../../numerics/integration.md#limitations) is only used where no calculated
  motion is stable, so quasi-periodic and chaotic motions next to a stable one are not
  shown. The grids have only 10 speeds per range and direction, between which other
  motions can occur.
- Branches that are not connected to the ones shown are only found by the integration,
  as single points.
