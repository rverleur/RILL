import pytest

from python.rill.problem_config import load_input_deck
from python.rill.material_library import load_material_library


def test_problem_config():
    MATERIALS = load_material_library()
    SLABS = load_input_deck("python/tests/fixtures/problems/input_deck.toml")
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

