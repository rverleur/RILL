from dataclasses import replace

import numpy as np
import pytest

from rill.mesh import Mesh


@pytest.mark.parametrize("resolution", [1.0, 2.0])
def test_mesh_geometry_and_initial_state(problem, resolution):
    _, setup, slabs = problem
    setup = replace(setup, resolution=resolution, dx=None)
    mesh = Mesh(slabs, setup)
    cells = round(27 * resolution)

    assert mesh.faces.position.shape == (cells + 1, 1)
    assert mesh.centers.density.shape == (cells + 2, 1)
    assert mesh.faces.position[[0, -1], 0] == pytest.approx([-7.0, 20.0])
    np.testing.assert_allclose(np.diff(mesh.faces.position[:, 0]), 1 / resolution)

    start = 1
    for slab in slabs:
        count = round(slab.thickness * resolution)
        centers = mesh.centers[start : start + count]
        np.testing.assert_allclose(centers.mass, slab.material.rho_0 / resolution)
        np.testing.assert_allclose(centers.density, slab.material.rho_0)
        np.testing.assert_allclose(centers.sound_speed, slab.material.c_0)
        assert all(parent is slab for parent in centers.parent[:, 0])
        start += count

    for name in ("energy", "pressure", "viscosity"):
        np.testing.assert_array_equal(getattr(mesh.centers, name), 0)
    for name in ("mass", "density", "energy", "pressure", "viscosity", "sound_speed"):
        np.testing.assert_array_equal(getattr(mesh.centers, name)[[0, -1]], 0)
    assert all(parent is None for parent in mesh.centers.parent[[0, -1], 0])
    assert mesh.centers.mass.sum() == pytest.approx(
        sum(slab.material.rho_0 * slab.thickness for slab in slabs)
    )


def test_face_velocities_and_interface_parents(problem):
    materials, setup, slabs = problem
    mesh = Mesh(slabs, setup)
    expected_velocity = np.zeros(28)
    expected_velocity[:7] = 1.0
    expected_velocity[7] = materials["aluminum"].rho_0 / (
        materials["aluminum"].rho_0 + materials["material_x"].rho_0
    )
    np.testing.assert_allclose(mesh.faces.velocity[:, 0], expected_velocity)

    for index, parent in [
        (0, slabs[0]),
        (3, slabs[0]),
        (7, slabs[1]),
        (17, slabs[2]),
        (-1, slabs[3]),
    ]:
        assert mesh.faces.parent[index, 0] is parent
