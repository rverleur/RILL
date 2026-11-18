import pytest

from rill.datatypes import Material, Slab, GridCenter, GridFace
from rill.material_library import load_material_library

def test_material():    # Ensure that Mie Gruneisen EOS returns P_H when e = e_H
    mat = Material('test', 1.0, 1.0, 1.0, 1.0, 1.0) # Create Test Material
    u_p = 1.0           # Set material velocity
    U_s = mat.u_s(u_p)  # Compute shock velocity with empirical Hugoniot
    e = 1/2*u_p**2      # Calculate hugoniot energy
    v = mat.v_0*(1-u_p/U_s) # Calculate hugoniot state specific volume
    p, U_s1, u_p1 = mat.state(v,e)  # Compute state with implemented EOS
    assert U_s == pytest.approx(U_s1)   # ensure new computed shock velocity matches
    assert u_p1 == pytest.approx(u_p)   # ensure new computed shock velocity matches
    p_h = u_p**2/(mat.v_0-v)    # Compute hugoniot pressure
    assert p == pytest.approx(p_h)  # Check that pressures match within floating point error

def test_slab():
    materials = load_material_library("python/tests/fixtures/materials/material_library.json")
    slab = Slab("test", materials["test"], 0, 1, 1)
    assert slab.right_edge() == pytest.approx(1.0)

    faces = slab.build_faces(dx = 1)
    assert faces[0] == pytest.approx(GridFace(0, 1, slab))
    assert faces[1] == pytest.approx(GridFace(1, 1, slab))

    centers = slab.build_centers(dx = 1)
    assert centers[0] == pytest.approx(GridCenter(1, 1, 0, 0, 0, 1, slab))