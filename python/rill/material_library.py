import json
from pathlib import Path

from rill.datatypes import Material


def load_material_library(
    material_library_path: Path = "data/inputs/material_library.json",
) -> dict[str, Material]:
    REPO_ROOT = Path(__file__).parents[2]
    LIBRARY_PATH = REPO_ROOT / material_library_path
    with LIBRARY_PATH.open(encoding="utf-8") as file:
        raw_data = json.load(file)

    MATERIALS = {}
    for name, props in raw_data.items():
        MATERIALS[name] = Material(**props)
    return MATERIALS
