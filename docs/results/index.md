# Results

These pages show how the rotor-bearing systems behave: at which speed whirl
begins, how unbalance changes the motion, and where it becomes unstable. Every
result combines the theory of a rotor with that of a bearing, so there is one page
per combination:

| Rotor | Bearings | Results | Task |
|---|---|---|---|
| [Symmetric](../theory/rotors/symmetric.md) | [Short](../theory/bearings/short.md) | [Equilibria, whirl, period doubling and the influence of load and unbalance](symmetric/short.md) | `mise run sym:short` |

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
  \(\Omega^*\) and the largest eccentricity ratio \(\varepsilon\):

    ```text
    rotation       PD    2.39644   0.38196
    ```

    The branch `rotation` is the motion of period 1.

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
