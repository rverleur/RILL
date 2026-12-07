"""Inspect the saved aluminum midpoint velocity using the RILL history loader."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import matplotlib.pyplot as plt

from rill.history_loader import load_histories

if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[3]
    output_root = base_dir / "outputs/runs"
    runs = [
        "Convergence_Study_9_20261207T010152Z_pv5l1kbn",
        "Convergence_Study_18_20261207T010204Z_i6va83fy",
        "Convergence_Study_36_20261207T010218Z_afg6_eet",
        "Convergence_Study_72_20261207T012752Z__zdifho4",
    ]
    histories = load_histories(output_root)
    fig, ax = plt.subplots(figsize=(5, 3.2), dpi=500)
    axins = ax.inset_axes([0.55, 0.15, 0.4, 0.5])
    zones = [9, 18, 36, 72]
    for i, run_name in enumerate(runs):
        pdv = histories[run_name]["pdv"]
        vtime, velocity = pdv.series("velocity_km_s")
        if i == 3:
            ax.plot(vtime, velocity, "-.", label=f"{zones[i]} zones/mm")
            axins.plot(vtime, velocity, "-.")
        else:
            ax.plot(vtime, velocity, label=f"{zones[i]} zones/mm")
            axins.plot(vtime, velocity)
    fig.suptitle("RILL | Mesh Convergence PDV", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Time [$\mu$s]", fontsize=9)
    ax.set_ylabel(r"Velocity [km/s]", fontsize=9)
    ax.legend(fontsize=7, fancybox=False, facecolor="white", edgecolor="black", framealpha=1.0)
    ax.tick_params(labelsize=8)
    axins.set_xlim(1.9, 2.2)
    axins.set_ylim(-0.05, 1.65)
    axins.set_xticks([])
    axins.set_yticks([])
    ax.indicate_inset_zoom(axins, edgecolor="black")
    plt.tight_layout()
    plt.show()
