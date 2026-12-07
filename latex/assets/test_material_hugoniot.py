# Import numpy and pytest utilities
import numpy as np
import pytest

# Import important functions from this python package
from rill.material_library import load_material_library
from rill.problem_config import load_input_deck

# Setup Global variables for use later
_, _, SLABS = load_input_deck(materials=load_material_library())
MATERIALS = {slab.material.name: slab.material for slab in SLABS}

# Perform several runs through this cycling through all available materials
@pytest.mark.parametrize("material", MATERIALS.values(), ids=list(MATERIALS))

# Test both vector and scalar inputs
@pytest.mark.parametrize("vector_input", [False, True], ids=["scalar", "vector"])
def test_material_state_on_hugoniot(material, vector_input):
    # Setup different test cases for speed
    u_p = np.array([0.0, 0.25, 1.0, 2.0])

    # Compute U_s using the material properties and empirical Hugoniot
    U_s = material.c_0 + material.s_1 * u_p + material.s_2 / material.c_0 * u_p**2

    # Compute Hugoniot energy
    e_h = 0.5 * u_p**2

    # Compute Hugoniot volume
    v_h = (1 - u_p / U_s) / material.rho_0

    # Compute Hugoniot pressure
    p_h = material.rho_0 * U_s * u_p

    # Do both scalar and vector input tests
    if vector_input:
        # Use the Material class' "state" method to compute the pressure,
        #  Shock velocity, and particle velocity for a vector of inputs
        actual = material.state(v_h, e_h)
    else:
        # Loop over scalar inputs to check scalar evaluation pathway
        actual = np.array(
            [material.state(float(v), float(e)) for v, e in
             zip(v_h, e_h, strict=True)]).T

    # Assert that all of p_h, U_s, and u_p are close calculated both ways
    np.testing.assert_allclose(actual, (p_h, U_s, u_p), rtol=1e-12, atol=1e-12)
