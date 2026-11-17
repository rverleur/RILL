# AI assistance record

Date: November 16, 2026.

Tool attribution requested by the author: **ChatGPT-6 Astra**. The model label is
recorded as supplied by the author.

The author requested review of the supplied assignment documents and their AI
rules; a hydrocode name; empty, separate Python, Rust, data, output, and LaTeX
containers; a placeholder-only report; local PDF compilation; and Git
initialization with an initial commit.

The assistant proposed **RILL**, created the administrative scaffold, prepared
LaTeX formatting and section prompts, drafted this disclosure, built and visually
checked the template PDF, and initialized and committed the repository. Assignment
requirements were reviewed with read-only AI subagent assistance. The supplied
assignment PDFs were read but not changed or copied into this repository.

During the initial November 16 scaffold, no substantive hydrocode source code or
scientific report prose was generated.
No numerical method, software architecture, discretization/update scheme,
verification implementation or procedure, derivation, scientific figure, or
simulation result was supplied. Section prompts only restate the assignment's
requirements. The language directories are empty. The entirety of the substantive
hydrocode code and report text remains the author's work to complete.

AI did generate the LaTeX template, placeholder prompts, name suggestion,
administrative documentation, ignore rules, and standard license text. These are
explicitly excluded from any claim that all text or source files are student-written.

## Files created or touched in the initial scaffold

- `.gitignore`
- `README.md`
- `AGENTS.md`
- `AI_USAGE.md`
- `LICENSE`
- `python/.gitkeep`
- `rust/.gitkeep`
- `data/inputs/.gitkeep`
- `data/reference/.gitkeep`
- `outputs/runs/.gitkeep`
- `outputs/figures/.gitkeep`
- `outputs/tables/.gitkeep`
- `latex/assets/.gitkeep`
- `build/.gitkeep`
- `latex/report.tex`
- `latex/metadata.tex`
- `latex/sections/01_problem.tex`
- `latex/sections/02_method.tex`
- `latex/sections/03_verification.tex`
- `latex/sections/04_results.tex`
- `latex/sections/05_detonation.tex`
- `latex/sections/06_design.tex`
- `latex/sections/07_reproducibility.tex`
- `latex/sections/08_conclusions.tex`
- `latex/sections/09_references.tex`
- `latex/sections/10_appendix.tex`

Generated local artifacts: `build/report.pdf`, LaTeX auxiliary/log files in
`build/`, and Git metadata in `.git/`. Temporary PDF text extraction and rendered
preview images were created outside the repository for review.

## Future assistance

Update this record and the report's AI-use subsection after any further use.
Describe the tool, actual request, assistance received, and exact files touched.
The initial disclosure above applies only to the November 16 scaffold. Later
assistance is recorded below.

## November 17, 2026: Python scaffold and environment

Tool: **Codex**. No additional model label was supplied by the author for this
session. Read-only AI subagent assistance reviewed the layout and disclosure.

The author requested an intelligent file layout for material/cell data types,
material-library loading, problem-configuration loading, initialization of both
Lagrangian meshes, leapfrog integration, and future tests including an
explicit-solution comparison. The author explicitly requested no implementation,
a local virtual environment with scientific libraries, and a commit named
`Scaffold python project`.

Codex arranged the requested components into empty Python modules and test-file
placeholders, added fixture directories, documented the layout and IDE setup,
and added dependency and pytest configuration files. This is AI assistance with
module/file organization. Section 10 prohibits AI code-architecture and
verification-suite design and does not expressly exempt an empty layout; this
record does not assert an assignment exception.

No material constants, configuration schema, mesh construction logic, integration
equations, test implementations, verification cases, error tolerances, or
simulation results were generated. All Python source/test placeholders remain
empty. The student must still implement the hydrocode and its tests.

The local environment is in `python/.venv/` and is ignored by Git. Installed
packages and versions are recorded in `python/requirements-lock.txt`; direct
dependencies are listed in `python/requirements.txt`. Environment validation
checks imports and dependency compatibility, not numerical correctness.

Files created or touched in this session:

- `README.md`
- `AI_USAGE.md`
- `latex/sections/07_reproducibility.tex`
- `python/.gitkeep` (removed)
- `python/README.md`
- `python/requirements.txt`
- `python/requirements-lock.txt`
- `python/pyproject.toml`
- `python/run.py`
- `python/rill/__init__.py`
- `python/rill/datatypes.py`
- `python/rill/material_library.py`
- `python/rill/problem_config.py`
- `python/rill/mesh.py`
- `python/rill/leapfrog.py`
- `python/tests/test_datatypes.py`
- `python/tests/test_material_library.py`
- `python/tests/test_problem_config.py`
- `python/tests/test_mesh.py`
- `python/tests/test_leapfrog.py`
- `python/tests/verification/test_explicit_solution.py`
- `python/tests/fixtures/materials/.gitkeep`
- `python/tests/fixtures/problems/.gitkeep`
- `python/tests/fixtures/reference/.gitkeep`

Local generated artifacts include `python/.venv/`, Python/pytest caches, the
rebuilt report and its auxiliary files in `build/`, and Git metadata. Assignment
text extraction, plotting checks, and report preview images use temporary files
outside the repository. The supplied assignment PDF was read but not changed.
