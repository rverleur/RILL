import numpy as np
from rill.datatypes import *
from rill.mesh import *
from rill.material_library import *
from rill.problem_config import *


class Leapfrog:
    def __init__(self, materials: dict[Material], setup: SolverSetup, slabs: list[Slab]):
        self.materials = materials
        self.t_start = setup.t_start
        self.t_end = setup.t_end
        self.dt = setup.dt
        self.dx = setup.dx
        self.t_steps = round((self.t_end - self.t_start)/self.dt)
        self.slabs = slabs
        self.mesh = Mesh(slabs, setup)
        self.faces = self.mesh.faces
        self.centers = self.mesh.centers

    def half_step(self, t_index):
        old_faces = self.faces[:,t_index]
        old_centers = self.centers[:,t_index]

        new_faces = np.empty_like(old_faces)
        new_centers = np.empty_like(old_centers)
