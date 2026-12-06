from dataclasses import fields, replace

import numpy as np
import pytest

from rill.datatypes import InvalidSoundSpeedError
from rill.mesh import Mesh

GRIDS = [
    ("faces", ("position", "velocity")),
    ("centers", ("density", "energy", "pressure", "viscosity", "sound_speed")),
]


@pytest.mark.parametrize("grid_name, dynamic", GRIDS)
def test_grid_copy_is_independent_and_slices_are_views(problem, grid_name, dynamic):
    _, setup, slabs = problem
    grid = getattr(Mesh(slabs, setup), grid_name)[1:4].copy()
    grid.concat(grid.copy())
    copied = grid.copy()

    for field in fields(grid):
        original = getattr(grid, field.name)
        duplicate = getattr(copied, field.name)
        np.testing.assert_array_equal(duplicate, original)
        assert not np.shares_memory(original, duplicate)
    assert copied.parent[0, 0] is grid.parent[0, 0]

    view = grid[1, -1]
    for name in dynamic:
        assert getattr(view, name).shape == (1, 1)
        getattr(view, name)[:] += 1.0
        assert getattr(grid, name)[1, -1] == pytest.approx(getattr(copied, name)[1, -1] + 1)
        np.testing.assert_array_equal(getattr(grid, name)[:, 0], getattr(copied, name)[:, 0])
    assert view.parent.shape == (1, 1)
    if grid_name == "centers":
        assert grid.mass.shape == (3, 1)
        np.testing.assert_array_equal(view.mass, grid.mass[1:2])


@pytest.mark.parametrize("grid_name, dynamic", GRIDS)
def test_history_growth_trim_and_append_preserve_data(problem, grid_name, dynamic):
    _, setup, slabs = problem
    grid = getattr(Mesh(slabs, setup), grid_name)[1:4].copy()
    static = {
        field.name: getattr(grid, field.name).copy()
        for field in fields(grid)
        if field.name not in dynamic
    }
    expected = {name: getattr(grid, name).copy() for name in dynamic}
    new = grid.copy()
    for offset, name in enumerate(dynamic, start=1):
        getattr(new, name)[:] += offset
        expected[name] = np.concatenate((expected[name], getattr(new, name)), axis=1)
    assert grid.concat(new) is grid
    first_views = {name: getattr(grid, name) for name in dynamic}

    for name in dynamic:
        getattr(new, name)[:] += 10
        np.testing.assert_array_equal(getattr(grid, name), expected[name])
        expected[name] = np.concatenate((expected[name], getattr(new, name)), axis=1)
    grid.concat(new)
    for name in dynamic:
        assert np.shares_memory(first_views[name], getattr(grid, name))

    batch = replace(new, **{name: np.repeat(getattr(new, name), 1024, axis=1) for name in dynamic})
    grid.concat(batch)
    for name in dynamic:
        expected[name] = np.concatenate((expected[name], getattr(batch, name)), axis=1)
        np.testing.assert_array_equal(getattr(grid, name), expected[name])
        assert getattr(grid, name).flags.f_contiguous
    for name, values in static.items():
        np.testing.assert_array_equal(getattr(grid, name), values)
        assert getattr(grid, name).shape == (3, 1)

    assert grid.trim() is grid
    for name in dynamic:
        assert getattr(grid, name).flags.owndata
        np.testing.assert_array_equal(getattr(grid, name), expected[name])
    grid.concat(new)
    for name in dynamic:
        np.testing.assert_array_equal(
            getattr(grid, name), np.concatenate((expected[name], getattr(new, name)), axis=1)
        )


def test_grouped_material_updates_match_scalar_states_after_slicing(problem):
    _, setup, slabs = problem
    slabs[-1] = replace(slabs[-1], material=slabs[0].material)
    centers = Mesh(slabs, setup).centers[1:-1].copy()
    centers.density *= np.linspace(1.01, 1.1, len(centers))[:, None]
    centers.energy[:, 0] = np.linspace(0.1, 0.2, len(centers))
    later = centers.copy()
    later.density *= 1.01
    later.energy += 0.1
    centers.concat(later)
    centers = centers[1:-1].copy()

    expected = np.empty((3, *centers.density.shape))
    expected_sound = np.empty_like(centers.density)
    for row, parent in enumerate(centers.parent[:, 0]):
        for column in range(centers.density.shape[1]):
            v = 1 / centers.density[row, column]
            p, U_s, u_p = parent.material.state(v, centers.energy[row, column])
            expected[:, row, column] = p, U_s, u_p
            expected_sound[row, column] = parent.material.sound_speed(v, U_s, p)

    pressure, U_s, u_p = centers.state()
    np.testing.assert_allclose((pressure, U_s, u_p), expected, rtol=1e-12, atol=1e-12)
    centers.pressure[:] = pressure
    np.testing.assert_allclose(centers.update_sound_speed(U_s), expected_sound, rtol=1e-12)


@pytest.mark.parametrize("bad_pressure", [-1e6, np.nan], ids=["negative-c-squared", "nonfinite"])
def test_grouped_sound_speed_reports_first_invalid_cell(problem, bad_pressure):
    _, setup, slabs = problem
    centers = Mesh(slabs, setup).centers[1:-1]
    _, U_s, _ = centers.state()
    centers.pressure[4, 0] = bad_pressure
    centers.pressure[20, 0] = bad_pressure

    with pytest.raises(InvalidSoundSpeedError) as caught:
        centers.update_sound_speed(U_s)

    assert caught.value.cell_index == 4
    assert caught.value.material == "aluminum"
    if np.isnan(bad_pressure):
        assert np.isnan(caught.value.sound_speed_squared)
        assert caught.value.reason == "nonfinite sound-speed squared"
    else:
        assert caught.value.sound_speed_squared < 0
        assert caught.value.reason == "negative sound-speed squared"
