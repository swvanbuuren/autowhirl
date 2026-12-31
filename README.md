# autowhirl

Bifurcation analysis of rigid rotors on journal bearings with
[AUTO-07p](https://github.com/auto-07p/auto-07p). The rotor and bearing
models are C++ (AUTO equation programs and a Python module); running AUTO,
post-processing and plotting are Python.

Supported platform: Debian-based Linux on x86-64.

## Improvements on the literature

autowhirl builds on the theses of
[van de Vrande (2001)](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla) and
[van Buuren (2013)](https://publikationen.bibliothek.kit.edu/en/1000036099), and
improves on them:

- **Hybrid bearing:** the force is finite for every motion within the bearing.
  The published definition becomes infinite for some of them.
- **Galerkin bearing:** fewer functions for the same accuracy.
- **Speed:** a force of the Galerkin bearing takes about a microsecond, against
  milliseconds in the thesis.
- **More motions:** conical whirl of a rigid rotor, stability maps in speed and
  unbalance, and quasi-periodic and chaotic motion.
- **Corrections** of errors in published equations.

[Improvements](https://swvanbuuren.github.io/autowhirl/improvements/) gives the
numbers and comparisons, and what the theses cover that autowhirl does not.

## Key findings

For a rigid rotor on two bearings as long as their diameter:

- **Onset of whirl:** the load hardly changes the speed at which a balanced rotor
  becomes unstable, but a disturbance can start a large whirl at a lower speed.
- **Unbalance:** a small one makes the motion unstable earlier. A large one keeps it
  stable, but brings the journal close to the wall. Chaotic motion mainly
  needs a heavy rotor and a large unbalance.
- **Tilt of the rotor:** it does not lower the onset of whirl of the rotor studied.
  Opposite unbalances at the two bearings give the largest stable range.
- **Bearing model:** its choice matters more than asperity contact. The hybrid bearing
  suffices for the onset of whirl under light loads; otherwise use the
  Galerkin bearing, with which a complete parameter study takes minutes.
- **Tilt within a bearing:** it matters only for large conical motions, and is
  essential close to the wall.

[Key findings](https://swvanbuuren.github.io/autowhirl/#key-findings) gives the numbers,
with links to the results behind them.

## Quick start

[Install mise](https://mise.jdx.dev/installing-mise.html), then:

```sh
git clone https://github.com/swvanbuuren/autowhirl.git
cd autowhirl
mise trust && mise install   # compilers and build tools
mise run example             # build everything and run the example
```

This runs [`examples/ab_demo.py`](examples/ab_demo.py): a continuation of
AUTO's `ab` demo model, a C++ model run by AUTO from Python.
It prints the special points AUTO found on the branch of equilibria:

```text
 TY  LAB       PAR(1)         U(1)         U(2)
 EP    1    0.0000000    0.0000000    0.0000000
 LP    2    0.0823936    0.2327388    1.3033370
 LP    3    0.0448805    0.7672612    4.2966630
 HB    4    0.0586371    0.9011473    5.0464249
 UZ    5    0.2500000    0.9840873    5.5108886
```

Two folds (LP) and a Hopf bifurcation (HB). A second run follows the periodic
orbits that begin at the Hopf point. The bifurcation diagrams are saved in
`build/example/plots`; `mise run example --show` also opens them in a window to
zoom in. AUTO's files for the runs are in `build/example/ab` and
`build/example/ab-orbits`.

The analyses have one task per rotor and bearing type:

```sh
mise run sym:short           # symmetric rotor on short bearings: Hopf points
mise run sym:short --load 6 --unbalance 0.4 --show   # orbits of one case
mise run sym:short --load 6 --unbalance 0.4 --integrate   # with its chaotic motion
mise run sym:hybrid --map 2 --contact --show         # stability map with contact
mise run mis:short --load 1 --unbalance 0 --show     # rotor that tilts: both whirl modes
```

[Tasks](https://swvanbuuren.github.io/autowhirl/tasks/) describes all tasks with
their options and results; `mise tasks` lists them in the terminal.

## Documentation

The full documentation is at <https://swvanbuuren.github.io/autowhirl/>. To
work on autowhirl itself, see
[Setup](https://swvanbuuren.github.io/autowhirl/development/setup/).

## License

Released under the [MIT License](LICENSE).
