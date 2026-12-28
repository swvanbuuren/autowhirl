# Showing the results of a rotor with two journals

Written 2026-12-28 for phase 5. The symmetric rotor needs one curve per motion:
the eccentricity ratio against the speed. The misaligned rotor has two
eccentricity ratios, a mode (does it move in parallel or does it tilt?) and one
more parameter, the phase between the unbalances. This note records how other
work shows this, and why the plots of the `mis` models look as they do.

## Boyaci (2011)

[Thesis](https://publikationen.bibliothek.kit.edu/1000025224), pp. 71, 146, 148
and 153 to 162. He shows:

- bifurcation diagrams with the largest and smallest vertical displacement of
  both shaft ends in one plot, in which the color gives the mode;
- small drawings of the rotor in each mode;
- orbits of both journals at chosen speeds;
- spectra against the speed (waterfall diagrams) from time integration;
- stability maps with the Hopf curve of each mode.

| Element | Assessment | Here |
|---|---|---|
| Color for the mode | Answers the first question of a reader at once. He assigns the mode by inspection | Kept, but calculated: the conical share |
| Drawing of the mode | The clearest element of all | Kept, but drawn from the calculated motion |
| Both ends in one plot | Four curves per motion cross each other, and it is unclear which belong together | One panel per bearing with a common speed axis |
| Vertical displacement | Depends on the direction of the load, and does not show how close the journal is to the wall | Largest eccentricity ratio |
| Orbits | Needed to see the shape of the motion | Kept, joined with the drawing of the mode |
| Spectra | Needed for time integration, where the motion can have any frequency. AUTO follows periodic motions, whose frequencies are known: multiples of the speed divided by the period in revolutions | Left out. Phase 7 adds time integration, with sections instead of spectra |
| Hopf curves per mode | Good for the balanced rotor | A table and markers per mode, as only the load varies |

## Alternatives

- **Cylindrical and conical amplitude as the two curves,** instead of the two
  bearings. The mode is then visible, but the distance of each journal to its
  wall is not, and that decides on contact and on the validity of the bearing
  model.
- **Three-dimensional plots** with both eccentricities and the speed. They look
  attractive, but no value can be read from them, and curves hide each other.
- **Phase angle between the journals.** It is defined only if both orbits are
  nearly circular.
- **Animation.** Good for a presentation, but not in a page that must also be
  read on paper, and not comparable between cases. It could be part of phase 8.

## The plots

1. **Diagram of a case.** One panel per bearing and one for the conical share, below
   each other with the same speed axis. A motion has the same color and line style in
   all panels.
2. **Motion of the rotor.** For each special point both bearing circles, one behind
   the other, with the paths of the journals and the axis of the rotor at sixteen
   instants. Parallel lines are a cylindrical and crossing lines a conical motion.
   The circles are not distorted, so eccentricities can be read from them. The drawing
   replaces the separate orbit plots.
3. **Floquet multipliers,** as for the symmetric rotor.
4. **Overview of a load.** Rows for the phase, columns for the unbalance. The vertical
   axis is the larger eccentricity ratio of the two bearings, and the color the
   conical share. The scale has two hues with gray between them, because both ends
   have a meaning. Equilibria are black: they have no mode.
5. **Equilibria.** One curve per load, since both journals have the same position. A
   filled marker is a Hopf point of the conical mode.

Color has one meaning per figure: the branch in the diagram of a case, the mode in
the overview. The conical share weighs the velocities
([definition](../../docs/theory/rotors/misaligned.md#share-of-the-conical-motion)),
so that the constant deflection by the load does not count.

## What the plots showed

- With opposite unbalances the motion of period 1 loses its stability at a branch
  point, after which the journals have different paths. The studies now follow that
  branch as well.
- With equal phases some unstable branches of period 2 end in the middle of a
  diagram, where another branch crosses. Continuing there gave a mixture of both
  branches, so they still end there.
- For a phase of 180° AUTO reported period doublings that are torus bifurcations.
  The motion then has a symmetry that suppresses period doubling (Swift and
  Wiesenfeld, 1984, https://doi.org/10.1103/PhysRevLett.52.705), and a complex
  pair of multipliers passes close to -1. The studies correct the type.
