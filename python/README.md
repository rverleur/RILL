# Python prototype scaffold

All Python source and test files are intentionally empty. This layout reserves
places for the components requested by the author; it supplies no implementation,
input schema, material data, numerical formulas, verification case, or tolerance.

## Layout

```text
python/
  .venv/                          Local environment (ignored by Git)
  README.md                       Layout and environment instructions
  requirements.txt                Direct scientific and development dependencies
  requirements-lock.txt           Exact installed dependency versions
  pyproject.toml                  Test discovery and local import settings
  run.py                          Future IDE entry point
  rill/
    __init__.py                   Package marker
    datatypes.py                  Material shock properties and cell data types
    material_library.py           Material-library loading
    problem_config.py             Problem-definition and solver-settings loading
    mesh.py                       Initialization of both Lagrangian meshes
    leapfrog.py                   Leapfrog integration using loaded settings
  tests/
    test_datatypes.py             Data-type test placeholder
    test_material_library.py      Material-library loading test placeholder
    test_problem_config.py        Problem/config loading test placeholder
    test_mesh.py                  Mesh-initialization test placeholder
    test_leapfrog.py              Integration test placeholder
    verification/
      test_explicit_solution.py   Explicit-solution comparison placeholder
    fixtures/
      materials/                  Future small material-library inputs
      problems/                   Future small problem-definition inputs
      reference/                  Future student-supplied reference data
```

`problem_config.py` is reserved for slab positions, material selections, initial
velocities, thicknesses, mesh resolution, time-step size, simulation time span,
and other solver controls. `mesh.py` is reserved for initializing both meshes'
positions, velocities, and thermodynamic state from that problem description.
The representations and algorithms remain to be implemented by the author.

Use the existing repository-level `data/inputs/` for actual material libraries
and problem files, and `outputs/` for generated simulation data and figures.
Keep small test inputs in `tests/fixtures/` separate from production inputs.
The verification placeholder contains no selected benchmark or acceptance error.

## Environment

The initial environment was created with Python 3.14.6 on macOS ARM64. In your
IDE, select `RILL/python/.venv/bin/python` as the interpreter and open `run.py`
when an entry point has been implemented. Future user-editable run settings
belong in an `if __name__ == "__main__":` block rather than an argument parser.

From this `python/` directory, recreate the environment with:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
```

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

Once tests have been written, run them from this directory with:

```sh
.venv/bin/python -m pytest
```

At scaffold stage pytest collects zero tests and returns exit code 5. There are
no completed numerical checks or hydrocode results yet. The local `.venv/` is
excluded from Git; the dependency files are committed instead.
