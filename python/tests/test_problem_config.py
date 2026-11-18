import pytest

from rill.problem_config import load_input_deck
from rill.material_library import load_material_library


def test_problem_config():
    MATERIALS = load_material_library("python/tests/fixtures/materials/material_library.json")
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck("python/tests/fixtures/problems/input_deck.toml")
    assert SCHEMA == 1

    assert SOLVER_SETUP.t_start == pytest.approx(0.0)
    assert SOLVER_SETUP.t_end == pytest.approx(0.010)
    assert SOLVER_SETUP.dt == pytest.approx(1e-6)
    assert SOLVER_SETUP.dx == pytest.approx(1.0)

    assert SLABS[0].material == pytest.approx(MATERIALS["tantalum"])
    assert SLABS[0].left_edge == pytest.approx(-7.0)
    assert SLABS[0].thickness == pytest.approx(3.0)
    assert SLABS[0].velocity == pytest.approx(1.0)

    assert SLABS[1].material == pytest.approx(MATERIALS["aluminum"])
    assert SLABS[1].left_edge == pytest.approx(-4.0)
    assert SLABS[1].thickness == pytest.approx(4.0)
    assert SLABS[1].velocity == pytest.approx(1.0)

    assert SLABS[2].material == pytest.approx(MATERIALS["material_x"])
    assert SLABS[2].left_edge == pytest.approx(0.0)
    assert SLABS[2].thickness == pytest.approx(10.0)
    assert SLABS[2].velocity == pytest.approx(0.0)

    assert SLABS[3].material == pytest.approx(MATERIALS["pmma"])
    assert SLABS[3].left_edge == pytest.approx(10.0)
    assert SLABS[3].thickness == pytest.approx(10.0)
    assert SLABS[3].velocity == pytest.approx(0.0)

