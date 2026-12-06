from rill.leapfrog import Leapfrog
from rill.material_library import load_material_library
from rill.problem_config import load_input_deck


def test_leapfrog():
    MATERIALS = load_material_library("python/tests/fixtures/materials/material_library.json")
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck("python/tests/fixtures/problems/input_deck.toml")

    integrator = Leapfrog(MATERIALS, SOLVER_SETUP, SLABS)
    integrator.update_timestep()
