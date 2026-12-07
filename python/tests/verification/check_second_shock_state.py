"""Inspect the saved aluminum midpoint velocity using the RILL history loader."""

import sys
from pathlib import Path

import numpy as np

from rill.material_library import load_material_library

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


from rill.history_loader import load_histories


def get_matx_shock_state(output_root, runs, mat_x):
    states = []
    for i, run_name in enumerate(runs):
        histories = load_histories(output_root)
        mid_x = histories[run_name]["mid_x"]
        vtime, velocity = mid_x.series("velocity_km_s")
        # Pressure
        state_time, lpressure = mid_x.series("pressure_GPa", side="left")
        _, rpressure = mid_x.series("pressure_GPa", side="right")
        pressure = 1 / 2 * (lpressure + rpressure)
        # Density
        _, ldensity = mid_x.series("density_g_cm3", side="left")
        _, rdensity = mid_x.series("density_g_cm3", side="right")
        density = 1 / 2 * (ldensity + rdensity)
        # Energy
        _, lenergy = mid_x.series("energy_MJ_kg", side="left")
        _, renergy = mid_x.series("energy_MJ_kg", side="right")
        # Sound Speed
        _, lsound_speed = mid_x.series("sound_speed_km_s", side="left")
        _, rsound_speed = mid_x.series("sound_speed_km_s", side="right")
        t_sample = 2.375
        p_sample = np.interp(t_sample, state_time, pressure)
        rho_sample = np.interp(t_sample, state_time, density)
        v_sample = np.interp(t_sample, vtime, velocity)
        eta_sample = 1 - mat_x.rho_0 / rho_sample
        p_h, v_h = get_matx_hugoniot(eta_sample, mat_x)
        err_v = (v_h - v_sample) / v_sample * 100
        err_p = (p_h - p_sample) / p_sample * 100
        states.append([1.00 + 0.25 * i, eta_sample, v_h, p_h, v_sample, p_sample, err_v, err_p])
    return states


def get_matx_hugoniot(eta, mat_x):
    c_0 = mat_x.c_0
    s_1 = mat_x.s_1
    s_2 = mat_x.s_2
    v_0 = mat_x.v_0
    U_s = 2 * c_0 / ((1 - s_1 * eta) + np.sqrt((1 - s_1 * eta) ** 2 - 4 * s_2 * eta**2))
    u_p = eta * U_s
    p_h = u_p**2 / (v_0 * eta)
    return p_h, u_p


def print_table(state):
    print("\nRILL | Second Shock Comparison")
    print(
        f"{'Flyer':>12} | {'Compression':^12} |{'Principal Hugoniot':^25} | {'RILL':^25} | {'Error (%)':^23}"
    )
    header = (
        f"{'u_fly (km/s)':>12} | {'n':^12} |{'u_p (km/s)':>12} {'P (GPa)':>12} | "
        f"{'u_p (km/s)':>12} {'P (GPa)':>12} | {'u_p':>11} {'P':>11}"
    )
    print(header)
    print("-" * len(header))
    for flyer, eta, hug_u, hug_p, rill_u, rill_p, error_u, error_p in state:
        print(
            f"{flyer:12.2f} & {eta:12.6g} &{hug_u:11.6g} & {hug_p:11.6g} & {rill_u:11.6f} & {rill_p:11.6g} & {error_u:+10.4f} & {error_p:+10.4f} \\\\"
        )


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
    material_library = base_dir / "data/inputs/material_library.json"
    materials = load_material_library(material_library)
    mat_x = materials["material_x"]
    states = get_matx_shock_state(output_root, runs, mat_x)
    print_table(states)
