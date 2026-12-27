# Scaling

All models are written in dimensionless form. This page defines the scaled
quantities; the other theory pages and the code use no others. The scaling is
that of the
[thesis](https://publikationen.bibliothek.kit.edu/en/1000036099)
(eqs. 4.2, 4.4, 4.5, 4.10 and 6.1). Dimensionless quantities carry an
asterisk, unless their symbol exists only in dimensionless form.

## Quantities

The bearing has inner radius \(R_i\), diameter \(D = 2R_i\), length \(L\) and
radial clearance \(c\), and is filled with a lubricant of dynamic viscosity
\(\eta\). Lengths in the film are scaled with the clearance and time \(t\) with
a reference angular frequency \(\Omega_0\).

| Quantity | Definition |
|---|---|
| Time | \(\tau = \Omega_0 t\), with \((\;)' = \mathrm{d}(\;)/\mathrm{d}\tau\) |
| Axial coordinate | \(z^* = z/L\), from \(-\tfrac12\) to \(\tfrac12\) |
| Film thickness | \(h = H/c\) |
| Eccentricity vector, eccentricity ratio | \(\boldsymbol\varepsilon = \boldsymbol e/c = (\varepsilon_x, \varepsilon_y)\), \(\varepsilon = \lVert\boldsymbol\varepsilon\rVert\) |
| Slenderness | \(\kappa = R_i/L\), so \(L/D = 1/(2\kappa)\) |
| Speed | \(\Omega^* = (\Omega_1 + \Omega_2)/\Omega_0\), with the angular velocities \(\Omega_1\) of the bearing and \(\Omega_2\) of the journal |
| Pressure | \(p^* = (c/R_i)^2\, p/(6\eta\Omega_0)\) |
| Force | \(F^* = (c/R_i)^2\, F/(\eta\Omega_0 L D)\) |
| Unbalance | \(a^* = a/c\), with the distance \(a\) between the center of mass and the axis of the rotor |

In the rotor models the bearing stands still, so \(\Omega^* = \Omega/\Omega_0\)
with the rotor speed \(\Omega\).

## Force and pressure

A pressure \(p\) acts on the journal area \(R_i\,\mathrm{d}\theta\,\mathrm{d}z\).
With the definitions above, a force component with direction cosine
\(\cos\theta\) becomes

\begin{equation}
F^* = \frac{6 R_i L}{L D} \int\!\!\int p^* \cos\theta \,
\mathrm{d}\theta\, \mathrm{d}z^*
= 3 \int\!\!\int p^* \cos\theta \, \mathrm{d}\theta\, \mathrm{d}z^* .
\label{eq:force-scaling}
\end{equation}

The factor 3 belongs to this combination of pressure and force scales.

!!! warning "Forces from other sources"
    Some sources leave the factor 3 out of \(\eqref{eq:force-scaling}\) and
    include it in the force scale. Their loads then differ by a factor 3 from
    the loads used here. Convert them before comparing results.

## Reference frequency and load

For a rotor of mass \(m\) that carries a constant load \(F_0\), the reference
frequency is

\begin{equation}
\Omega_0 = \sqrt{\frac{F_0}{m c}} .
\label{eq:reference-frequency}
\end{equation}

It makes the scaled load in the equations of motion equal to one. The
load then remains only in the parameter

\begin{equation}
F_0^* = \Bigl(\frac{c}{R_i}\Bigr)^{2} \frac{F_0}{\eta\,\Omega_0 L D}
= \Bigl(\frac{c}{R_i}\Bigr)^{2} \frac{\sqrt{F_0\, m\, c}}{\eta L D} ,
\label{eq:load-parameter}
\end{equation}

which does not depend on the speed. A continuation in \(\Omega^*\) at constant
\(F_0^*\), \(a^*\) and \(\kappa\) therefore describes the slow run-up of one given
machine, provided that the viscosity stays constant. In a real machine the
lubricant heats up with increasing speed, which lowers \(\eta\) and raises
\(F_0^*\).

For a rotor on two identical bearings, each bearing carries \(F_0/2\). The
Sommerfeld number, a common measure of the load on one bearing, is
then

\[
S = \frac{\eta\,(\Omega/2\pi)\, L D}{F_0/2} \Bigl(\frac{R_i}{c}\Bigr)^{2}
= \frac{\Omega^*}{\pi F_0^*} .
\]
