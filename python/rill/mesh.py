import numpy as np
import math
from rill.datatypes import Slab, SolverSetup, GridFace, GridCenter

class Mesh:
    def __init__(self, slabs: list[Slab], setup: SolverSetup):
        self.dx = setup.dx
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
        num = round((self.right_boundary - self.left_boundary) / self.dx) + 1
        self.faces = np.empty(num, dtype=GridFace)

        faces = [slab.build_faces(self.dx) for slab in self.slabs]

        # Copy the first slab
        start_index = len(faces[0])
        self.faces[:start_index] = faces[0]

        for face_set in faces[1:]:
            left_face = self.faces[start_index - 1]
            right_face = face_set[0]

            rho_left = left_face.parent.material.rho_0
            rho_right = right_face.parent.material.rho_0

            # equal cell size so density ~ mass
            left_face.velocity = ((rho_left * left_face.velocity
                                  + rho_right * right_face.velocity)
                                  / (rho_left + rho_right))

            # copy remaining faces
            end_index = start_index + len(face_set) - 1
            self.faces[start_index:end_index] = face_set[1:]
            start_index = end_index

    def build_centers(self):
        num = round((self.right_boundary - self.left_boundary) / self.dx)
        self.centers = np.empty(num, dtype=GridCenter)
        start_index = 0
        for slab in self.slabs:
            centers = slab.build_centers(self.dx)
            self.centers[start_index:start_index + len(centers)] = centers
            start_index += len(centers)


