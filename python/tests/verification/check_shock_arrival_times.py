"""Inspect the saved aluminum midpoint velocity using the RILL history loader."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


from rill.history_loader import load_histories


def find_shock_arrival_time(histories, run_name, tracer, t_before, t_after):
    history = histories[run_name][tracer]
    time, velocity = history.series("velocity_km_s")

    ta_shock_val = np.interp(t_after, time, velocity)
    ta_start_val = np.interp(t_before, time, velocity)
    ta_mid_val = 1 / 2 * (ta_shock_val + ta_start_val)

    arrival_time = first_crossing(time, velocity, ta_mid_val)
    return arrival_time


def first_crossing(x, y, threshold=0.0):
    y_shifted = y - threshold

    crossings = np.where(np.diff(np.signbit(y_shifted)))[0]

    if len(crossings) == 0:
        return None  # No crossing found

    idx = crossings[0]

    # Linear interpolation between idx and idx + 1
    x0, x1 = x[idx], x[idx + 1]
    y0, y1 = y_shifted[idx], y_shifted[idx + 1]

    # Avoid division by zero if y0 == y1
    if y1 == y0:
        return x0

    return x0 - y0 * (x1 - x0) / (y1 - y0)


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
    print("Tantalum\t|\tPMMA")
    for run_name in runs:
        histories = load_histories(output_root)
        arrival_time_ta = find_shock_arrival_time(histories, run_name, "ta_al", 0, 1.25)
        arrival_time_pmma = find_shock_arrival_time(histories, run_name, "pdv", 0, 3)
        print(f"{arrival_time_ta:.6f}\t|\t{arrival_time_pmma:.6f}")
