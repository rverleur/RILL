import toml_rs
from pathlib import Path

from rill.material_library import load_material_library
from rill.datatypes import Slab, SolverSetup, OutputSetup


def load_input_deck(input_deck_path: Path = "data/inputs/input_deck.toml", materials=None):
    MATERIALS = load_material_library() if materials is None else materials
    REPO_ROOT = Path(__file__).parents[2]
    INPUT_PATH = REPO_ROOT / input_deck_path
    with open(INPUT_PATH, 'rb') as file:
        raw_data = toml_rs.load(file)
    SCHEMA = raw_data["schema_version"]
    SOLVER_SETUP = SolverSetup(**raw_data["solver_setup"],
                               title=raw_data.get("title", INPUT_PATH.stem),
                               output=OutputSetup(**raw_data.get("output", {})))
    BODIES = raw_data["bodies"]
    SLABS = []
    for body in BODIES:
        vel = body["velocity"]
        left_edge = body["left_edge"]
        for slab in body["slabs"]:
            SLABS.append(Slab(name = slab["name"],
                              material = MATERIALS[slab["material"]],
                              left_edge = left_edge,
                              thickness = slab["thickness"],
                              velocity = vel))
            left_edge = left_edge + slab["thickness"]
    return SCHEMA, SOLVER_SETUP, SLABS
