"""Run one input-deck case and display/export its retained simulation data."""

import time
from pathlib import Path

import numpy as np

from rill.leapfrog import Leapfrog
from rill.material_library import load_material_library
from rill.plotter import _time_axes, plot_project
from rill.problem_config import load_input_deck
from rill.run_io import prepare_snapshot_times, print_run_summary, write_run_outputs

if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    material_library = base_dir / "data/inputs/material_library.json"
    input_deck = base_dir / "data/inputs/input_deck.toml"

    output_root = base_dir / "outputs/runs"

    MATERIALS = load_material_library(material_library)
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck(input_deck, MATERIALS)
    output = SOLVER_SETUP.output
    integrator = Leapfrog(MATERIALS, SOLVER_SETUP, SLABS)
    print("Integrator Started")
    start = time.perf_counter()
    integrator.simulate()
    runtime_seconds = time.perf_counter() - start
    whole, _ = _time_axes(integrator)
    tracer_locations = output.locations(integrator.slabs)
    pdv_initial_x = next((x for name, x in tracer_locations.items() if name.lower() == "pdv"), None)
    history_indices = output.indices(whole, dt=output.tracer_dt)
    save_snapshots = output.plot_dt > 0 or output.plot_every > 0
    snapshot_indices = (
        output.indices(whole, dt=output.plot_dt, every=output.plot_every)
        if save_snapshots
        else np.array([], dtype=int)
    )
    snapshot_times = prepare_snapshot_times(integrator)
    print_run_summary(
        integrator,
        input_deck=input_deck,
        material_library=material_library,
        runtime_seconds=runtime_seconds,
        snapshot_times=snapshot_times,
        tracer_locations=tracer_locations,
        pdv_initial_x=pdv_initial_x,
        snapshot_indices=snapshot_indices,
    )
    print(
        f"Output cadence: tracer_dt={output.tracer_dt:g} us; "
        f"plot_dt={output.plot_dt:g} us; plot_every={output.plot_every} cycles"
    )
    print(f"{runtime_seconds:.4f}")
    write_run_outputs(
        integrator,
        output_root,
        save_histories=bool(tracer_locations),
        save_snapshots=save_snapshots,
        history_indices=history_indices,
        snapshot_indices=snapshot_indices,
        tracer_locations=tracer_locations,
        pdv_initial_x=pdv_initial_x,
        title=SOLVER_SETUP.title,
    )

    # Figures are displayed with plt.show(); no figure files are saved automatically.
    figures = plot_project(
        integrator,
        code_name="RILL",
        tracer_locations=tracer_locations,
        snapshot_times=snapshot_times,
        pdv_initial_x=pdv_initial_x,
        output_settings=output,
        time_indices=snapshot_indices,
    )
