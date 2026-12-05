"""Generate the motion sequence, export MRI observations and validate calibration."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from calibration import PITCH, calibrate
from registration import ROBOT_MARKERS

OUT = Path(__file__).resolve().parent / "results"


def simulate(angle, coefficient):
    """Generate simulated MRI marker observations during needle insertion."""

    alpha = np.deg2rad(angle)

    # Central insertion direction and perpendicular bending directions
    axis = np.array([0, -np.sin(alpha), np.cos(alpha)])
    side = np.array([1, 0, 0])
    other = np.cross(axis, side)

    # Calibration motion sequence
    configurations = [
        (0, 0),
        (10, 0),
        (10, 20),
        (10, -20)
    ]

    depths = np.arange(0, 60.01, PITCH / 4)

    settings = []
    observations = []

    for translation, roll in configurations:

        # Rotation of the robot about its central z-axis
        theta = np.deg2rad(roll)
        c = np.cos(theta)
        s = np.sin(theta)

        rotation = np.array([
            [c, -s, 0],
            [s,  c, 0],
            [0,  0, 1]
        ])

        offset = np.array([0, 0, translation])

        for depth in depths:

            # Calculate needle spin and lateral deflection
            phase = 2 * np.pi * depth / PITCH
            deflection = coefficient * depth**2

            bend_direction = (
                np.cos(phase) * side
                + np.sin(phase) * other
            )

            # Needle tip position in robot coordinates
            tip = depth * axis + deflection * bend_direction

            # Combine the three fixed markers and the needle tip
            points = np.vstack((ROBOT_MARKERS, tip))

            # Transform all four markers into MRI coordinates
            mri_points = points @ rotation.T + offset

            settings.append((translation, roll, depth))
            observations.append(mri_points)

    return np.array(settings), np.array(observations)



def main():
    settings, markers = simulate(45, 0.001)
    depth = settings[:, 2]
    headers = [f"M{i}_{a}_mm" for i in range(1, 5) for a in "xyz"]
    with (OUT / "observations.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["translation_mm", "roll_deg", "depth_mm", *headers])
        writer.writerows(np.column_stack((settings, markers.reshape(len(depth), 12))))
    axis, lateral, coefficient = calibrate(depth, markers)
    angle = np.rad2deg(np.arccos(np.clip(axis[2], -1, 1)))
    expected = 0.001 * depth**2
    np.testing.assert_allclose(lateral, expected, rtol=0, atol=1e-10)
    np.testing.assert_allclose([angle, coefficient], [45, 0.001], rtol=0, atol=1e-10)
    # Change both unknowns to detect an estimator that simply returns nominal values.
    alternate, other_markers = simulate(37, 0.0007)
    other_axis, _, other_k = calibrate(alternate[:, 2], other_markers)
    np.testing.assert_allclose([np.rad2deg(np.arccos(other_axis[2])), other_k],
                               [37, 0.0007], rtol=0, atol=1e-10)
    print(f"{len(depth)} observations; angle {angle:.8f} deg; coefficient {coefficient:.10f} /mm")
    print(f"Mean deflection at 50 mm: {lateral[depth == 50].mean():.8f} mm")
    print(f"Maximum absolute deflection error: {np.max(abs(lateral - expected)):.3g} mm")
    print("Alternate angle and coefficient check passed.")
    fig, ax = plt.subplots(figsize=(7, 4.3), layout="constrained")
    grid = np.linspace(0, 60, 241)
    ax.plot(grid, 0.001 * grid**2, color="#203451", label="Prescribed curve")
    ax.scatter(depth, lateral, facecolors="none", edgecolors="#ba5128", s=23,
               label="Recovered from MRI markers")
    ax.annotate("50 mm insertion, 2.5 mm deflection", (50, 2.5), (12, 3.0),
                arrowprops={"arrowstyle": "->"})
    ax.set(xlabel="Insertion depth (mm)", ylabel="Lateral deflection (mm)",
           title="Needle deflection during insertion")
    ax.legend(loc="upper left")
    fig.savefig(OUT / "deflection.png", dpi=180)


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal
