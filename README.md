# autowhirl

Bifurcation analysis of rigid rotors on journal bearings with
[AUTO-07p](https://github.com/auto-07p/auto-07p). The rotor and bearing
models are C++ (AUTO equation programs and a Python module); running AUTO,
post-processing and plotting are Python.

Supported platform: Debian-based Linux on x86-64.

## Quick start

[Install mise](https://mise.jdx.dev/installing-mise.html) and the C library
headers (`sudo apt install libc6-dev`), then:

```sh
git clone https://github.com/swvanbuuren/autowhirl.git
cd autowhirl
mise trust && mise install   # compilers and build tools
mise run examples            # build everything and run the example
```

This runs [`examples/ab_demo.py`](examples/ab_demo.py): a continuation of
AUTO's `ab` demo model, a C++ model run by AUTO from Python.
It prints the special points AUTO found on the branch:

```text
 TY  LAB       PAR(1)         U(1)  stable
 EP    1    0.0000000    0.0000000    True
 LP    2    0.0823936    0.2327388    True
 LP    3    0.0448805    0.7672612   False
 HB    4    0.0586371    0.9011473   False
 UZ    5    0.2500000    0.9840873    True
```

Two folds (LP) and a Hopf bifurcation (HB). AUTO's files for the run are in
`build/examples/ab`.

Run `mise tasks` for an overview of all available tasks.

## Documentation

The full documentation is at <https://swvanbuuren.github.io/autowhirl/>. To
work on autowhirl itself, see
[Setup and tasks](https://swvanbuuren.github.io/autowhirl/development/setup/).

## License

Released under the [MIT License](LICENSE).
