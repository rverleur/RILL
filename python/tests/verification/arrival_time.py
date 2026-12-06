import matplotlib.pyplot as plt

# Draw a t-x diagram for the slowest speed collision based on boundary-boundary
# solution
fig, ax = plt.subplots(figsize=(5, 3.5), dpi=500)
u_0 = 1.0
u_p = 0.72275372441621
U_al = -5.6715100092823
U_x = 3.7800617861029
u_al_lab = U_al + u_0
t_end = 2.75
t_start = -1.0
t_ta = 0.705280
t_pmma = 2.64546
ax.plot([-7 + t_start * u_0, -7 + t_ta * u_0], [t_start, t_ta], "k--")
ax.plot([-4 + t_start * u_0, -4 + t_ta * u_0], [t_start, t_ta], "k--")
ax.plot([t_start * u_0, 0], [t_start, 0], "k--")
ax.plot([0, 0], [t_start, 0], "k--")
ax.plot([10, 10], [t_start, t_pmma], "k--")
ax.plot([20, 20], [t_start, t_pmma], "k--")
ax.plot([0, t_pmma * u_p], [0, t_pmma], "k--")
ax.plot([0, t_ta * u_al_lab], [0, t_ta], "k-")
ax.plot([0, t_pmma * U_x], [0, t_pmma], "k-")
ax.set_xlabel("Position, x, [mm]")
ax.set_ylabel(r"Time, t, [$\mu$s]")
plt.tight_layout()
ax.fill(
    [-7 + t_start * u_0, -7 + t_ta * u_0, -4 + t_ta * u_0, -4 + t_start * u_0],
    [t_start, t_ta, t_ta, t_start],
    facecolor=[0.7, 0.7, 1],
)
ax.fill(
    [-4 + t_start * u_0, -4 + t_ta * u_0, u_p * t_ta, 0, t_start * u_0],
    [t_start, t_ta, t_ta, 0, t_start],
    facecolor=[1, 0.7, 0.7],
)
ax.fill(
    [0, 0, u_p * t_pmma, 10, 10], [t_start, 0, t_pmma, t_pmma, t_start], facecolor=[0.7, 1, 0.7]
)
ax.fill([10, 10, 20, 20], [t_start, t_pmma, t_pmma, t_start], facecolor=[0.7, 0.7, 0.7])
ax.text(-3.8, 1.3, "?", size=30, color=[0, 0, 0, 0.5])
ax.text(-6.8, -0.85, "Tantalum", size=10, color=[0, 0, 0.75], rotation=79)
ax.text(-3.4, -0.85, "Aluminum", size=10, color=[0.75, 0, 0], rotation=79)
ax.text(2.5, -0.4, "Material-X", size=10, color=[0, 0.5, 0])
ax.text(13.5, -0.4, "PMMA", size=10, color=[0, 0, 0])
ax.text(5, 1.5, r"$U_{X}$", bbox={"facecolor": [0.7, 1, 0.7, 0.8], "edgecolor": [0, 0, 0, 0]})
ax.text(-2.5, 0.4, r"$U_{Al}$", bbox={"facecolor": [1, 0.7, 0.7, 0.8], "edgecolor": [0, 0, 0, 0]})
ax.set_xlim([-7, 20])
ax.set_ylim([-1, t_pmma])
plt.show()
