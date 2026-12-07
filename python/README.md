# Python

## Set up a virtual environment

Use Python 3.11 or newer. Run these commands from the repository root (the folder
containing `python/` and `data/`). Replace `python` with your Python command if needed.

```sh
python -m venv .venv
```

Activate the environment with the command for your shell:

- macOS/Linux: `source .venv/bin/activate`
- Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Install the dependencies:

```sh
python -m pip install -r python/requirements.txt
```

For IDE execution, select the interpreter inside `.venv`.

## Run the project case

With the environment active, run:

```sh
python python/run.py
```

Alternatively, open `python/run.py` in your IDE and run it with the environment's
interpreter. Input and output paths are resolved relative to the script.

The script reads `data/inputs/input_deck.toml` and
`data/inputs/material_library.json`. The current case uses a tantalum-backed
aluminum flyer moving at 1 km/s into Material X and a PMMA window, with
35 zones/mm and a requested end time of 5 µs.

The run prints a summary, writes `histories.csv` and `snapshots.csv` to a new
folder under `outputs/runs/`, and displays PDV, tracer, field-map, and snapshot
plots. Figures are saved manually from their windows. If the solver stops early,
outputs contain the completed states.

Change the input deck to adjust geometry, flyer velocity, solver settings,
tracers, or output intervals. Material properties are defined in the JSON file.
Input and output paths are set in the main block of `run.py`.

Run the automated tests from the repository root with:

```sh
python -m pytest python
```

## Code layout

```text
python/
  README.md                         Setup, execution, and code layout
  requirements.txt                  Direct dependency list
  requirements-lock.txt             Pinned dependency versions
  pyproject.toml                    Pytest discovery and Ruff configuration
  run.py                            Loads inputs, runs the solver, exports CSVs, and displays plots
  rill/
    __init__.py                     Package marker
    datatypes.py                    Material equations, solver settings, slabs, and grid histories
    material_library.py             Loads material properties from JSON
    problem_config.py               Loads solver settings and slab geometry from TOML
    mesh.py                         Initializes face and cell geometry and state
    leapfrog.py                     Advances the simulation with leapfrog integration and artificial viscosity
    run_io.py                       Prints summaries, exports CSVs, and loads tracer histories
    history_loader.py               Re-exports tracer-history loading functions
    plotter.py                      Plots PDV, tracers, field maps, snapshots, and run comparisons
  tests/
    conftest.py                     Shared material and problem fixtures
    test_datatypes.py               Checks history storage and material-state calculations
    test_material_library.py        Checks loaded material properties
    test_problem_config.py          Checks input controls, slab geometry, and tracer locations
    test_mesh.py                    Checks initial mesh geometry, state, and interface velocities
    test_leapfrog.py                Checks timestep control, integration, pressure flooring, and early stops
    fixtures/
      materials/                   Material-library test input
      problems/                    Problem-deck test input
    verification/
      test_material_hugoniot.py     Checks material equations against Hugoniot states
      explicit_solution_comparison.py
                                   Compares saved impact-tracer states with reference calculations
      check_shock_arrival_times.py  Finds velocity-threshold crossing times in saved tracer histories
      check_second_shock_state.py   Compares saved Material-X states with its principal Hugoniot
      mesh_convergence.py          Overlays saved PDV histories from different mesh resolutions
      arrival_time.py              Plots a time-position diagram from specified shock speeds
    detonation/
      znd_analysis.py              Calculates ZND and CJ states and plots Hugoniots and the Rayleigh line
```
