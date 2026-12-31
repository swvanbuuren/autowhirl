# Improvements on the literature

autowhirl builds on two theses: *Nonlinear dynamics of elementary rotor systems with compliant
plain journal bearings* by [van de Vrande (2001)](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla) and *Modeling
and simulation of porous journal bearings in multibody systems* by
[van Buuren (2013)](https://publikationen.bibliothek.kit.edu/en/1000036099). This page lists
where it goes beyond them, and [where it does not](#what-the-theses-cover-and-autowhirl-does-not).

| Subject | In the theses | In autowhirl |
|---|---|---|
| [Hybrid bearing](#hybrid-bearing-without-poles) | The force becomes infinite for some motions | Finite for every motion within the bearing |
| [Galerkin bearing](#galerkin-bearing-with-fewer-functions) | With four axial functions the error stays above 0.04% | Below 0.0001% with four axial functions |
| [Calculation speed](#calculation-speed) | 2 to 4 milliseconds for the force of the Galerkin bearing | 1 microsecond |
| [Tilting rotor](#conical-motion-of-a-rigid-rotor) | Rigid rotors only move parallel to themselves | Cylindrical and conical whirl, with a phase between two unbalances |
| [Stability maps](#stability-maps) | Bifurcations against the speed, for selected unbalances | Bifurcations also followed with speed and unbalance together |
| [Quasi-periodic and chaotic motion](#quasi-periodic-and-chaotic-motion) | Single examples, or beyond the scope | Found and classified over the whole range of speeds |
| [Published equations](#corrected-equations) | Several errors | Derived again, corrected and tested |

## Hybrid bearing without poles

The hybrid bearing combines the short and the long bearing into a closed-form solution for a
finite length. Van de Vrande (eq. 4.17) combines the components along and perpendicular to the
eccentricity. For a journal that moves inwards the force then becomes infinite at one angle, for every
eccentricity. autowhirl combines the components along and perpendicular to the pure squeeze velocity, which
always have the same sign.

- The force is finite for every motion within the bearing.
- The error of the damping at \(\varepsilon = 0.1\) falls from 13% to 5%.
- For heavier loads, from about \(F_0^* = 2\), the Hopf speed of van de Vrande's definition is closer to that of the
  Galerkin bearing. There neither definition is accurate, and the Galerkin bearing should be used.

![Force against the angle between squeeze velocity and eccentricity: smooth for autowhirl, and with a pole for the definition of van de Vrande](theory/bearings/figures/hybrid-frames.png)

[Derivation and comparison](theory/bearings/hybrid.md#improvement-on-van-de-vrande)

## Galerkin bearing with fewer functions

Both van Buuren and autowhirl solve the Reynolds equation for a finite length with Galerkin's
method, and converge to the same force. autowhirl uses harmonics of Sommerfeld's angle instead of the
geometric one, and polynomials along the bearing instead of cosines.

- With four axial functions, enough harmonics and \(L/D = 1\), the error of the force falls from at least 0.04% to
  below 0.0001%, for \(\varepsilon \le 0.9\).
- The matrix has two diagonals on each side of the main one instead of three.
- The model is accurate enough to serve as the reference for the others: it agrees within 1% with the
  finite-difference solution of van de Vrande up to \(\varepsilon = 0.99\).

[All differences](theory/bearings/galerkin.md#differences-from-the-thesis) and the
[accuracy](theory/bearings/galerkin.md#accuracy)

## Calculation speed

Van Buuren gives calculation times for a single force in table 5.1 (p. 62), for \(L/D = 1\),
\(\boldsymbol\varepsilon = (0.5, -0.5)\) and \(\boldsymbol\varepsilon' = (0.9, 0.3)\). The same state here gives the same load, with \(N\) harmonics and \(M\) axial functions:

| Method | Unknowns | Load \(F^*\) | Time |
|---|---|---|---|
| Van Buuren, finite differences | 24576 | 11.4155 | 2.056 s |
| Van Buuren, Galerkin, \(N = 10\), \(M = 5\) | 100 | 11.4147 | 3 ms |
| Van Buuren, Galerkin, \(N = 25\), \(M = 15\) | 750 | 11.4216 | 4 ms |
| autowhirl, Galerkin, \(N = 24\), \(M = 4\) | 196 | 11.4219 | 0.001 ms |

The derivatives, which path-following also needs, bring the time here to 0.002 ms. The ratio of more than a
thousand shows the order of magnitude only, because the thesis does not describe the computer and the
program for this table. Its times leave out work that is needed only once; those here contain everything. They were
measured on a desktop processor of 2013. The computer of the thesis was probably some years older, which can explain
a factor of a few, but not the whole ratio.

!!! example "Reproduce this result"

    ```sh
    mise run bench
    ```

    Prints the time of each bearing model, for a journal close to the wall. The Galerkin bearing takes
    the same time there, because its number of operations hardly depends on the state.

For complete bifurcation diagrams only a qualitative comparison is possible, because neither thesis gives their
calculation times. Van Buuren uses MATCONT (p. 10), a toolbox for Matlab, and autowhirl uses AUTO-07p. Three differences favor autowhirl:

- **Compiled code:** AUTO and the model form one compiled program. A toolbox for Matlab runs in the Matlab
  environment, which adds work to each of the many calls of a small model.
- **Fixed sizes:** the number of functions is known at compile time. The compiler writes out all loops of the
  Galerkin bearing, which makes it 4.5 times faster than the same equations with loops.
- **Less work per force:** four axial functions suffice, one elimination solves for both directions, and the
  derivatives reuse its factors.

For the symmetric rotor on Galerkin bearings, the equilibria and Hopf points for nine loads take about 3 seconds. All
63 combinations of load and unbalance take [11 minutes](results/symmetric/galerkin.md#all-loads-and-unbalances),
including the integration in time where no periodic motion is stable. This makes it practical to study whole ranges
of parameters instead of selected cases.

## Conical motion of a rigid rotor

Van de Vrande treats a rigid rotor whose journals move equally. Van Buuren does the same (sec. 6.1), and adds
first results for a balanced rotor with a flexible shaft (sec. 6.2). In autowhirl
the two journals of a rigid rotor move independently. This gives a second Hopf point, with conical whirl,
and shows the influence of the phase between the unbalances at both bearings.

[Theory](theory/rotors/misaligned.md) and [results](results/index.md)

## Stability maps

The bifurcation diagrams of the theses have the speed on the horizontal axis and one unbalance each. autowhirl
also follows the period doublings, folds and torus bifurcations themselves, with speed and unbalance as free
parameters. A single map then shows where a motion is stable for all unbalances.

[Reading a stability map](results/index.md#stability-maps)

## Quasi-periodic and chaotic motion

Path-following finds only equilibria and periodic motions. Van de Vrande shows examples of quasi-periodic and chaotic
motion (pp. 11 and 61), and van Buuren leaves them out (p. 35). autowhirl integrates in time wherever no
periodic motion is stable, and classifies the motion by its sections and its largest Lyapunov exponent.

[Method](numerics/integration.md)

## Corrected equations

Every equation was derived again before it was implemented. The following errors were found:

| Source | Error | Consequence |
|---|---|---|
| Van de Vrande, p. 63 | [Hopf speed 1.9594](theory/rotors/symmetric.md#other-bearings) of the long bearing is that for \(F_0^* = 1\), not 2 | Wrong value in the text; the diagram is correct |
| Van Buuren, eqs. 4.22 and 4.23 | [\(\tfrac12\) instead of \(\tfrac12\Omega^*\)](theory/bearings/short.md) | Valid only for \(\Omega^* = 1\) |
| Van Buuren, eq. 4.23 | [Opposite sign](theory/bearings/long.md) of the pressure in the long bearing | Suction where the film carries |
| Van Buuren, eqs. 2.13 and 4.12 | [Prefactor of asperity contact](theory/bearings/contact.md) with one rough surface | Contact pressure too small by a factor \(\sqrt2\) |
| Van Buuren, p. 53 | [Pressure boundaries](theory/bearings/galerkin.md#mean-pressure-and-its-boundaries) taken as independent of the axial position | Only true for a journal at rest; the effect on the force is below 0.2% |

These are errors in the printed text. Whether they also occur in the programs of the authors is not known.

## Reproducible results

The source code is public. Each result in this documentation comes with the command that calculates it, and
the tests compare the models with published values and with independent calculations.

## What the theses cover and autowhirl does not

- **Van de Vrande:** bearings with a compliant surface, and experiments.
- **Van Buuren:** porous bushes, flow factors for rough surfaces, flexible shafts and multibody systems. The
  [tilt of a journal within its bearing](theory/bearings/galerkin-tilted.md) is included for Galerkin bearings, with the
  option `--tilted-film`.
