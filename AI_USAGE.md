# AI assistance record

Date: November 16, 2026.

Tool attribution requested by the author: **ChatGPT-6 Astra**. The model label is
recorded as supplied by the author.

The author requested review of the supplied assignment documents and their AI
rules; empty, separate Python, Rust, data, output, and LaTeX
containers; a placeholder-only report; local PDF compilation; and Git
initialization with an initial commit.

The assistant created the administrative scaffold, prepared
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

AI did generate the LaTeX template, placeholder prompts,administrative 
documentation, ignore rules, and standard license text. These are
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

## November 17, 2026: Test imports only

The author asked Codex to help with the imports in the data-type test file,
explicitly excluding test implementation. Codex added imports for the author's
`Material` and `Slab` classes alongside the existing `pytest` import and attempted
pytest collection. The runtime check could not run: `python/.venv/` was absent,
and the system Python did not have pytest installed. Read-only AI subagent
assistance reviewed the import setup.
No tests, assertions, fixtures, or changes to `datatypes.py` were supplied.
The earlier statements about empty Python files describe the scaffold when it
was created; the author has since added code to `datatypes.py`.

Files touched: `python/tests/test_datatypes.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`.

## November 17, 2026: Virtual environment relocation repair

During troubleshooting, Codex initially recreated `python/.venv/` before the
author clarified that the original environment had been moved to `.venv/` at the
repository root. The author removed that duplicate. Subsequent read-only checks
identified stale absolute paths in the moved environment's activation scripts
and command launchers. At the author's explicit request, Codex then rebuilt the
repository-root `.venv/` in place, retaining its name and installed package
versions, and checked activation, launchers, dependency consistency, and pytest
collection. Read-only AI subagent assistance reviewed the environment checks.

Files touched: the ignored repository-root `.venv/`, `python/README.md`,
`AI_USAGE.md`, and `latex/sections/07_reproducibility.tex`. Package inventories,
downloaded wheels, and installation logs were stored temporarily outside the
repository. No hydrocode or test implementation was edited.

## December 5, 2026: First timestep conceptual explanation

Tool: **Codex**. No additional model label was supplied by the author for this
session. Read-only AI subagent assistance inspected velocity initialization.

The author asked how to obtain the first timestep and whether to use it for the
first velocity update before averaging adjacent timesteps on later cycles.
Codex read the assignment ground rules, hydrocode equation handout, and existing
initialization/integrator code. It explained the handout's initial half-step
velocity convention, the spacing between successive velocity times, and the
role of the specified zero initial pressure and artificial viscosity. The
explanation distinguished that convention from starting with a time-zero
velocity under nonzero acceleration. No solver or test code was changed.

Files changed: `AI_USAGE.md` and `latex/sections/07_reproducibility.tex`.
Temporary handout previews were generated outside the repository; the report
PDF was not rebuilt.

## December 5, 2026: Review of the author's half_step implementation

Tool: **Codex**, with read-only AI subagent review. The author requested review
of `half_step` and duplicated initial timesteps, explicitly treating the
commented array append as correctly implemented and excluding its implementation.
Codex reviewed the existing momentum, position, and density expressions and
array initialization. A temporary in-memory invocation using the existing input
fixture reproduced a density operand shape mismatch and inspected initial
timesteps and empty parent arrays. The review also identified uninitialized
ghost pressure/viscosity and parent metadata, and noted that real-cell
thermodynamic fields await the author's second stage.

Only `AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were changed.
No solver code, array-joining implementation, or tests were written or modified;
the report PDF was not rebuilt.

## December 5, 2026: NumPy storage and aliasing explanation

Tool: **Codex**, with read-only AI subagent review. The author asked how to
avoid allocating growing history arrays at every timestep after changing new
state initialization and correcting the density indexing. Codex reviewed the
current assignments and explained Python aliasing, NumPy views, and general
storage tradeoffs: reserving capacity, growing capacity occasionally, storing
snapshots in a list, or reusing working buffers when full history is not needed.
Official NumPy documentation was consulted. A temporary invocation using the
existing fixture confirmed that the revised density expression runs but writes
through a view into the stored old density; a separate reference check showed
how field rebinding differs from writing into an array slice.

Only `AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were changed.
No storage implementation, numerical update, or tests were written or modified;
the report PDF was not rebuilt.

## December 5, 2026: Copy methods and custom append semantics

Tool: **Codex**, with read-only AI subagent review. The author asked whether a
custom copy method would fix state aliasing, how custom datatypes could support
append/concatenate, and how to retain history without predicting the number of
adaptive timesteps. Codex explained independent dataclass/array copies, shared
object references in parent arrays, and the difference between an explicit
custom method and NumPy's `__array_function__` dispatch. It discussed the copying
cost of repeated concatenation and the alternatives of independent snapshots in
a growing list or capacity that grows when full, using official NumPy/Python
documentation. No copy, append, storage, solver, or test implementation was
supplied. Only `AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were
changed; the report PDF was not rebuilt.

## December 5, 2026: Review of implemented copy methods

Tool: **Codex**, with read-only AI subagent review. The author requested
verification of the new `GridFaces.copy` and `GridCenters.copy` methods.
Inspection and temporary in-memory checks using the existing input fixture
showed that both create new dataclass wrappers but share all array storage;
changing copied velocity or density changed the original values. Codex
explained that individual arrays need copying and observed that `half_step`
still uses direct assignment instead of calling the methods. Only
`AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were changed. No
datatype, solver, or test implementation was modified, and the report PDF was
not rebuilt.

## December 5, 2026: GridFaces concat review and equivalent GridCenters method

Tool: **Codex**, with read-only AI subagent review. The author asked Codex to
verify the author's `GridFaces.concat` method for appending a new timestep and,
if correct, write the equivalent method for `GridCenters`. Codex confirmed the
existing two-dimensional array convention and added `GridCenters.concat`,
applying the author's field-wise concatenation pattern to all seven fields.
Temporary in-memory checks with the existing mesh fixture verified field order,
single and repeated appends, independent result storage, parent references,
ghost rows, and unchanged inputs. No numerical update expressions, integration
call sites, or test files were changed.

Files changed: `python/rill/datatypes.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Review of completed half_step updates and storage

Tool: **Codex**, with read-only AI subagent review. The author asked whether
`half_step` correctly updates velocity, position, and density and stores them
in the integrator's face and center histories. Codex reviewed the existing
expressions, copy methods, and append calls. Temporary in-memory checks used
the existing initialized fixture and a controlled nonzero-pressure/viscosity
input with unequal timesteps. These checks covered expected face motion,
cell mass consistency, momentum balance, appended shapes and field order,
unchanged prior history, independent time columns, parent references, and zero
ghost mass/pressure/viscosity. The review found no issue in the requested
updates and storage and distinguished these checks from validation of the
unfinished thermodynamic stage or a complete simulation.

Only `AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were changed.
No solver code or test files were changed, and the report PDF was not rebuilt.

## December 5, 2026: Static review of full_step energy and pressure

Tool: **Codex**, with read-only AI subagent review. The author requested a
review of the unfinished `full_step` energy and pressure expressions, including
whether `Material.state` accepts array inputs, explicitly without running the
code. Codex inspected the source, equation handout, and official SciPy/NumPy
documentation. It confirmed the energy transcription and its array-view write,
conditional on the existing step order. It identified object-array attribute
access, scalar control flow/root-solving in `state`, inclusion of ghost cells,
and pressure-field rebinding rather than writing into stored array contents.
The scalar EOS algebra was distinguished from these calling/storage issues.
No Python code, solver, or tests were run, and no implementation was changed.

Only `AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were changed.
The report PDF was not rebuilt.

## December 5, 2026: Runner and plotter imports only

Tool: **Codex**, with read-only AI subagent review of imports and dependencies.
The author requested import-only initialization of a future runner for
`data/inputs/input_deck.toml` and `data/inputs/material_library.json`, and a
`rill.plotter` module for future project plots. Codex added `Path`, `Leapfrog`,
and the existing input/material loader imports to the already empty
`python/run.py`. It created `python/rill/plotter.py` with `Path`, NumPy, and
Matplotlib imports. No simulation calls, plotting functions, configuration,
numerical equations, or tests were added. The files and existing import targets
were inspected without executing Python or running the simulation.

Files changed: `python/run.py`, `python/rill/plotter.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Simulation plotting and runner connection

Tool: **Codex**, with read-only AI subagent review of plotting requirements,
time indexing, moving-grid geometry, and the implementation. The author
explicitly requested plotting code allowed by the assignment, connected to
the author's completed integrator, with RILL on every plot, labeled units,
5 by 3.5 inch figures at 500 dpi, display through `plt.show()`, and no execution
of the simulation or plotting code.

Codex implemented PDV and velocity-tracer figures, a pressure time-position
map using the moving mesh, and selectable full-field snapshots. It included
first-tension markers and a helper for comparing already-completed runs,
without creating additional runs, analytical predictions, detonation results,
or a verification suite. Plotting time axes account for the duplicated startup
timestep, unused next timestep, and staggered velocities. Pressure-map time
sampling is configurable and does not change stored simulation data. Codex
connected the plotter in `python/run.py` and placed the run/settings inside an
IDE-friendly main guard. No numerical solver implementation was changed.

Source was parsed for syntax without importing or executing either target
module, and reviewed statically. No simulation, plot rendering, or tests were
run. No figures were saved or visually inspected. Files changed:
`python/rill/plotter.py`, `python/run.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Plot appearance adjustments

Tool: **Codex**, with read-only AI subagent review of plot styling. The author
requested grid-free figures, explicitly blended opaque colors, shading behind
lines, sensible legend ordering, square white opaque legends with black borders,
and tight layout before display. Codex updated the plotting helpers accordingly,
including outlined light pressure-map lines for readable legend samples and
separate ordering of data and tension entries. Every figure builder now calls
`fig.tight_layout()` after adding its legend.

The plotting source was syntax-parsed and reviewed statically without importing
or executing it. No simulation, plot rendering, or tests were run. Files changed:
`python/rill/plotter.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Velocity time-position heatmap

Tool: **Codex**, with read-only AI subagent review. The author requested an
additional heatmap colored by velocity, generated immediately after pressure.
Codex added `plot_velocity_map` and its call in `plot_project`. It displays stored
face velocities at their half-step times and midpoint face positions, in spatial
display bins bounded by neighboring face midpoints and the free surfaces. The
color scale retains negative velocities. Pressure and velocity maps share their
colorbar, interface, tension-marker, legend, and layout formatting.

Source was syntax-parsed and reviewed statically without executing the plotter
or simulation. No plots were rendered or saved, and no tests were run. Files
changed: `python/rill/plotter.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Matching heatmap presentation

Tool: **Codex**, with read-only AI subagent review. The author requested matching
pressure/velocity colors and axis limits, distinct interface lines, lower-right
heatmap legends with black fill and white borders/text, and a lower-right
velocity-tracer legend. Codex shared the magma colormap, full stored-domain limits,
and fixed map/colorbar bounds after tight layout. Interface dash patterns match
between maps. The velocity map retains its half-step data extent within the full
time-axis limits. The tracer legend retains its existing white styling.

Source was syntax-parsed and reviewed statically. No simulation, plot rendering,
or tests were run. Files changed: `python/rill/plotter.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Invalid sound-speed and timestep review

Tool: **Codex**, with read-only AI subagent review. The author supplied warnings
from the sound-speed square root and nonlinear root solver, followed by a plotting
error rejecting invalid timesteps. Codex statically traced possible propagation
of NaN through sound speed, timestep, and simulation time; reviewed the existing
Hugoniot derivative; and explained the handout's explicit Hugoniot inversion as
an alternative to the iterative solve. It distinguished root-finding failure
from a negative sound-speed argument in an expanded EOS state, and noted the
separate event-detection tolerance and pressure-floor conditions. Official SciPy
and NumPy documentation was consulted. The first failing cell was not identified
from runtime data, and no numerical fix was implemented or validated.

Only `AI_USAGE.md` and `latex/sections/07_reproducibility.tex` were changed. No
solver or plotting code, simulation, or tests were executed or modified, and
the report PDF was not rebuilt.

## December 5, 2026: Early stop and incomplete-history plotting

Tool: **Codex**, with AI subagent implementation of plotting changes and read-only
review of the stop/rollback logic. In intervening requests, the author asked for
the handout's explicit Hugoniot root to replace `fsolve` in `Material.state`, with
only that source file changed at the time. The author later authorized runtime
diagnosis. A temporary diagnostic run identified the first invalid sound speed
in PMMA cell 945 at 4.0751327146 microseconds. The reference BITWHIZ source was
also inspected read-only to distinguish its expansion EOS from its spall logic.

The author then explicitly requested an early stop on negative sound-speed
squared, reporting the failure while still displaying incomplete plots to the
requested end time. Codex added an exception before the invalid square root,
cell-index context, stop metadata, and rollback of the incomplete timestep and
its tensile flags. The runner distinguishes early termination from completion.
Plotting retains the requested time axes, marks the early stop, leaves missing
intervals blank, and labels unavailable snapshot requests. Initial-only histories
are supported. No expansion EOS or sound-speed floor was introduced.

The existing 2 km/s, 35-zone/mm input was run with floating-point exceptions
enabled. It stopped at the reproduced failure and retained complete finite data
through 4.0737986183 microseconds. All nine project figures were rendered with a
noninteractive backend; pressure-map, PDV, and snapshot previews were visually
inspected. Temporary checks covered history/timestep alignment, normal completion,
first-step rollback, unavailable snapshots, and comparison plots. No permanent
test files were added. Diagnostic snapshots and preview images were stored only
under the system temporary directory; the plotting application still displays
without saving figures.

Files changed: `python/rill/datatypes.py`, `python/rill/leapfrog.py`,
`python/rill/plotter.py`, `python/run.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Plot legend placement and event details

Tool: **Codex**, with read-only AI subagent review. The author requested removal
of no-data text while retaining cutoff lines, less obstructive legends, and
rounded event times with cell numbers and materials. A follow-up specified that
heatmap legends remain on the right. Codex centralized the event labels using
two decimal places and one-based physical cell numbers, removed no-data text,
and kept unavailable snapshots omitted. Heatmap legends use the upper-right
blank interval when they fit, otherwise the lower right. Dense tracer and
comparison legends sit below the axes; PDV and snapshot legends use automatic
placement. The redundant tension-shading legend entry was removed, and the
opaque background shading was retained as a fill collection.

The previously saved early-stopped run was reused to render all nine figures
noninteractively, check event labels and matched heatmap bounds, and inspect
representative previews. Comparison labels, missing snapshots, and right-side
heatmap placement were also checked. No simulation was rerun and no numerical
code was changed. Preview images were saved only in the temporary directory;
the plotting application still calls `plt.show()` without saving figures.
Files changed: `python/rill/plotter.py`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Fixed active plot areas and dynamic figure height

Tool: **Codex**, with read-only AI subagent review. The author requested slightly
shorter, consistent active regions within separate line-plot and heatmap classes,
figure-height growth for external legends, half-width heatmap colorbars on the
right, white legends with black borders below heatmaps, and parenthesized cell
materials. A follow-up required constant figure width for consistent LaTeX text
scaling. Codex set all figures to 5 inches wide at 500 dpi, with 4.1-by-2.2-inch
line panels and 3.2-by-2.3-inch heatmap panels. It measures legend height to grow
the canvas without shrinking the panels. Line legends search for a clear inside
position using curve, stair, marker, and text geometry, then move below when
needed. Heatmap legends always sit below; colorbars are 0.0875 inches wide.
Event labels now use forms such as `cell 1 (tantalum)`.

The saved run was reused to render all nine project figures and a comparison.
Temporary checks measured physical panel dimensions, constant figure width,
colorbar dimensions and styling, event labels, and legend/curve intersections.
A crowded synthetic line plot checked external placement and height growth.
Representative previews were visually inspected. No simulation was rerun or
numerical code modified. Previews remained in the temporary directory; normal
plotting still displays without saving. Files changed: `python/rill/plotter.py`,
`AI_USAGE.md`, and `latex/sections/07_reproducibility.tex`. The report PDF was not
rebuilt.

## December 5, 2026: Single-velocity report output audit and plumbing

Tool: **Codex**, with AI subagent review of the handout and implementation of
runner output plumbing. The author requested confirmation that one input-deck
velocity produces the figures and numerical information needed for the report,
and addition of missing output. Codex reviewed Sections 3, 6, 7, 8, 10, and 11
of the project handout using PDF extraction and page inspection, along with
the existing code and student-written report sections.

The required single-run PDV, velocity histories, and pressure time-position map
were already present. Codex added pressure histories for real cells beside named
tracers, a console summary including compression ranges and event details, and
separately controlled named-history and full-field-snapshot CSV output. Exports
preserve distinct whole-state and staggered velocity times and coordinates,
exclude ghosts and incomplete steps, and use unique per-run folders. Default
snapshot requests also include the final retained early-stop state. Figures
remain display-only. Current IDE instructions and output descriptions were
added to the Python and repository READMEs. No automatic shock-plateau or
arrival selection, new verification procedure, numerical update, or analytical
report content was implemented. The separate hand calculations, detonation
analysis, and multi-run comparisons remain the author's work.

The actual runner entry point was exercised with the previous saved history
substituted for integration and file output redirected to a temporary folder.
All ten figures rendered; 36,933 history records and 7,564 snapshot records were
checked against the retained arrays. Temporary checks also covered independent
output switches, custom tracer/PDV inclusion, unavailable snapshot requests,
initial-only histories, fixed plot dimensions, and legend bounds. Representative
previews were visually inspected. No simulation was rerun, and no permanent
test files were added. Files changed: `python/run.py`, `python/rill/plotter.py`,
`python/README.md`, `README.md`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`. The report PDF was not rebuilt.

## December 5, 2026: Schema 2 input controls and saved-run plotting

Tool: **Codex**, with AI subagents implementing dataclass/input/mesh plumbing
and plotting controls, and inspecting BITWHIZ v1.6.0 source. The author requested
the supplied reference deck's controls in TOML, excluding Riemann options and
material definitions, with external material JSON retained. The author expressly
chose a serial solver and omission of the two OpenMP controls.

Codex added numeric definitions, configurable AV coefficients and CFL, cycle
limits, origin and tracer location references, per-slab zoning, and initial
velocity-profile options. Slab dataclasses own profile evaluation and location
resolution; settings dataclasses own output sampling. Mesh construction now
supports different cell widths by slab and mass-weighted initial face velocities.
Profile normalization and zone-count rounding follow the reference implementation.
The existing timestep and AV expressions now read their coefficients from settings;
the EOS and negative-sound-speed early-stop rule were retained.

Output controls select tracer and snapshot cadences, palettes and color windows,
robust/full color ranges, and an optional pressure animation. Exact reference
color tables, source links, and attribution were added as data. Compressed state
files support `plots_only` without reintegration. The default schema 2 deck keeps
2 km/s, 35 zones/mm, and 5 microseconds, with 0.005-microsecond output intervals
and 35 requested movie frames. Figures remain display-only. The Python and root
READMEs document the controls and saved-run behavior.

Six existing unit tests passed. Temporary checks covered loader compatibility,
profiles, local zoning, sampling, configurable coefficients, cycle limits,
CSV records, state save/load, and the actual runner's `plots_only` path. Short
integrations of one to three steps were used; three default steps matched the
pre-refactor arrays within floating-point tolerance. All eleven default figure
windows rendered noninteractively; a cycle-cutoff preview was visually inspected.
Previously saved full-run history was also used to check plotting and color
controls. No full simulation or new permanent scientific verification suite was
run or added. Test outputs stayed in temporary folders. The report PDF was not
rebuilt.

Reference source: [BITWHIZ v1.6.0](https://github.com/kitte048/bitwhiz/tree/v1.6.0),
particularly `src/main/maincode.f95`, `src/modules/dist_mod.f95`,
`src/modules/deck_mod.f95`, and `src/modules/pics_mod.f95`.
Files changed: `data/inputs/input_deck.toml`,
`data/reference/bitwhiz_colormaps.json`, `python/rill/datatypes.py`,
`python/rill/problem_config.py`, `python/rill/mesh.py`,
`python/rill/leapfrog.py`, `python/rill/plotter.py`, `python/run.py`,
`python/README.md`, `README.md`, `AI_USAGE.md`, and
`latex/sections/07_reproducibility.tex`.

## December 6, 2026: Narrowing schema 2 to the requested controls

Tool: **Codex**, with AI subagents simplifying datatypes/mesh and plotting and
checking the assignment's figure requirements. The author requested rollback of
the preceding expanded schema. The current implementation removes saved-state
save/load and plots-only execution, pressure animation, palette selection and
custom color tables, configurable color ranges, local zoning, velocity profiles,
numeric definitions, and stack-origin transformations. Section 8 of the handout
requires static tracer and pressure time-position figures, not a pressure movie.

Schema 2 now uses the original body/slab layout with explicit body left edges,
shared uniform velocities, and one global resolution. It retains configurable
BL, BQ, CFL, cycle limits, named tracer locations, and tracer/snapshot cadence.
Input validity and range checks were removed in favor of TOML comments, as
requested. The existing negative-sound-speed early stop and runtime history
consistency checks remain. The material library and EOS were unchanged. Ten
static figures use the original fixed magma palette for both heatmaps. Existing
output folders were left intact; new runs write CSVs without a state cache.

Six existing tests passed after removing the obsolete mesh-test assertion that
expected the deleted configuration check. Temporary checks verified exact
agreement with the pre-refactor default fields over three steps, coefficient
controls, schema loading, tracer sampling, actual runner CSV output, and all ten
static figures. No full simulation or permanent new verification tests were
added. Documentation was corrected to describe the narrower interface.

Files changed: `data/inputs/input_deck.toml`, `python/rill/datatypes.py`,
`python/rill/problem_config.py`, `python/rill/mesh.py`,
`python/rill/leapfrog.py`, `python/rill/plotter.py`, `python/run.py`,
`python/tests/test_mesh.py`, `python/README.md`, `README.md`, `AI_USAGE.md`,
and `latex/sections/07_reproducibility.tex`.
The preceding change's `data/reference/bitwhiz_colormaps.json` was removed.
The report PDF was not rebuilt.
