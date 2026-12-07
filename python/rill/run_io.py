"""Save run CSVs, print output summaries, and load named tracer histories.

Loading uses only pandas and NumPy; plotter helpers are imported when exporting
or summarizing a run so reading saved data does not initialize matplotlib.
"""

import csv
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

CSV_FIELDS = (
    "record_kind",
    "tracer",
    "state_index",
    "face_id",
    "cell_id",
    "slab",
    "material",
    "initial_x_mm",
    "state_time_us",
    "velocity_time_us",
    "x_state_mm",
    "x_velocity_mm",
    "left_face_state_mm",
    "right_face_state_mm",
    "velocity_km_s",
    "pressure_GPa",
    "density_g_cm3",
    "energy_MJ_kg",
    "specific_volume_cm3_g",
    "viscosity_GPa",
    "sound_speed_km_s",
    "compression_eta",
)


def prepare_snapshot_times(integrator, snapshot_times=None):
    """Keep requested times visible; also show the last retained early-stop state."""
    requested = np.asarray(
        np.linspace(integrator.t_start, integrator.t_end, 4)
        if snapshot_times is None
        else snapshot_times,
        dtype=float,
    )
    if snapshot_times is None and integrator.t < integrator.t_end:
        requested = np.append(requested, integrator.t)
    return np.unique(requested)


def _snapshot_indices(integrator, requested):
    from rill.plotter import _time_axes

    whole, _ = _time_axes(integrator)
    tolerance = 16 * np.finfo(float).eps * max(1.0, abs(integrator.t))
    return np.unique(
        [
            int(np.argmin(np.abs(whole - requested_time)))
            for requested_time in requested
            if requested_time <= integrator.t + tolerance
        ]
    ).astype(int)


def _output_tracers(integrator, tracer_locations, pdv_initial_x):
    from rill.plotter import _cell_tracers, _pdv_face, _tracer_faces

    if tracer_locations == {}:
        return [], []
    faces = _tracer_faces(integrator, tracer_locations)
    pdv = (
        _pdv_face(integrator, pdv_initial_x)
        if tracer_locations is None or pdv_initial_x is not None
        else None
    )
    if pdv is not None and not any(face == pdv for _, face in faces):
        name = "PDV node"
        while name in {label for label, _ in faces}:
            name += " (required)"
        faces.append((name, pdv))
    locations = {name: float(integrator.faces.position[face, 0]) for name, face in faces}
    return faces, _cell_tracers(integrator, locations)


def print_run_summary(
    integrator,
    *,
    input_deck,
    material_library,
    runtime_seconds,
    snapshot_times=None,
    tracer_locations=None,
    pdv_initial_x=None,
    snapshot_indices=None,
):
    """Print measured run data; no arrival or shock-state selection is inferred."""
    from rill.plotter import _pdv_face, _time_axes

    whole, velocity_time = _time_axes(integrator)
    requested = prepare_snapshot_times(integrator, snapshot_times)
    parents = integrator.centers.parent[1:-1, 0]
    print("\nRILL single-velocity run summary")
    print(f"Input deck: {Path(input_deck).resolve()}")
    print(f"Material library: {Path(material_library).resolve()}")
    print(f"Flyer velocity: {integrator.slabs[0].velocity:g} km/s")
    widths = np.diff(integrator.faces.position[:, 0])
    print(f"Initial cell widths: {widths.min():.9g} to {widths.max():.9g} mm")
    if hasattr(integrator, "setup"):
        setup = integrator.setup
        print(
            f"Run: {setup.title}; AV: BL={setup.BL:g}, BQ={setup.BQ:g}, CFL={setup.CFL:g}; "
            f"cycle limit: {setup.cycle_max}"
        )
    print(
        f"Physical cells: {len(parents)}; faces: {len(integrator.faces.position)}; "
        f"completed steps: {len(whole) - 1}; integration runtime: {runtime_seconds:.3f} s"
    )
    print(f"Requested interval: {integrator.t_start:.9g} to {integrator.t_end:.9g} us")
    print(
        f"Retained whole-state interval: {whole[0]:.9g} to {whole[-1]:.9g} us; "
        f"last velocity sample: {velocity_time[-1]:.9g} us"
    )
    if len(whole) > 1:
        used_dt = np.asarray(integrator.dt[1 : len(whole)])
        print(f"Used timestep range: {used_dt.min():.9g} to {used_dt.max():.9g} us")
    else:
        print("Used timestep range: none; only the initial state was retained.")
    print("Slabs (left to right):")
    for slab in integrator.slabs:
        count = sum(parent is slab for parent in parents)
        print(
            f"  {slab.name} ({slab.material.name}): {count} cells, "
            f"x0 = {slab.left_edge:g} to {slab.right_edge():g} mm, "
            f"{count / slab.thickness:g} zones/mm, mean initial velocity = {slab.velocity:g} km/s"
        )
    if tracer_locations is None or pdv_initial_x is not None:
        pdv = _pdv_face(integrator, pdv_initial_x)
        print(f"PDV face: {pdv} (zero-based), x0 = {integrator.faces.position[pdv, 0]:g} mm")
    faces, _ = _output_tracers(integrator, tracer_locations, pdv_initial_x)
    print("Named history locations (faces are zero-based; physical cells are one-based):")
    for name, face in faces:
        adjacent = [cell for cell in (face, face + 1) if 1 <= cell <= len(parents)]
        print(
            f"  {name}: face {face}, x0 = {integrator.faces.position[face, 0]:.9g} mm; "
            f"adjacent cells {', '.join(map(str, adjacent))}"
        )

    onset = integrator.tensile_time
    if onset is None:
        print("First tension: not observed in the retained interval.")
    else:
        cell = integrator.tensile_index
        material = integrator.centers.parent[cell, 0].material.name
        print(f"First tension: t = {onset:.9g} us, cell {cell} ({material}).")
        print("Results after first tension have the handout's stated interpretation limit.")
    print(
        "Reported/exported pressures are stored P >= 0 floored values; "
        "pre-floor tensile pressures are not retained."
    )
    stop = integrator.early_stop
    if getattr(integrator, "cycle_limit_reached", False):
        print(
            f"Termination: cycle limit {integrator.setup.cycle_max} reached at {integrator.t:.9g} us."
        )
    elif stop is None:
        tolerance = 16 * np.finfo(float).eps * max(1.0, abs(integrator.t_end))
        print(
            "Termination: requested end time reached."
            if whole[-1] >= integrator.t_end - tolerance
            else "Termination: retained history ends before the requested end; no early-stop flag."
        )
    else:
        print(
            f"Early stop: {stop['reason']} at attempted t = {stop['time']:.9g} us, "
            f"cell {stop['cell_index']} ({stop['material']})."
        )
        print(
            f"  Failed attempted state: c^2 = {stop['sound_speed_squared']:.9g} (km/s)^2, "
            f"rho = {stop['density']:.9g} g/cm^3, P = {stop['pressure']:.9g} GPa."
        )
        print("  Failed-step fields were discarded; later times have no output data.")

    reference_density = np.asarray([parent.material.rho_0 for parent in parents])
    eta = 1 - reference_density[:, None] / integrator.centers.density[1:-1]
    material_names = np.asarray([parent.material.name for parent in parents])
    print("Compression eta = 1 - rho0/rho over all retained real-cell states (dimensionless):")
    print(f"  Overall: {eta.min():.9g} to {eta.max():.9g}")
    for name in dict.fromkeys(material_names):
        values = eta[material_names == name]
        print(f"  {name}: {values.min():.9g} to {values.max():.9g}")
    if onset is not None:
        before_tension = whole < onset - 16 * np.finfo(float).eps * max(1.0, abs(onset))
        if np.any(before_tension):
            values = eta[:, before_tension]
            print(
                f"  Overall strictly before first tension (through "
                f"{whole[before_tension][-1]:.9g} us): {values.min():.9g} to {values.max():.9g}"
            )

    print("Snapshot requests and nearest retained times (us):")
    tolerance = 16 * np.finfo(float).eps * max(1.0, abs(integrator.t))
    selected = np.arange(len(whole)) if snapshot_indices is None else snapshot_indices
    for requested_time in requested:
        if requested_time > integrator.t + tolerance or not len(selected):
            print(f"  requested {requested_time:.9g}: unavailable; omitted")
            continue
        index = selected[np.argmin(np.abs(whole[selected] - requested_time))]
        velocity_index = selected[np.argmin(np.abs(velocity_time[selected] - requested_time))]
        print(
            f"  requested {requested_time:.9g}: state {whole[index]:.9g}; "
            f"plotted velocity {velocity_time[velocity_index]:.9g}; "
            f"CSV paired velocity {velocity_time[index]:.9g}"
        )
    print(
        "CSV snapshots pair each whole-state column with its separately timed velocity "
        "column; plotted velocity snapshots independently use the nearest half-step."
    )


def _face_record(integrator, face, index, name, whole, velocity_time):
    positions = integrator.faces.position
    adjacent = [cell for cell in (face, face + 1) if 1 <= cell < len(integrator.centers.parent) - 1]
    parents = [integrator.centers.parent[cell, 0] for cell in adjacent]
    return {
        "record_kind": "face",
        "tracer": name,
        "state_index": index,
        "face_id": face,
        "slab": " | ".join(dict.fromkeys(parent.name for parent in parents)),
        "material": " | ".join(dict.fromkeys(parent.material.name for parent in parents)),
        "initial_x_mm": positions[face, 0],
        "state_time_us": whole[index],
        "velocity_time_us": velocity_time[index],
        "x_state_mm": positions[face, index],
        "x_velocity_mm": (
            positions[face, index]
            if index == 0
            else 0.5 * (positions[face, index - 1] + positions[face, index])
        ),
        "velocity_km_s": integrator.faces.velocity[face, index],
    }


def _cell_record(integrator, cell, index, name, whole):
    centers = integrator.centers
    positions = integrator.faces.position
    parent = centers.parent[cell, 0]
    density = centers.density[cell, index]
    return {
        "record_kind": "cell",
        "tracer": name,
        "state_index": index,
        "cell_id": cell,
        "slab": parent.name,
        "material": parent.material.name,
        "initial_x_mm": 0.5 * (positions[cell - 1, 0] + positions[cell, 0]),
        "state_time_us": whole[index],
        "x_state_mm": 0.5 * (positions[cell - 1, index] + positions[cell, index]),
        "left_face_state_mm": positions[cell - 1, index],
        "right_face_state_mm": positions[cell, index],
        "pressure_GPa": centers.pressure[cell, index],
        "density_g_cm3": density,
        "energy_MJ_kg": centers.energy[cell, index],
        "specific_volume_cm3_g": 1 / density,
        "viscosity_GPa": centers.viscosity[cell, index],
        "sound_speed_km_s": centers.sound_speed[cell, index],
        "compression_eta": 1 - parent.material.rho_0 / density,
    }


def _run_prefix(title):
    return "".join(
        character if character.isalnum() or character in "._-" else "_" for character in title
    )


def write_run_outputs(
    integrator,
    output_root,
    *,
    save_histories=True,
    save_snapshots=True,
    snapshot_times=None,
    tracer_locations=None,
    pdv_initial_x=None,
    history_indices=None,
    snapshot_indices=None,
    title=None,
):
    """Export two independently controlled CSVs, without extrapolation or ghosts.

    State indices and face IDs are zero-based; cell IDs are one-based. Blank
    fields are inapplicable to that record kind. Whole-state face coordinates
    and midpoint coordinates at the velocity time are separate columns.
    """
    from rill.plotter import _time_axes

    if not save_histories and not save_snapshots:
        print("CSV output disabled for both histories and snapshots.")
        return None
    whole, velocity_time = _time_axes(integrator)
    requested = (
        prepare_snapshot_times(integrator, snapshot_times)
        if save_snapshots and snapshot_indices is None
        else None
    )
    output_root = Path(output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    prefix = f"{_run_prefix(title or f'ufly_{integrator.slabs[0].velocity:g}_km_s')}_{stamp}_"
    run_folder = Path(tempfile.mkdtemp(prefix=prefix, dir=output_root))
    if save_histories:
        faces, cells = _output_tracers(integrator, tracer_locations, pdv_initial_x)
        indices = np.arange(len(whole)) if history_indices is None else history_indices
        path = run_folder / "histories.csv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for index in indices:
                writer.writerows(
                    _face_record(integrator, face, index, name, whole, velocity_time)
                    for name, face in faces
                )
                writer.writerows(
                    _cell_record(integrator, cell, index, name, whole) for name, cell in cells
                )
        print(
            f"High-rate histories: {path.resolve()} ({len(indices)} stored columns, "
            f"initial/final retained samples included)"
        )
    if save_snapshots:
        indices = (
            _snapshot_indices(integrator, requested)
            if snapshot_indices is None
            else snapshot_indices
        )
        path = run_folder / "snapshots.csv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for index in indices:
                writer.writerows(
                    _face_record(integrator, face, index, "", whole, velocity_time)
                    for face in range(len(integrator.faces.position))
                )
                writer.writerows(
                    _cell_record(integrator, cell, index, "", whole)
                    for cell in range(1, len(integrator.centers.parent) - 1)
                )
        print(f"Low-rate full-field snapshots: {path.resolve()} ({len(indices)} retained states)")
    return run_folder


_FACE_TIMES = {
    "velocity_km_s": "velocity_time_us",
    "x_velocity_mm": "velocity_time_us",
    "x_state_mm": "state_time_us",
}
_CELL_FIELDS = {
    "x_state_mm",
    "left_face_state_mm",
    "right_face_state_mm",
    "pressure_GPa",
    "density_g_cm3",
    "energy_MJ_kg",
    "specific_volume_cm3_g",
    "viscosity_GPa",
    "sound_speed_km_s",
    "compression_eta",
}


@dataclass
class TracerHistory:
    """One named face tracer and its neighboring cells, with all CSV columns."""

    name: str
    face: pd.DataFrame
    left_cell: pd.DataFrame
    right_cell: pd.DataFrame

    def series(self, field: str, *, side: str | None = None) -> tuple[pd.Series, pd.Series]:
        """Return (time, values) in the units named by the original CSV columns.

        Velocity and velocity-position use velocity_time_us; other quantities
        use state_time_us. Cell quantities require side="left" or side="right".
        x_state_mm defaults to the face position unless a cell side is supplied.
        No interpolation, averaging, or removal of samples is performed.
        """
        if side not in (None, "left", "right"):
            raise ValueError("side must be 'left', 'right', or None for the face.")
        if side is None:
            if field in _FACE_TIMES:
                data, time_column = self.face, _FACE_TIMES[field]
            elif field in _CELL_FIELDS:
                raise ValueError(f"{field} is cell data; specify side='left' or side='right'.")
            else:
                raise KeyError(f"Unknown time-series field {field!r}.")
        else:
            if field not in _CELL_FIELDS:
                raise KeyError(f"{field!r} is not a cell time-series field.")
            data = self.left_cell if side == "left" else self.right_cell
            time_column = "state_time_us"
        if data.empty:
            raise ValueError(f"Tracer {self.name!r} has no saved {side or 'face'} samples.")
        return data[time_column], data[field]


def load_history(path: str | Path) -> dict[str, TracerHistory]:
    """Load one histories.csv (or its run directory), keyed by saved tracer name."""
    csv_path = Path(path).expanduser()
    if csv_path.is_dir():
        csv_path /= "histories.csv"
    history = pd.read_csv(csv_path)
    required = {
        "record_kind",
        "tracer",
        "state_index",
        "initial_x_mm",
        "state_time_us",
        "velocity_time_us",
    }
    missing = required - set(history.columns)
    if missing:
        raise ValueError(f"{csv_path}: missing history columns {sorted(missing)}.")

    tracers = {}
    faces = history.loc[history["record_kind"] == "face"]
    for name, face in faces.groupby("tracer", sort=False):
        cells = history.loc[
            (history["record_kind"] == "cell")
            & history["tracer"].str.startswith(f"{name}: cell ", na=False)
        ]
        initial_x = face["initial_x_mm"].iloc[0]
        tables = {
            "face": face,
            "left_cell": cells.loc[cells["initial_x_mm"] < initial_x],
            "right_cell": cells.loc[cells["initial_x_mm"] > initial_x],
        }
        tracers[name] = TracerHistory(
            name=name,
            **{
                label: data.sort_values("state_index").reset_index(drop=True)
                for label, data in tables.items()
            },
        )
    if not tracers:
        raise ValueError(f"{csv_path}: no named face tracers found.")
    return tracers


def load_histories(
    output_root: str | Path | None = None, *, pattern: str = "*"
) -> dict[str, dict[str, TracerHistory]]:
    """Load run folders matching a glob pattern, retaining each full folder name.

    Defaults to this repository's outputs/runs directory. Only histories.csv is
    read. Reruns remain separate entries; no run is silently selected or replaced.
    """
    root = (
        Path(__file__).resolve().parents[2] / "outputs/runs"
        if output_root is None
        else Path(output_root).expanduser()
    )
    paths = sorted(root.glob(f"{pattern}/histories.csv"))
    if not paths:
        raise FileNotFoundError(f"No histories.csv files match {pattern!r} under {root}.")
    return {path.parent.name: load_history(path) for path in paths}
