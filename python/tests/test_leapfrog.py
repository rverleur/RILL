from dataclasses import replace

import numpy as np
import pytest

from rill.datatypes import GridCenters, InvalidSoundSpeedError, Slab, SolverSetup
from rill.leapfrog import Leapfrog


@pytest.fixture
def translating_slab(problem):
    materials, _, _ = problem
    material = materials["aluminum"]
    setup = SolverSetup(t_start=0.25, t_end=0.75, resolution=2, CFL=0.5)
    slabs = [Slab("moving slab", material, 0.0, 2.0, 0.5)]
    return Leapfrog(materials, setup, slabs)


def test_initial_timesteps_are_duplicated_and_scale_with_cfl(problem):
    materials, setup, slabs = problem
    setup = replace(setup, t_end=setup.t_start + 10)
    integrator = Leapfrog(materials, setup, slabs)
    slower = Leapfrog(materials, replace(setup, CFL=setup.CFL / 2), slabs)

    assert len(integrator.dt) == 2
    assert 0 < integrator.dt[0] == integrator.dt[1] < setup.t_end - setup.t_start
    assert np.all(np.isfinite(integrator.dt))
    np.testing.assert_allclose(slower.dt, np.array(integrator.dt) / 2)
    assert integrator.t == setup.t_start
    assert integrator.faces.position.shape[1] == 1
    assert integrator.centers.density.shape[1] == 1


def test_half_step_uses_averaged_velocity_timestep_and_current_position_timestep(problem):
    materials, _, _ = problem
    material = materials["aluminum"]
    setup = SolverSetup(t_start=0, t_end=1, resolution=1)
    integrator = Leapfrog(materials, setup, [Slab("two cells", material, 0, 2, 0)])
    integrator.dt = [0.1, 0.2]
    # Equal unit-width cells with these pressures give face accelerations (-4, 1, 2).
    integrator.centers.pressure[1:-1, 0] = material.rho_0 * np.array([2, 1])

    integrator.half_step()

    assert integrator.t == pytest.approx(0.2)
    np.testing.assert_allclose(integrator.faces.velocity[:, -1], [-0.6, 0.15, 0.3])
    np.testing.assert_allclose(integrator.faces.position[:, -1], [-0.12, 1.03, 2.06])
    np.testing.assert_allclose(
        integrator.centers.density[1:-1, -1], material.rho_0 / np.array([1.15, 1.03])
    )


def test_uniform_slab_translates_without_changing_its_state(translating_slab):
    integrator = translating_slab
    material = integrator.slabs[0].material
    initial_position = integrator.faces.position.copy()
    velocity = integrator.slabs[0].velocity

    integrator.simulate()

    columns = integrator.faces.position.shape[1]
    elapsed = np.concatenate(([0.0], np.cumsum(integrator.dt[1:columns])))
    assert columns > 2
    assert integrator.t == pytest.approx(integrator.t_end)
    assert integrator.early_stop is None
    assert integrator.tensile_time is None
    np.testing.assert_allclose(
        integrator.faces.position, initial_position + velocity * elapsed, atol=1e-12
    )
    np.testing.assert_allclose(integrator.faces.velocity, velocity, atol=1e-12)
    np.testing.assert_allclose(integrator.centers.density[1:-1], material.rho_0, atol=1e-12)
    np.testing.assert_allclose(integrator.centers.sound_speed[1:-1], material.c_0, atol=1e-12)
    for name in ("energy", "pressure", "viscosity"):
        np.testing.assert_allclose(getattr(integrator.centers, name), 0, atol=1e-11)


def test_short_impact_retains_finite_consistent_history_and_initial_mesh(problem):
    materials, setup, slabs = problem
    integrator = Leapfrog(materials, setup, slabs)
    initial_faces = integrator.mesh.faces.copy()
    initial_centers = integrator.mesh.centers.copy()

    integrator.simulate()

    columns = integrator.faces.position.shape[1]
    assert columns > 1
    assert integrator.early_stop is None
    assert not integrator.cycle_limit_reached
    assert integrator.t == pytest.approx(setup.t_end)
    assert len(integrator.dt) == columns + 1
    assert np.all(np.isfinite(integrator.dt[1:columns]))
    assert np.all(np.array(integrator.dt[1:columns]) > 0)
    assert sum(integrator.dt[1:columns]) == pytest.approx(integrator.t - integrator.t_start)
    assert integrator.dt[-1] == 0

    for grid, mesh, initial, names in (
        (integrator.faces, integrator.mesh.faces, initial_faces, ("position", "velocity")),
        (
            integrator.centers,
            integrator.mesh.centers,
            initial_centers,
            ("density", "energy", "pressure", "viscosity", "sound_speed"),
        ),
    ):
        for name in names:
            values = getattr(grid, name)
            assert values.shape[1] == columns
            assert np.all(np.isfinite(values))
            np.testing.assert_array_equal(values[:, :1], getattr(initial, name))
            np.testing.assert_array_equal(getattr(mesh, name), getattr(initial, name))
            assert not np.shares_memory(values, getattr(mesh, name))
        assert grid.parent.shape == (len(grid), 1)

    widths = np.diff(integrator.faces.position, axis=0)
    assert np.all(widths > 0)
    assert np.all(integrator.centers.density[1:-1] > 0)
    assert np.all(integrator.centers.pressure >= 0)
    assert np.any(integrator.centers.pressure > 0)
    assert np.all(integrator.centers.viscosity >= 0)
    assert integrator.centers.mass.shape == (len(integrator.centers), 1)
    np.testing.assert_allclose(
        integrator.centers.density[1:-1] * widths,
        np.broadcast_to(integrator.centers.mass[1:-1], widths.shape),
    )


def test_cycle_limit_stops_after_the_requested_number_of_steps(problem, capsys):
    materials, setup, slabs = problem
    setup = replace(setup, t_end=setup.t_start + 10, cycle_max=2)
    integrator = Leapfrog(materials, setup, slabs)

    integrator.simulate()

    assert integrator.cycle_limit_reached
    assert integrator.early_stop is None
    assert integrator.t < integrator.t_end
    assert integrator.faces.position.shape[1] == 3
    assert integrator.centers.pressure.shape[1] == 3
    assert len(integrator.dt) == 4
    assert integrator.t == pytest.approx(integrator.t_start + sum(integrator.dt[1:3]))
    assert "Stopped at cycle limit 2" in capsys.readouterr().out


def test_final_timestep_is_clipped_to_the_remaining_time(problem):
    materials, setup, slabs = problem
    setup = replace(setup, t_end=setup.t_start + 10)
    probe = Leapfrog(materials, setup, slabs)
    probe.half_step()
    probe.full_step()
    remainder = probe.dt[-1] / 4
    integrator = Leapfrog(materials, replace(setup, t_end=probe.t + remainder), slabs)

    integrator.simulate()

    assert integrator.early_stop is None
    assert not integrator.cycle_limit_reached
    assert integrator.faces.position.shape[1] == 3
    assert integrator.dt[1] == pytest.approx(probe.dt[1])
    assert integrator.dt[2] == pytest.approx(remainder)
    assert integrator.dt[-1] == 0
    assert integrator.t == integrator.t_end


def test_pressure_floor_records_only_the_first_meaningful_tension(translating_slab, monkeypatch):
    integrator = translating_slab
    integrator.setup.cycle_max = 3
    state = GridCenters.state
    calls = 0

    def controlled_state(centers):
        nonlocal calls
        pressure, shock_speed, particle_speed = state(centers)
        pressure[:] = 0
        if calls == 0:
            pressure[0] = -1e-10
        elif calls == 1:
            pressure[2:] = -1e-5
        else:
            pressure[0] = -1e-5
        calls += 1
        return pressure, shock_speed, particle_speed

    monkeypatch.setattr(GridCenters, "state", controlled_state)
    integrator.simulate()

    assert calls == 3
    assert integrator.tensile_time == pytest.approx(integrator.t_start + sum(integrator.dt[1:3]))
    assert integrator.tensile_index == 3
    np.testing.assert_array_equal(integrator.centers.pressure, 0)


@pytest.mark.parametrize("prior_tension", [False, True])
def test_invalid_sound_speed_rolls_back_state_and_tension(
    translating_slab, monkeypatch, capsys, prior_tension
):
    integrator = translating_slab
    state = GridCenters.state
    sound_speed = GridCenters.update_sound_speed
    calls = 0
    retained = {}

    def controlled_state(centers):
        pressure, shock_speed, particle_speed = state(centers)
        pressure[:] = 0
        if calls == 0 and prior_tension:
            pressure[2] = -1e-5
        elif calls == 1:
            pressure[1] = -1e-5
        return pressure, shock_speed, particle_speed

    def fail_second_step(centers, shock_speed):
        nonlocal calls
        calls += 1
        if calls == 1:
            retained["tension"] = (integrator.tensile_time, integrator.tensile_index)
            retained["time"] = integrator.t
            return sound_speed(centers, shock_speed)
        retained["faces"] = integrator.faces[:, :-1].copy()
        retained["centers"] = integrator.centers[:, :-1].copy()
        retained["attempted_time"] = integrator.t
        retained["density"] = float(centers.density[2, 0])
        assert integrator.tensile_time is not None
        error = InvalidSoundSpeedError(centers.parent[2, 0].material.name, -0.25)
        error.cell_index = 2
        raise error

    monkeypatch.setattr(GridCenters, "state", controlled_state)
    monkeypatch.setattr(GridCenters, "update_sound_speed", fail_second_step)
    integrator.simulate()

    assert calls == 2
    assert integrator.t == retained["time"]
    assert (integrator.tensile_time, integrator.tensile_index) == retained["tension"]
    assert not integrator.cycle_limit_reached
    assert integrator.faces.position.shape[1] == 2
    assert len(integrator.dt) == 3
    assert integrator.t == pytest.approx(integrator.t_start + integrator.dt[1])
    assert integrator.early_stop == {
        "time": retained["attempted_time"],
        "last_valid_time": retained["time"],
        "cell_index": 3,
        "material": integrator.slabs[0].material.name,
        "sound_speed_squared": -0.25,
        "density": retained["density"],
        "pressure": 0.0,
        "reason": "negative sound-speed squared",
    }
    for grid, expected, names in (
        (integrator.faces, retained["faces"], ("position", "velocity")),
        (
            integrator.centers,
            retained["centers"],
            ("density", "energy", "pressure", "viscosity", "sound_speed"),
        ),
    ):
        for name in names:
            np.testing.assert_array_equal(getattr(grid, name), getattr(expected, name))
    output = capsys.readouterr().out
    assert "Stopped early" in output
    assert "Last complete state" in output
