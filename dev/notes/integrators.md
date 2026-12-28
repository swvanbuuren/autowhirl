# Choice of the time integrator

Written 2026-12-28 for phase 7, the quasi-periodic and chaotic motions. The
integrator has to follow 6 or 10 states over hundreds of revolutions at many speeds,
stop exactly at each revolution for the sections, and recognize a step beyond the wall.

## Options

| Option | Assessment |
|---|---|
| [Ascent](https://github.com/AnyarInc/Ascent) (commit ffe35a8, Apache 2.0) | Header-only and small, but see below: no working error control with GCC 16 as delivered, accepts NaN, needs `std::vector` states. One small change since January 2023 |
| [Boost.Odeint](https://github.com/boostorg/odeint) | Maintained, accepts `std::array`. Brings the Boost headers (13 MB package) for one method. Not measured |
| [SUNDIALS CVODE](https://github.com/LLNL/sundials) | The standard for large stiff systems. A compiled C library with its own vectors, matrices and memory; more than 6 to 10 mildly stiff states need. Not measured |
| SciPy on the pybind11 model | Works without new code, but every evaluation passes through Python: 1 to 2 s for 500 revolutions |
| **Own Dormand-Prince 5(4)** | About 60 lines on `std::array`, without heap allocation, inlined with the model. Chosen |

## Ascent

- **No error control.** `DOPRI45.h` calls `abs` without `std::`. With `ascent/Ascent.h` as
  its documentation describes and GCC 16, this is the integer version, which rounds the
  error estimate to zero. The step then grows without limit: for the harmonic oscillator
  the error at t = 20 is 5.2, for the tolerances 1e-6 and 1e-8 alike. With `<math.h>`
  included first the error is 3.5e-6 and 3.7e-8.
- **NaN is accepted.** The test `e > e_max` is false for NaN. A right-hand side that
  returns NaN gives an accepted step, and the next step is 4.5 times larger. That is
  what happens when a step ends beyond the wall.

## Measurement

500 revolutions, one core, `-O3` and bounds checks as in the build. The error is that after
two revolutions, against a tolerance of 1e-13. Another calculation was running, so the
times are rough; the numbers of evaluations are exact. Ascent has the correction above.

| Model, speed, eccentricity | Tolerance | Own: evaluations per revolution | Time | Error | Ascent: evaluations | Time | Error |
|---|---|---|---|---|---|---|---|
| `sym-short`, 5, chaotic | 1e-8 | 459 | 44 ms | 2.5e-8 | 553 | 74 ms | 1.2e-8 |
| `sym-short`, 25, up to 0.86 | 1e-8 | 908 | 56 ms | 2.3e-7 | 1038 | 148 ms | 1.1e-7 |
| `mis-short`, 20 | 1e-8 | 1248 | 195 ms | 3.8e-8 | 1461 | 393 ms | 2.8e-8 |
| `mis-hybrid-contact`, 12 | 1e-8 | 777 | 424 ms | 3.8e-8 | 925 | 633 ms | 1.6e-8 |
| `sym-hybrid-contact`, 12, at 0.97 | 1e-8 | 5106 | 1.4 s | 2.0e-8 | 5762 | 1.7 s | 8.3e-9 |
| `sym-long-contact`, 12, at 0.97 | 1e-8 | 5605 | 1.2 s | 3.8e-8 | 6310 | 2.0 s | 7.8e-9 |

- **Speed.** SciPy needs 1 to 2 s for the first two cases, so the C++ integrator is about
  20 to 40 times faster.
- **Stiffness.** Close to the wall the film becomes stiff, and an explicit method needs
  about ten times as many steps. This is still about a second for 500 revolutions, so an
  implicit method is not needed.
- **Fixed steps are not enough.** Runge-Kutta 4 with 400 steps per revolution is accurate in
  the middle of the bearing, but has errors of 0.01 to 0.03 at low speed and near the
  wall with contact.
