import numpy as np
import pytest

from rill.material_library import load_material_library
from rill.problem_config import load_input_deck

_, _, SLABS = load_input_deck(materials=load_material_library())
MATERIALS = {slab.material.name: slab.material for slab in SLABS}


@pytest.mark.parametrize("material", MATERIALS.values(), ids=list(MATERIALS))
@pytest.mark.parametrize("vector_input", [False, True], ids=["scalar", "vector"])
def test_material_state_on_hugoniot(material, vector_input):
    u_p = np.array([0.0, 0.25, 1.0, 2.0])
    U_s = material.c_0 + material.s_1 * u_p + material.s_2 / material.c_0 * u_p**2
    e_h = 0.5 * u_p**2
    v_h = (1 - u_p / U_s) / material.rho_0
    p_h = material.rho_0 * U_s * u_p

    if vector_input:
        actual = material.state(v_h, e_h)
    else:
        actual = np.array(
            [material.state(float(v), float(e)) for v, e in zip(v_h, e_h, strict=True)]
        ).T

    np.testing.assert_allclose(actual, (p_h, U_s, u_p), rtol=1e-12, atol=1e-12)
