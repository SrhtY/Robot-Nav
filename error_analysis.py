"""Gaussian marker localization error in the Stage 2 spherical target volume."""
from pathlib import Path
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import gammainc
from scipy.stats import binom
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from registration import ROBOT_MARKERS, mri_to_robot

OUT = Path(__file__).resolve().parent / "results"
CENTER = np.array([0., -55., 55.])
RADIUS = 30.
ORIGIN = ROBOT_MARKERS.mean(axis=0)
MARKERS = ROBOT_MARKERS - ORIGIN
INERTIA = np.eye(3) * np.sum(MARKERS**2) - MARKERS.T @ MARKERS
ANGLE_COV = np.linalg.inv(INERTIA)


def angular_grid(order):
    # Gauss-Legendre in cos(polar angle), uniform midpoint rule in azimuth.
    z, weights = np.polynomial.legendre.leggauss(order)
    az = (np.arange(2 * order) + 0.5) * np.pi / order
    radial = np.sqrt(1 - z[:, None]**2)
    directions = np.stack(np.broadcast_arrays(radial * np.cos(az), radial * np.sin(az),
                                               z[:, None]), axis=-1)
    return directions.reshape(-1, 3)**2, np.repeat(weights / (4 * order), 2 * order)


def linear_q95(point, grid):
    x, y, z = point - ORIGIN
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    eigen = np.linalg.eigvalsh(np.eye(3)/3 + cross @ ANGLE_COV @ cross.T)
    dirs, weights = grid
    scale2 = np.sum(dirs * eigen, axis=1)
    def residual(q):
        return np.dot(weights, gammainc(1.5, q*q / (2 * scale2))) - 0.95
    return brentq(residual, 0, 5*np.sqrt(eigen.max()))


def extrema():
    grid = angular_grid(16)
    feasible = {"type": "ineq", "fun": lambda v: 1 - v @ v}
    starts = [np.zeros(3), *np.eye(3), *(-np.eye(3))]
    targets = []
    for sign in (1, -1):
        fits = [minimize(lambda v: sign * linear_q95(CENTER + RADIUS*v, grid),
                         start, constraints=feasible, method="SLSQP",
                         options={"ftol": 1e-11, "maxiter": 150}) for start in starts]
        valid = [fit for fit in fits if fit.success and np.linalg.norm(fit.x) <= 1+1e-7]
        best = min(valid, key=lambda f: f.fun)
        point = CENTER + RADIUS * best.x
        assert abs(linear_q95(point, angular_grid(32)) - sign*best.fun) < 1e-4
        targets.append(point)
    return np.array(targets)


def errors(sigma, standard_noise, targets):
    observed = ROBOT_MARKERS + sigma * standard_noise
    centroids = observed.mean(axis=1)
    h = (observed - centroids[:, None]).transpose(0, 2, 1) @ MARKERS
    u, _, vt = np.linalg.svd(h)
    v = vt.transpose(0, 2, 1).copy()
    v[:, :, -1] *= np.linalg.det(v @ u.transpose(0, 2, 1))[:, None]
    r = v @ u.transpose(0, 2, 1)
    # MRI and robot coincide in truth. The noisy transform maps the MRI target
    # into an erroneous robot command, so the placement error is its displacement.
    predicted = np.einsum("nij,nkj->nki", r, targets[None] - centroids[:, None]) + ORIGIN
    exact = mri_to_robot(observed[0])
    np.testing.assert_allclose(predicted[0], targets @ exact[:3,:3].T + exact[:3,3], atol=1e-10)
    return np.linalg.norm(predicted - targets, axis=2)


def main():
    targets = extrema()
    slopes = [linear_q95(p, angular_grid(32)) for p in targets]
    print("Targets [best, worst] mm:\n", targets, "\nLinear q95 per unit sigma:", slopes)
    noise = np.random.default_rng(3306).standard_normal((20000, 3, 3))
    rows = []
    for sigma in np.linspace(0, 1.5, 31):
        e = errors(sigma, noise, targets)
        rows.append([sigma, *np.quantile(e, .95, axis=0), *(e <= 3).mean(axis=0)])
    data = np.array(rows)
    assert data[0,1:3].max() < 1e-10
    np.savetxt(OUT / "sweep.csv", data, delimiter=",", fmt="%.8f",
               header="sigma_mm,best_q95_mm,worst_q95_mm,best_coverage,worst_coverage", comments="")
    for j, name in enumerate(("best", "worst")):
        crossing = brentq(lambda s: np.quantile(errors(s, noise, targets)[:,j], .95)-3,
                          0, 1.5, xtol=.0001)
        print(f"{name} crossing: sigma={crossing:.5f} mm")
    validation = np.random.default_rng(3307).standard_normal((60000,3,3))
    ranks = binom.interval(.95, len(validation), .95)
    for sigma in sorted({.50, .55, np.floor(crossing*100)/100, round(crossing,3)}):
        e = errors(sigma, validation, targets)
        bounds = np.sort(e[:,1])[[int(ranks[0])-1, int(ranks[1])]]
        print(f"Independent sigma={sigma:.3f}: q95 {np.quantile(e,.95,axis=0)}, "
              f"coverage {(e<=3).mean(axis=0)}, worst q95 95% interval {bounds}")
    fig, ax = plt.subplots(figsize=(7,4.4), layout="constrained")
    for j, name in enumerate(("Best target", "Worst target"), 1):
        ax.plot(data[:,0],data[:,j],label=name)
    ax.axhline(3,ls="--",color="#666666",label="3 mm tolerance")
    ax.set(xlabel="Marker noise per coordinate, σ (mm)", ylabel="95th percentile of TRE (mm)",
           xlim=(0,1.5), ylim=(0,None))
    ax.legend()
    fig.savefig(OUT/"tre_sweep.png",dpi=180)


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
