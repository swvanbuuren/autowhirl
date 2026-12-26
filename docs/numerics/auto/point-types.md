# AUTO point types

`fort.7` stores a type as a number, AUTO's terminal output as a name.
`autowhirl.branch.type_name` translates the number, and `SpecialPoint.type`
holds the name.

## On branches

| Name | Code | Meaning | What happens there |
|---|---|---|---|
| (none) | 0 | Ordinary point | Nothing special; no label |
| `EP` | 9 | End point | First point of a run that starts from the model (`IRS = 0`), or last point after a normal stop |
| `MX` | -9 | No convergence | The run stopped too early: Newton's method failed even at the smallest step |
| `RG` | 4 | Regular point | Stored every `NPR` steps. AUTO's terminal output leaves the name blank |
| `UZ` | -4 | User-requested point | A parameter reached a value from `UZR` or `UZSTOP` |
| `LP` | 2, 5 | Fold, or *limit point* | The branch turns back; two solutions meet and disappear. The response jumps if the parameter is moved past it |
| `BP` | 1, 6 | Branch point | Two branches cross |
| `HB` | 3 | Hopf bifurcation | An equilibrium changes stability and a branch of periodic orbits begins. For a balanced rotor this is where whirl starts |
| `PD` | 7 | Period doubling | A branch of orbits with twice the period begins |
| `TR` | 8 | Torus bifurcation, or *Neimark-Sacker* | A second frequency appears; the motion is generally no longer periodic |

Where two codes are listed, the first is for equilibria and the second for
periodic orbits.

## On two-parameter curves

The next types occur when AUTO follows a curve of bifurcations in two
parameters (`ISW = 2`). They mark where such a curve changes character or
meets another one.

| Name | Codes | Meaning |
|---|---|---|
| `CP` | -22 | Cusp: two fold curves meet |
| `BT` | -21, -31 | Bogdanov-Takens: a fold and a Hopf curve meet |
| `ZH` | -13, -23, -33 | Zero-Hopf: a zero and an imaginary pair of eigenvalues at once |
| `GH` | -32 | Generalised Hopf, or *Bautin*: the orbits that begin at the Hopf point change between stable and unstable |
| `R1` | -25, -55, -85 | 1:1 resonance |
| `R2` | -76, -86 | 1:2 resonance |
| `R3` | -87 | 1:3 resonance |
| `R4` | -88 | 1:4 resonance |
| `LPD` | 28, 78 | Fold and period doubling at once (maps only) |
| `LTR` | 23, 83 | Fold and torus bifurcation at once (maps only) |
| `PTR` | 77, 87 | Period doubling and torus bifurcation at once (maps only) |
| `TTR` | 88 | Two torus bifurcations at once (maps only) |

In a two-digit code, the first digit is the type of the curve and the second
the type of the point. For example, -32 is a `GH` point on a Hopf curve (3),
and 29 is the end point (9) of a fold curve (2).
