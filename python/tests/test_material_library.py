import pytest

from rill.material_library import load_material_library


def test_material_library():
    MATERIALS = load_material_library("python/tests/fixtures/materials/material_library.json")
    assert MATERIALS["tantalum"].name == "tantalum"
    assert MATERIALS["tantalum"].rho_0 == pytest.approx(16.65)
    assert MATERIALS["tantalum"].c_0 == pytest.approx(3.4)
    assert MATERIALS["tantalum"].s_1 == pytest.approx(1.2)
    assert MATERIALS["tantalum"].s_2 == pytest.approx(0.0)
    assert MATERIALS["tantalum"].gamma_0 == pytest.approx(1.60)

    assert MATERIALS["aluminum"].name == "aluminum"
    assert MATERIALS["aluminum"].rho_0 == pytest.approx(2.78)
    assert MATERIALS["aluminum"].c_0 == pytest.approx(5.3)
    assert MATERIALS["aluminum"].s_1 == pytest.approx(1.34)
    assert MATERIALS["aluminum"].s_2 == pytest.approx(0.0)
    assert MATERIALS["aluminum"].gamma_0 == pytest.approx(2.00)

    assert MATERIALS["material_x"].name == "material_x"
    assert MATERIALS["material_x"].rho_0 == pytest.approx(1.60)
    assert MATERIALS["material_x"].c_0 == pytest.approx(2.50)
    assert MATERIALS["material_x"].s_1 == pytest.approx(1.80)
    assert MATERIALS["material_x"].s_2 == pytest.approx(-0.10)
    assert MATERIALS["material_x"].gamma_0 == pytest.approx(1.20)

    assert MATERIALS["pmma"].name == "pmma"
    assert MATERIALS["pmma"].rho_0 == pytest.approx(1.187)
    assert MATERIALS["pmma"].c_0 == pytest.approx(2.55)
    assert MATERIALS["pmma"].s_1 == pytest.approx(1.54)
    assert MATERIALS["pmma"].s_2 == pytest.approx(0.0)
    assert MATERIALS["pmma"].gamma_0 == pytest.approx(0.90)

    assert MATERIALS["test"].name == "test"
    assert MATERIALS["test"].rho_0 == pytest.approx(1.000)
    assert MATERIALS["test"].c_0 == pytest.approx(1.00)
    assert MATERIALS["test"].s_1 == pytest.approx(1.00)
    assert MATERIALS["test"].s_2 == pytest.approx(0.0)
    assert MATERIALS["test"].gamma_0 == pytest.approx(1.00)
