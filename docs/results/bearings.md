# Load, stiffness and damping of the bearings

This page compares the bearing models without a rotor, for a journal that rests at a given
eccentricity ratio. The [Galerkin bearing](../theory/bearings/galerkin.md) is the
reference, because it solves the Reynolds equation for a finite length. The diagrams have the
form of figures 5.16 to 5.18 in the
[thesis](https://publikationen.bibliothek.kit.edu/en/1000036099), for \(L/D = 1\) and
\(\Omega^* = 1\).

!!! example "Reproduce this result"

    ```sh
    mise run bearings --show
    ```

    Takes about 3 seconds. Prints the load capacity for five eccentricity ratios. The
    diagrams are `capacity.png`, `stiffness.png` and `damping.png` in
    `build/bearings/kappa=0.5/plots/`. Another length is selected with `--kappa`.

## Load capacity and equilibrium

![Load capacity against the eccentricity ratio on a logarithmic scale, and the path of the equilibrium in the bearing, for the short, the long, the hybrid and the Galerkin bearing](figures/bearings-capacity.png)

The left diagram shows the force of the film, the right one the position in which the journal
rests under a downward load. The table gives the load capacity \(F^*\):

| Bearing | \(\varepsilon = 0.1\) | \(\varepsilon = 0.3\) | \(\varepsilon = 0.5\) | \(\varepsilon = 0.7\) | \(\varepsilon = 0.9\) |
|---|---|---|---|---|---|
| Short | 0.161 | 0.585 | 1.501 | 4.83 | 48.0 |
| Long | 0.472 | 1.446 | 2.577 | 4.37 | 11.4 |
| Hybrid | 0.120 | 0.411 | 0.921 | 2.20 | 9.03 |
| Galerkin | 0.114 | 0.378 | 0.796 | 1.76 | 7.01 |

- **The simple models carry too much.** The short bearing has no circumferential pressure
  flow, and its load is 1.4 times too large at \(\varepsilon = 0.1\) and 6.9 times at 0.9. The
  long bearing has no axial flow. It is wrong by a factor 4.2 at \(\varepsilon = 0.1\) and 1.6
  at 0.9.
- **The hybrid bearing** carries 5% too much at \(\varepsilon = 0.1\) and 29% at 0.9.
- **Equal direction, different load.** The equilibria of the hybrid and the Galerkin bearing lie
  on almost the same path. Their attitude angles differ by at most 3°, so the error of the
  hybrid model is mainly in the magnitude of the force.

## Stiffness and damping

The coefficients are the negative derivatives of the force with respect to position and velocity
in the equilibrium (thesis eq. 4.37), with a load in the negative \(y\)-direction:

\[
k_{ij} = -\frac{\partial F^*_i}{\partial\varepsilon_j} , \qquad
b_{ij} = -\frac{\partial F^*_i}{\partial\varepsilon'_j} , \qquad i, j \in \{x, y\} .
\]

![Magnitude of the four stiffness coefficients against the eccentricity ratio on a logarithmic scale; the coefficient k_xy changes its sign between 0.66 and 0.78](figures/bearings-stiffness.png)

![Magnitude of the four damping coefficients against the eccentricity ratio on a logarithmic scale; the direct coefficients are positive and the coupling coefficients negative](figures/bearings-damping.png)

- **Cause of the whirl.** For a light load the direct stiffness vanishes and the coupling
  coefficients \(k_{xy} = -k_{yx}\) remain. A displacement then causes a force
  perpendicular to it, which drives the journal around the bearing.
- **Stability at a large eccentricity.** \(k_{xy}\) changes its sign at
  \(\varepsilon = 0.663\) for the short, 0.782 for the long, 0.776 for the hybrid and 0.745
  for the Galerkin bearing. Above this value the stiffness no longer drives the whirl in both
  directions, and at a somewhat larger eccentricity ratio the equilibrium becomes stable
  [at any speed](../theory/rotors/symmetric.md#equilibrium-and-its-stability).
- **Damping.** Close to the center the ratio of the coupling stiffness to the
  damping is \(\tfrac12\) in every model, hence the whirl with half the speed at a light load.
  The magnitude of the damping differs: 3.14 for the short, 9.42 for the long, 2.36 for the
  hybrid and 2.25 for the Galerkin bearing.
- **Unequal coupling.** For the short bearing \(b_{xy} = b_{yx}\). For the Galerkin bearing they
  differ, by a factor 1.6 at \(\varepsilon = 0.5\), as in thesis figure 5.18. The
  reason is the cavitation: a part of the pressure is cut off that depends on the direction of
  the motion.

The curves for the short, the long and the Galerkin bearing agree with the thesis figures as
far as these can be read. This includes the load 10, which they reach at
\(\varepsilon = 0.787\), 0.884 and 0.926, and the changes of sign of \(k_{xy}\).

The Galerkin bearing was also compared with the finite-difference solution in figures 4.7 to
4.9 of [van de Vrande (2001)](https://research.tue.nl/p/en/research-outputs/nonlinear-dynamics-of-elementary-rotor-systems-with-compliant-pla), by reading the coordinates of
his curves from the PDF. The load and all eight coefficients agree within 1%.
