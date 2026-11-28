"""Compute independent pose predictions, localize all inputs and plot measured profiles."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation
from localization import localize
from registration import ROBOT_MARKERS

ROOT = Path(__file__).resolve().parent


def predictions():
    rx = Rotation.from_euler("x", 30, degrees=True)
    ry = Rotation.from_euler("y", 30, degrees=True)
    rz = Rotation.from_euler("z", 15, degrees=True)
    return [pose.apply(ROBOT_MARKERS) for pose in (Rotation.identity(), rx, ry * rx, rz * rx)]


def main():
    truth = predictions()
    files = sorted((ROOT / "reference").glob("Case-*.csv"))
    if len(files) != 4:
        raise ValueError("Expected four case files.")
    fig, panels = plt.subplots(4, 3, figsize=(12, 8), sharex=True, sharey=True,
                               layout="constrained")
    with (ROOT / "results" / "marker_errors.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["case", "marker", "pred_x", "pred_y", "pred_z",
                         "obs_x", "obs_y", "obs_z", "error_mm"])
        for i, file in enumerate(files):
            data = np.genfromtxt(file, delimiter=",", names=True)
            pos = data["position_mm"]
            signals = np.column_stack([data[name] for name in "XYZ"])
            measured, centers, scores = localize(pos, signals)
            errors = np.linalg.norm(measured - truth[i], axis=1)
            comparisons = [np.sqrt(np.mean(np.sum((measured - target)**2, axis=1)))
                           for target in truth]
            print(file.name, "counts", [len(c) for c in centers],
                  "geometry best/runner-up", np.round(scores[:2], 3),
                  "pose RMS", np.round(comparisons, 3), "errors", np.round(errors, 3))
            assert np.argmin(comparisons) == i
            for j in range(3):
                writer.writerow([file.name, f"M{j+1}", *truth[i][j], *measured[j], errors[j]])
            for j, ax in enumerate(panels[i]):
                ax.plot(pos, signals[:, j], lw=1, color="#355971")
                for peak in centers[j]:
                    ax.axvline(peak, color="#bb591d", ls=":", lw=1.4)
                if i == 0:
                    ax.set_title("XYZ"[j] + " projection")
                if j == 0:
                    ax.set_ylabel(f"Case {i+1}")
                if i == 3:
                    ax.set_xlabel("Position (mm)")
    fig.suptitle("Normalized MRI signal and detected peak centres (dotted)")
    fig.savefig(ROOT / "results" / "profiles.png", dpi=160)


if __name__ == "__main__":
    main()

# Author: Serhat Yaylacam
