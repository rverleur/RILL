"""Compare the initial Al/Material-X impact with the supplied impedance match."""

import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np

from rill.leapfrog import Leapfrog
from rill.material_library import load_material_library
from rill.problem_config import load_input_deck


def sample_state(integrator, slab, interface, sample_time, distance_range):
    columns = integrator.faces.position.shape[1]
    used_dt = np.asarray(integrator.dt[1:columns])
    whole_time = integrator.t_start + np.concatenate(([0.0], np.cumsum(used_dt)))
    velocity_time = np.concatenate(([whole_time[0]], 0.5 * (whole_time[:-1] + whole_time[1:])))
    if not whole_time[0] <= sample_time <= velocity_time[-1]:
        raise ValueError(f"The retained history does not cover the sample time {sample_time:g} us.")

    initial_faces = integrator.faces.position[:, 0]
    initial_centers = 0.5 * (initial_faces[:-1] + initial_faces[1:])
    distance = np.abs(initial_centers - interface)
    in_slab = np.array([parent is slab for parent in integrator.centers.parent[1:-1, 0]])
    cells = (
        np.flatnonzero(in_slab & (distance >= distance_range[0]) & (distance <= distance_range[1]))
        + 1
    )
    if not cells.size:
        raise ValueError(f"No {slab.name} cells fall in the requested sampling band.")

    # Velocities are face values at half times; pressures are cell values at whole times.
    cell_velocity = 0.5 * (integrator.faces.velocity[cells - 1] + integrator.faces.velocity[cells])
    velocity = np.array([np.interp(sample_time, velocity_time, values) for values in cell_velocity])
    pressure = np.array(
        [
            np.interp(sample_time, whole_time, values)
            for values in integrator.centers.pressure[cells]
        ]
    )
    return velocity.mean(), pressure.mean()


def print_table(rows):
    print("\nRILL | Boundary-Boundary Interaction")
    print(f"{'Flyer':>12} | {'Hand calculation':^25} | {'RILL':^25} | {'Error (%)':^23}")
    header = (
        f"{'u_fly (km/s)':>12} | {'u_p (km/s)':>12} {'P (GPa)':>12} | "
        f"{'u_p (km/s)':>12} {'P (GPa)':>12} | {'u_p':>11} {'P':>11}"
    )
    print(header)
    print("-" * len(header))
    for flyer, hand_u, hand_p, rill_u, rill_p, error_u, error_p in rows:
        print(
            f"{flyer:12.2f} | {hand_u:12.6f} {hand_p:12.5f} | "
            f"{rill_u:12.6f} {rill_p:12.5f} | {error_u:+11.5f} {error_p:+11.5f}"
        )


def compare_impacts(input_deck, material_library, reference_states, sample_delay, distance_range):
    materials = load_material_library(material_library)
    rows = []
    for flyer_velocity, hand_u, hand_p in reference_states:
        _, setup, slabs = load_input_deck(input_deck, materials)
        impact_index = next(
            i
            for i, (left, right) in enumerate(zip(slabs[:-1], slabs[1:], strict=True))
            if left.material.name == "aluminum" and right.material.name == "material_x"
        )
        for slab in slabs[: impact_index + 1]:
            slab.velocity = flyer_velocity
        left, right = slabs[impact_index : impact_index + 2]
        interface = right.left_edge
        integrator = Leapfrog(materials, setup, slabs)
        with redirect_stdout(StringIO()):
            integrator.simulate()

        means = [
            sample_state(integrator, slab, interface, setup.t_start + sample_delay, distance_range)
            for slab in (left, right)
        ]
        rill_u, rill_p = np.mean(means, axis=0)
        error_u = 100 * (rill_u - hand_u) / hand_u
        error_p = 100 * (rill_p - hand_p) / hand_p
        rows.append((flyer_velocity, hand_u, hand_p, rill_u, rill_p, error_u, error_p))

    print_table(rows)
    return rows


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[3]
    input_deck = base_dir / "data/inputs/input_deck.toml"
    material_library = base_dir / "data/inputs/material_library.json"
    reference_states = [
        (1.00, 0.722754, 4.37129),
        (1.25, 0.889655, 5.79303),
        (1.50, 1.05299, 7.33057),
        (1.75, 1.21338, 8.97934),
        (2.00, 1.37129, 10.7358),
    ]
    # Both primary shocks have passed these cells; neither has reached the next interface.
    sample_delay = 0.4  # us after the initial impact
    distance_range = (0.5, 1.0)  # mm in initial material coordinates

    results = compare_impacts(
        input_deck, material_library, reference_states, sample_delay, distance_range
    )
