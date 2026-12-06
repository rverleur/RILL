# RILL

ME 697 hydrocode course project, Fall 2026. RILL is named for a small stream.

Current scope: the student's chosen artificial-viscosity option, with a working
Python prototype followed by a Rust reimplementation for learning. HVRB and
reactive simulations are deferred. The assignment's separate, non-code detonation
analysis remains required.

The Python prototype now runs the input-deck case and displays its figures,
prints a run summary, and exports separately controlled tracer histories and
field snapshots. Schema 2 TOML controls the serial AV coefficients, one global
resolution, the body/slab stack, tracer locations, and output cadence.
See [the Python run instructions](python/README.md) for IDE
setup, settings, output files, and the remaining separate report deliverables.

## Layout

```text
RILL/
  python/              Python hydrocode, runner, plotting, and student tests
  rust/                Student-authored Rust reimplementation (currently empty)
  data/
    inputs/            Input deck and material library
    reference/         Future data with source attribution
  outputs/
    runs/              Per-run CSV histories and snapshots
    figures/           Manually saved figures used in the report
    tables/            Future tables used in the report
  latex/
    report.tex         Main report document and formatting
    metadata.tex       Author/date placeholders and report title
    sections/          Section headings and requirement prompts
    assets/            Author-created assets, including handwritten scans
  build/               Generated report.pdf and all LaTeX build files (ignored)
  AGENTS.md            Assignment boundaries for future AI assistance
  AI_USAGE.md          Initial assistance record and file manifest
  LICENSE              MIT license for original repository material
```

Empty directories are retained with `.gitkeep` files. See
[python/README.md](python/README.md) for the layout and IDE/environment setup.
The Rust directory remains empty. Inputs and report-supporting outputs are not
ignored by Git. Keep the data and source attribution needed to reproduce the
submitted results in this repository.

## Build the report

Requirements: the local TeX installation, `pdflatex`, and `latexmk`.
From the repository root:

```sh
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error -outdir=../build latex/report.tex
```

Open `build/report.pdf`. All compilation products are isolated in `build/` and
are excluded from commits. The LaTeX source is tracked and recreates the PDF.
Edit `latex/metadata.tex` to supply the author and report date. Replace any
remaining gray prompts with original work.

Figures can be loaded from `outputs/figures/` or `latex/assets/`; exported LaTeX
tables can be included from `outputs/tables/`. Add **RILL to the header of every
submitted plot**, as required by assignment Section 11.

## Assignment and authorship

The source documents remain in the sibling `../Assignment Details/` directory:

- `ME697_Class_Project_rev-0.pdf`: scope, deliverables, grading, and AI rules.
- `Hydrocode_Eqns_rev-0.pdf`: hydrocode equation sheet.
- `ME697_Lec19_2026-10-07_Addendum.pdf`: artificial-viscosity lecture addendum.
- `Wilkins-AppendixAandB.pdf`: second-shock and KO reference material.
- `Wilkins-EOSandStrengthPropertyTable.pdf`: reference property tables.
- `HVRB_Eqns_rev-0.pdf`: optional extra-credit burn-model material.

The assignment does not prescribe a font, margin, page count, or report heading
sequence. This template uses US Letter, 11-point type, one-inch margins, numbered
sections, a contents page, and page headers/footers.

Section 10 prohibits AI assistance with the numerical method, code architecture,
discretization/update scheme, and verification suite. It permits ordinary editor
assistance, input/file-I/O plumbing, plotting/formatting, and refactoring
student-written code; conceptual help and review require judgment. The original
scaffold used broad file containers as document/file organization. On November
17, the author additionally requested an AI-arranged empty Python module and
test-file layout. This assistance is recorded in `AI_USAGE.md` and the report;
Section 10 does not state an exception for empty module/test layouts.

The report prompts restate assignment requirements; they do not supply solutions,
derivations, scientific figures, test procedures, or results. Make and date the
required handwritten PDV prediction **before running simulations**. Preserve the
original and include a scan in the report. Update the AI declaration as assistance
changes; the current record is in `AI_USAGE.md`.

## Before submission

- Complete the Python implementation and all required analysis in the student's
  own work; the later Rust learning exercise does not replace the required case.
- Supply setup/dependency details and exact instructions for one specified case,
  including its inputs, termination time, and expected output locations. The
  current default case and IDE runner are documented in `python/README.md`.
- Cite public sources for every model, method, and constant.
- Submit the completed report as one PDF and the source as one archive or a public
  repository link, including `LICENSE`. Due: December 11, 2026, at 11:59 p.m.

The MIT license applies to original repository material. Third-party sources and
data retain their own rights and must be identified separately when added.
