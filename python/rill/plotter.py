"""Display completed or early-stopped RILL runs without saving or rerunning them.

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
from matplotlib.legend import Legend
from matplotlib.transforms import Bbox

if TYPE_CHECKING:
    from rill.datatypes import OutputSetup
    from rill.leapfrog import Leapfrog


FIGURE_SIZE = (5, 3.5)
FIGURE_DPI = 500
HEATMAP_CMAP = "magma"
# Physical sizes in inches: legends may grow the figure, never these panels.
LINE_AXES_SIZE = (4.1, 2.2)
HEATMAP_AXES_SIZE = (3.2, 2.3)
HEATMAP_COLORBAR_WIDTH = 0.0875
INTERFACE_LINESTYLES = ("--", "-.", ":", (0, (5, 2, 1, 2, 1, 2)))
# Blend 8% red with 92% white explicitly; the resulting RGB fill is opaque.
TENSION_SHADE = tuple(0.08 * component + 0.92 for component in to_rgb("tab:red"))


def _time_axes(integrator: Leapfrog) -> tuple[np.ndarray, np.ndarray]:
    columns = integrator.faces.position.shape[1]
    if columns < 1:
        raise ValueError("Plotting requires the initial state.")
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


def _selected_indices(count, time_indices=None):
    return np.arange(count) if time_indices is None else np.unique(time_indices).astype(int)


def _map_indices(times, time_indices, settings, maximum):
    if time_indices is None and settings is not None:
        time_indices = settings.indices(times, dt=settings.plot_dt, every=settings.plot_every)
    selected = _selected_indices(len(times), time_indices)
    count = len(selected) if maximum is None else min(len(selected), maximum)
    return selected[np.unique(np.linspace(0, len(selected) - 1, count, dtype=int))]


def _run_annotation(integrator: Leapfrog) -> str:
    """Describe the initial flyer speed and cell widths consistently."""
    widths = np.diff(integrator.faces.position[:, 0])
    zoning = (
        f"{widths[0]:.5g}"
        if np.allclose(widths, widths[0])
        else f"{widths.min():.4g}–{widths.max():.4g}"
    )
    return (
        rf"$u_{{fly}}={integrator.slabs[0].velocity:g}$ km/s, "
        rf"$\Delta x_0={zoning}$ mm"
    )


def _figure(title: str, ylabel: str, code_name: str, *, subtitle: str) -> tuple[Figure, Axes]:
    fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI, layout="none", facecolor="white")
    ax.set_facecolor("white")
    fig.suptitle(f"{code_name} | {title}", fontsize=11, fontweight="bold")
    ax.set_title(subtitle, fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.tick_params(labelsize=8)
    ax.grid(False, which="both")
    return fig, ax


def _set_plot_area(
    fig: Figure, ax: Axes, bottom: float, top: float, colorbar_axes: Axes | None
) -> None:
    """Reserve physical panel dimensions independently of legend height."""
    width, height = HEATMAP_AXES_SIZE if colorbar_axes is not None else LINE_AXES_SIZE
    left = 0.65 if colorbar_axes is not None else 0.7
    figure_width = FIGURE_SIZE[0]
    figure_height = bottom + height + top
    fig.set_size_inches(figure_width, figure_height, forward=True)
    ax.set_position(
        (left / figure_width, bottom / figure_height, width / figure_width, height / figure_height)
    )
    if colorbar_axes is not None:
        colorbar_axes.set_box_aspect(None)
        colorbar_axes.set_aspect("auto")
        colorbar_axes.set_position(
            (
                (left + width + 0.15) / figure_width,
                bottom / figure_height,
                HEATMAP_COLORBAR_WIDTH / figure_width,
                height / figure_height,
            )
        )
    fig.suptitle(
        fig.get_suptitle(), y=1 - 0.08 / figure_height, fontsize=11, fontweight="bold", va="top"
    )


def _legend(
    ax: Axes, handles: Sequence[Artist], fontsize: float, ncols: int, *, heatmap: bool
) -> Legend:
    legend = ax.legend(
        handles=handles,
        fontsize=fontsize,
        ncols=ncols,
        loc="lower left",
        borderaxespad=0,
        frameon=True,
        columnspacing=1.0,
        labelspacing=0.35,
        fancybox=False,
        shadow=False,
        facecolor="white",
        edgecolor="black",
        framealpha=1.0,
        labelcolor="black",
        handlelength=3.5 if heatmap else 2.0,
    )
    legend.set_in_layout(False)
    return legend


def _place_legend_inside(ax: Axes, legend: Legend) -> bool:
    """Find a clear location, considering curves, stairs, markers, and text."""
    extent = legend.get_window_extent()
    pixels_per_point = ax.figure.dpi / 72
    inset = 4 * pixels_per_point
    area = ax.bbox.padded(-inset)
    if extent.width > area.width or extent.height > area.height:
        return False

    paths = []
    for artist in [*ax.lines, *ax.patches]:
        if not artist.get_visible():
            continue
        clearance = 2 + artist.get_linewidth() / 2
        if artist in ax.lines and artist.get_marker() not in (None, "None", "", " "):
            clearance += artist.get_markersize() / 2
        paths.append(
            (artist.get_transform().transform_path(artist.get_path()), clearance * pixels_per_point)
        )
    texts = [text.get_window_extent() for text in ax.texts if text.get_visible()]
    # Background tension shading is decorative and intentionally excluded.
    # Try the corners first, then search the remaining interior space.
    x_values = np.linspace(area.x0, area.x1 - extent.width, 7)
    y_values = np.linspace(area.y0, area.y1 - extent.height, 7)
    candidates = [
        (x_values[-1], y_values[-1]),
        (x_values[0], y_values[-1]),
        (x_values[-1], y_values[0]),
        (x_values[0], y_values[0]),
    ]
    candidates.extend((x, y) for y in reversed(y_values) for x in reversed(x_values))
    for x, y in candidates:
        box = Bbox.from_bounds(x, y, extent.width, extent.height)
        if any(box.overlaps(text) for text in texts):
            continue
        if any(
            path.intersects_bbox(box.padded(clearance), filled=False)
            or box.padded(clearance).count_contains(path.vertices)
            for path, clearance in paths
        ):
            continue
        legend.set_bbox_to_anchor(ax.transAxes.inverted().transform((x, y)))
        return True
    return False


def _finish_figure(
    fig: Figure,
    ax: Axes,
    handles: Sequence[Artist],
    *,
    fontsize: float = 7,
    colorbar_axes: Axes | None = None,
) -> None:
    """Keep active areas fixed; grow the canvas when a legend goes below."""
    fig.tight_layout()
    _set_plot_area(fig, ax, 0.55, 0.5, colorbar_axes)
    fig.draw_without_rendering()
    # Measure labels and subtitles without letting them shrink the active area.
    tight = ax.get_tightbbox(bbox_extra_artists=[])
    bottom = max(0.55, (ax.bbox.y0 - tight.y0) / fig.dpi + 0.12)
    top = max(0.4, (tight.y1 - ax.bbox.y1) / fig.dpi + 0.3)
    _set_plot_area(fig, ax, bottom, top, colorbar_axes)
    if not handles:
        return

    if colorbar_axes is None:
        for ncols in (1, 2):
            legend = _legend(ax, handles, fontsize, ncols, heatmap=False)
            if _place_legend_inside(ax, legend):
                return
            legend.remove()

    # Heatmap legends always go below; crowded line legends share this layout.
    legend = _legend(ax, handles, fontsize, 2, heatmap=colorbar_axes is not None)
    if legend.get_window_extent().width / fig.dpi > FIGURE_SIZE[0] - 0.24:
        legend.remove()
        legend = _legend(ax, handles, fontsize, 1, heatmap=colorbar_axes is not None)
    legend_height = legend.get_window_extent().height / fig.dpi
    _set_plot_area(fig, ax, bottom + legend_height + 0.12, top, colorbar_axes)
    legend.set_loc("lower center")
    legend.set_bbox_to_anchor((0.5, 0.12 / fig.get_figheight()), transform=fig.transFigure)


def _material_name(name: str) -> str:
    key = name.lower().replace("_", "").replace(" ", "").replace("-", "")
    return {"materialx": "Material X", "pmma": "PMMA"}.get(key, name.replace("_", " ").title())


def _event_label(integrator: Leapfrog, event: str, *, run: str | None = None) -> str:
    """Use the same compact event details in every legend (one-based cells)."""
    if event == "First tension":
        when = integrator.tensile_time
        cell = integrator.tensile_index
        material = integrator.centers.parent[cell, 0].material.name
    else:
        stop = integrator.early_stop
        when, cell, material = stop["time"], stop["cell_index"], stop["material"]
    prefix = f"{run}: " if run is not None else ""
    return f"{prefix}{event}: {when:.2f} µs\ncell {cell} ({material.replace('_', ' ').lower()})"


def _interfaces(integrator: Leapfrog) -> list[tuple[str, float]]:
    return [
        (
            f"{_material_name(left.material.name)}/{_material_name(right.material.name)}",
            float(right.left_edge),
        )
        for left, right in zip(integrator.slabs[:-1], integrator.slabs[1:], strict=True)
    ]


def _face_index(integrator: Leapfrog, initial_x: float, *, exact: bool = False) -> int:
    x0 = integrator.faces.position[:, 0]
    index = int(np.argmin(np.abs(x0 - initial_x)))
    if exact and not np.isclose(x0[index], initial_x, rtol=0.0, atol=1e-8):
        raise ValueError(f"The requested interface at {initial_x} mm is not a mesh face.")
    return index


def _pdv_face(integrator: Leapfrog, initial_x: float | None) -> int:
    if initial_x is not None:
        return _face_index(integrator, initial_x, exact=True)
    candidates = [
        position
        for name, position in _interfaces(integrator)
        if set(name.split("/")) == {"Material X", "PMMA"}
    ]
    if len(candidates) != 1:
        raise ValueError("Specify pdv_initial_x when there is no unique Material X/PMMA interface.")
    return _face_index(integrator, candidates[0], exact=True)


def _tracer_faces(
    integrator: Leapfrog, tracer_locations: Mapping[str, float] | None = None
) -> list[tuple[str, int]]:
    """Resolve named initial positions consistently for plots and output logs."""
    if tracer_locations is None:
        locations = [("Left free surface", float(integrator.faces.position[0, 0]))]
        locations.extend(_interfaces(integrator))
        locations.append(("Right free surface", float(integrator.faces.position[-1, 0])))
    else:
        locations = list(tracer_locations.items())
    if not locations:
        raise ValueError("Provide at least one tracer location.")
    return [(name, _face_index(integrator, initial_x)) for name, initial_x in locations]


def _cell_tracers(
    integrator: Leapfrog, tracer_locations: Mapping[str, float] | None = None
) -> list[tuple[str, int]]:
    """Keep both material states beside an interface; omit exterior ghost cells."""
    count = integrator.centers.pressure.shape[0] - 2
    tracers = []
    for name, face in _tracer_faces(integrator, tracer_locations):
        for cell in (face, face + 1):
            if 1 <= cell <= count:
                material = integrator.centers.parent[cell, 0].material.name.replace("_", " ")
                tracers.append((f"{name}: cell {cell} ({material})", cell))
    return tracers


def _mark_tension(ax: Axes, integrator: Leapfrog, end_time: float) -> list[Artist]:
    onset = integrator.tensile_time
    if onset is not None and np.isfinite(onset):
        # A fill collection keeps this background out of automatic legend
        # placement's patch bounding boxes; the marker identifies the event.
        ax.fill_between(
            [onset, end_time],
            0,
            1,
            transform=ax.get_xaxis_transform(),
            facecolor=TENSION_SHADE,
            edgecolor="none",
            alpha=1.0,
            zorder=0,
        )
        marker = ax.axvline(
            onset,
            color="tab:red",
            linestyle="--",
            linewidth=1.0,
            label=_event_label(integrator, "First tension"),
            zorder=1,
        )
        return [marker]
    return []


def _mark_early_stop(
    ax: Axes,
    integrator: Leapfrog,
    *,
    horizontal: bool = False,
    run: str | None = None,
    color: str = "tab:orange",
) -> list[Artist]:
    stop = getattr(integrator, "early_stop", None)
    if stop is None and not getattr(integrator, "cycle_limit_reached", False):
        return []
    when = stop["time"] if stop else integrator.t
    label = (
        _event_label(integrator, "Early stop", run=run)
        if stop
        else f"{run + ': ' if run else ''}Cycle limit: {when:.2f} µs"
    )
    draw = ax.axhline if horizontal else ax.axvline
    marker = draw(when, color=color, linestyle="-.", linewidth=1.1, label=label, zorder=3)
    return [marker]


def plot_pdv(
    integrator: Leapfrog,
    *,
    pdv_initial_x: float | None = None,
    code_name: str = "RILL",
    time_indices=None,
) -> Figure:
    """Plot the PDV node, using a fixed initial face and staggered velocity times."""
    whole, velocity_time = _time_axes(integrator)
    indices = _selected_indices(len(whole), time_indices)
    face = _pdv_face(integrator, pdv_initial_x)
    fig, ax = _figure(
        "PDV trace",
        r"Particle velocity, $u$ [km/s]",
        code_name,
        subtitle=_run_annotation(integrator),
    )
    tension_handles = _mark_tension(ax, integrator, whole[-1])
    x0 = integrator.faces.position[face, 0]
    (line,) = ax.plot(
        velocity_time[indices],
        integrator.faces.velocity[face, indices],
        color="tab:blue",
        linewidth=1.4,
        label=rf"PDV node: $x_0={x0:g}$ mm",
        zorder=2,
        marker="o" if velocity_time.size == 1 else None,
        markersize=3,
    )
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(integrator.t_start, integrator.t_end)
    stop_handles = _mark_early_stop(ax, integrator)
    _finish_figure(fig, ax, [line, *tension_handles, *stop_handles])
    return fig


def plot_velocity_tracers(
    integrator: Leapfrog,
    *,
    tracer_locations: Mapping[str, float] | None = None,
    code_name: str = "RILL",
    time_indices=None,
) -> Figure:
    """Follow initial face locations; off-grid requests use the nearest face.

    Defaults are the two free surfaces and every material interface. Legends
    report the actual initial face coordinate, including for snapped tracers.
    """
    whole, velocity_time = _time_axes(integrator)
    indices = _selected_indices(len(whole), time_indices)
    fig, ax = _figure(
        "Velocity-time tracers",
        r"Particle velocity, $u$ [km/s]",
        code_name,
        subtitle=_run_annotation(integrator),
    )
    tension_handles = _mark_tension(ax, integrator, whole[-1])
    handles = []
    for name, face in _tracer_faces(integrator, tracer_locations):
        x0 = integrator.faces.position[face, 0]
        (line,) = ax.plot(
            velocity_time[indices],
            integrator.faces.velocity[face, indices],
            linewidth=1.1,
            label=rf"{name}: $x_0={x0:g}$ mm",
            zorder=2,
            marker="o" if velocity_time.size == 1 else None,
            markersize=3,
        )
        handles.append(line)
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(integrator.t_start, integrator.t_end)
    stop_handles = _mark_early_stop(ax, integrator)
    _finish_figure(fig, ax, [*handles, *tension_handles, *stop_handles], fontsize=6.5)
    return fig


def plot_pressure_tracers(
    integrator: Leapfrog,
    *,
    tracer_locations: Mapping[str, float] | None = None,
    code_name: str = "RILL",
    time_indices=None,
) -> Figure:
    """Display actual cell pressures beside each named face, without averaging."""
    whole, _ = _time_axes(integrator)
    indices = _selected_indices(len(whole), time_indices)
    fig, ax = _figure(
        "Pressure-time tracers",
        r"Pressure, $P$ [GPa]",
        code_name,
        subtitle=_run_annotation(integrator),
    )
    tension_handles = _mark_tension(ax, integrator, whole[-1])
    handles = []
    for index, (name, cell) in enumerate(_cell_tracers(integrator, tracer_locations)):
        x0 = 0.5 * (integrator.faces.position[cell - 1, 0] + integrator.faces.position[cell, 0])
        (line,) = ax.plot(
            whole[indices],
            integrator.centers.pressure[cell, indices],
            linewidth=1.1,
            linestyle=("-", "--", "-.", ":")[index % 4],
            label=f"{name}\n$x_0={x0:.3f}$ mm",
            zorder=2,
            marker="o" if whole.size == 1 else None,
            markersize=3,
        )
        handles.append(line)
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(integrator.t_start, integrator.t_end)
    stop_handles = _mark_early_stop(ax, integrator)
    _finish_figure(fig, ax, [*handles, *tension_handles, *stop_handles], fontsize=6.5)
    return fig


def _finish_time_position_map(
    fig: Figure,
    ax: Axes,
    mesh: QuadMesh,
    integrator: Leapfrog,
    positions: np.ndarray,
    times: np.ndarray,
    colorbar_label: str,
) -> None:
    """Apply shared heatmap labels and overlays using the displayed face geometry."""
    colorbar = fig.colorbar(mesh, ax=ax, pad=0.02)
    colorbar.set_label(colorbar_label, fontsize=8)
    colorbar.ax.tick_params(labelsize=7)
    colorbar.ax.grid(False, which="both")
    handles = []
    for index, (name, initial_x) in enumerate(_interfaces(integrator)):
        face = _face_index(integrator, initial_x, exact=True)
        # An opaque black outline keeps light lines visible on the map and legend.
        (line,) = ax.plot(
            positions[face],
            times,
            color="white",
            linestyle=INTERFACE_LINESTYLES[index % len(INTERFACE_LINESTYLES)],
            linewidth=0.8,
            label=name,
            zorder=2,
            path_effects=[
                patheffects.Stroke(linewidth=1.6, foreground="black"),
                patheffects.Normal(),
            ],
        )
        handles.append(line)
    for face in (0, -1):
        ax.plot(positions[face], times, color="white", linewidth=0.8, zorder=2)
    onset = integrator.tensile_time
    if onset is not None and np.isfinite(onset):
        marker = ax.axhline(
            onset,
            color="cyan",
            linestyle=":",
            linewidth=1.0,
            label=_event_label(integrator, "First tension"),
            zorder=3,
            path_effects=[
                patheffects.Stroke(linewidth=1.8, foreground="black"),
                patheffects.Normal(),
            ],
        )
        handles.append(marker)
    ax.set_xlabel(r"Current position, $x$ [mm]", fontsize=9)
    # The requested time range remains visible beyond incomplete histories.
    ax.set_ylim(integrator.t_start, integrator.t_end)
    ax.set_xlim(float(integrator.faces.position.min()), float(integrator.faces.position.max()))
    ax.set_aspect("auto")
    handles.extend(_mark_early_stop(ax, integrator, horizontal=True))
    _finish_figure(fig, ax, handles, fontsize=6.5, colorbar_axes=colorbar.ax)


def plot_pressure_map(
    integrator: Leapfrog,
    *,
    max_time_samples: int | None = 800,
    code_name: str = "RILL",
    output_settings: OutputSetup | None = None,
    time_indices=None,
) -> Figure:
    """Plot pressure in current physical coordinates with moving interfaces.

    Only the displayed time samples may be thinned; all spatial cells remain.
    Set max_time_samples=None to display every stored time. Geometry is linearly
    interpolated to temporal bin edges, bounded by the actual simulation times.
    """
    whole, _ = _time_axes(integrator)
    indices = _map_indices(whole, time_indices, output_settings, max_time_samples)
    times = whole[indices]
    positions = integrator.faces.position[:, indices]
    if not np.all(np.isfinite(positions)):
        raise ValueError("Cannot draw moving mesh geometry with nonfinite positions.")
    pressure = np.ma.masked_invalid(integrator.centers.pressure[1:-1, indices].T)
    if pressure.count() == 0:
        raise ValueError("The pressure history contains no finite values to plot.")

    time_edges = np.concatenate(([times[0]], 0.5 * (times[:-1] + times[1:]), [times[-1]]))
    position_edges = np.concatenate(
        (positions[:, :1], 0.5 * (positions[:, :-1] + positions[:, 1:]), positions[:, -1:]), axis=1
    ).T
    time_grid = np.broadcast_to(time_edges[:, None], position_edges.shape)

    fig, ax = _figure(
        "Pressure time-position map",
        r"Time, $t$ [µs]",
        code_name,
        subtitle=_run_annotation(integrator),
    )
    mesh = ax.pcolormesh(
        position_edges,
        time_grid,
        pressure,
        shading="flat",
        cmap=plt.get_cmap(HEATMAP_CMAP).with_extremes(bad="white"),
        vmin=0.0,
        vmax=max(float(pressure.max()), 1e-12),
        zorder=0,
    )
    _finish_time_position_map(fig, ax, mesh, integrator, positions, times, r"Pressure, $P$ [GPa]")
    return fig


def plot_velocity_map(
    integrator: Leapfrog,
    *,
    max_time_samples: int | None = 800,
    code_name: str = "RILL",
    output_settings: OutputSetup | None = None,
    time_indices=None,
) -> Figure:
    """Color face velocities at their half-step times and midpoint positions.

    Each face value fills a display bin bounded by neighboring face midpoints;
    the outer bins stop at the free surfaces. Velocities are not averaged.
    Column zero uses the supplied initial state. Color data end at the last stored
    velocity time; the final half-step strip stays blank within the shared full
    simulation limits, without extrapolating velocity values.
    Set max_time_samples=None to display every stored time.
    """
    whole, velocity_time = _time_axes(integrator)
    indices = _map_indices(whole, time_indices, output_settings, max_time_samples)
    times = velocity_time[indices]
    positions = integrator.faces.position[:, indices].copy()
    later = indices > 0
    positions[:, later] = 0.5 * (
        integrator.faces.position[:, indices[later] - 1] + positions[:, later]
    )
    if not np.all(np.isfinite(positions)):
        raise ValueError("Cannot draw moving mesh geometry with nonfinite positions.")
    velocity = np.ma.masked_invalid(integrator.faces.velocity[:, indices].T)
    if velocity.count() == 0:
        raise ValueError("The velocity history contains no finite values to plot.")

    # One spatial display bin per face, clipped to the physical domain.
    spatial_edges = np.concatenate(
        (positions[:1], 0.5 * (positions[:-1] + positions[1:]), positions[-1:]), axis=0
    )
    time_edges = np.concatenate(([times[0]], 0.5 * (times[:-1] + times[1:]), [times[-1]]))
    position_edges = np.concatenate(
        (
            spatial_edges[:, :1],
            0.5 * (spatial_edges[:, :-1] + spatial_edges[:, 1:]),
            spatial_edges[:, -1:],
        ),
        axis=1,
    ).T
    time_grid = np.broadcast_to(time_edges[:, None], position_edges.shape)

    fig, ax = _figure(
        "Velocity time-position map",
        r"Time, $t$ [µs]",
        code_name,
        subtitle=_run_annotation(integrator),
    )
    mesh = ax.pcolormesh(
        position_edges,
        time_grid,
        velocity,
        shading="flat",
        cmap=plt.get_cmap(HEATMAP_CMAP).with_extremes(bad="white"),
        vmin=min(float(velocity.min()), 0.0),
        vmax=max(float(velocity.max()), 1e-12),
        zorder=0,
    )
    _finish_time_position_map(
        fig, ax, mesh, integrator, positions, times, r"Particle velocity, $u$ [km/s]"
    )
    return fig


def plot_field_snapshots(
    integrator: Leapfrog,
    *,
    times: Sequence[float] | None = None,
    fields: Sequence[str] = ("velocity", "pressure", "density", "energy", "specific_volume"),
    code_name: str = "RILL",
    time_indices=None,
) -> list[Figure]:
    """Plot selected stored snapshots, labeling actual sample times.

    Velocity uses its own half-step times and midpoint face positions. Other
    fields use whole-step times and their actual cell boundaries. Requests are
    snapped to the nearest available sample within the completed interval.
    Requests beyond an early stop are omitted.
    Optional additional fields are 'viscosity' and 'sound_speed'.
    """
    whole, velocity_time = _time_axes(integrator)
    selected = _selected_indices(len(whole), time_indices)
    requested = np.asarray(
        np.linspace(integrator.t_start, integrator.t_end, 4) if times is None else times,
        dtype=float,
    )
    tolerance = 16 * np.finfo(float).eps * max(1.0, abs(integrator.t))
    available = requested <= integrator.t + tolerance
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
        indices = np.unique(
            [
                selected[np.argmin(np.abs(sample_times[selected] - time))]
                for time in requested[available]
            ]
        )
        title, ylabel = labels[field]
        fig, ax = _figure(title, ylabel, code_name, subtitle=_run_annotation(integrator))
        handles = []
        for index in indices:
            label = rf"$t={sample_times[index]:.5g}$ µs"
            positions = integrator.faces.position[:, index]
            if field == "velocity":
                if index > 0:
                    positions = 0.5 * (integrator.faces.position[:, index - 1] + positions)
                (handle,) = ax.plot(
                    positions, integrator.faces.velocity[:, index], linewidth=1.1, label=label
                )
            else:
                values = (
                    1.0 / integrator.centers.density[1:-1, index]
                    if field == "specific_volume"
                    else getattr(integrator.centers, field)[1:-1, index]
                )
                handle = ax.stairs(values, positions, baseline=None, linewidth=1.1, label=label)
            handles.append(handle)
        ax.set_xlabel(r"Current position, $x$ [mm]", fontsize=9)
        if not indices.size:
            ax.set_xlim(
                float(integrator.faces.position.min()), float(integrator.faces.position.max())
            )
            ax.set_yticks([])
        _finish_figure(fig, ax, handles)
        figures.append(fig)
    return figures


def plot_pdv_comparison(
    runs: Mapping[str, Leapfrog],
    *,
    title: str = "PDV comparison",
    pdv_initial_x: float | None = None,
    code_name: str = "RILL",
) -> Figure:
    """Overlay supplied completed or early-stopped runs.

    Mapping keys become curve labels. This helper never creates or runs cases;
    call plt.show() after adding the desired comparison figures.
    """
    if not runs:
        raise ValueError("Provide at least one completed run to compare.")
    annotations = {label: _run_annotation(run) for label, run in runs.items()}
    subtitle = (
        next(iter(annotations.values()))
        if len(set(annotations.values())) == 1
        else "\n".join(f"{label}: {text}" for label, text in annotations.items())
    )
    fig, ax = _figure(title, r"Particle velocity, $u$ [km/s]", code_name, subtitle=subtitle)
    limits = []
    handles = []
    tension_handles = []
    stop_handles = []
    for label, integrator in runs.items():
        whole, velocity_time = _time_axes(integrator)
        face = _pdv_face(integrator, pdv_initial_x)
        (line,) = ax.plot(
            velocity_time,
            integrator.faces.velocity[face],
            linewidth=1.2,
            label=label,
            zorder=2,
            marker="o" if velocity_time.size == 1 else None,
            markersize=3,
        )
        handles.append(line)
        limits.append((integrator.t_start, integrator.t_end))
        onset = integrator.tensile_time
        if onset is not None and np.isfinite(onset):
            marker = ax.axvline(
                onset,
                color=line.get_color(),
                linestyle=":",
                linewidth=0.9,
                label=_event_label(integrator, "First tension", run=label),
                zorder=1,
            )
            tension_handles.append(marker)
        stop_handles.extend(_mark_early_stop(ax, integrator, run=label, color=line.get_color()))
    ax.set_xlabel(r"Time, $t$ [µs]", fontsize=9)
    ax.set_xlim(min(start for start, _ in limits), max(end for _, end in limits))
    _finish_figure(fig, ax, [*handles, *tension_handles, *stop_handles], fontsize=6.5)
    return fig


def plot_project(
    integrator: Leapfrog,
    *,
    code_name: str = "RILL",
    tracer_locations: Mapping[str, float] | None = None,
    snapshot_times: Sequence[float] | None = None,
    snapshot_fields: Sequence[str] = (
        "velocity",
        "pressure",
        "density",
        "energy",
        "specific_volume",
    ),
    pdv_initial_x: float | None = None,
    max_heatmap_times: int | None = 800,
    output_settings: OutputSetup | None = None,
    time_indices=None,
) -> list[Figure]:
    """Display the available per-run project figures with one plt.show().

    No files are saved. Comparison figures need additional completed runs;
    analytical predictions and detonation analysis are not inferred here.
    """
    whole, _ = _time_axes(integrator)
    tracer_indices = None
    snapshots = (
        output_settings is None or output_settings.plot_dt > 0 or output_settings.plot_every > 0
    )
    if output_settings is not None:
        if tracer_locations is None:
            tracer_locations = output_settings.locations(integrator.slabs)
        tracer_indices = output_settings.indices(whole, dt=output_settings.tracer_dt)
        if snapshots and time_indices is None:
            time_indices = output_settings.indices(
                whole, dt=output_settings.plot_dt, every=output_settings.plot_every
            )
    figures = []
    if output_settings is None or pdv_initial_x is not None or "pdv" in tracer_locations:
        if pdv_initial_x is None and tracer_locations:
            pdv_initial_x = tracer_locations.get("pdv")
        figures.append(
            plot_pdv(
                integrator,
                pdv_initial_x=pdv_initial_x,
                code_name=code_name,
                time_indices=tracer_indices,
            )
        )
    if tracer_locations is None or tracer_locations:
        figures.extend(
            [
                plot_velocity_tracers(
                    integrator,
                    tracer_locations=tracer_locations,
                    code_name=code_name,
                    time_indices=tracer_indices,
                ),
                plot_pressure_tracers(
                    integrator,
                    tracer_locations=tracer_locations,
                    code_name=code_name,
                    time_indices=tracer_indices,
                ),
            ]
        )
    if snapshots:
        figures.extend(
            [
                plot_pressure_map(
                    integrator,
                    max_time_samples=max_heatmap_times,
                    code_name=code_name,
                    output_settings=output_settings,
                    time_indices=time_indices,
                ),
                plot_velocity_map(
                    integrator,
                    max_time_samples=max_heatmap_times,
                    code_name=code_name,
                    output_settings=output_settings,
                    time_indices=time_indices,
                ),
            ]
        )
        figures.extend(
            plot_field_snapshots(
                integrator,
                times=snapshot_times,
                fields=snapshot_fields,
                code_name=code_name,
                time_indices=time_indices,
            )
        )
    if figures:
        plt.show()
    return figures
