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
        self.dx = setup.dx
        self.dt = []
        self.t = self.t_start
        self.tensile_time = None
        self.tensile_index = None
        self.slabs = slabs
        self.mesh = Mesh(slabs, setup)
        self.faces = self.mesh.faces
        self.centers = self.mesh.centers
        self.update_timestep()
        self.update_timestep()

    def simulate(self):
        print("Simulating...")
        i = 0
        while self.t<self.t_end:
            if i%100==0:
                print("\tt = {} us".format(self.t))
            self.half_step()
            self.full_step()
            i+=1

    def update_timestep(self):
        dx = (self.faces[1:,-1].position-self.faces[:-1,-1].position)
        u = 1/2*np.abs(self.faces[:-1,-1].velocity+self.faces[1:,-1].velocity)
        c = self.centers[1:-1,-1].sound_speed
        t_k = dx/(u+c)
        dt = 0.6*np.min(t_k)
        dt = min(dt, self.t_end-self.t)
        self.dt.append(dt)


    def half_step(self):
        # Update Time
        self.t = self.t+self.dt[-1]

        old_faces = self.faces[:,-1]
        old_centers = self.centers[:,-1]

        left_centers = old_centers[:-1]
        right_centers = old_centers[1:]
        vel_dt = 1/2*(self.dt[-1]+self.dt[-2])

        new_faces = old_faces.copy()
        new_centers = old_centers.copy()
        new_faces.velocity = (old_faces.velocity+2*vel_dt/(left_centers.mass+right_centers.mass)*
                              ((left_centers.pressure-right_centers.pressure)+(left_centers.viscosity-right_centers.viscosity)))
        new_faces.position = old_faces.position+new_faces.velocity*self.dt[-1]

        left_faces = new_faces[:-1]
        right_faces = new_faces[1:]
        new_centers.mass = old_centers.mass
        new_centers.density[1:-1] = new_centers.mass[1:-1]/(right_faces.position - left_faces.position)

        self.faces = self.faces.concat(new_faces)
        self.centers = self.centers.concat(new_centers)


    def full_step(self):
        old_faces = self.faces[:,-2]
        old_centers = self.centers[:,-2]
        new_faces = self.faces[:,-1]
        new_centers = self.centers[:,-1]
        # energy update
        e = old_centers.energy[1:-1]
        dt = self.dt[-1]
        m = old_centers.mass
        P = old_centers.pressure
        q = old_centers.viscosity
        u_left = new_faces.velocity[:-1]
        u_right = new_faces.velocity[1:]
        u_old_left = old_faces.velocity[:-1]
        u_old_right = old_faces.velocity[1:]

        new_centers.energy[1:-1] = (e+dt/m[1:-1]*((m[1:-1]*P[:-2]+m[:-2]*P[1:-1])/(m[1:-1]+m[:-2])+(q[1:-1]+q[:-2])/(2))*u_left-
                                    dt/m[1:-1]*((m[2:]*P[1:-1]+m[1:-1]*P[2:])/(m[1:-1]+m[2:])+(q[1:-1]+q[2:])/(2))*u_right+
                                    1/8*((u_old_left+u_old_right)**2-(u_left+u_right)**2))
        # pressure update from material EOS
        new_centers.pressure[1:-1], U_s , u_p = new_centers[1:-1].state()
        tensile = new_centers.pressure<-1e-10
        if max(tensile) != 0 and self.tensile_time is None:
            self.tensile_time = self.t
            self.tensile_index = np.argmax(tensile)
        new_centers.pressure[tensile] = 0

        # sound speed update
        new_centers.sound_speed[1:-1] = new_centers[1:-1].update_sound_speed(U_s)
        # AV update
        du_k = u_left - u_right
        drho = new_centers.density[1:-1] - old_centers.density[1:-1]
        B_L = 0.1
        B_Q = 2
        new_centers.viscosity[1:-1] = np.where((du_k>0) & (drho>0),
                                               B_L*new_centers.density[1:-1]*new_centers.sound_speed[1:-1]*np.abs(du_k)+
                                               B_Q*new_centers.density[1:-1]*du_k**2,
                                               0)
        self.update_timestep()



