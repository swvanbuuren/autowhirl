# Checking derivatives

Every model supplies the derivatives of its equations to AUTO as formulas, which
are derived by hand on the theory pages. An error in such a formula is easy to
make and hard to notice: AUTO may still converge, but more slowly or not
everywhere. The tests therefore calculate the same derivatives in a second way,
with dual numbers.

## Dual numbers

A dual number consists of a value and a derivative. It is written as

\[
a + a'\,\delta , \qquad \delta^2 = 0 ,
\]

where \(\delta\) is a symbol, not a small number. Calculating with such numbers
as usual, and leaving out the terms with \(\delta^2\), reproduces the rules of
differentiation:

\begin{equation}
\begin{aligned}
(a + a'\delta) + (b + b'\delta) &= (a + b) + (a' + b')\,\delta , \\
(a + a'\delta)\,(b + b'\delta) &= ab + (a'b + ab')\,\delta , \\
\frac{a + a'\delta}{b + b'\delta} &=
\frac ab + \frac{a'b - ab'}{b^2}\,\delta , \\
g(a + a'\delta) &= g(a) + g'(a)\,a'\,\delta .
\end{aligned}
\label{eq:dual-rules}
\end{equation}

The last rule, the chain rule, covers functions such as the square root. A
calculation that starts with \(x + 1\,\delta\) instead of \(x\) thus ends with the
value of the result and its derivative with respect to \(x\). This is known as
forward-mode automatic differentiation (Griewank and Walther, 2008).

For example, for \(f(x) = x/(1 - x^2)^2\) at \(x = 0.5\):

| Step | Value | Derivative |
|---|---|---|
| \(x\) | 0.5 | 1 |
| \(x^2\) | 0.25 | 1 |
| \(1 - x^2\) | 0.75 | -1 |
| \((1 - x^2)^2\) | 0.5625 | -1.5 |
| \(x/(1 - x^2)^2\) | 0.8889 | 4.1481 |

The formula \(f'(x) = (1 + 3x^2)/(1 - x^2)^3\) gives the same derivative, but
has to be derived first.

## Why not finite differences

A finite difference such as \((f(x + s) - f(x - s))/(2s)\) is an approximation.
A large step \(s\) causes a truncation error, and a small one amplifies the
rounding of \(f\), so that several digits are always lost. Dual numbers have no
step and no truncation error. Only rounding remains, so the tests can compare
them with the formulas much more strictly.

## Use in the tests

The force of a bearing and the equations of a rotor are written in C++ for a
general number type. AUTO uses them with ordinary floating-point numbers. The
tests insert dual numbers, which carry one derivative for each state and each
parameter, and compare the results with the formulas.

Dual numbers are only used in the tests. The formulas are faster, because
they share intermediate results, and they can be arranged to avoid the loss of
digits close to the wall.

## What this does not check

- **The equations themselves.** Dual numbers differentiate the force as it is
  implemented. If the force is wrong, both derivatives agree and are wrong as
  well. The force is therefore checked separately, by numerical integration of
  the pressure.
- **Singular states.** Where a derivative does not exist or is defined as a
  limit, such as at
  [zero pure squeeze velocity](../theory/bearings/short.md#limits), the
  calculation with dual numbers does not give the chosen value. These states have
  their own tests.

## References

- A. Griewank and A. Walther, *Evaluating derivatives: principles and techniques
  of algorithmic differentiation*, 2nd edition, SIAM, 2008,
  [doi](https://doi.org/10.1137/1.9780898717761).
