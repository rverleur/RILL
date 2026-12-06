from dataclasses import dataclass, field, fields
from typing import Any, Self

import numpy as np


class InvalidSoundSpeedError(FloatingPointError):
    """An EOS state that cannot supply a finite, real sound speed."""

    def __init__(self, material, sound_speed_squared):
        self.material = material
        self.sound_speed_squared = float(sound_speed_squared)
        self.cell_index = None  # Filled by the GridCenters wrapper.
        self.reason = (
            "negative sound-speed squared"
            if sound_speed_squared < 0
            else "nonfinite sound-speed squared"
        )
        super().__init__(f"{self.reason}: {self.sound_speed_squared:g} (km/s)^2 in {material}")


@dataclass
class Material:  # Dataclass to hold material properties and state equations
    name: str  # Material name
    rho_0: float  # [g/cm^3]
    c_0: float  # [km/s]
    s_1: float  # [-]
    s_2: float  # [-]
    gamma_0: float  # [-]

    def __init__(self, name: str, rho_0: float, c_0: float, s_1: float, s_2: float, gamma_0: float):
        self.name = name
        self.rho_0 = rho_0
        self.c_0 = c_0
        self.s_1 = s_1
        self.s_2 = s_2
        self.gamma_0 = gamma_0
        self.v_0 = 1 / self.rho_0 if self.rho_0 > 0 else None

    def u_s(self, u_p) -> float | np.ndarray[Any, Any]:  # Empirical Hugoniot
        return self.c_0 + self.s_1 * u_p + self.s_2 / self.c_0 * u_p**2

    def state(
        self, v, e
    ) -> tuple[
        float | np.ndarray[Any, Any], float | np.ndarray[Any, Any], float | np.ndarray[Any, Any]
    ]:
        # Mie-Gruneisen EOS
        if np.ndim(v) == 0 and np.ndim(e) == 0 and v == self.v_0:
            return self.rho_0 * self.gamma_0 * e, self.c_0, 0.0
        v, e = np.broadcast_arrays(v, e)
        eta = 1 - v / self.v_0
        discriminant = (1 - self.s_1 * eta) ** 2 - 4 * self.s_2 * eta**2
        U_s = 2 * self.c_0 / (1 - self.s_1 * eta + np.sqrt(discriminant))
        u_p = eta * U_s
        p_h = self.rho_0 * U_s * u_p
        e_h = 1 / 2 * u_p**2
        p = p_h + self.rho_0 * self.gamma_0 * (e - e_h)

        return p, U_s, u_p

    def dph(self, v, U_s) -> float | np.ndarray[Any, Any]:
        eta = 1 - v / self.v_0
        return (
            (-(U_s**2) / self.v_0**2)
            * (1 + self.s_1 * eta + 2 * self.s_2 / self.c_0 * eta**2 * U_s)
            / (1 - self.s_1 * eta - 2 * self.s_2 / self.c_0 * eta**2 * U_s)
        )

    def ph(self, v, U_s) -> float | np.ndarray[Any, Any]:
        eta = 1 - v / self.v_0
        return eta * U_s**2 / self.v_0

    def deh(self, v, U_s) -> float | np.ndarray[Any, Any]:
        return 1 / 2 * ((self.v_0 - v) * self.dph(v, U_s) - self.ph(v, U_s))

    def sound_speed(self, v, U_s, P) -> float | np.ndarray[Any, Any]:
        v, U_s, P = np.broadcast_arrays(v, U_s, P)
        dph = self.dph(v, U_s)
        deh = 1 / 2 * ((self.v_0 - v) * dph - self.ph(v, U_s))
        radicand = self.rho_0 * self.gamma_0 * (P + deh) - dph
        c_squared = v * v * radicand
        invalid = np.flatnonzero((radicand < 0) | ~np.isfinite(c_squared))
        if invalid.size:
            first = int(invalid[0])
            error = InvalidSoundSpeedError(self.name, c_squared.flat[first])
            if c_squared.ndim:
                error.cell_index = np.unravel_index(first, c_squared.shape)[0]
            raise error
        return v * np.sqrt(radicand)


@dataclass
class Slab:  # Dataclass to hold slab objects
    name: str  # Slab name for easy identification
    material: Material  # Material object to hold material properties
    left_edge: float  # Position of left side of slab at t=0 [mm]
    thickness: float  # Thickness of slab [mm]
    velocity: float  # Slab velocity at t=0 [km/s]

    def right_edge(self):  # Get right edge position
        return self.left_edge + self.thickness

    @staticmethod
    def location(location, slabs):
        if not isinstance(location, str):
            return float(location)
        location = location.strip().lower()

        def matches(name, slab):
            return name in (slab.name.lower(), slab.material.name.lower())

        if ":" in location:
            left, right = (name.strip() for name in location.split(":"))
            found = [
                b.left_edge
                for a, b in zip(slabs[:-1], slabs[1:], strict=True)
                if matches(left, a) and matches(right, b)
            ]
        elif "@" in location:
            name, fraction = location.split("@")
            fraction = float(fraction)
            selected = [slab for slab in slabs if slab.name.lower() == name.strip()]
            if not selected:
                selected = [slab for slab in slabs if slab.material.name.lower() == name.strip()]
            found = [slab.left_edge + fraction * slab.thickness for slab in selected]
        else:
            return float(location)
        return found[0]


@dataclass
class OutputSetup:
    plot_dt: float = 0.0
    plot_every: int = 0
    tracer_dt: float = 0.0
    tracers: dict = field(default_factory=dict)

    def locations(self, slabs):
        return {name: Slab.location(location, slabs) for name, location in self.tracers.items()}

    @staticmethod
    def indices(times, dt=0, every=0):
        times = np.asarray(times)
        if not len(times) or (dt == 0 and every == 0):
            return np.arange(len(times))
        indices = [0, len(times) - 1]
        if dt > 0:
            targets = times[0] + np.arange(1, int((times[-1] - times[0]) / dt) + 1) * dt
            indices.extend(np.searchsorted(times, targets).tolist())
        if every > 0:
            indices.extend(range(0, len(times), int(every)))
        return np.unique(indices).astype(int)


@dataclass
class SolverSetup:  # Dataclass to hold solver settings
    t_start: float = 0.0  # Simulation start time [us]
    t_end: float = 5.0  # Simulation end time [us]
    resolution: float | None = None
    dx: float | None = None
    title: str = "RILL"
    cycle_max: int = 1000000
    BL: float = 0.1
    BQ: float = 2.0
    CFL: float = 0.6
    output: OutputSetup = field(default_factory=OutputSetup)

    def __post_init__(self):
        if self.dx is not None:
            self.resolution = 1 / self.dx
        self.dx = 1 / self.resolution if self.resolution is not None else None


def empty_like(template: GridFaces | GridCenters) -> GridFaces | GridCenters:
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
        return GridCenters(
            mass=mass,
            density=density,
            energy=energy,
            pressure=pressure,
            viscosity=viscosity,
            sound_speed=sound_speed,
            parent=parent,
        )


class _GridHistory:
    _static = ("parent",)

    def __post_init__(self):
        self._buffers = None
        for name in self._static:
            value = getattr(self, name)
            if isinstance(value, np.ndarray) and value.ndim == 2 and value.shape[1] != 1:
                setattr(self, name, value[:, :1].copy())

    def __len__(self) -> int:
        return len(getattr(self, self._dynamic[0]))

    def __getitem__(self, idx) -> Self:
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
                key = normalized_idx[:1] if f.name in self._static else normalized_idx
                sliced_data[f.name] = val[key]
            else:
                sliced_data[f.name] = val
        result = type(self)(**sliced_data)
        if hasattr(self, "_material_groups") and isinstance(normalized_idx[0], slice):
            start, stop, step = normalized_idx[0].indices(len(self))
            if step == 1:
                result._groups = [
                    (max(lo, start) - start, min(hi, stop) - start, material)
                    for lo, hi, material in self._material_groups()
                    if lo < stop and hi > start
                ]
        return result

    def copy(self) -> Self:
        copied = {}
        for f in fields(self):
            value = getattr(self, f.name)
            copied[f.name] = value.copy(order="F") if isinstance(value, np.ndarray) else value
        result = type(self)(**copied)
        if hasattr(self, "_groups"):
            result._groups = self._groups
        return result

    def concat(self, new: Self) -> Self:
        used = getattr(self, self._dynamic[0]).shape[1]
        count = getattr(new, self._dynamic[0]).shape[1]
        capacity = self._buffers[self._dynamic[0]].shape[1] if self._buffers else 0
        if used + count > capacity:
            capacity = max(1024, capacity)
            while capacity < used + count:
                capacity *= 2
            buffers = {}
            for name in self._dynamic:
                values = getattr(self, name)
                buffers[name] = np.empty((len(self), capacity), dtype=values.dtype, order="F")
                buffers[name][:, :used] = values
            self._buffers = buffers
        for name in self._dynamic:
            self._buffers[name][:, used : used + count] = getattr(new, name)
            setattr(self, name, self._buffers[name][:, : used + count])
        return self

    def trim(self) -> Self:
        self._buffers = {name: getattr(self, name).copy(order="F") for name in self._dynamic}
        for name, values in self._buffers.items():
            setattr(self, name, values)
        return self


@dataclass
class GridFaces(_GridHistory):  # Datatype for a grid face
    position: np.ndarray[Any, Any]  # Position of face
    velocity: np.ndarray[Any, Any]  # Velocity of face
    parent: np.ndarray[Any, Any] | None
    _dynamic = ("position", "velocity")


@dataclass
class GridCenters(_GridHistory):  # Datatype for a grid cell center
    mass: np.ndarray[Any, Any]  # cell mass (computed once)
    density: np.ndarray[Any, Any]  # density [g/cm^3]
    energy: np.ndarray[Any, Any]  # energy [MJ/kg]
    pressure: np.ndarray[Any, Any]  # pressure [GPa]
    viscosity: np.ndarray[Any, Any]  # viscosity [GPa]
    sound_speed: np.ndarray[Any, Any]  # sound speed [km/s]
    parent: np.ndarray[Any, Any] | None
    _static = ("mass", "parent")
    _dynamic = ("density", "energy", "pressure", "viscosity", "sound_speed")

    def _material_groups(self):
        if not hasattr(self, "_groups"):
            self._groups = []
            parents = self.parent[:, 0]
            start = 0
            for end in range(1, len(parents) + 1):
                if end == len(parents) or parents[end] is not parents[start]:
                    material = parents[start].material if parents[start] is not None else None
                    self._groups.append((start, end, material))
                    start = end
        return self._groups

    def state(self) -> tuple[np.ndarray[Any, Any], np.ndarray[Any, Any], np.ndarray[Any, Any]]:
        pressure = np.empty_like(self.density, dtype=float)
        U_s = np.empty_like(self.density, dtype=float)
        u_p = np.empty_like(self.density, dtype=float)
        for start, stop, material in self._material_groups():
            rows = slice(start, stop)
            pressure[rows], U_s[rows], u_p[rows] = material.state(
                1 / self.density[rows], self.energy[rows]
            )
        return pressure, U_s, u_p

    def update_sound_speed(self, U_s) -> np.ndarray[Any, Any]:
        sound_speed = np.empty_like(self.density, dtype=float)
        for start, stop, material in self._material_groups():
            rows = slice(start, stop)
            try:
                sound_speed[rows] = material.sound_speed(
                    1 / self.density[rows], U_s[rows], self.pressure[rows]
                )
            except InvalidSoundSpeedError as error:
                error.cell_index = start + int(error.cell_index)
                raise
        return sound_speed
