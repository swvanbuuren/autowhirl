# autowhirl

Bifurcation analysis of rigid rotors on journal bearings with
[AUTO-07p](https://github.com/auto-07p/auto-07p).

- **C++** holds the rotor and bearing models. The same headers build the AUTO
  equation programs and the Python module `autowhirl._core`.
- **Python** (`autowhirl`) prepares and runs AUTO, reads its output and
  post-processes the results.

The models covered are analytical short, long and hybrid journal bearings, and a
bearing of finite length solved with Galerkin's method, all with optional asperity contact,
on a symmetric or misaligned rigid rotor. Every model is documented with
its equations before it is implemented.

## Improvements on the literature

autowhirl builds on the theses of van de Vrande (2001) and van Buuren (2013), and
[improves on them](improvements.md) in several points:

- a hybrid bearing whose force is finite for every motion within the bearing;
- a Galerkin bearing that needs fewer functions for the same accuracy;
- forces of the Galerkin bearing in about a microsecond instead of milliseconds;
- conical motion of a rigid rotor, stability maps, and quasi-periodic and chaotic motion;
- corrections of errors in published equations.

## Key findings

The findings hold for a rigid rotor on two bearings with \(L/D = 1\), and for the
calculated ranges of load, unbalance and speed. Unless stated otherwise, the numbers are those of the
[Galerkin bearing](theory/bearings/galerkin.md), the most accurate of the models. All quantities are
[dimensionless](theory/scaling.md#quantities): speed \(\Omega^*\), load \(F_0^*\) and unbalance \(a^*\).

**Onset of whirl**

- **The load hardly changes the speed at which a balanced rotor becomes unstable.** It lies between 2.50 and
  2.79, although the load varies by a factor of 16
  ([equilibria](results/symmetric/galerkin.md#equilibria-without-unbalance)).
- **Whirl can exist below this speed.** For the lightest and the heaviest loads, a sufficient disturbance starts a
  large whirl up to 7% earlier. The stability of the equilibrium alone therefore does not
  give a safe speed.

**Influence of unbalance**

- **A small unbalance destabilizes, a large one stabilizes.** For loads up to 2, unbalances of 0.1 and 0.2 lower
  the speed at which the motion becomes unstable by 9 to 19%. At 0.6 the motion reached from low speed
  remains stable at all speeds, but at the highest one the journal uses at least 92% of the clearance
  ([all cases](results/symmetric/galerkin.md#all-loads-and-unbalances)).
- **Chaotic motion mainly needs a heavy rotor and a large unbalance.** Without tilt it occurs over ranges of speed
  for \(a^* = 0.4\) and \(F_0^* \ge 4\), and for \(a^* = 0.3\) with the heaviest rotor. A cascade of period doublings can also end in a jump to a motion
  close to the wall, without any chaos.

**Rotors that tilt**

- **The freedom to tilt does not lower the onset of whirl** of the rotor studied. Its cylindrical motion becomes
  unstable near 2.5, and its conical one only near 3.7
  ([results](results/misaligned/galerkin.md#equilibria-without-unbalance)).
- **Opposite unbalances at the two bearings give the largest stable range.** At the end of this range the two
  journals can begin to move differently, although rotor and bearings are symmetric. A measurement at one bearing
  is then not enough ([example](results/misaligned/short.md#opposite-unbalances), on short bearings).

**Choice of the model**

- **The bearing model matters more than asperity contact,** which only changes motions close to the wall. The
  hybrid bearing gives the onset of whirl within 3% for loads up to 2. With unbalance, the short bearing is wrong by
  up to 70% in some speeds, and the long bearing is unsuitable at this length
  ([comparison](results/symmetric/comparison.md#choice-of-the-bearing)).
- **The tilt of a journal within its bearing can mostly be neglected.** Below an eccentricity ratio of about 0.6 at
  the bearing ends it changes the speeds of stability by at most 0.5%. Close to the wall it is essential: without it,
  the calculated journal ends can pass through the wall
  ([comparison](results/misaligned/galerkin.md#tilt-of-the-journals-within-their-bearings)).
- **An accurate bearing model is affordable.** With compiled models, all 63 combinations of load and unbalance on
  Galerkin bearings take [minutes](improvements.md#calculation-speed). Only the film of a tilted journal still takes hours.

## Quick start

On Debian-based Linux (x86-64),
[install mise](https://mise.jdx.dev/installing-mise.html), then build
everything and run the example:

```sh
git clone https://github.com/swvanbuuren/autowhirl.git
cd autowhirl
mise trust && mise install
mise run example
```

[Tasks](tasks.md) lists everything that can be run, such as `mise run sym:short`
for a rotor on short bearings. To work on autowhirl itself, see
[Setup](development/setup.md).

## Status

The [symmetric rotor](theory/rotors/symmetric.md) on
[short](theory/bearings/short.md), [long](theory/bearings/long.md),
[hybrid](theory/bearings/hybrid.md) and
[Galerkin bearings](theory/bearings/galerkin.md) is implemented, with optional
[asperity contact](theory/bearings/contact.md) and with analytical derivatives for
AUTO, and so is the [misaligned rotor](theory/rotors/misaligned.md), whose two
journals move independently. The [results](results/index.md) show how the motion
depends on speed, load and unbalance, up to cascades of period doublings and
stability maps. [Integration in time](numerics/integration.md) adds the quasi-periodic and
chaotic motions, which AUTO cannot follow.
