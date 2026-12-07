# RILL

ME 697 hydrocode course project, Fall 2026. RILL is named for a small stream.

Current scope: artificial-viscosity option in Python. HVRB and
reactive simulations are not implemented.

The Python prototype runs the input-deck case and displays its figures,
prints a run summary, and exports separately controlled tracer histories and
field snapshots. Setup is controlled throug the input_deck

## Layout

```text
RILL/
  python/              Python hydrocode, runner, plotting, and student tests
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
  AGENTS.md            Local AI guidance (ignored)
  AI_USAGE.md          Local assistance record (ignored)
  LICENSE              MIT license for original repository material
```

See [python/README.md](python/README.md) for the layout and IDE/environment setup.
Inputs remain tracked. Generated outputs are ignored by Git.

## Build the report

Requirements: the local TeX installation, `pdflatex`, and `latexmk`.
From the repository root:

```sh
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error -outdir=../build latex/report.tex
```

Open `build/report.pdf`. All compilation products are isolated in `build/` and
are excluded from commits. The LaTeX source is tracked and recreates the PDF.

Figures can be loaded from `outputs/figures/` or `latex/assets/`; exported LaTeX
tables can be included from `outputs/tables/`.
