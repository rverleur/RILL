import numpy as np
import json
from pathlib import Path

from rill.datatypes import Material

REPO_ROOT = Path(__file__).parents[2]
LIBRARY_PATH = REPO_ROOT / "data" / "inputs" / "material_library.json"
with LIBRARY_PATH.open(encoding="utf-8") as file:
    raw_data = json.load(file)

MATERIALS = {}
for name,props in raw_data.items():
    MATERIALS[name] = Material(**props)