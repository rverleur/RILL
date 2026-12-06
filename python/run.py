from pathlib import Path

from rill.leapfrog import Leapfrog
from rill.material_library import load_material_library
from rill.plotter import plot_project
from rill.problem_config import load_input_deck
import time

if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    material_library = Path(base_dir, "data/inputs/material_library.json")
    input_deck = Path(base_dir, "data/inputs/input_deck.toml")

    # Plot settings: locations are initial x [mm]; snapshot times are t [µs].
    # None selects free surfaces/interfaces and four evenly spaced snapshots.
    tracer_locations = None
    snapshot_times = None
    snapshot_fields = ("velocity", "pressure", "density", "energy", "specific_volume")
    pdv_initial_x = None  # Automatically find the Material X/PMMA interface.
    max_heatmap_times = 800  # Display sampling only; None uses every stored time.

    MATERIALS = load_material_library(material_library)
    SCHEMA, SOLVER_SETUP, SLABS = load_input_deck(input_deck)

    integrator = Leapfrog(MATERIALS, SOLVER_SETUP, SLABS)
    print("Integrator Started")
    start = time.time()
    integrator.simulate()
    end = time.time()
    print("Integrator Finished in {} seconds".format(end-start))

    # Display plots from the completed integrator; nothing is saved to disk.
    figures = plot_project(
        integrator,
        code_name="RILL",
        tracer_locations=tracer_locations,
        snapshot_times=snapshot_times,
        snapshot_fields=snapshot_fields,
        pdv_initial_x=pdv_initial_x,
        max_heatmap_times=max_heatmap_times,
    )
