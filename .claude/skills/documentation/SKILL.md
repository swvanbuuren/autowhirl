---
name: documentation
description: Write, update, fix, check or verify the published documentation in docs/ (theory, results, numerics, API and development pages, zensical.toml navigation). Use for any change to docs/, when a code change makes a page outdated, when a theory page is needed before a model is implemented, and when asked whether the documentation is correct, complete, readable or renders properly.
argument-hint: "[write|update|fix|check] [page or topic]"
---

# Documentation

A page is finished when its content agrees with its sources, it says
everything the reader needs in as few words as possible, and the rendered page
has been looked at. A successful build alone proves none of these.

## Which steps apply

| Request | Steps |
|---|---|
| Write a page | 1 to 5 |
| Update after a code or theory change | 1 to 5; also search `docs/` for other pages that state the old fact |
| Fix a defect | Reproduce it (step 4), correct it, then 4 and 5; look for the same defect on other pages |
| Check or verify | 1, 4 and 5, for theory also "Check theory against the literature". Report the findings; change files only if asked to |

## 1. Collect the sources

Read `dev/PLAN.md` section 7 for the planned pages and the rules for a theory
page. Then list the sources of the page and read them, not a memory of them:

| Content | Source |
|---|---|
| Theory | [Thesis](https://publikationen.bibliothek.kit.edu/en/1000036099) (KIT Scientific Publishing, 2013), the literature it cites, and the publications in [theory-sources.md](theory-sources.md) |
| Misaligned rotor, until phase 5 is done | `archive/impedance/misalign/doc/documentation.tex` |
| Behaviour of this project | `src/`, `cpp/`, `tests/`, `mise.toml`, and the output of the command itself |
| AUTO-07p | Its manual and code at the pinned commit, `cmake/Auto07p.cmake` |

- **Thesis equations: look at the page image.** Text extraction garbles them.
  Download the PDF to the scratch directory from
  https://publikationen.bibliothek.kit.edu/1000036099/2829417.
  PDF page = printed page + 32, so eq. 4.22 on p. 49 is
  `pdftoppm -r 130 -f 81 -l 81 -png <pdf> <scratch>/thesis`.
- **The thesis contains typos.** Read [thesis-errata.md](thesis-errata.md) and
  derive every equation again before using it. Where the page deviates from
  the thesis, it says so.
- **Cite the thesis by its link above, with the equation number.** Published
  pages never refer to `archive/`: readers cannot open it.
- Never fill a gap with an assumption. If the sources disagree or are
  silent, tell the user.

## 2. Decide on the content

Determine who reads the page and which question it answers. Put each fact on
one page and link to it from the others. A new page also needs an entry in
`nav` in `zensical.toml`. API pages are generated: correct the docstring, not
the page. `docs/` holds published material only; notes go in `dev/`.

A theory page contains the assumptions, the governing equations with their
scaling and boundary conditions, the solution, its limits, the source of each
main result (thesis equation number or literature), and the checks that will
validate the implementation. Leave out long algebra, but keep each step that a
reader needs to reproduce the result. It treats one rotor or one bearing, and
holds only what follows from the equations without AUTO.

**Results** belong to a combination of rotor and bearing, never to a theory page.
Each task `<rotor>:<bearing>` has its page `docs/results/<rotor>/<bearing>.md`,
linked from the table in `docs/results/index.md` and from both theory pages;
`docs/results/symmetric/short.md` is the example. Asperity contact is a section
on that page. Results about the method (settings, the AUTO demo) stay in
`docs/numerics/`. A results page shows:

- the diagrams, each introduced by a sentence and with alternative text that
  states what it shows;
- the parameter values;
- **for every result, how to reproduce it:** a box `!!! example "Reproduce this
  result"` with the `mise run` command, its duration, and where the reader finds
  the numbers (printed points) and the diagram (file). Run each command and
  compare its output with the page. If no task gives a number, say so;
- a discussion: observation, explanation from the theory, consequence;
- the comparison with theory or reference data, and the known limitations.

Diagrams come from the code, never drawn or edited by hand. `mise run
docs:figures` copies them into `figures/` next to the page; add new ones to that
task. They are committed, so a changed result is visible in the pull request and
the site builds without running AUTO. After a change in a model, settings or
plots, run the task again, look at the images, and correct the text if needed.

## 3. Write

**Concise, but complete.** Every sentence must give the reader something they
need. After drafting, remove sentences one by one; put one back only if a
fact, condition, reason or limit is lost. Never shorten by dropping the
definition of a symbol, an assumption, a range of validity, a unit or a
known limitation.

**Style: that of the thesis, without its detours.** Read the thesis section on
the same subject, or section 4.1 or 4.2, before writing the first page.

- Open with one to three sentences that say what is treated and why.
- Use connected, sober prose in the present tense, with the model or
  the equation as subject: "The film thickness is expressed as...", "This
  solution is also known as the Ocvirk solution". No "you" on theory pages,
  no marketing, no exclamation marks.
- Build up in the thesis order: physical situation, assumptions,
  governing equation, boundary conditions, solution, validity.
- Make an equation part of the sentence, punctuate it, and define every new
  symbol directly after it: "where \(\kappa = R_i/L\) and ...".
- Justify each simplification and state its consequence: "Because the
  clearance is much smaller than the radius, ...".
- Discuss a result as observation, explanation, consequence. State
  limitations openly.
- Use the thesis notation and terms (eccentricity ratio, attitude angle,
  pure squeeze velocity), one term per concept, and American spelling.
- Use a list for assumptions and a table for lookup data. Reasoning
  belongs in paragraphs.
- Drop the thesis's filler: "it should be noted that", "the reader is
  referred to", "as was mentioned before", "in order to".

Development and API pages have the same sober tone, but instructions are
direct ("Run `mise run setup`") and reference data stays in tables.

**Markdown that renders here.** Wrap source lines at about 80 columns. The
following was tested with this configuration; the build does not warn about
violations.

| For | Write | Does not work |
|---|---|---|
| Numbered equation | `\begin{equation} ... \label{eq:name} \end{equation}` with blank lines around it; `aligned` inside it for several lines | `\label` inside `\[ ... \]`: no number is shown |
| Reference on the same page | `\(\eqref{eq:name}\)` | Bare `\eqref{eq:name}`: shown as text |
| Reference to another page | A link to the heading above the equation | `\eqref`: shows (???) |
| Unnumbered or inline math | `\[ ... \]`, `\( ... \)` | |
| Bars in a table cell | `\lvert x \rvert`, `\lVert x \rVert` | A pipe character: splits the cell |
| List | Blank line before it | List directly after text: becomes running text |
| Bold vector | `\boldsymbol v`. Other TeX packages than the default ones, `ams` and `boldsymbol` must first be loaded in `docs/javascripts/mathjax.js` | A macro of a package that is not loaded: shown in red, and the checker does not report it |
| Long equation | At most about 640 px wide, else split it with `aligned` | A wider one gets a scrollbar, also not reported |
| Footnotes, `{ #id }` | Not enabled; use plain text and heading anchors | |

Label equations that code, tests or text cite, as `eq:short-bearing-force`.
Labels are unique across the site. Before renaming one, search `src/`, `cpp/`
and `tests/` for it.

## 4. Build and look at the result

Run from the repository root, naming the pages you are working on:

```sh
uv run --no-sync python .claude/skills/documentation/scripts/check_docs.py \
  --out <scratch>/docs-shots docs/theory/reynolds.md
```

The script runs `mise run docs` and assesses its output, because that command
exits with 0 even if it reports broken links. It then checks the rendered HTML
for the defects in the table above (except split table cells), checks the
navigation, and saves screenshots of the named pages with Firefox. MathJax and
Mermaid need network access. Without pages it checks the whole site but makes
no screenshots. Correct every finding at its cause. If the script cannot run,
use `mise run docs`, read its full output, and tell the user what was not
checked.

**Open every screenshot with the Read tool.** Look for:

- red or raw LaTeX, `(???)`, missing equation numbers, equations that are cut
  off;
- Markdown shown as text, broken tables, diagrams shown as code;
- wrong heading levels, a missing navigation entry, walls of text.

## 5. Verify the content

Read the rendered page from top to bottom, as a reader who does not know the
subject. Go back to the sources for this step; do not rely on what you
remember from writing.

1. **Cross-check.** Compare each equation, number, name, default, path and
   command with its source, one by one, including signs, factors and
   indices.
2. **Equations.** Check dimensions and limits (ε → 0, zero squeeze velocity,
   L/D → 0 or ∞). Test a derived or corrected equation numerically or
   symbolically in the scratch directory.
3. **Code.** Run the examples and commands that are safe to run. Compare
   the documented options with the code. Do not run commands that
   install, publish or release.
4. **Completeness.** Is every symbol defined, every assumption stated, every
   claim supported by a source? Is anything from the sources missing that the
   reader needs?
5. **Readability.** Is the order logical? Can a sentence go without loss?

### Check theory against the literature

For every theory page that is new or whose equations or claims change, and
whenever a review of the theory is requested. Agreement with the thesis alone is
not enough: it contains errors, and it does not state every limit.

1. **Read the sources of the page** in [theory-sources.md](theory-sources.md),
   at least two that are independent of each other for each main result. Look at
   the page image for equations. A search result or abstract is a lead, not a
   source.
2. **Look for newer work.** List the publications that cite the theses of
   van de Vrande and van Buuren and the other sources marked "yes" under
   "Follow":

   ```sh
   uv run --no-sync python .claude/skills/documentation/scripts/citations.py
   ```

   It leaves out what is already screened. Read those that treat the subject of
   the page and are accessible, and add a row for each one screened.
3. **Question every sentence, not only the equations.** For each claim: which
   source supports it, for which parameters does it hold, and what happens
   outside them (light and heavy load, ε → 0 and 1, short and long)? "Always",
   "only", "close to" and "begins" need a range or a number.
4. **Explain each disagreement** between sources: another scaling, another
   assumption (such as fixed pressure boundaries) or an error. Convert the
   published value and reproduce it, with their assumption if needed. An error
   in the thesis goes into [thesis-errata.md](thesis-errata.md).
5. **Make it repeatable.** Transcribe the equations in `tests/theory.py`,
   independent of the C++ code, and compare in `tests/test_theory.py`:
   published values, and each number the page gives as our own result. The tests
   read the tables from the page, so the page cannot drift from its equations.
   They run in `mise run test` and in CI. See each new test fail once.
6. **Cite** on the page every source that supports a claim, with the equation,
   section or figure.

After any correction, repeat step 4 for that page and check the corrected
statement again. Before a commit, `mise run check` must pass.

## Report

State which pages changed, which sources each was checked against, the result
of the build and of the visual check, deviations from the thesis, for theory the
publications screened and any disagreement between them, and anything
that could not be verified. Never call something verified that was not
checked in this session.
