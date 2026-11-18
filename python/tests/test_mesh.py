import pytest

from rill.datatypes import Material, Slab, GridCenter, GridFace, SolverSetup
from rill.material_library import load_material_library
from rill.problem_config import load_input_deck
from rill.mesh import Mesh

def test_mesh():
    MATERIALS = load_material_library("python/tests/fixtures/materials/material_library.json")
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck("python/tests/fixtures/problems/input_deck.toml")

    BAD_SETUP = SolverSetup(0.0, 1.0, 1e-6, 0.16289)
    BAD_SETUP.dx = 0.34673843638
    with pytest.raises(ValueError):
        mesh = Mesh(SLABS, BAD_SETUP)
    mesh = Mesh(SLABS, SOLVER_SETUP)

    assert len(mesh.faces) == 28
    assert (mesh.faces[0].position, mesh.faces[0].velocity) == pytest.approx((-7.0, 1.0))
    assert mesh.faces[3].velocity == pytest.approx(1.0)
    assert (mesh.faces[-1].position, mesh.faces[-1].velocity) == pytest.approx((20.0, 0.0))
    assert mesh.faces[7].velocity == pytest.approx(MATERIALS["aluminum"].rho_0/(MATERIALS["aluminum"].rho_0+MATERIALS["material_x"].rho_0))

    assert len(mesh.centers) == 27
    assert (mesh.centers[0].mass,
            mesh.centers[0].density,
            mesh.centers[0].energy,
            mesh.centers[0].pressure,
            mesh.centers[0].viscosity,
            mesh.centers[0].sound_speed) == pytest.approx((MATERIALS["tantalum"].rho_0, MATERIALS["tantalum"].rho_0, 0, 0, 0, MATERIALS["tantalum"].c_0))
    assert (mesh.centers[3].mass,
            mesh.centers[3].density,
            mesh.centers[3].energy,
            mesh.centers[3].pressure,
            mesh.centers[3].viscosity,
            mesh.centers[3].sound_speed) == pytest.approx((MATERIALS["aluminum"].rho_0, MATERIALS["aluminum"].rho_0, 0, 0, 0, MATERIALS["aluminum"].c_0))
    assert (mesh.centers[7].mass,
            mesh.centers[7].density,
            mesh.centers[7].energy,
            mesh.centers[7].pressure,
            mesh.centers[7].viscosity,
            mesh.centers[7].sound_speed) == pytest.approx((MATERIALS["material_x"].rho_0, MATERIALS["material_x"].rho_0, 0, 0, 0, MATERIALS["material_x"].c_0))
    assert (mesh.centers[17].mass,
            mesh.centers[17].density,
            mesh.centers[17].energy,
            mesh.centers[17].pressure,
            mesh.centers[17].viscosity,
            mesh.centers[17].sound_speed) == pytest.approx((MATERIALS["pmma"].rho_0, MATERIALS["pmma"].rho_0, 0, 0, 0, MATERIALS["pmma"].c_0))
    assert (mesh.centers[-1].mass,
            mesh.centers[-1].density,
            mesh.centers[-1].energy,
            mesh.centers[-1].pressure,
            mesh.centers[-1].viscosity,
            mesh.centers[-1].sound_speed) == pytest.approx((MATERIALS["pmma"].rho_0, MATERIALS["pmma"].rho_0, 0, 0, 0, MATERIALS["pmma"].c_0))