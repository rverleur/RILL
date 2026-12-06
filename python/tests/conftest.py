from pathlib import Path

import pytest

from rill.material_library import load_material_library
from rill.problem_config import load_input_deck

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def materials():
    return load_material_library(FIXTURES / "materials/material_library.json")


@pytest.fixture
def problem(materials):
    _, setup, slabs = load_input_deck(FIXTURES / "problems/input_deck.toml", materials)
    return materials, setup, slabs
