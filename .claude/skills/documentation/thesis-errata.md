# Known errors in the thesis

Found by reading the thesis and deriving the equations again. The list is not
complete; add an entry when you have verified a new one.

They apply to the version published by
[KIT Scientific Publishing](https://publikationen.bibliothek.kit.edu/en/1000036099).
Pages are printed pages; PDF page = printed page + 32.

| Where | Printed | Correct | Why |
|---|---|---|---|
| Eq. 3.7, p. 31; eq. 3.11, p. 32 | \(V_1 = v_{y1} - V_p\), \(+V_p\) on the right | \(V_1 = v_{y1} + V_p\), \(-V_p\) on the right | With \(V_p\) from eq. 4.3, positive into the film, only this gives the sign of the porous term in eq. 4.5 |
| Eq. 3.16, 3.17, p. 33 | \(\dot\phi_y\) term along \(\mathbf{i}''_x\) | Along \(\mathbf{i}''_y\) | It is the rotation about the y-axis; eq. 3.18 has it in the y-component |
| Eq. 2.13, p. 22; eq. 4.12 for \(i = \mathrm{sr}\), p. 46 | \(\frac{2\sqrt2}{3}\), \(\frac{\sqrt2}{9}\) | \(\frac43\), \(\frac29\) | Eq. 2.12 has the effective radius \(\hat\beta/2\) of two equal asperities; an asperity on a smooth surface has \(\hat\beta\). Eq. 2.14 (two rough surfaces) is correct |
| Text below eq. 2.16, p. 22 | "valid for arbitrary film thicknesses" | Accurate only for \(d \lesssim 1\) | Compared with eq. 2.15 the fit is 1.9 times too large at \(d = 2\) and 4.4 times at \(d = 3\) (\(n = 3/2\)) |
| Eq. 4.22, 4.23, p. 49 | \(\gamma' - \frac{1}{2}\) | \(\gamma' - \frac{1}{2}\Omega^*\) | Eq. 4.19, and the pressure boundaries given directly below both equations. The printed form holds only for \(\Omega^* = 1\) |
| Text below eq. 4.22, p. 49 | \(\theta_1 = \frac{1}{2}\pi + \tan^{-1}(\ldots/\varepsilon')\) for all \(\varepsilon'\) | Only for \(\varepsilon' > 0\); for \(\varepsilon' < 0\) it is \(\theta_2\) | \(\tan^{-1}\) does not distinguish opposite directions of \(\boldsymbol v_s\); the pressure in eq. 4.22 is negative above it for \(\varepsilon' < 0\) |
| Eq. 4.23, p. 49 | \(p^*_h = (\ldots)\) | \(p^*_h = -(\ldots)\) | Substitution in eq. 4.5 without the axial term gives the right side with the opposite sign; in the steady state the printed pressure is negative on \(0 < \theta < \pi\), where the text says it is positive |
| Footnote on p. 53 | With the Gümbel condition the pressure boundaries "always are independent from the axial coordinate for aligned axes" | Only for a journal at rest | The sine and cosine parts of eq. 4.28 depend on \(z\) in a different way. In a moving bearing the boundaries shift by up to 5° between the middle and the ends at \(L/D = 1\), and 7° at \(L/D = 2\). The effect on the force is below 0.2% |
| Text on p. 64 and in sec. 5.5, p. 88 and 89 | Load and moment capacity of a misaligned bearing approach infinity when the minimum film thickness goes to zero | They remain finite; only the pressure is unbounded | Scaling near the point of contact, and finite differences with concentrated points down to a film of 1e-5 (`docs/theory/bearings/galerkin-tilted.md`). The thesis cites Boedo and Booker (2004) |
| Fig. 5.30, p. 89 | Color scale of the moment from 0.0001 to 1 | Values of fig. 5.3; the scale of fig. 5.30 is probably mislabeled | At four points of fig. 5.3 it reads 23 to 48% more than that figure, with which the project agrees within 1%. At small tilts its moment is not proportional to the tilt. Fig. 5.29, the force, is correct |
| Eq. 4.31, p. 52 | Sums and systems from \(n = 0\) for sine and cosine | The sine of \(n = 0\) is zero, so its system begins at \(n = 1\) | With \(n = 0\) the matrix of the sines is singular |
| Eq. 4.27, p. 51 | \(+\lambda_1^2\) | \(-\lambda_1^2\) | Follows from eq. 4.6 with 4.25 and 4.26; the modified Bessel functions in appendix C need it |
| Text before eq. 6.6, p. 106 | \(m_0 = m_\text{disk}/4\), \(M_0 = m_\text{rotor}/4\), mass \(2(M_0 + 2m_0)\) at the disk | \(m_0 = m_\text{rotor}/4\), \(M_0 = m_\text{disk}/2\), mass \(2(M_0 + m_0)\) | Figure 6.11 and the mass factors in eq. 6.6 |
| Appendix B, first paragraph, p. 125 | \(\iota = c/L\) | \(\iota = L/c\) | Nomenclature, and \(\bar\varepsilon = \bar e/c\) with \(\bar e = L\sqrt{\phi_x^2 + \phi_y^2}\) |
| Eq. B.7, p. 126 | \(\iota\,(\ldots)/\bar\varepsilon\) | \(\iota^2(\ldots)/\bar\varepsilon^2\) | Time derivative of the angle of \((\phi_x, \phi_y)\), with eq. B.5 |
