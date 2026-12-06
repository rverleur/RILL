from pathlib import Path

import numpy as np
import pytest

from rill.datatypes import OutputSetup, Slab
from rill.problem_config import load_input_deck

PROBLEMS = Path(__file__).parent / "fixtures/problems"


def test_schema_two_controls_and_stack(materials):
    schema, setup, slabs = load_input_deck(PROBLEMS / "input_deck.toml", materials)

    assert schema == 2
    assert setup.title == "RILL test case"
    assert (setup.t_start, setup.t_end, setup.resolution, setup.dx) == pytest.approx(
        (0.0, 0.1, 1.0, 1.0)
    )
    assert setup.cycle_max == 100
    coefficients = setup.BL, setup.BQ, setup.CFL
    assert coefficients == pytest.approx((0.15, 1.5, 0.5))
    assert (setup.output.plot_dt, setup.output.plot_every, setup.output.tracer_dt) == pytest.approx(
        (0.025, 2, 0.01)
    )

    expected = [
        ("backer", "tantalum", -7.0, 3.0, 1.0),
        ("flyer_layer", "aluminum", -4.0, 4.0, 1.0),
        ("sample", "material_x", 0.0, 10.0, 0.0),
        ("window", "pmma", 10.0, 10.0, 0.0),
    ]
    for slab, (name, material, left, thickness, velocity) in zip(slabs, expected, strict=True):
        assert slab.name == name
        assert slab.material is materials[material]
        assert (slab.left_edge, slab.thickness, slab.velocity, slab.right_edge()) == pytest.approx(
            (left, thickness, velocity, left + thickness)
        )


def test_tracer_locations(problem):
    _, setup, slabs = problem
    assert setup.output.locations(slabs) == pytest.approx(
        {"pdv": 10.0, "impact": 0.0, "mid_sample": 5.0, "position": -6.0}
    )
    assert Slab.location(" aluminum : material_x ", slabs) == pytest.approx(0.0)
    assert Slab.location("PMMA@0.25", slabs) == pytest.approx(12.5)
    assert Slab.location("-2.5", slabs) == pytest.approx(-2.5)