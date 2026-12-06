import numpy as np

from rill.datatypes import GridCenters, GridFaces, Slab, SolverSetup


class Mesh:
    def __init__(self, slabs: list[Slab], setup: SolverSetup):
        self.dx = setup.dx
        self.t_start = setup.t_start
        self.t_end = setup.t_end
        self.slabs = slabs
        self.left_boundary = self.slabs[0].left_edge
        self.right_boundary = self.slabs[-1].right_edge()
        self.build_faces()
        self.build_centers()

    def build_faces(self):
        num = round((self.right_boundary - self.left_boundary) / self.dx) + 1
        velocities = np.zeros((num, 1))
        positions = np.zeros((num, 1))
        parents = np.empty((num, 1), dtype=object)

        positions[:, 0] = np.linspace(self.left_boundary, self.right_boundary, num)
        for slab in self.slabs:
            first = round((slab.left_edge - self.left_boundary) / self.dx)
            last = round((slab.right_edge() - self.left_boundary) / self.dx)

            velocities[first : last + 1, 0] = slab.velocity
            parents[first : last + 1, 0] = slab

        # Replace interface values with weighted average.
        for left, right in zip(
            self.slabs[:-1], self.slabs[1:], strict=True
        ):  # Find interior interfaces
            interface = round(
                (right.left_edge - self.left_boundary) / self.dx  # Calculate index with constant dx
            )

            rho_left = left.material.rho_0
            rho_right = right.material.rho_0

            velocities[interface, 0] = (rho_left * left.velocity + rho_right * right.velocity) / (
                rho_left + rho_right
            )
            parents[interface, 0] = left
        self.faces = GridFaces(positions, velocities, parents)

    def build_centers(self):
        num = round((self.right_boundary - self.left_boundary) / self.dx) + 2
        masses = np.zeros((num, 1))
        densities = np.zeros((num, 1))
        energies = np.zeros((num, 1))
        pressures = np.zeros((num, 1))
        viscosities = np.zeros((num, 1))
        sound_speeds = np.zeros((num, 1))
        parents = np.empty((num, 1), dtype=object)

        for slab in self.slabs:
            first = round((slab.left_edge - self.left_boundary) / self.dx) + 1
            last = round((slab.right_edge() - self.left_boundary) / self.dx)

            masses[first : last + 1, 0] = slab.material.rho_0 * self.dx
            densities[first : last + 1, 0] = slab.material.rho_0
            sound_speeds[first : last + 1, 0] = slab.material.c_0
            parents[first : last + 1, 0] = slab

        self.centers = GridCenters(
            masses, densities, energies, pressures, viscosities, sound_speeds, parents
        )
