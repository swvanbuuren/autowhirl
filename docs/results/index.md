# Results

These pages show how the rotor-bearing systems behave: at which speed whirl
begins, how unbalance changes the motion, and where it becomes unstable. Every
result combines the theory of a rotor with that of a bearing, so there is one page
per combination:

| Rotor | Bearings | Results | Task |
|---|---|---|---|
| [Symmetric](../theory/rotors/symmetric.md) | [Short](../theory/bearings/short.md) | [Equilibria, whirl, period doubling and the influence of load and unbalance](symmetric/short.md) | `mise run sym:short` |
| Symmetric | [Long](../theory/bearings/long.md) | [The same cases on long bearings](symmetric/long.md) | `mise run sym:long` |
| Symmetric | [Hybrid](../theory/bearings/hybrid.md) | [The same cases on hybrid bearings](symmetric/hybrid.md) | `mise run sym:hybrid` |
| Symmetric | [Galerkin](../theory/bearings/galerkin.md) | [The same cases on bearings of finite length](symmetric/galerkin.md) | `mise run sym:galerkin` |
| [Misaligned](../theory/rotors/misaligned.md) | Short | [Cylindrical and conical whirl, and the influence of the phase between two unbalances](misaligned/short.md) | `mise run mis:short` |
| Misaligned | Long | [The same cases on long bearings](misaligned/long.md) | `mise run mis:long` |
| Misaligned | Hybrid | [The same cases on hybrid bearings](misaligned/hybrid.md) | `mise run mis:hybrid` |
| Misaligned | Galerkin | [The same cases on bearings of finite length, also with the tilt of the journals within their bearings](misaligned/galerkin.md) | `mise run mis:galerkin` |

[Load, stiffness and damping of the bearings](bearings.md) compares the bearing models
without a rotor, and [Comparison of the bearings](symmetric/comparison.md) shows what the
choice of the bearing model changes for the symmetric rotor. Each page also contains results with
[asperity contact](../theory/bearings/contact.md).

The accuracy of the calculations is treated in
[Accuracy](../numerics/accuracy.md). The [demo model](../numerics/auto/demo.md#results)
of AUTO has its own results, which do not concern rotors.

## Reproducing a result

Every result is introduced by the command that calculates it. Follow the
[quick start](../index.md#quick-start) once, then run the command from the
repository root. For example:

```sh
mise run sym:short --load 2 --unbalance 0.2 --show
```

- **On screen.** With `--show` the diagrams open in a window, to zoom in and to
  identify a special point by pointing at it. Without it they are only saved.
- **Printed.** While AUTO calculates, the command shows its
  [progress](../tasks.md#output). At the end it prints the special points, from which the speeds on the
  page are taken. For a run with orbits each line gives the branch, the
  [type](../numerics/auto/point-types.md) of the point, the speed
  \(\Omega^*\) and the largest eccentricity ratio \(\varepsilon\), for two
    journals the larger one of both:

    ```text
    rotation       PD    2.39644   0.38196
    ```

    The branch `rotation` is the motion of period 1. Further branches of the same
    period have a number, such as `period-2-no2`; the legend of the diagram calls
    it "Period 2 (2)".

- **Saved.** The last line of the output names the directory with the diagrams. The
  [tasks page](../tasks.md#output) describes the other files.

The times on the results pages were measured on a computer with four cores and do
not include the first build. The [options](../tasks.md#options) select other loads,
unbalances and bearings.

## Reading the diagrams

The bifurcation diagrams show the eccentricity ratio against the speed: that of the
equilibrium, or the largest one that a periodic motion reaches. All quantities are
[dimensionless](../theory/scaling.md#quantities). Solid lines are stable and
dashed lines unstable. A marker shows a bifurcation, with its type in the
legend. The motion of period 1 repeats itself every revolution, and that of
period 2 every second revolution.

The path of the journal is drawn inside the circle \(\varepsilon = 1\), where it
would touch the wall. The Floquet multipliers \(\mu\) are drawn with the unit
circle: a periodic motion is stable if all of them lie inside it, except the
ones that are always equal to 1.

In the grids of all cases the speed axis ends at 20, although the calculation goes on to 30.

### Integrated motions

With `--integrate` the diagram also shows the motions in the ranges where no motion of AUTO is
stable. They were found by [integration in time](../numerics/integration.md) at a number of speeds.
Shown is the largest eccentricity ratio in each revolution:

- **Light gray area:** quasi-periodic. The rotor whirls with a frequency that has no fixed ratio to its
  speed, so these values fill a continuous range.
- **Dark gray area:** chaotic. The values scatter irregularly.
- **Black points:** periodic. AUTO did not follow this motion, because it has a longer period or is
  not connected to the calculated branches.

An area extends from the smallest to the largest value, and its edges are
[interpolated between the speeds](../numerics/integration.md#areas-in-the-diagrams).

The *sections* show the position of the journal once per revolution, always at the same angle
of the unbalance. A motion of period \(p\) gives \(p\) points, a quasi-periodic one a closed
curve, and a chaotic one a scattered set. One panel is drawn for each range of speed with the same
kind of motion, at most eight.

### Two journals

The two journals of the [misaligned rotor](../theory/rotors/misaligned.md) can move
differently, which needs more than one curve:

- **Diagram of a case.** The panels below each other show the largest eccentricity
  ratio in bearing 1, that in bearing 2, and the
  [conical share](../theory/rotors/misaligned.md#share-of-the-conical-motion) \(\chi\).
  They have the same speed axis, and a branch has the same color in all of them. The
  share is 0 if the rotor moves parallel to itself (cylindrical motion) and 1 if both
  journals move in opposite directions (conical motion).
- **Motion of the rotor.** The two circles are the bearings, drawn one behind the
  other, with the paths of the journals. The gray lines are the axis of the rotor at
  sixteen instants, and the black line with two dots is one of them. Parallel lines
  show a cylindrical motion, and lines that cross between the bearings a conical one.
  The circles are not distorted, so the eccentricity can be read from them.
- **Overview.** There is one grid of diagrams per load, with a phase per row and an
  unbalance per column. The vertical axis is the larger eccentricity ratio of the
  two bearings. The color is not the branch but the conical share: blue for a
  cylindrical motion, orange for a conical one and gray for equal parts. Equilibria are
  black.

### Stability maps

A stability map belongs to one load, and for the misaligned rotor to one phase. Its axes are the speed and the unbalance, and
each curve shows where a bifurcation occurs. A horizontal line in the map
corresponds to one bifurcation diagram. The gray lines show, for some
unbalances, at which speeds the motion of period 1 is stable that is
reached from low speed. Curves of motions that exist next to it can cross these
lines. [Accuracy](../numerics/accuracy.md#stability-maps) describes how the curves
are calculated and what a map does not contain.
