# Python prototype

## Run one flyer velocity

In your IDE, select `RILL/.venv/bin/python` and run `python/run.py`. Paths are
resolved relative to the script, so the IDE's working directory does not matter.
The default case reads `data/inputs/input_deck.toml` and
`data/inputs/material_library.json`: a 2 km/s flyer, 35 zones/mm, and requested
termination at 5 microseconds. Change the input deck for another case; the runner
does not launch a velocity sweep or mesh study.

The script prints run and mesh information, first-tension and early-stop details,
per-material compression ranges, and the requested versus available snapshot
times. A negative sound-speed squared stops the current model early; outputs
contain only complete retained states, and plots still show the requested time
extent. Pressure output contains the stored pressure after the nonnegative floor.

The default deck displays ten static figures with `plt.show()`: PDV, velocity-time tracers, pressure-time
tracers, pressure and velocity time-position maps, and snapshots of velocity,
pressure, density, energy, and specific volume. Plots are not automatically saved;
use the figure window to save the figures you need. Figures remain 5 inches wide
at 500 dpi; height grows to accommodate an external legend. Every figure from
`rill.plotter` shows the flyer velocity and initial cell spacing below its title.

The `if __name__ == "__main__":` block contains the input and output paths.
Simulation and output controls belong in the schema 2 TOML deck described below.
The runner still handles one velocity at a time.

`rill.run_io` handles CSV exports with `write_run_outputs`, console summaries,
and saved-history loading. The runner imports these helpers and coordinates the
simulation and plots.

The run folder's `histories.csv` contains named face histories and the cells on
each side of an interface, with the PDV node included. `snapshots.csv` contains
full-field face and cell records at selected completed state indices. Columns
identify record type, index, material, initial position, units, and timestamps.
Face velocity and its midpoint position use `velocity_time_us`; thermodynamic
fields and mesh geometry use `state_time_us`. These are staggered, not simultaneous
samples. Cell indices are one-based physical cell numbers; face indices start
at zero. Ghost cells and the incomplete attempted step are excluded. Each run
gets a new folder, so additional velocities or resolutions do not overwrite it.

These numerical records support the report's comparisons. They do not choose
shock plateaus or wave-arrival thresholds, complete the hand calculations and
detonation analysis, or replace the separate velocity and mesh comparisons.

## Inspect saved tracer data

`rill.history_loader` retains the existing loading API through re-exports from
`rill.run_io`. It loads only `histories.csv` files and discovers their saved
tracer names. Existing analysis imports work unchanged. In an IDE script with
`python/` on the import path:

```python
import matplotlib.pyplot as plt
from rill.history_loader import load_histories

histories = load_histories()  # Defaults to this repository's outputs/runs.
run_name = list(histories)[0]  # Choose a folder name from list(histories).
run = histories[run_name]
mid_al = run["mid_al"]  # list(run) shows the available tracer names.

time, velocity = mid_al.series("velocity_km_s")
plt.plot(time, velocity)
state_time, pressure = mid_al.series("pressure_GPa", side="left")
```

Each tracer exposes `.face`, `.left_cell`, and `.right_cell` DataFrames with
the original CSV columns, ordered by saved state index. `.series(field)` returns
the corresponding `(time, values)` pair: `velocity_km_s` and `x_velocity_mm` use
velocity times; `x_state_mm` uses state times and defaults to the face position.
For pressure, density, energy, specific volume, viscosity, sound speed, compression,
or cell geometry, specify `side="left"` or `side="right"`. Quantities retain the
units in their column names. Missing boundary cells raise an error when requested;
no values are averaged, interpolated, or inferred.

Pass another output directory to `load_histories(output_root)`, or restrict its
run-folder glob with `pattern="double_shock_1p00_*"`. Full folder names remain
the dictionary keys, so reruns are kept separately. `load_history(path)` loads
one run directory or one histories CSV directly into a dictionary of tracers.

## Schema 2 input controls

Keep `schema_version = 2` and a top-level `title` for the run-folder prefix.
Material properties remain in `material_library.json`. Valid input ranges and
mesh-alignment requirements are comments in the deck rather than runtime checks.

| Section | Controls |
| --- | --- |
| `[solver_setup]` | `t_start`, `t_end` (us), global `resolution` (zones/mm), `cycle_max`, `BL`, `BQ`, `CFL` |
| `[output]` | `plot_dt`, `plot_every`, `tracer_dt` |
| `[output.tracers]` | Named initial locations, such as `pdv = "sample:window"`, `mid_x = "sample@0.5"`, or `probe = 12.3` |
| `[[bodies]]` | `name`, `left_edge` (mm), and shared uniform `velocity` (km/s) |
| `[[bodies.slabs]]` | `name`, `material`, `thickness` (mm) |

The stack uses the schema 1 structure: each body starts at its explicit left edge,
and its slabs are placed consecutively with the body's uniform initial velocity.
All cells use `dx = 1/resolution`; slab boundaries must align with that grid.
The loader also accepts the earlier schema 1 `dx` input. Material and EOS code
is unchanged.

Tracer locations accept slab names or unambiguous material names: `A:B` selects
an interface, `A@f` selects a fraction across a slab, and a number selects an
initial x coordinate in mm. Histories follow the nearest initial face; pressure
histories use the adjacent real cells. A tracer named `pdv` also enables the
separate PDV plot.

`plot_dt` requests full-field samples at time intervals in us; `plot_every`
requests them every N completed cycles. Either enables snapshots and field
plots; if both are positive their selections are combined. Both default to zero
(off). Named tracers enable histories independently; `tracer_dt = 0` keeps every
cycle. Sampling selects the first completed state at or after each requested
time and includes the initial and final retained states. It does not change
integration timesteps or reduce the integrator's stored history.

Dynamic history arrays grow from 1,024 time columns by doubling their capacity
when needed and are trimmed at completion. Only used columns are exposed, and
each time column is contiguous in memory. Cell mass and face/center parent maps
are stored once as `(rows, 1)` arrays; slicing a grid in time retains those static
fields. Material calculations operate on each slab's cell arrays. The solver
continues to use float64 and retain every completed timestep.
`concat(new)` now appends in place and returns the grid, so the existing
`self.faces = self.faces.concat(new_faces)` form still works. `copy()` keeps
independent array contents, while grid slicing returns views of dynamic fields.

The default deck uses `plot_dt = tracer_dt = 0.005` us. Static field figures
select four times across the requested interval, plus the final retained state
after an early stop or cycle cutoff; unavailable later requests are omitted.
The heatmaps use the existing fixed `magma` palette and retain the requested time
extent after an early stop. Each run integrates, exports CSVs, and displays the
static figures; no animation, saved-state cache, or replot-only mode is included.

## Layout

```text
python/
  README.md                       Layout and environment instructions
  requirements.txt                Direct scientific and development dependencies
  requirements-lock.txt           Exact installed dependency versions
  pyproject.toml                  Test discovery and local import settings
  run.py                          IDE entry point coordinating simulation and output
  rill/
    __init__.py                   Package marker
    datatypes.py                  Material shock properties and cell data types
    material_library.py           Material-library loading
    problem_config.py             Problem-definition and solver-settings loading
    run_io.py                     CSV saving/loading and console run summaries
    history_loader.py             Compatibility imports for saved-history loading
    mesh.py                       Initialization of both Lagrangian meshes
    leapfrog.py                   Leapfrog integration using loaded settings
    plotter.py                    Single-run figures and comparison plotting
  tests/
    conftest.py                   Shared material and small-problem fixtures
    test_datatypes.py             History storage and grouped material updates
    test_material_library.py      Material-library loading
    test_problem_config.py        Schema controls, tracer locations, and sampling
    test_mesh.py                  Geometry, initial state, and interfaces
    test_leapfrog.py              Integration, timestep limits, and early stops
    verification/
      test_material_hugoniot.py    EOS consistency for production-deck materials
      explicit_solution_comparison.py  IDE script for the initial impact table
    fixtures/
      materials/                  Small material-library inputs
      problems/                   Small problem-definition inputs
      reference/                  Future student-supplied reference data
```

Use repository-level `data/inputs/` for material libraries and problem files,
and `outputs/` for generated simulation data and manually saved figures (ignored by Git).
Keep small test inputs in `tests/fixtures/` separate from production inputs.

## Environment

The environment uses Python 3.14.6 on macOS ARM64 and lives at `RILL/.venv/`,
one level above this directory. In your IDE, select `RILL/.venv/bin/python`
as the interpreter and open `run.py`. Script-level paths belong in the
`if __name__ == "__main__":` block rather than an argument parser; case controls
belong in the TOML input deck.

From this `python/` directory, recreate the environment with:

```sh
python3 -m venv ../.venv
../.venv/bin/python -m pip install -r requirements-lock.txt
```

Create the environment at its intended location; moving it afterward leaves
absolute paths in activation scripts and installed command launchers outdated.

`requirements.txt` lists the directly requested/useful packages. The lock file
records the installed versions, including transitive dependencies, from this
environment; availability on other Python versions or platforms may differ.
To intentionally resolve newer versions, install from `requirements.txt` and
refresh the lock file after validating the environment.

NumPy and SciPy support numerical work; Matplotlib and pandas support plots and
tabular data; SymPy supports symbolic analysis; PyYAML supports YAML inputs;
h5py supports HDF5 data; tqdm supports progress reporting; pytest and pytest-cov
support tests; ipykernel supports IDE interactive sessions and notebooks.
Installing these packages does not commit the project to a particular input or
output format.

Activate the environment and run the tests from this directory with:

```sh
source ../.venv/bin/activate
python -m pytest
```

Use `deactivate` when finished. Without activation, use
`../.venv/bin/python -m pytest`. The repository-root `.venv/` is excluded from
Git; the dependency files are committed instead.

The core tests use a small schema 2 fixture and a separate legacy `dx` fixture.
They cover mesh initialization, history growth/copying/trimming, grouped material
updates, tracer sampling, timestep clipping, uniform translation, a short impact,
pressure flooring, cycle limits, and invalid-sound-speed rollback. No full project
simulation or interactive plotting is needed.

The separate Hugoniot check loads the actual production input deck and material
library, selects each distinct material in the stack, and checks scalar and array
EOS inputs at particle velocities of 0, 0.25, 1, and 2 km/s. It independently forms
the empirical shock speed, Hugoniot volume, energy, and pressure, then checks that
`Material.state(v_H, e_H)` returns `P_H`, `U_s`, and `u_p`. Run just that check with:

```sh
../.venv/bin/python -m pytest tests/verification/test_material_hugoniot.py
```

These regression and EOS consistency tests do not replace the report's separate
analytical comparisons and mesh study. AI assistance with the test expansion is
recorded in the report.

Run `tests/verification/explicit_solution_comparison.py` directly in the IDE to
produce the initial aluminum/Material-X impedance-match comparison. It loads the
production deck and material library, runs the five supplied flyer velocities,
and prints an aligned console table without plotting or saving files. The main
block contains the supplied reference states and sampling settings.

The default comparison samples at 0.4 us after impact, using cells initially
0.5--1.0 mm into each material. For this stack, both primary shocks have passed
those cells and neither has reached the next interface. Pressure and cell-averaged
face velocity are interpolated to that time using their separate whole-step and
half-step clocks. The table averages the two material means equally and reports
signed percent error as `100 * (RILL - reference) / reference`; both velocity
columns use km/s. The script raises an error if the retained history does not
cover the sampling time.

## Formatting and linting

Ruff settings live in `python/pyproject.toml`: Python 3.14, a 100-character
formatting target, four-space indentation, double quotes, and LF line endings.
Lint rules cover unused imports/variables, import ordering, common bugs,
unnecessary constructs, modern Python syntax, NumPy issues, and unused `noqa`
comments. Formatting does not sort imports; the lint fixer handles that.

From the repository root, check without changing files:

```sh
.venv/bin/python -m ruff check python
.venv/bin/python -m ruff format --check python
```

To apply available safe lint fixes and then format:

```sh
.venv/bin/python -m ruff check --fix python
.venv/bin/python -m ruff format python
```

Review the diff and remaining diagnostics after fixing. Ruff does not detect all
unused functions or validate the numerical method; continue using the tests.
For IDE integration, point the Ruff plugin at `RILL/.venv/bin/ruff`; it discovers
the configuration for files under `python/` automatically. Install Ruff into an
existing environment with `.venv/bin/python -m pip install ruff`, or recreate the
environment using the requirements files above.
