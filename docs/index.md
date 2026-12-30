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
