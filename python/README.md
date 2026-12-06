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

Ten figures display with `plt.show()`: PDV, velocity-time tracers, pressure-time
tracers, pressure and velocity time-position maps, and snapshots of velocity,
pressure, density, energy, and specific volume. Plots are not automatically saved;
use the figure window to save the figures you need. Figures remain 5 inches wide
at 500 dpi; height grows to accommodate an external legend.

Edit these settings in the `if __name__ == "__main__":` block:

- `tracer_locations`: named initial face positions in mm. The default follows
  free surfaces and interfaces; pressure histories use the adjacent real cells.
- `snapshot_times`: requested times in microseconds. The default uses four
  evenly spaced requests and also includes the last retained state after an
  early stop. Later unavailable requests are reported and omitted.
- `snapshot_fields` and `max_heatmap_times`: displayed fields and heatmap-only
  time sampling. They do not change simulation history or exported field values.
- `save_histories` and `save_snapshots`: independent CSV output switches.
- `history_stride`: stored columns between history samples; 1 retains every
  step. Initial and final retained samples are always included.
- `output_root`: parent of the unique per-run folder, normally `outputs/runs/`.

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

## Layout

```text
python/
  README.md                       Layout and environment instructions
  requirements.txt                Direct scientific and development dependencies
  requirements-lock.txt           Exact installed dependency versions
  pyproject.toml                  Test discovery and local import settings
  run.py                          IDE entry point, console summary, CSV exports
  rill/
    __init__.py                   Package marker
    datatypes.py                  Material shock properties and cell data types
    material_library.py           Material-library loading
    problem_config.py             Problem-definition and solver-settings loading
    mesh.py                       Initialization of both Lagrangian meshes
    leapfrog.py                   Leapfrog integration using loaded settings
    plotter.py                    Single-run figures and comparison plotting
  tests/
    test_datatypes.py             Student-written data-type tests
    test_material_library.py      Student-written loading tests
    test_problem_config.py        Student-written configuration tests
    test_mesh.py                  Student-written mesh tests
    test_leapfrog.py              Student-written integrator tests
    verification/
      test_explicit_solution.py   Explicit-solution comparison placeholder
    fixtures/
      materials/                  Small material-library inputs
      problems/                   Small problem-definition inputs
      reference/                  Future student-supplied reference data
```

Use repository-level `data/inputs/` for material libraries and problem files,
and `outputs/` for generated simulation data and manually saved figures.
Keep small test inputs in `tests/fixtures/` separate from production inputs.

## Environment

The environment uses Python 3.14.6 on macOS ARM64 and lives at `RILL/.venv/`,
one level above this directory. In your IDE, select `RILL/.venv/bin/python`
as the interpreter and open `run.py`. User-editable run settings
belong in an `if __name__ == "__main__":` block rather than an argument parser.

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
support future tests; ipykernel supports IDE interactive sessions and notebooks.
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
