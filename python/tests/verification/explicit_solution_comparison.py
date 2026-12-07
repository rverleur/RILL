"""Compare the initial Al/Material-X impact with the supplied impedance match."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np

from rill.history_loader import load_histories


def print_table(rows):
    print("\nRILL | Boundary-Boundary Interaction")
    print(f"{'Flyer':>12} | {'Hand calculation':^25} | {'RILL':^25} | {'Error (%)':^23}")
    header = (
        f"{'u_fly (km/s)':>12} | {'u_p (km/s)':>12} {'P (GPa)':>12} | "
        f"{'u_p (km/s)':>12} {'P (GPa)':>12} | {'u_p':>11} {'P':>11}"
    )
    print(header)
    print("-" * len(header))
    for flyer, hand_u, hand_p, rill_u, rill_p, error_u, error_p in rows:
        print(
            f"{flyer:12.2f} & {hand_u:.6g} & {hand_p:.6g} & {rill_u:12.6f} & {rill_p:.6g} & {error_u:+.4f} & {error_p:+.4f} \\\\"
        )


def compare_impacts(reference_states, output_root, runs, sample_delay):
    rows = []
    for i, run_name in enumerate(runs):
        flyer_velocity, hand_u, hand_p = reference_states[i]
        histories = load_histories(output_root)
        values = histories[run_name]["impact"]
        vtime, velocity = values.series("velocity_km_s")
        lptime, lpressure = values.series("pressure_GPa", side="left")
        rptime, rpressure = values.series("pressure_GPa", side="right")
        rill_u = np.interp(sample_delay, vtime, velocity)
        pl = np.interp(sample_delay, lptime, lpressure)
        pr = np.interp(sample_delay, rptime, rpressure)
        rill_p = 1 / 2 * (pl + pr)

        error_u = 100 * (rill_u - hand_u) / hand_u
        error_p = 100 * (rill_p - hand_p) / hand_p
        rows.append((flyer_velocity, hand_u, hand_p, rill_u, rill_p, error_u, error_p))
    print_table(rows)


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[3]
    output_root = base_dir / "outputs/runs"
    runs = [
        "double_shock_1p00_20261206T220651Z_lxdocrj6",
        "double_shock_1p25_20261206T220633Z_h0nyfnae",
        "double_shock_1p50_20261206T220615Z_su6s32yr",
        "double_shock_1p75_20261206T220600Z_8l80gjzr",
        "double_shock_2p00_20261206T220543Z_ztfmvucv",
    ]
    reference_states = [
        (1.00, 0.722754, 4.37129),
        (1.25, 0.889655, 5.79303),
        (1.50, 1.05299, 7.33057),
        (1.75, 1.21338, 8.97934),
        (2.00, 1.37129, 10.7358),
    ]
    sample_delay = 0.4
compare_impacts(reference_states, output_root, runs, sample_delay)
