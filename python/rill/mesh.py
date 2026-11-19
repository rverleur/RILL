import numpy as np
import math
from rill.datatypes import Slab, SolverSetup, GridFaces, GridCenters

class Mesh:
    def __init__(self, slabs: list[Slab], setup: SolverSetup):
        self.dx = setup.dx
        self.dt = setup.dt
        self.t_start = setup.t_start
        self.t_end = setup.t_end
        self.t_steps = round((self.t_end - self.t_start) / self.dt)
        self.slabs = slabs
        self.check_slab_edges()
        self.left_boundary = self.slabs[0].left_edge
        self.right_boundary = self.slabs[-1].right_edge()
        self.build_faces()
        self.build_centers()

    def check_slab_edges(self):
        origin = self.slabs[0].left_edge
        tolerance = 1e-9  # Tolerance

        for slab in self.slabs:
            left_index = (slab.left_edge - origin) / self.dx
            cell_count = slab.thickness / self.dx

            if not math.isclose(
                    left_index, round(left_index),
                    rel_tol=0.0, abs_tol=tolerance
            ):
                raise ValueError(
                    f"Slab {slab.name!r} left edge does not align with the grid."
                )

            if not math.isclose(
                    cell_count, round(cell_count),
                    rel_tol=0.0, abs_tol=tolerance
            ):
                raise ValueError(
                    f"Slab {slab.name!r} thickness is not a whole number of cells."
                )

    def build_faces(self):
        num = round((self.right_boundary - self.left_boundary)/self.dx) + 1
        velocities = np.zeros((num, self.t_steps))
        positions = np.zeros((num, self.t_steps))
        parents = np.empty((num, self.t_steps), dtype=object)

        positions[:,0] = np.linspace(self.left_boundary, self.right_boundary, num)
        for slab in self.slabs:
            first = round((slab.left_edge - self.left_boundary) / self.dx)
            last = round((slab.right_edge() - self.left_boundary) / self.dx)

            velocities[first:last + 1, 0] = slab.velocity
            parents[first:last + 1, 0] = slab

        # Replace interface values with weighted average.
        for left, right in zip(self.slabs[:-1], self.slabs[1:]):    # Find interior interfaces
            interface = round(
                (right.left_edge - self.left_boundary) / self.dx    # Calculate index with constant dx
            )

            rho_left = left.material.rho_0
            rho_right = right.material.rho_0

            velocities[interface, 0] = (rho_left * left.velocity + rho_right * right.velocity) / (rho_left + rho_right)
            parents[interface, 0] = left
        self.faces = GridFaces(positions,velocities,parents)

    def build_centers(self):
        num = round((self.right_boundary - self.left_boundary) / self.dx) + 2
        masses = np.zeros((num, self.t_steps))
        densities = np.zeros((num, self.t_steps))
        energies = np.zeros((num, self.t_steps))
        pressures = np.zeros((num, self.t_steps))
        viscosities = np.zeros((num, self.t_steps))
        sound_speeds = np.zeros((num, self.t_steps))
        parents = np.empty((num, self.t_steps), dtype=object)

        for slab in self.slabs:
            first = round((slab.left_edge - self.left_boundary) / self.dx) + 1
            last = round((slab.right_edge() - self.left_boundary) / self.dx)

            masses[first:last + 1, 0] = slab.material.rho_0*self.dx
            densities[first:last + 1, 0] = slab.material.rho_0
            sound_speeds[first:last + 1, 0] = slab.material.c_0
            parents[first:last + 1, 0] = slab

        self.centers = GridCenters(masses, densities, energies, pressures, viscosities, sound_speeds, parents)


def get_slab_props(slabs: list[Slab], position: float, tolerance: float = 1e-9) -> Slab | list[Slab] | None:
    if not slabs or not math.isfinite(position):
        return None

    interfaces = [slab.left_edge for slab in slabs]
    interfaces.append(slabs[-1].right_edge())

    for index, boundary in enumerate(interfaces):
        if math.isclose(
            position, boundary, rel_tol=0.0, abs_tol=tolerance
        ):
            if index == 0:
                return slabs[0]

            if index == len(slabs):
                return slabs[-1]

            return slabs[index - 1:index + 1]

    for index, slab in enumerate(slabs):
        if interfaces[index] < position < interfaces[index + 1]:
            return slab

    return None
