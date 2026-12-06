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


def test_legacy_spacing_and_defaults(materials):
    schema, setup, slabs = load_input_deck(PROBLEMS / "legacy_input_deck.toml", materials)

    assert schema == 1
    assert (setup.dx, setup.resolution) == pytest.approx((0.5, 2.0))
    coefficients = setup.BL, setup.BQ, setup.CFL
    assert coefficients == pytest.approx((0.1, 2.0, 0.6))
    assert setup.output == OutputSetup()
    assert len(slabs) == 1
    assert slabs[0].material is materials["aluminum"]
    assert (slabs[0].left_edge, slabs[0].right_edge()) == pytest.approx((2.0, 3.0))


def test_tracer_locations(problem):
    _, setup, slabs = problem
    assert setup.output.locations(slabs) == pytest.approx(
        {"pdv": 10.0, "impact": 0.0, "mid_sample": 5.0, "position": -6.0}
    )
    assert Slab.location(" aluminum : material_x ", slabs) == pytest.approx(0.0)
    assert Slab.location("PMMA@0.25", slabs) == pytest.approx(12.5)
    assert Slab.location("-2.5", slabs) == pytest.approx(-2.5)


@pytest.mark.parametrize(
    "dt, every, expected",
    [
        (0, 0, [0, 1, 2, 3, 4, 5]),
        (0.1, 0, [0, 2, 4, 5]),
        (0, 3, [0, 3, 5]),
        (0.1, 3, [0, 2, 3, 4, 5]),
        (1.0, 0, [0, 5]),
    ],
    ids=["all", "time", "cycles", "combined", "endpoints"],
)
def test_output_sampling_on_adaptive_times(dt, every, expected):
    times = np.array([0.0, 0.04, 0.11, 0.16, 0.22, 0.31])
    np.testing.assert_array_equal(OutputSetup.indices(times, dt, every), expected)


@pytest.mark.parametrize("times, expected", [([], []), ([2.0], [0])])
def test_output_sampling_short_history(times, expected):
    np.testing.assert_array_equal(OutputSetup.indices(times, dt=0.1, every=3), expected)
