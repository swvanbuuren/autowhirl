# autowhirl

Bifurcation analysis of rigid rotors on journal bearings with
[AUTO-07p](https://github.com/auto-07p/auto-07p).

- **C++** holds the rotor and bearing models. The same headers build the AUTO
  equation programs and the Python module `autowhirl._core`.
- **Python** (`autowhirl`) prepares and runs AUTO, reads its output and
  post-processes the results.

The models covered are analytical short, long and hybrid journal bearings
with asperity contact, on a symmetric or misaligned rigid rotor, and later a
finite bearing solved with Galerkin's method. Every model is documented with
its equations before it is implemented.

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

The [symmetric rotor](theory/rotor-symmetric.md) on
[short bearings](theory/short-bearing.md) is implemented, with analytical
derivatives for AUTO. Its [Hopf points](theory/rotor-symmetric.md#results) are
the first result. The periodic orbits and their bifurcations are the next step.
