import numpy as np
from scipy.optimize import fsolve
from dataclasses import dataclass

@dataclass
class Material:     # Dataclass to hold material properties and state equations
    name: str       # Material name
    rho_0: float    # [g/cm^3]
    c_0: float      # [km/s]
    s_1: float      # [-]
    s_2: float      # [-]
    gamma_0: float  # [-]
    def __init__(self,
                 name: str,
                 rho_0: float,
                 c_0: float,
                 s_1: float,
                 s_2: float,
                 gamma_0: float):
        self.name = name
        self.rho_0 = rho_0
        self.c_0 = c_0
        self.s_1 = s_1
        self.s_2 = s_2
        self.gamma_0 = gamma_0
        self.v_0 = 1/self.rho_0

    def u_s(self, u_p): # Empirical Hugoniot
        return self.c_0+self.s_1*u_p+self.s_2/self.c_0*u_p**2

    def state(self, v, e):  # Mie-Gruneisen EOS
        if v == self.v_0:
            return self.rho_0 * self.gamma_0 * e, self.c_0, 0.0
        def func(x):
            return [1-v/self.v_0 - x[0]/x[1],
                    x[1] - self.u_s(x[0])]
        [u_p, U_s] = fsolve(func, [0.5, 3.0])
        p_h = self.rho_0*U_s*u_p
        e_h = 1/2*u_p**2
        p = p_h+self.rho_0*self.gamma_0*(e - e_h)
        
        return p, U_s, u_p

@dataclass
class Slab:                 # Dataclass to hold slab objects
    name: str               # Slab name for easy identification
    material: Material      # Material object to hold material properties
    left_edge: float        # Position of left side of slab at t=0 [mm]
    thickness: float        # Thickness of slab [mm]
    velocity: float         # Slab velocity at t=0 [km/s]
    def right_edge(self):   # Get right edge position
        return self.left_edge + self.thickness
    def build_faces(self, dx):
        num = round(self.thickness/dx)+1
        faces = np.empty(num, dtype=GridFace)
        pos = self.left_edge
        for i, face in enumerate(faces):
            faces[i] = GridFace(pos, self.velocity, self)
            pos += dx
        return faces
    def build_centers(self, dx):
        num = round(self.thickness/dx)
        centers = np.empty(num, dtype=GridCenter)
        density = self.material.rho_0
        energy = 0
        pressure = 0
        viscosity = 0
        sound_speed = self.material.c_0
        mass = density*dx
        for i, center in enumerate(centers):
            centers[i] = GridCenter(mass, density, energy, pressure, viscosity, sound_speed, self)
        return centers


@dataclass
class SolverSetup:          # Dataclass to hold solver settings
    t_start: float          # Simulation start time [us]
    t_end: float            # Simulation end time [us]
    dt: float               # Simulation time step [us]
    dx: float               # Initial cell width [mm]

@dataclass
class GridFace:             # Datatype for a grid face
    position: float         # Position of face
    velocity: float         # Velocity of face
    parent: Slab

@dataclass
class GridCenter:           # Datatype for a grid cell center
    mass: float             # cell mass (computed once)
    density: float          # density [g/cm^3]
    energy: float           # energy [MJ/kg]
    pressure: float         # pressure [GPa]
    viscosity: float        # viscosity [GPa]
    sound_speed: float      # sound speed [km/s]
    Parent: Slab