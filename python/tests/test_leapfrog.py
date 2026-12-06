import numpy as np

from rill.datatypes import *
from rill.material_library import *
from rill.problem_config import *
from rill.mesh import *
from rill.leapfrog import *

def test_leapfrog():
    MATERIALS = load_material_library(
        "python/tests/fixtures/materials/material_library.json")
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck(
        "python/tests/fixtures/problems/input_deck.toml")

    integrator = Leapfrog(MATERIALS, SOLVER_SETUP, SLABS)
    integrator.update_timestep()