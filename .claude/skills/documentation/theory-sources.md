# Sources for the theory

Used by "Check theory against the literature" in [SKILL.md](SKILL.md).
`scripts/citations.py` reads this file: it follows the rows with "yes" and
skips every DOI that occurs here.

## Sources in use

| Source | DOI or link | Follow | Used for |
|---|---|---|---|
| van Buuren (2013), thesis | 10.5445/ksp/1000036099 | yes | Everything; errors in [thesis-errata.md](thesis-errata.md) |
| van de Vrande (2001), thesis | 10.6100/ir550147 | yes | Short, long and hybrid bearing (ch. 4); symmetric rotor on short bearings with our scaling and κ = 1/2 (sec. 5.2): Hopf speeds 2.7563, 2.7353, 2.6712, period doublings, folds |
| Childs, Moes, van Leeuwen (1977) | 10.1115/1.3453021 | no: over 100, search by subject | Pure squeeze velocity, impedance (eqs. 3 to 19), limits of the Ocvirk solution (p. 199) |
| Hollis, Taylor (1986) | 10.1115/1.3261158 | yes | Sub- and supercritical whirl on short bearings. Only the abstract was accessible |
| van Breemen (2016), MSc thesis | https://repository.tudelft.nl/file/File_63f2b171-2a2d-4cb7-8132-f34787825b51 | no | Type of the Hopf bifurcation (fig. 4.2). Pressure boundaries fixed at 0 and π; its Γ is 2/F₀* for κ = 1/2 |
| San Andrés (2010), Notes 5 | https://rotorlab.tamu.edu/me626/Notes_pdf/Notes05%20rigid%20rotor%20on%20JBs%2010.pdf | no | Steady-state force (eq. 5.5), always stable for ε > 0.75, whirl frequency ratio |
| Ocvirk (1952), NACA TN 2808 | https://ntrs.nasa.gov/citations/19930083541 | no | Origin of the short-bearing solution |

Open copies: van de Vrande https://pure.tue.nl/ws/files/2435915/200210035.pdf,
Childs https://pure.tue.nl/ws/files/3344698/Metis251029.pdf.

## Screened citing publications

"Nothing" means that the passages on the source and on our subjects contain
nothing that changes a page. "Not accessible" is to be tried again.

| Publication | DOI | Cites | Result (2026-12-27) |
|---|---|---|---|
| Mihajlovic (2005), thesis | 10.6100/ir591879 | van de Vrande | Friction in rotors; nothing |
| Becker, Seemann (2017) | 10.5445/ir/1000082803 | van de Vrande | Deformed bearings, compares the pressure model only; nothing |
| Baum (2018), thesis | 10.5445/ir/1000081337 | van de Vrande | Gas foil bearings; also subcritical Hopf bifurcations with a fold at a lower speed (ch. 5) |
| Numerical continuation applied to nonlinear rotor dynamics (2016) | 10.1016/j.piutam.2016.03.032 | van de Vrande | Not accessible |
| Stellmach et al. (2026) | 10.2139/ssrn.7635278 | van Buuren | Porous gas bearings; nothing |
| Misaligned turbulent gas bearings (2026) | 10.30678/fjt.176240 | van Buuren | Gas, turbulent; read again for phase 5 (misalignment) |
| Porous misaligned crankshaft bearing (2023) | 10.1051/meca/2022027 | van Buuren | Not accessible; for phase 5 |
| Chatzisavvas (2018), thesis | 10.26083/tuprints-00007780 | van Buuren | Not accessible; for phase 6 (Galerkin bearing) |
| Marian (2021), thesis | 10.25593/978-3-96147-440-0 | van Buuren | Not accessible; surface textures |
| Rübel (2009), thesis | 10.11588/heidok.00009914 | Hollis | Short bearing valid up to L/R = 1, that is L/D = 1/2 (sec. 5.1.6): agrees |
| Rabinowitsch fluid, short bearings (2025) | 10.3390/lubricants13050194 | Hollis | Non-Newtonian; nothing |
| Stability of rotors in semi-floating ring bearings (2014) | 10.1007/s11071-014-1759-5 | van de Vrande | Not accessible; short bearing, flexible rotor |
| Analysis of compliant cylindrical journal bearings (2013) | 10.1016/j.mechmachtheory.2013.01.008 | van de Vrande | Not accessible; compliant bearings |
| Oil whirl in a hydrodynamic journal bearing (2019) | 10.1007/s40430-019-1724-9 | van Buuren | Not accessible; oil whirl, so try again first |
| Mobility method with non-Newtonian fluid (2020) | 10.1007/s12239-020-0123-7 | van Buuren | Not accessible; engine bearings |
| Dimples in porous journal bearings (2025) | 10.1177/13506501251345197 | van Buuren | Not accessible; outside our models |
| Transient gas storage in porous bearings (2026) | 10.2139/ssrn.7550203 | van Buuren | Not read; outside our models |

OpenAlex misses citations: the rows of 2013 and 2014 came from
Semantic Scholar. For a new page, also use "cited by" in Google Scholar or
Semantic Scholar.
