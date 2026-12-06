import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import fsolve

# Define the equation for the riemann line


def rayleigh_line(v, rho_0, D):
    v_0 = 1 / rho_0
    P = rho_0**2 * D**2 * (v_0 - v)
    return P


# Define the equation for the reactants hugoniot


def emperical_hugoniot(v, rho_0, c_0, s_1, s_2):
    v_0 = 1 / rho_0
    eta = 1 - v / v_0
    U_s = 2 * c_0 / ((1 - s_1 * eta) + np.sqrt((1 - s_1 * eta) ** 2 - 4 * s_2 * eta**2))
    u_p = eta * U_s
    P = u_p**2 / (v_0 - v)
    return P


def linear_hugoniot(v, rho_0, c_0, s_1, s_2):
    v_0 = 1 / rho_0
    eta = 1 - v / v_0
    U_s = c_0 / (1 - s_1 * eta)
    u_p = eta * U_s
    P = u_p**2 / (v_0 - v)
    return P


def products_hugoniot(v, gamma, Q, rho_0):
    v_0 = 1 / rho_0
    P = 2 * (gamma - 1) * Q / (v * (gamma + 1) - v_0 * (gamma - 1))
    return P


if __name__ == "__main__":
    rho_0 = 1.60
    v_0 = 1 / rho_0
    c_0 = 2.50
    s_1 = 1.80
    s_2 = -0.10
    gamma = 2 * s_1 - 1
    Q = 4.8828
    D = np.sqrt(2 * (gamma**2 - 1) * Q)

    def eqn(v):
        return rayleigh_line(v, rho_0, D) - emperical_hugoniot(v, rho_0, c_0, s_1, s_2)

    [v_znd] = fsolve(eqn, np.array([0.4]))
    p_znd = emperical_hugoniot(v_znd, rho_0, c_0, s_1, s_2)
    print(f"The ZND Point is: ({v_znd / v_0:.6f}, {p_znd:.6f})")

    def eqn2(v):
        return rayleigh_line(v, rho_0, D) - products_hugoniot(v, gamma, Q, rho_0)

    v_cj = fsolve(eqn2, np.array([0.4]))[0]
    p_cj = products_hugoniot(v_cj, gamma, Q, rho_0)
    print(f"The CJ Point is: ({v_cj / v_0:.6f}, {p_cj:.6f})")

    fig, ax = plt.subplots(figsize=(5, 3.5), dpi=500)
    x = np.linspace(0, v_0 * 1.3, 1000)
    ax.plot(x / v_0, emperical_hugoniot(x, rho_0, c_0, s_1, s_2), "-k", label="Reactants Hugoniot")
    ax.plot(x / v_0, linear_hugoniot(x, rho_0, c_0, s_1, s_2), "-r ", label="Linear Hugoniot")
    ax.plot(x / v_0, rayleigh_line(x, rho_0, D), "--k", label="Rayleigh Line")
    ax.plot(x / v_0, products_hugoniot(x, gamma, Q, rho_0), "-.k", label="Products Hugoniot")

    ax.plot(v_znd / v_0, p_znd, "ok", label="ZND State")
    ax.plot(v_cj / v_0, p_cj, "ok", marker="s", label="CJ State")
    ax.legend(fontsize=10, fancybox=False, framealpha=1.0, facecolor="white", edgecolor="k")
    ax.set_xlabel(r"$\upsilon_r = \frac{\upsilon}{\upsilon_0}$ [-]")
    ax.set_ylabel(r"Pressure, P [GPa]")
    ax.set_xlim(0.5, 1.3)
    ax.set_ylim(0, 50)
    plt.tight_layout()
    plt.show()
