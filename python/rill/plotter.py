"""Display figures from completed RILL runs without saving or rerunning them.

Velocity samples after the initial condition live at half-step times. Positions
and thermodynamic fields live at whole-step times. The duplicated startup dt
and the final unused next dt are excluded when reconstructing the time axes.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.collections import QuadMesh
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure

if TYPE_CHECKING:
    from rill.leapfrog import Leapfrog


FIGURE_SIZE = (5, 3.5)
FIGURE_DPI = 500
HEATMAP_CMAP = "magma"
# Shared figure-relative bounds keep both map panels and colorbars identical.
HEATMAP_AXES_BOUNDS = (0.13, 0.16, 0.64, 0.71)
HEATMAP_COLORBAR_BOUNDS = (0.80, 0.16, 0.035, 0.71)
INTERFACE_LINESTYLES = ("--", "-.", ":", (0, (5, 2, 1, 2, 1, 2)))
# Blend 8% red with 92% white explicitly; the resulting RGB fill is opaque.
TENSION_SHADE = tuple(0.08 * component + 0.92 for component in to_rgb("tab:red"))


def _time_axes(integrator: Leapfrog) -> tuple[np.ndarray, np.ndarray]:
    columns = integrator.faces.position.shape[1]
    if columns < 2:
        raise ValueError("Plotting requires at least one completed timestep.")
    if integrator.centers.pressure.shape[1] != columns:
        raise ValueError("Face and center histories have different time lengths.")

    # dt[0] is the synthetic previous step; dt[columns] is the unused next step.
    used_dt = np.asarray(integrator.dt[1:columns], dtype=float)
    if used_dt.size != columns - 1 or not np.all(np.isfinite(used_dt) & (used_dt > 0)):
        raise ValueError("The stored history needs finite, positive used timesteps.")
    whole = integrator.t_start + np.concatenate(([0.0], np.cumsum(used_dt)))
    # Column zero contains the supplied physical initial velocities. Display
    # those at t_start; all subsequently calculated velocities retain half times.
    velocity = np.concatenate(([whole[0]], 0.5 * (whole[:-1] + whole[1:])))
    return whole, velocity


def _figure(title: str, ylabel: str, code_name: str) -> tuple[Figure, Axes]:
    fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI,
                           layout="none", facecolor="white")
    ax.set_facecolor("white")
    fig.suptitle(f"{code_name} | {title}", fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=9)
    ax.tick_params(labelsize=8)
    ax.grid(False, which="both")
    return fig, ax


def _finish_figure(fig: Figure, ax: Axes, handles: Sequence[Artist], *,
                   fontsize: float = 7, loc: str = "best",
                   dark_legend: bool = False) -> None:
    """Order legend entries independently of drawing order, then fit the layout."""
    if handles:
        ax.legend(handles=handles, fontsize=fontsize, loc=loc, frameon=True,
                  fancybox=False, shadow=False,
                  facecolor="black" if dark_legend else "white",
                  edgecolor="white" if dark_legend else "black", framealpha=1.0,
                  labelcolor="white" if dark_legend else "black",
                  handlelength=3.5 if dark_legend else 2.0)
    fig.tight_layout()


def _material_name(name: str) -> str:
    key = name.lower().replace("_", "").replace(" ", "").replace("-", "")
    return {"materialx": "Material X", "pmma": "PMMA"}.get(
        key, name.replace("_", " ").title()
    )


def _interfaces(integrator: Leapfrog) -> list[tuple[str, float]]:
    return [
        (f"{_material_name(left.material.name)}/{_material_name(right.material.name)}",
         float(right.left_edge))
        for left, right in zip(integrator.slabs[:-1], integrator.slabs[1:])
    ]


def _face_index(integrator: Leapfrog, initial_x: float, *, exact: bool = False) -> int:
    x0 = integrator.faces.position[:, 0]
    if not np.isfinite(initial_x) or initial_x < x0[0] - 1e-8 or initial_x > x0[-1] + 1e-8:
        raise ValueError(f"Initial tracer location {initial_x} mm is outside the mesh.")
    index = int(np.argmin(np.abs(x0 - initial_x)))
    if exact and not np.isclose(x0[index], initial_x, rtol=0.0, atol=1e-8):
        raise ValueError(f"The requested interface at {initial_x} mm is not a mesh face.")
    return index


def _pdv_face(integrator: Leapfrog, initial_x: float | None) -> int:
    if initial_x is not None:
        return _face_index(integrator, initial_x, exact=True)
    candidates = [
        position for name, position in _interfaces(integrator)
        if set(name.split("/")) == {"Material X", "PMMA"}
    ]
    if len(candidates) != 1:
        raise ValueError("Specify pdv_initial_x when there is no unique Material X/PMMA interface.")
    return _face_index(integrator, candidates[0], exact=True)


def _mark_tension(ax: Axes, integrator: Leapfrog, end_time: float) -> list[Artist]:
    onset = integrator.tensile_time
    if onset is not None and np.isfinite(onset):
        shade = ax.axvspan(onset, end_time, facecolor=TENSION_SHADE, edgecolor="none",
                          alpha=1.0, label="After first tension", zorder=0)
        marker = ax.axvline(onset, color="tab:red", linestyle="--", linewidth=1.0,
                           label=fr"First tension: $t={onset:.4g}$ µs", zorder=1)
        return [marker, shade]
    return []


def plot_pdv(integrator: Leapfrog, *, pdv_initial_x: float | None = None,
             code_name: str = "RILL") -> Figure:
    """Plot the PDV node, using a fixed initial face and staggered velocity times."""
    whole, velocity_time = _time_axes(integrator)
    face = _pdv_face(integrator, pdv_initial_x)
    fig, ax = _figure("PDV trace", r"Particle velocity, $u$ [km/s]", code_name)
    tension_handles = _mark_tension(ax, integrator, whole[-1])
    x0 = integrator.faces.position[face, 0]
    line, = ax.plot(velocity_time, integrator.faces.velocity[face], color="tab:blue",
                    linewidth=1.4, label=fr"PDV node: $x_0={x0:g}$ mm", zorder=2)
    ax.set_title(fr"$u_{{fly}}={integrator.slabs[0].velocity:g}$ km/s, "
                 fr"$\Delta x_0={integrator.dx:g}$ mm", fontsize=9)
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(whole[0], whole[-1])
    _finish_figure(fig, ax, [line, *tension_handles])
    return fig


def plot_velocity_tracers(integrator: Leapfrog, *,
                          tracer_locations: Mapping[str, float] | None = None,
                          code_name: str = "RILL") -> Figure:
    """Follow initial face locations; off-grid requests use the nearest face.

    Defaults are the two free surfaces and every material interface. Legends
    report the actual initial face coordinate, including for snapped tracers.
    """
    whole, velocity_time = _time_axes(integrator)
    if tracer_locations is None:
        locations = [("Left free surface", float(integrator.faces.position[0, 0]))]
        locations.extend(_interfaces(integrator))
        locations.append(("Right free surface", float(integrator.faces.position[-1, 0])))
    else:
        locations = list(tracer_locations.items())
    if not locations:
        raise ValueError("Provide at least one tracer location.")

    fig, ax = _figure("Velocity-time tracers", r"Particle velocity, $u$ [km/s]", code_name)
    tension_handles = _mark_tension(ax, integrator, whole[-1])
    handles = []
    for name, initial_x in locations:
        face = _face_index(integrator, initial_x)
        x0 = integrator.faces.position[face, 0]
        line, = ax.plot(velocity_time, integrator.faces.velocity[face], linewidth=1.1,
                        label=fr"{name}: $x_0={x0:g}$ mm", zorder=2)
        handles.append(line)
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(whole[0], whole[-1])
    _finish_figure(fig, ax, [*handles, *tension_handles], fontsize=6.5, loc="lower right")
    return fig


def _finish_time_position_map(fig: Figure, ax: Axes, mesh: QuadMesh,
                              integrator: Leapfrog, positions: np.ndarray,
                              times: np.ndarray, colorbar_label: str) -> None:
    """Apply shared heatmap labels and overlays using the displayed face geometry."""
    colorbar = fig.colorbar(mesh, ax=ax, pad=0.02)
    colorbar.set_label(colorbar_label, fontsize=8)
    colorbar.ax.tick_params(labelsize=7)
    colorbar.ax.grid(False, which="both")
    handles = []
    for index, (name, initial_x) in enumerate(_interfaces(integrator)):
        face = _face_index(integrator, initial_x, exact=True)
        # An opaque black outline keeps light lines visible on the map and legend.
        line, = ax.plot(positions[face], times, color="white",
                        linestyle=INTERFACE_LINESTYLES[index % len(INTERFACE_LINESTYLES)],
                        linewidth=0.8, label=name, zorder=2,
                        path_effects=[patheffects.Stroke(linewidth=1.6, foreground="black"),
                                      patheffects.Normal()])
        handles.append(line)
    for face in (0, -1):
        ax.plot(positions[face], times, color="white", linewidth=0.8, zorder=2)
    onset = integrator.tensile_time
    if onset is not None and np.isfinite(onset):
        marker = ax.axhline(onset, color="cyan", linestyle=":", linewidth=1.0,
                           label="First tension", zorder=3,
                           path_effects=[patheffects.Stroke(linewidth=1.8, foreground="black"),
                                         patheffects.Normal()])
        handles.append(marker)
    ax.set_xlabel(r"Current position, $x$ [mm]", fontsize=9)
    # Both maps use the full stored domain, independent of display sampling.
    whole, _ = _time_axes(integrator)
    ax.set_ylim(whole[0], whole[-1])
    ax.set_xlim(float(integrator.faces.position.min()),
                float(integrator.faces.position.max()))
    ax.set_aspect("auto")
    _finish_figure(fig, ax, handles, fontsize=6.5, loc="lower right", dark_legend=True)
    # Apply common panel bounds after tight_layout so differing colorbar labels
    # cannot change the physical width or height of either heatmap.
    ax.set_position(HEATMAP_AXES_BOUNDS)
    colorbar.ax.set_box_aspect(None)
    colorbar.ax.set_aspect("auto")
    colorbar.ax.set_position(HEATMAP_COLORBAR_BOUNDS)


def plot_pressure_map(integrator: Leapfrog, *, max_time_samples: int | None = 800,
                      code_name: str = "RILL") -> Figure:
    """Plot pressure in current physical coordinates with moving interfaces.

    Only the displayed time samples may be thinned; all spatial cells remain.
    Set max_time_samples=None to display every stored time. Geometry is linearly
    interpolated to temporal bin edges, bounded by the actual simulation times.
    """
    whole, _ = _time_axes(integrator)
    if max_time_samples is not None and max_time_samples < 2:
        raise ValueError("max_time_samples must be at least two, or None.")
    count = whole.size if max_time_samples is None else min(whole.size, max_time_samples)
    indices = np.unique(np.linspace(0, whole.size - 1, count, dtype=int))
    times = whole[indices]
    positions = integrator.faces.position[:, indices]
    if not np.all(np.isfinite(positions)):
        raise ValueError("Cannot draw moving mesh geometry with nonfinite positions.")
    pressure = np.ma.masked_invalid(integrator.centers.pressure[1:-1, indices].T)
    if pressure.count() == 0:
        raise ValueError("The pressure history contains no finite values to plot.")

    time_edges = np.concatenate(([times[0]], 0.5 * (times[:-1] + times[1:]), [times[-1]]))
    position_edges = np.concatenate((positions[:, :1],
                                     0.5 * (positions[:, :-1] + positions[:, 1:]),
                                     positions[:, -1:]), axis=1).T
    time_grid = np.broadcast_to(time_edges[:, None], position_edges.shape)

    fig, ax = _figure("Pressure time-position map", r"Time, $t$ [µs]", code_name)
    mesh = ax.pcolormesh(position_edges, time_grid, pressure, shading="flat",
                         cmap=plt.get_cmap(HEATMAP_CMAP).with_extremes(bad="white"),
                         vmin=0.0, vmax=max(float(pressure.max()), 1e-12), zorder=0)
    _finish_time_position_map(fig, ax, mesh, integrator, positions, times,
                              r"Pressure, $P$ [GPa]")
    return fig


def plot_velocity_map(integrator: Leapfrog, *, max_time_samples: int | None = 800,
                      code_name: str = "RILL") -> Figure:
    """Color face velocities at their half-step times and midpoint positions.

    Each face value fills a display bin bounded by neighboring face midpoints;
    the outer bins stop at the free surfaces. Velocities are not averaged.
    Column zero uses the supplied initial state. Color data end at the last stored
    velocity time; the final half-step strip stays blank within the shared full
    simulation limits, without extrapolating velocity values.
    Set max_time_samples=None to display every stored time.
    """
    _, velocity_time = _time_axes(integrator)
    if max_time_samples is not None and max_time_samples < 2:
        raise ValueError("max_time_samples must be at least two, or None.")
    count = (velocity_time.size if max_time_samples is None
             else min(velocity_time.size, max_time_samples))
    indices = np.unique(np.linspace(0, velocity_time.size - 1, count, dtype=int))
    times = velocity_time[indices]
    positions = integrator.faces.position[:, indices].copy()
    later = indices > 0
    positions[:, later] = 0.5 * (integrator.faces.position[:, indices[later] - 1]
                                 + positions[:, later])
    if not np.all(np.isfinite(positions)):
        raise ValueError("Cannot draw moving mesh geometry with nonfinite positions.")
    velocity = np.ma.masked_invalid(integrator.faces.velocity[:, indices].T)
    if velocity.count() == 0:
        raise ValueError("The velocity history contains no finite values to plot.")

    # One spatial display bin per face, clipped to the physical domain.
    spatial_edges = np.concatenate((positions[:1],
                                    0.5 * (positions[:-1] + positions[1:]),
                                    positions[-1:]), axis=0)
    time_edges = np.concatenate(([times[0]], 0.5 * (times[:-1] + times[1:]), [times[-1]]))
    position_edges = np.concatenate((spatial_edges[:, :1],
                                     0.5 * (spatial_edges[:, :-1] + spatial_edges[:, 1:]),
                                     spatial_edges[:, -1:]), axis=1).T
    time_grid = np.broadcast_to(time_edges[:, None], position_edges.shape)

    fig, ax = _figure("Velocity time-position map", r"Time, $t$ [µs]", code_name)
    mesh = ax.pcolormesh(position_edges, time_grid, velocity, shading="flat",
                         cmap=plt.get_cmap(HEATMAP_CMAP).with_extremes(bad="white"),
                         vmin=min(float(velocity.min()), 0.0),
                         vmax=max(float(velocity.max()), 1e-12), zorder=0)
    _finish_time_position_map(fig, ax, mesh, integrator, positions, times,
                              r"Particle velocity, $u$ [km/s]")
    return fig


def plot_field_snapshots(integrator: Leapfrog, *, times: Sequence[float] | None = None,
                          fields: Sequence[str] = ("velocity", "pressure", "density",
                                                   "energy", "specific_volume"),
                          code_name: str = "RILL") -> list[Figure]:
    """Plot selected stored snapshots, labeling actual sample times.

    Velocity uses its own half-step times and midpoint face positions. Other
    fields use whole-step times and their actual cell boundaries. Requests are
    snapped to the nearest available sample without changing the solution.
    Optional additional fields are 'viscosity' and 'sound_speed'.
    """
    whole, velocity_time = _time_axes(integrator)
    requested = np.asarray(np.linspace(whole[0], whole[-1], 4) if times is None else times,
                           dtype=float)
    if requested.ndim != 1 or requested.size == 0 or not np.all(np.isfinite(requested)):
        raise ValueError("Snapshot times must be a nonempty sequence of finite times.")
    if np.any(requested < whole[0]) or np.any(requested > whole[-1]):
        raise ValueError("Snapshot times must be inside the simulated interval.")
    labels = {
        "velocity": ("Velocity snapshots", r"Particle velocity, $u$ [km/s]"),
        "pressure": ("Pressure snapshots", r"Pressure, $P$ [GPa]"),
        "density": ("Density snapshots", r"Density, $\rho$ [g/cm$^3$]"),
        "energy": ("Internal-energy snapshots", r"Specific internal energy, $e$ [MJ/kg]"),
        "specific_volume": ("Specific-volume snapshots", r"Specific volume, $V$ [cm$^3$/g]"),
        "viscosity": ("Artificial-viscosity snapshots", r"Artificial viscosity, $q$ [GPa]"),
        "sound_speed": ("Sound-speed snapshots", r"Sound speed, $c$ [km/s]"),
    }
    figures = []
    for field in fields:
        if field not in labels:
            raise ValueError(f"Unknown snapshot field {field!r}; choose from {tuple(labels)}.")
        sample_times = velocity_time if field == "velocity" else whole
        indices = np.unique([int(np.argmin(np.abs(sample_times - time))) for time in requested])
        title, ylabel = labels[field]
        fig, ax = _figure(title, ylabel, code_name)
        handles = []
        for index in indices:
            label = fr"$t={sample_times[index]:.5g}$ µs"
            positions = integrator.faces.position[:, index]
            if field == "velocity":
                if index > 0:
                    positions = 0.5 * (integrator.faces.position[:, index - 1] + positions)
                handle, = ax.plot(positions, integrator.faces.velocity[:, index],
                                  linewidth=1.1, label=label)
            else:
                values = (1.0 / integrator.centers.density[1:-1, index]
                          if field == "specific_volume"
                          else getattr(integrator.centers, field)[1:-1, index])
                handle = ax.stairs(values, positions, baseline=None, linewidth=1.1, label=label)
            handles.append(handle)
        ax.set_xlabel(r"Current position, $x$ [mm]", fontsize=9)
        _finish_figure(fig, ax, handles)
        figures.append(fig)
    return figures


def plot_pdv_comparison(runs: Mapping[str, Leapfrog], *, title: str = "PDV comparison",
                         pdv_initial_x: float | None = None, code_name: str = "RILL") -> Figure:
    """Overlay supplied completed runs (e.g. flyer speeds or mesh resolutions).

    Mapping keys become curve labels. This helper never creates or runs cases;
    call plt.show() after adding the desired comparison figures.
    """
    if not runs:
        raise ValueError("Provide at least one completed run to compare.")
    fig, ax = _figure(title, r"Particle velocity, $u$ [km/s]", code_name)
    limits = []
    handles = []
    tension_handles = []
    for label, integrator in runs.items():
        whole, velocity_time = _time_axes(integrator)
        face = _pdv_face(integrator, pdv_initial_x)
        line, = ax.plot(velocity_time, integrator.faces.velocity[face], linewidth=1.2,
                        label=label, zorder=2)
        handles.append(line)
        limits.append((whole[0], whole[-1]))
        onset = integrator.tensile_time
        if onset is not None and np.isfinite(onset):
            marker = ax.axvline(onset, color=line.get_color(), linestyle=":", linewidth=0.9,
                               label=f"First tension: {label}", zorder=1)
            tension_handles.append(marker)
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(min(start for start, _ in limits), max(end for _, end in limits))
    _finish_figure(fig, ax, [*handles, *tension_handles])
    return fig


def plot_project(integrator: Leapfrog, *, code_name: str = "RILL",
                  tracer_locations: Mapping[str, float] | None = None,
                  snapshot_times: Sequence[float] | None = None,
                  snapshot_fields: Sequence[str] = ("velocity", "pressure", "density",
                                                     "energy", "specific_volume"),
                  pdv_initial_x: float | None = None,
                  max_heatmap_times: int | None = 800) -> list[Figure]:
    """Display the available per-run project figures with one plt.show().

    No files are saved. Comparison figures need additional completed runs;
    analytical predictions and detonation analysis are not inferred here.
    """
    figures = [
        plot_pdv(integrator, pdv_initial_x=pdv_initial_x, code_name=code_name),
        plot_velocity_tracers(integrator, tracer_locations=tracer_locations, code_name=code_name),
        plot_pressure_map(integrator, max_time_samples=max_heatmap_times, code_name=code_name),
        plot_velocity_map(integrator, max_time_samples=max_heatmap_times, code_name=code_name),
    ]
    figures.extend(plot_field_snapshots(integrator, times=snapshot_times,
                                        fields=snapshot_fields, code_name=code_name))
    plt.show()
    return figures
