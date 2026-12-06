import pytest


@pytest.mark.parametrize(
    "name, expected",
    [
        ("tantalum", (16.65, 3.40, 1.20, 0.0, 1.60)),
        ("aluminum", (2.78, 5.30, 1.34, 0.0, 2.00)),
        ("material_x", (1.60, 2.50, 1.80, -0.10, 1.20)),
        ("pmma", (1.187, 2.55, 1.54, 0.0, 0.90)),
        ("test", (1.0, 1.0, 1.0, 0.0, 1.0)),
        ("boundary", (0.0, 0.0, 0.0, 0.0, 0.0)),
    ],
)
def test_material_library(materials, name, expected):
    material = materials[name]
    assert material.name == name
    assert (
        material.rho_0,
        material.c_0,
        material.s_1,
        material.s_2,
        material.gamma_0,
    ) == pytest.approx(expected)
    if name == "boundary":
        assert material.v_0 is None
    else:
        assert material.v_0 == pytest.approx(1 / expected[0])
