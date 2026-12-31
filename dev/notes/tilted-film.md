# Film of a tilted journal: state of the work

Written 2026-12-31, after step 5 of phase 8. The design and its measurements are
in `dev/PLAN.md` (sections 5 and 9), the equations in
`docs/theory/bearings/galerkin-tilted.md` and in "Tilt within a bearing" of
`docs/theory/rotors/misaligned.md`. This note holds what neither of them says.

## State

- Step 1, theory, is finished and approved.
- Step 2, the kernel, is finished: `bearings/tilted.hpp`, `bearings/tilted_solver.hpp`,
  `contact/tilted.hpp`, tests in `cpp/tests/test_tilted_bearing.cpp`. Measurements in
  [kernels.md](kernels.md#film-of-a-tilted-journal). Only `models.hpp` names its size.
- Step 3, the rotor, is finished: `rotors/tilted.hpp` supplies the forces to
  `rotors/misaligned.hpp`, and `mise run mis:galerkin --tilted-film` runs it. The build uses
  `-march=x86-64-v3`.
- Step 4, the size, is finished: `mise run accuracy:tilted` confirms N = 16, M = K = 8.
- Step 5, the results, is finished: section "Tilt of the journals within their bearings" of
  `docs/results/misaligned/galerkin.md`. `mise run docs:figures-tilted` repeats the sweep in about 10 hours.
- Not calculated: the stability map with the tilted film.

## Thesis figs. 5.29 and 5.30

Read from the colors of the rendered page at 113 points with ends up to 0.93, for both directions
of the tilt. The force differs by at most 0.05 decades, less than one color step (0.07). The moment
of fig. 5.30 follows ours as log10(read) = 0.89 log10(ours) + 0.05, within one step. Fig. 5.3 shows that
the scale is wrong: at its four points in `test_tilted.py` fig. 5.30 reads 23 to 48% more. No test uses
these figures, because figs. 5.2 and 5.3 are more accurate.

## Reference for the kernel

`tools/make_reference_tilted.py` writes `tests/reference/tilted_bearing.csv` with it.

`tests/tilted.py` is the Python version of the page, and `tests/test_tilted.py`
compares it with finite differences and the thesis:

- `film_force` returns force and moment, `film_partials` the 4 x 9 derivatives, with the
  columns position, tilt, both velocities (x and y each) and kappa;
- `boundary_steps` is the search for the zeros;
- `OBLIQUE`, `SHIFTED` and `FOUR_ZEROS` are test motions. In the last one two of eight
  cross-sections have four zeros;
- `motions` gives the nine motions of the tables on accuracy.

## Points to remember

- The tilted model has 17 parameters, and AUTO owns 11 to 16. The model must not write them:
  a `start` that cleared the period stopped every calculation with unbalance at its first step.
- Axial functions matter more than harmonics close to the wall. With M = 8 the conical whirl
  reaches the limit of 0.995 at a speed that is 1% too low, with M = 10 0.3%.
- Too few cross-sections shift the Hopf points: two gave 3.7080 instead of 3.6983.
- With four zeros the sum over the cross-sections converges slowly: K = 8 is about 3%
  off, K = 48 agrees with finite differences. A test must use the same K on both sides.
- Slightly beyond the wall (eccentricity ratio 1.01 at one end) the kernel returns a finite,
  meaningless force, in contrast to the aligned one; at 1.05 it is not a number. The rotor therefore stops at an eccentricity limit at the bearing ends.
- The film force stays finite when one end touches the wall, in contrast to the
  thesis. Runs with large conical motions therefore need `--contact`.
- The tilt raises the conical Hopf speed by less than 0.1% for beta = 10 and leaves the
  cylindrical one unchanged. An effect is to be expected only at large conical motions.
- With the aligned film the eccentricity ratio is that in the middle of the bearing, with the tilted film
  the one at its ends. Convert before comparing: a ratio of 0.96 in the middle can be beyond the wall at the end.
- Not read: Boedo and Booker (2004), only the abstract; Lombera Rodriguez and
  Tello (2022), not accessible. Both concern the contact at one end.
