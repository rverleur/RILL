import pytest

from rill.material_library import load_material_library
from rill.mesh import Mesh
from rill.problem_config import load_input_deck


def test_mesh():
    MATERIALS = load_material_library("python/tests/fixtures/materials/material_library.json")
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck("python/tests/fixtures/problems/input_deck.toml")

    mesh = Mesh(SLABS, SOLVER_SETUP)

    assert len(mesh.faces) == 28
    assert (mesh.faces[0, 0].position, mesh.faces[0, 0].velocity) == pytest.approx((-7.0, 1.0))
    assert mesh.faces[3, 0].velocity == pytest.approx(1.0)
    assert (mesh.faces[-1, 0].position, mesh.faces[-1, 0].velocity) == pytest.approx((20.0, 0.0))
    assert mesh.faces[7, 0].velocity == pytest.approx(
        MATERIALS["aluminum"].rho_0 / (MATERIALS["aluminum"].rho_0 + MATERIALS["material_x"].rho_0)
    )

    assert len(mesh.centers) == 29
    assert (
        mesh.centers[1, 0].mass,
        mesh.centers[1, 0].density,
        mesh.centers[1, 0].energy,
        mesh.centers[1, 0].pressure,
        mesh.centers[1, 0].viscosity,
        mesh.centers[1, 0].sound_speed,
    ) == pytest.approx(
        (
            MATERIALS["tantalum"].rho_0,
            MATERIALS["tantalum"].rho_0,
            0,
            0,
            0,
            MATERIALS["tantalum"].c_0,
        )
    )
    assert (
        mesh.centers[4, 0].mass,
        mesh.centers[4, 0].density,
        mesh.centers[4, 0].energy,
        mesh.centers[4, 0].pressure,
        mesh.centers[4, 0].viscosity,
        mesh.centers[4, 0].sound_speed,
    ) == pytest.approx(
        (
            MATERIALS["aluminum"].rho_0,
            MATERIALS["aluminum"].rho_0,
            0,
            0,
            0,
            MATERIALS["aluminum"].c_0,
        )
    )
    assert (
        mesh.centers[8, 0].mass,
        mesh.centers[8, 0].density,
        mesh.centers[8, 0].energy,
        mesh.centers[8, 0].pressure,
        mesh.centers[8, 0].viscosity,
        mesh.centers[8, 0].sound_speed,
    ) == pytest.approx(
        (
            MATERIALS["material_x"].rho_0,
            MATERIALS["material_x"].rho_0,
            0,
            0,
            0,
            MATERIALS["material_x"].c_0,
        )
    )
    assert (
        mesh.centers[18, 0].mass,
        mesh.centers[18, 0].density,
        mesh.centers[18, 0].energy,
        mesh.centers[18, 0].pressure,
        mesh.centers[18, 0].viscosity,
        mesh.centers[18, 0].sound_speed,
    ) == pytest.approx(
        (MATERIALS["pmma"].rho_0, MATERIALS["pmma"].rho_0, 0, 0, 0, MATERIALS["pmma"].c_0)
    )
    assert (
        mesh.centers[-2, 0].mass,
        mesh.centers[-2, 0].density,
        mesh.centers[-2, 0].energy,
        mesh.centers[-2, 0].pressure,
        mesh.centers[-2, 0].viscosity,
        mesh.centers[-2, 0].sound_speed,
    ) == pytest.approx(
        (MATERIALS["pmma"].rho_0, MATERIALS["pmma"].rho_0, 0, 0, 0, MATERIALS["pmma"].c_0)
    )
    assert (
        mesh.centers[0, 0].mass,
        mesh.centers[0, 0].density,
        mesh.centers[0, 0].energy,
        mesh.centers[0, 0].pressure,
        mesh.centers[0, 0].viscosity,
        mesh.centers[0, 0].sound_speed,
    ) == pytest.approx((0, 0, 0, 0, 0, 0))
    assert (
        mesh.centers[-1, 0].mass,
        mesh.centers[-1, 0].density,
        mesh.centers[-1, 0].energy,
        mesh.centers[-1, 0].pressure,
        mesh.centers[-1, 0].viscosity,
        mesh.centers[-1, 0].sound_speed,
    ) == pytest.approx((0, 0, 0, 0, 0, 0))
