# Sources for the theory

Used by "Check theory against the literature" in [SKILL.md](SKILL.md).
`scripts/citations.py` reads this file: it follows the rows with "yes" and
skips every DOI that occurs here.

## Sources in use

| Source | DOI or link | Follow | Used for |
|---|---|---|---|
| van Buuren (2013), thesis | 10.5445/ksp/1000036099 | yes | Everything; errors in [thesis-errata.md](thesis-errata.md) |
| van de Vrande (2001), thesis | 10.6100/ir550147 | yes | Short, long and hybrid bearing (ch. 4); finite bearing for L/D = 1 by finite differences: load, stiffness and damping (figs. 4.7 to 4.9; the PDF holds the curves as vector graphics, so their coordinates can be extracted; ours agree within 1%); symmetric rotor on short bearings with our scaling and κ = 1/2 (sec. 5.2): Hopf speeds 2.7563, 2.7353, 2.6712, period doublings, folds. Two problems: eq. 4.17 (hybrid) has poles for a moving journal; the Hopf speed 1.9594 on p. 63 belongs to F₀* = 1, not 2 |
| Childs, Moes, van Leeuwen (1977) | 10.1115/1.3453021 | no: over 100, search by subject | Pure squeeze velocity, impedance (eqs. 3 to 19), limits of the Ocvirk solution (p. 199); long bearing (eqs. 10 to 12, 20 to 22). Combines short and long bearing as mobility vectors (p. 202) |
| Hollis, Taylor (1986) | 10.1115/1.3261158 | yes | Sub- and supercritical whirl on short bearings. Only the abstract was accessible |
| van Breemen (2016), MSc thesis | https://repository.tudelft.nl/file/File_63f2b171-2a2d-4cb7-8132-f34787825b51 | no | Type of the Hopf bifurcation (fig. 4.2). Pressure boundaries fixed at 0 and π; its Γ is 2/F₀* for κ = 1/2 |
| San Andrés (2010), Notes 5 | https://rotorlab.tamu.edu/me626/Notes_pdf/Notes05%20rigid%20rotor%20on%20JBs%2010.pdf | no | Steady-state force (eq. 5.5), always stable for ε > 0.75, whirl frequency ratio |
| Moes, Bosma (1981) | 10.1115/1.3251711 | no | Origin of the hybrid bearing. Not accessible; known through van de Vrande (p. 37) |
| Greenwood, Williamson (1966); Greenwood, Tripp (1970) | 10.1098/rspa.1966.0242, 10.1243/pime_proc_1970_185_069_02 | no | Origin of the contact model. Not accessible; checked with the two rows below and by deriving the prefactors |
| Faraon (2005), thesis | https://ris.utwente.nl/ws/files/6070914/thesis_Faraon.pdf | no | Contact with one rough surface (eq. 3.15, equal to our \(\frac43\), because his E' is 2E, eq. 2.11) and with two (C.17) |
| Mixed lubrication of a journal bearing (2015) | 10.1016/j.triboint.2015.12.024 | no | Prefactor for two rough surfaces (eq. 9), equal to thesis eq. 2.14 |
| Boyaci (2011), thesis | 10.5445/ksp/1000025224 | no | Rotor on two short bearings: cylindrical and conical motion, Hopf points of both (fig. 5.6, ℓ/L_r = 0.4), presentation of the results (sec. 5). Sections and Lyapunov exponents (sec. 3.3, table 3.1). His rotor is elastic and has external damping |
| Schiffmann, Spakovszky (2012) | 10.1115/detc2012-70899 | no | Gyroscopic effect on the conical mode (eqs. 8 to 10). Open copy: http://hdl.handle.net/1721.1/116093 |
| Swift, Wiesenfeld (1984) | 10.1103/physrevlett.52.705 | no | A symmetric motion does not double its period. Abstract only; the page derives it from the multipliers |
| Ocvirk (1952), NACA TN 2808 | https://ntrs.nasa.gov/citations/19930083541 | no | Origin of the short-bearing solution |
| Sommerfeld (1904) | https://archive.org/details/zeitschriftfrma34runggoog | no | Scan of vol. 50 without text; PDF page = printed page + 20. Eq. 16 (p. 109) holds half of the Sommerfeld angle in an integral that he calls known; the substitution itself does not occur on the pages read (102 to 111, 132 to 151) |
| Priest, Hart, Dwyer-Joyce (2026) | 10.1016/j.triboint.2025.111051 | no | The Sommerfeld substitution by that name, with our signs (eq. 7). Open copy: https://strathprints.strath.ac.uk/93652/ |
| Shen, Wang (2007) | 10.1016/j.apnum.2006.07.012 | no | Polynomials that are orthogonal in both integrals, from an eigenvalue problem (sec. 2.1): the axial functions of the Galerkin bearing. Open copy: https://www.math.purdue.edu/~shen7/pub/SW_ANM.pdf |
| Higham (2009) | 10.1002/wics.18 | no | LDLᵀ exists and is unique for definite matrices. Open copy: https://eprints.maths.manchester.ac.uk/1199/ |
| Dormand, Prince (1980) | 10.1016/0771-050X(80)90013-3 | no | Time integration. Not read; the coefficients were compared with those of SciPy (`RK45`), all equal |
| Benettin et al. (1980) | 10.1007/BF02128236 | no | Largest Lyapunov exponent from a repeatedly scaled deviation. Not read; checked with the system of Lorenz |
| Sprott (1997, 2005) | https://sprott.physics.wisc.edu/chaos/lorenzle.htm | no | Largest exponent of the system of Lorenz, 0.906 |
| Amat, Busquier, Gutiérrez (2003) | 10.1016/S0377-0427(03)00420-5 | no | Halley's method and its third order (sec. 2) |
| Boedo, Booker (2004) | 10.1115/1.1739241 | no | Tilted journal: claims infinite load and moment at contact of one end. Abstract only (deposited at Crossref). Our scaling and finite differences contradict it |
| Eling et al. (2016) | 10.3390/lubricants4030033 | no | Film of a tilted journal (eq. 20), equal to thesis eq. 4.2 |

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
| Misaligned turbulent gas bearings (2026) | 10.30678/fjt.176240 | van Buuren | Abstract only: the download gives no PDF. Misalignment within the bearing, gas film; nothing |
| Porous misaligned crankshaft bearing (2023) | 10.1051/meca/2022027 | van Buuren | Abstract only: the download gives no PDF. Misalignment within the bearing; tilted film |
| Chatzisavvas (2018), thesis | 10.26083/tuprints-00007780 | van Buuren | Not accessible, tried again 2026-12-28 (bot check); Galerkin bearing |
| Marian (2021), thesis | 10.25593/978-3-96147-440-0 | van Buuren | Not accessible; surface textures |
| Rübel (2009), thesis | 10.11588/heidok.00009914 | Hollis | Short bearing valid up to L/R = 1, that is L/D = 1/2 (sec. 5.1.6): agrees |
| Rabinowitsch fluid, short bearings (2025) | 10.3390/lubricants13050194 | Hollis | Non-Newtonian; nothing |
| Stability of rotors in semi-floating ring bearings (2014) | 10.1007/s11071-014-1759-5 | van de Vrande | Not accessible; short bearing, flexible rotor |
| Analysis of compliant cylindrical journal bearings (2013) | 10.1016/j.mechmachtheory.2013.01.008 | van de Vrande | Not accessible; compliant bearings |
| Huang et al. (2021), stability of long bearings (https://www.sciopen.com/local/article_pdf/10.1007/s40544-020-0448-2.pdf) | 10.1007/s40544-020-0448-2 | Hollis | Same steady state as ours; pressure boundaries fixed at 0 and π for a moving journal, a different model with other damping; nothing |
| Continuation of quasi-periodic solutions (2024) | 10.1007/s11071-024-10616-9 | Hollis | Short bearing only; nothing |
| Nonlinear stability of long bearings by continuation (2013) | 10.1016/j.mechmachtheory.2013.10.002 | Hollis | Not accessible; long bearing, so try again first |
| Short and long bearings, laminar and turbulent (2017) | 10.1016/j.apm.2017.04.013 | Hollis | Not accessible; long bearing |
| Flexible rotors on journal bearings, parts I and II (2017) | 10.1115/1.4037730, 10.1115/1.4037731 | Hollis | Abstract only; finite bearings |
| Hysteresis loop by continuation (2014) | 10.1177/0954406214538618 | Hollis | Abstract only; short bearing, folds of the whirl as on the results page |
| Flexible rotors on journal bearings (2017), thesis | 10.14288/1.0344002 | Hollis | Abstract only; finite bearings |
| Limit cycle predictions of a journal-bearing system (1990) | 10.1115/1.2899561 | Hollis | Abstract only; nothing |
| Dissertation, LSU (2005) | 10.31390/gradschool_dissertations.1243 | Hollis | Download failed |
| Two papers in Nonlinear Dynamics (2023, 2024) | 10.1007/s11071-023-08788-x, 10.1007/s11071-024-10019-w | Hollis | Download failed |
| Finite length, high eccentricity (2011) | 10.1007/s11071-010-9706-6 | Found by search | Download failed; finite bearing |
| Models for finite bearings | 10.1115/1.4000389, 10.1115/1.2834144, 10.1115/1.4031753, 10.1115/1.4025760 | Moes, Bosma | Not read; approximations, superseded by the Galerkin bearing |
| Oil whirl in a hydrodynamic journal bearing (2019) | 10.1007/s40430-019-1724-9 | van Buuren | Not accessible; oil whirl, so try again first |
| Mobility method with non-Newtonian fluid (2020) | 10.1007/s12239-020-0123-7 | van Buuren | Not accessible; engine bearings |
| Dimples in porous journal bearings (2025) | 10.1177/13506501251345197 | van Buuren | Not accessible; outside our models |
| Transient gas storage in porous bearings (2026) | 10.2139/ssrn.7550203 | van Buuren | Not read; outside our models |
| Pfeil, Duvigneau, Woschke (2023) | 10.24425/bpasts.2023.148252 | Found by search | Finite bearing with the Gümbel condition; exact in the axial direction, finite elements around the circumference. Neglects the tilt within the bearing, as we do, and names it as an open problem. Agrees with the Galerkin page |
| Pfeil et al. (2021, 2023), earlier work of the previous row | 10.1002/pamm.202100028, 10.1016/j.ijmecsci.2023.108164 | Found by search | Not accessible |
| Tao (1959) | 10.1090/qam/134092 | Found by search | Not accessible (403); exact solution for a finite bearing with Heun functions |
| Pasini et al. (2020) | 10.2514/6.2020-3786 | Found by search | Not accessible; Fourier series of the pressure in a finite bearing |
| Lombera Rodríguez, Tello (2022) | 10.1007/s40324-021-00253-2 | Found by search | Not accessible, not even the abstract; try again first. By its title the load of a misaligned bearing is finite, as on our page |
| Jang, Khonsari (2015), review of misaligned bearings | 10.3390/lubricants3010027 | Found by search | Repeats the result of Boedo and Booker, and mentions that earlier studies found finite values; no equations or values to compare |

No publication was found that uses the Sommerfeld angle in Galerkin's method. That part of the
Galerkin page rests on its derivation and on the numerical checks in `tests/test_theory.py`
(2026-12-28, searched again 2026-12-29).

OpenAlex misses citations: the rows of 2013 and 2014 came from
Semantic Scholar. For a new page, also use "cited by" in Google Scholar or
Semantic Scholar.

### Judged by title only

They cite Hollis and Taylor, and their titles treat other rotors, other bearings or
stability in general (2026-12-28):

- 10.1016/j.jsv.2024.118907
- 10.1115/1.4055533
- 10.1007/s11071-022-07837-1
- 10.1115/1.4050367
- 10.1007/s11071-021-06234-4
- 10.1007/978-981-15-8049-9_42
- 10.1063/5.0001252
- 10.1063/5.0001248
- 10.1016/j.triboint.2019.106154
- 10.1177/1350650119893896
- 10.1115/1.4044822
- 10.1115/1.4043971
- 10.1115/1.4037995
- 10.14288/1.0371617
- 10.1002/9781118700280.ch8
- 10.70675/79e2dfc7z857dz447fza522z53b0c19029d3
- 10.1115/1.4034733
- 10.1002/9780470059432.ch6
- 10.1002/9780470059432.ch4
- 10.1002/9780470059432.ch5
- 10.1007/s00707-015-1541-x
- 10.1007/978-3-319-06590-8_171
- 10.1007/s10483-013-1706-9
- 10.1533/9780857094537.9.647
- 10.1177/0954406211413520
- 10.1016/j.ijnonlinmec.2011.06.005
- 10.1016/j.triboint.2010.08.009
- 10.1016/j.cnsns.2010.06.004
- 10.4028/www.scientific.net/amr.97-101.2634
- 10.1007/978-3-540-69741-1_8
- 10.1115/1.3007973
- 10.1007/s11071-008-9403-x
- 10.1515/ijnsns.2007.8.1.21
- 10.1115/1.2197842
- 10.1016/j.triboint.2005.07.031
- 10.1115/1.2125927
- 10.1115/1.2149394
- 10.1115/1.2159035
- 10.1243/135065005x33919
- 10.1115/1.2181185
- 10.1016/s0301-679x(01)00095-0
- 10.1142/s0218127401001955
- 10.1006/jsvi.1999.2388
- 10.1007/978-94-011-5320-1_26
- 10.1243/0959651981539550
- 10.1115/1.2834593
- 10.1023/a:1008256016459
- 10.1109/acc.1998.688390
- 10.12681/eadd/6777
- 10.1177/107754639500100403
- 10.1007/bf00430940
- 10.1016/0041-624x(91)90039-b
- 10.1007/bf01865277
- 10.1016/0022-460x(89)90594-4
