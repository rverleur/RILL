import numpy as np
from scipy.optimize import fsolve
from dataclasses import dataclass, fields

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
        self.v_0 = 1/self.rho_0 if self.rho_0 > 0 else None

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

    def dph(self, v, U_s):
        eta = 1-v/self.v_0
        return (-U_s**2/self.v_0**2)*(1+self.s_1*eta+2*self.s_2/self.c_0*eta**2*U_s)/(1-self.s_1*eta-2*self.s_2/self.c_0*eta**2*U_s)

    def ph(self, v, U_s):
        eta = 1-v/self.v_0
        return eta*U_s**2/self.v_0

    def deh(self, v, U_s):
        return 1/2*((self.v_0-v)*self.dph(v, U_s)-self.ph(v, U_s))

    def sound_speed(self, v, U_s, P):
        return v*np.sqrt(self.rho_0*self.gamma_0*(P+self.deh(v, U_s))-self.dph(v, U_s))

@dataclass
class Slab:                 # Dataclass to hold slab objects
    name: str               # Slab name for easy identification
    material: Material      # Material object to hold material properties
    left_edge: float        # Position of left side of slab at t=0 [mm]
    thickness: float        # Thickness of slab [mm]
    velocity: float         # Slab velocity at t=0 [km/s]
    def right_edge(self):   # Get right edge position
        return self.left_edge + self.thickness


@dataclass
class SolverSetup:          # Dataclass to hold solver settings
    t_start: float          # Simulation start time [us]
    t_end: float            # Simulation end time [us]
    resolution: float       # Grid resolution [zones per mm]
    dx: float
    def __init__(self, t_start: float, t_end: float, resolution: float):
        self.t_start = t_start
        self.t_end = t_end
        self.resolution = resolution
        self.dx = 1/resolution


def empty_like(template: "GridFaces" or "GridCenters"):
    if isinstance(template, GridFaces):
        position = np.empty_like(template.position)
        velocity = np.empty_like(template.velocity)
        parent = np.empty_like(template.parent)
        return GridFaces(position=position, velocity=velocity, parent=parent)
    elif isinstance(template, GridCenters):
        mass = np.empty_like(template.mass)
        density = np.empty_like(template.density)
        energy = np.empty_like(template.energy)
        pressure = np.empty_like(template.pressure)
        viscosity = np.empty_like(template.viscosity)
        sound_speed = np.empty_like(template.sound_speed)
        parent = np.empty_like(template.parent)
        return GridCenters(mass=mass, density=density, energy=energy,
                           pressure=pressure, viscosity=viscosity,
                           sound_speed=sound_speed, parent=parent)

@dataclass
class GridFaces:             # Datatype for a grid face
    position: np.ndarray[float]         # Position of face
    velocity: np.ndarray[float]         # Velocity of face
    parent: np.ndarray[Slab or None] or None
    def __len__(self) -> int:
        return len(self.position)
    def __getitem__(self, idx) -> "GridFaces":
        if not isinstance(idx, tuple):
            idx = (idx,)

        normalized_idx = tuple(
            (slice(i, None) if i == -1 else slice(i, i + 1))
            if isinstance(i, (int, np.integer))
            else i
            for i in idx
        )

        sliced_data = {}
        for f in fields(self):
            val = getattr(self, f.name)
            if isinstance(val, np.ndarray):
                sliced_data[f.name] = val[normalized_idx]
            else:
                sliced_data[f.name] = val

        return GridFaces(**sliced_data)

    def _normalize_index(i):
        if isinstance(i, (int, np.integer)):
            # If i is -1, slice(-1, None) grabs from the last element to the end
            return slice(i, None) if i == -1 else slice(i, i + 1)
        return
    def copy(self):
        pos = self.position.copy()
        vel = self.velocity.copy()
        par = self.parent.copy()
        return GridFaces(position=pos, velocity=vel, parent=par)
    def concat(self, new: "GridFaces") -> "GridFaces":
        return GridFaces(position=np.concatenate((self.position, new.position), axis=-1),
                         velocity=np.concatenate((self.velocity, new.velocity), axis=-1),
                         parent = np.concatenate((self.parent, new.parent), axis=-1))

@dataclass
class GridCenters:           # Datatype for a grid cell center
    mass: np.ndarray[float]             # cell mass (computed once)
    density: np.ndarray[float]          # density [g/cm^3]
    energy: np.ndarray[float]           # energy [MJ/kg]
    pressure: np.ndarray[float]         # pressure [GPa]
    viscosity: np.ndarray[float]        # viscosity [GPa]
    sound_speed: np.ndarray[float]      # sound speed [km/s]
    parent: np.ndarray[Slab or None] or None
    def __len__(self) -> int:
        return len(self.mass)
    def __getitem__(self, idx) -> "GridCenters":
        if not isinstance(idx, tuple):
            idx = (idx,)

        normalized_idx = tuple(
            (slice(i, None) if i == -1 else slice(i, i + 1))
            if isinstance(i, (int, np.integer))
            else i
            for i in idx
        )

        sliced_data = {}
        for f in fields(self):
            val = getattr(self, f.name)
            if isinstance(val, np.ndarray):
                sliced_data[f.name] = val[normalized_idx]
            else:
                sliced_data[f.name] = val

        return GridCenters(**sliced_data)

    def _normalize_index(i):
        if isinstance(i, (int, np.integer)):
            # If i is -1, slice(-1, None) grabs from the last element to the end
            return slice(i, None) if i == -1 else slice(i, i + 1)
        return i
    def copy(self):
        mas = self.mass.copy()
        den = self.density.copy()
        ene = self.energy.copy()
        pre = self.pressure.copy()
        vis = self.viscosity.copy()
        sos = self.sound_speed.copy()
        par = self.parent.copy()
        return GridCenters(mass=mas, density=den, energy=ene, pressure=pre, viscosity=vis, sound_speed=sos, parent=par)

    def concat(self, new: "GridCenters") -> "GridCenters":
        return GridCenters(
            mass=np.concatenate((self.mass, new.mass), axis=-1),
            density=np.concatenate((self.density, new.density), axis=-1),
            energy=np.concatenate((self.energy, new.energy), axis=-1),
            pressure=np.concatenate((self.pressure, new.pressure), axis=-1),
            viscosity=np.concatenate((self.viscosity, new.viscosity), axis=-1),
            sound_speed=np.concatenate((self.sound_speed, new.sound_speed), axis=-1),
            parent=np.concatenate((self.parent, new.parent), axis=-1),
        )
    def state(self):
        def cell_state(parent, density, energy):
            return parent.material.state(1.0/density, energy)

        evaluate = np.vectorize(cell_state, otypes=[float, float, float])

        return evaluate(self.parent, self.density, self.energy)

    def update_sound_speed(self, U_s):
        def cell_speed(parent, density, shock_speed, pressure):
            return parent.material.sound_speed(1.0 / density, shock_speed, pressure)
        evaluate = np.vectorize(cell_speed, otypes=[float])
        return evaluate(self.parent, self.density, U_s, self.pressure)
