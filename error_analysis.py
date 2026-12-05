"""Simulate targeting error caused by MRI marker localization noise."""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from registration import ROBOT_MARKERS, mri_to_robot


OUT = Path(__file__).resolve().parent / "results"

CENTER = np.array([0.0, -55.0, 55.0])
RADIUS = 30.0

MAX_TRE = 3.0
PERCENTILE = 95

def errors(sigma, standard_noise, targets):
    """Calculate targeting errors for noisy marker observations."""

    targets = np.asarray(targets, dtype=float)

    num_trials = len(standard_noise)
    num_targets = len(targets)

    tre = np.empty((num_trials, num_targets))

    for i in range(num_trials):

        # Add Gaussian localization noise to the true markers
        observed = ROBOT_MARKERS + sigma * standard_noise[i]

        # Estimate the MRI-to-robot transformation
        transform = mri_to_robot(observed)

        rotation = transform[:3, :3]
        translation = transform[:3, 3]

        # Calculate erroneous target positions
        predicted = targets @ rotation.T + translation

        # Calculate targeting error at each target
        tre[i] = np.linalg.norm(predicted - targets, axis=1)

    return tre

def workspace_points(spacing=5.0):
    """Generate candidate targets inside the spherical workspace."""

    offsets = np.arange(-RADIUS, RADIUS + spacing, spacing)

    points = []

    for x in offsets:
        for y in offsets:
            for z in offsets:

                offset = np.array([x, y, z])

                if np.linalg.norm(offset) <= RADIUS:
                    points.append(CENTER + offset)

    return np.array(points)

def nearby_points(target, spacing=1.0, extent=5.0):
    """Generate nearby candidate targets inside the workspace."""

    offsets = np.arange(-extent, extent + spacing, spacing)

    points = []

    for x in offsets:
        for y in offsets:
            for z in offsets:

                point = target + np.array([x, y, z])

                if np.linalg.norm(point - CENTER) <= RADIUS:
                    points.append(point)

    return np.array(points)

def extrema():
    """Estimate the best and worst targets in the workspace."""

    rng = np.random.default_rng(3306)
    noise = rng.standard_normal((2000, 3, 3))

    # Initial search across the entire workspace
    candidates = workspace_points()

    tre = errors(0.5, noise, candidates)
    q95 = np.percentile(tre, PERCENTILE, axis=0)

    best = candidates[np.argmin(q95)]
    worst = candidates[np.argmax(q95)]

    # Refine the search around the initial best target
    candidates = nearby_points(best)

    tre = errors(0.5, noise, candidates)
    q95 = np.percentile(tre, PERCENTILE, axis=0)

    best = candidates[np.argmin(q95)]

    # Refine the search around the initial worst target
    candidates = nearby_points(worst)

    tre = errors(0.5, noise, candidates)
    q95 = np.percentile(tre, PERCENTILE, axis=0)

    worst = candidates[np.argmax(q95)]

    return np.array([best, worst])

def noise_sweep(targets):
    """Calculate TRE percentiles and coverage at increasing noise levels."""

    sigmas = np.linspace(0, 1.5, 31)

    rng = np.random.default_rng(3307)
    noise = rng.standard_normal((10000, 3, 3))

    q95 = np.empty((len(sigmas), len(targets)))
    coverage = np.empty((len(sigmas), len(targets)))

    for i, sigma in enumerate(sigmas):

        tre = errors(sigma, noise, targets)

        q95[i] = np.percentile(tre, PERCENTILE, axis=0)
        coverage[i] = (tre <= MAX_TRE).mean(axis=0)

    return sigmas, q95, coverage

def permissible_mle(sigmas, q95):
    """Estimate the noise level where the 95th-percentile TRE reaches 3 mm."""

    for i in range(1, len(sigmas)):

        if q95[i - 1] <= MAX_TRE <= q95[i]:

            return np.interp(
                MAX_TRE,
                q95[i - 1:i + 1],
                sigmas[i - 1:i + 1]
            )

    raise ValueError("TRE threshold not reached within the noise sweep.")

def validate_thresholds(targets, best_mle, worst_mle):
    """Validate estimated thresholds using independent noise samples."""

    rng = np.random.default_rng(3308)
    noise = rng.standard_normal((20000, 3, 3))

    print("\nIndependent validation:")

    for sigma in [0.40, 0.44, worst_mle, best_mle]:

        tre = errors(sigma, noise, targets)

        q95 = np.percentile(tre, PERCENTILE, axis=0)
        coverage = (tre <= MAX_TRE).mean(axis=0)

        print(f"\nSigma: {sigma:.4f} mm")
        print(f"Best target q95: {q95[0]:.4f} mm")
        print(f"Worst target q95: {q95[1]:.4f} mm")
        print(f"Best target coverage: {coverage[0]:.2%}")
        print(f"Worst target coverage: {coverage[1]:.2%}")

def plot_results(sigmas, q95, best_mle, worst_mle):
    """Plot targeting error against marker localization noise."""

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(sigmas, q95[:, 0], label="Best target")
    ax.plot(sigmas, q95[:, 1], label="Worst target")

    ax.axhline(
        MAX_TRE,
        color="gray",
        linestyle="--",
        label="Maximum permissible TRE"
    )

    ax.scatter(
        [best_mle, worst_mle],
        [MAX_TRE, MAX_TRE],
        color="black",
        zorder=5
    )

    ax.annotate(
        f"{best_mle:.3f} mm",
        (best_mle, MAX_TRE),
        xytext=(10, -20),
        textcoords="offset points"
    )

    ax.annotate(
        f"{worst_mle:.3f} mm",
        (worst_mle, MAX_TRE),
        xytext=(-65, 10),
        textcoords="offset points"
    )

    ax.set_xlabel("Marker noise per coordinate, σ (mm)")
    ax.set_ylabel("95th-percentile TRE (mm)")
    ax.set_title("Effect of Marker Localization Error on Targeting")

    ax.set_xlim(0, sigmas[-1])
    ax.set_ylim(bottom=0)

    ax.grid(alpha=0.2)
    ax.legend()

    fig.tight_layout()
    fig.savefig(OUT / "tre_sweep.png", dpi=180)
    plt.close(fig)

def main():
    OUT.mkdir(parents=True, exist_ok=True)

    targets = extrema()

    print("Best target:", targets[0])
    print("Worst target:", targets[1])

    sigmas, q95, coverage = noise_sweep(targets)

    best_mle = permissible_mle(sigmas, q95[:, 0])
    worst_mle = permissible_mle(sigmas, q95[:, 1])

    # Save simulation results
    data = np.column_stack((sigmas, q95, coverage))

    np.savetxt(
        OUT / "sweep.csv",
        data,
        delimiter=",",
        fmt="%.8f",
        header=(
            "sigma_mm,best_q95_mm,worst_q95_mm,"
            "best_coverage,worst_coverage"
        ),
        comments=""
    )

    # Generate the TRE figure
    plot_results(sigmas, q95, best_mle, worst_mle)

    # Summarize results
    print(f"Best target maximum sigma: {best_mle:.4f} mm")
    print(f"Worst target maximum sigma: {worst_mle:.4f} mm")

    limit = min(best_mle, worst_mle)

    print(f"Estimated workspace sigma limit: {limit:.4f} mm")
    print(f"Equivalent 3D RMS MLE: {np.sqrt(3) * limit:.4f} mm")

    print("Results saved to results/sweep.csv")
    print("Figure saved to results/tre_sweep.png")
    validate_thresholds(targets, best_mle, worst_mle)

if __name__ == "__main__":
    main()


# Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal