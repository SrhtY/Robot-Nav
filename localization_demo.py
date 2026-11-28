"""Compute independent pose predictions, localize all inputs and plot measured profiles."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation
from localization import label_markers, marker_kernel, model_profiles, refine
from registration import ROBOT_MARKERS, mri_to_robot

ROOT = Path(__file__).resolve().parent
PROSTATE_CENTER = np.array([0., -55., 55.])
PROSTATE_RADIUS = 30.
COLORS = ("#2f6db5", "#c0392b", "#27885b")


def poses():
    """Robot-to-MRI rotations for the four scans, about fixed scanner axes."""
    rx = Rotation.from_euler("x", 30, degrees=True)
    ry = Rotation.from_euler("y", 30, degrees=True)
    rz = Rotation.from_euler("z", 15, degrees=True)
    return [Rotation.identity(), rx, ry * rx, rz * rx]


def predictions():
    return [pose.apply(ROBOT_MARKERS) for pose in poses()]


def prostate_points(count=2000):
    """Prostate centre and evenly spread surface points, in robot coordinates.

    A registration error moves each target by an affine function of its position,
    so the largest error over the solid sphere lies on its surface.
    """
    k = np.arange(count) + 0.5
    polar = np.arccos(1 - 2 * k / count)
    azimuth = np.pi * (1 + 5**0.5) * k
    surface = np.column_stack((np.sin(polar) * np.cos(azimuth),
                               np.sin(polar) * np.sin(azimuth), np.cos(polar)))
    return np.vstack((PROSTATE_CENTER, PROSTATE_CENTER + PROSTATE_RADIUS * surface))


def targeting_check(measured, pose):
    """Register the localized markers and return pose and targeting errors.

    The robot holds pose, so a robot point p lies at pose(p) in MRI. A perfect
    registration maps pose(p) back to p. Returns the residual rotation in degrees and
    the target error at the prostate centre and worst over the prostate, in mm.
    """
    frame = mri_to_robot(measured)
    rotation_error = np.degrees((Rotation.from_matrix(frame[:3, :3]) * pose).magnitude())
    targets = prostate_points()
    commanded = pose.apply(targets) @ frame[:3, :3].T + frame[:3, 3]
    errors = np.linalg.norm(commanded - targets, axis=1)
    return rotation_error, errors[0], errors.max()


def plot_profiles(panels, row, position, signals, fit, truth):
    model = model_profiles(position, *fit[:3])
    for axis, ax in enumerate(panels[row]):
        ax.plot(position, signals[:, axis], lw=0.9, color="#355971", label="Measured")
        ax.plot(position, model[:, axis], lw=1.1, ls="--", color="#bb591d", label="Model fit")
        for marker, color in enumerate(COLORS):
            ax.plot([fit.points[marker, axis]] * 2, [1.03, 1.13], color=color, lw=2,
                    label=f"M{marker + 1} localized")
            ax.plot(truth[marker, axis], 1.16, "v", color=color, ms=4, mec="none")
        if row == 0:
            ax.set_title("XYZ"[axis] + " projection")
        if axis == 0:
            ax.set_ylabel(f"Case {row + 1}")


def plot_blends(cases, path):
    """Zoom on each blended peak the fit separated and draw every marker's share."""
    panels = [(name, position, signals, fit, truth, axis, ids)
              for name, position, signals, fit, truth in cases
              for axis, ids in fit.split]
    columns = min(len(panels), 2)
    rows = -(-len(panels) // columns)
    fig, axes = plt.subplots(rows, columns, figsize=(6 * columns, 3.6 * rows),
                             layout="constrained", squeeze=False)
    for ax, (name, position, signals, fit, truth, axis, ids) in zip(axes.flat, panels):
        middle = fit.points[list(ids), axis].mean()
        window = np.abs(position - middle) <= 9
        samples = position[window]
        ax.plot(samples, signals[window, axis], "o", color="#355971", ms=4,
                label="Measured samples")
        model = model_profiles(position, *fit[:3])[:, axis]
        ax.step(samples, model[window], where="mid", color="#bb591d", lw=1.6,
                label="Model total")
        for marker in ids:
            share = fit.baselines[axis] + fit.amplitudes[marker] * marker_kernel(
                samples, fit.points[marker, axis])
            ax.step(samples, share, where="mid", color=COLORS[marker], lw=1, alpha=.8)
            ax.axvline(fit.points[marker, axis], color=COLORS[marker], lw=1.5,
                       label=f"M{marker + 1} localized")
            ax.axvline(truth[marker, axis], color=COLORS[marker], lw=1, ls=":",
                       label=f"M{marker + 1} predicted")
        ax.set(title=f"{name} | {'XYZ'[axis]} peak shared by "
                     + " and ".join(f"M{m + 1}" for m in ids),
               xlabel="Position (mm)", ylabel="Normalized signal")
        ax.legend(fontsize=7, loc="upper right")
    for ax in list(axes.flat)[len(panels):]:
        ax.axis("off")
    fig.suptitle("Blended peaks separated by the joint fit (solid: localized, dotted: predicted)")
    fig.savefig(path, dpi=160)


def main():
    truth = predictions()
    files = sorted((ROOT / "reference").glob("Case-*.csv"))
    if len(files) != 4:
        raise ValueError("Expected four case files.")
    fig, panels = plt.subplots(4, 3, figsize=(12, 8.5), sharex=True, sharey=True,
                               layout="constrained")
    cases = []
    with (ROOT / "results" / "marker_errors.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["case", "marker", "pred_x", "pred_y", "pred_z",
                         "obs_x", "obs_y", "obs_z", "error_mm"])
        for i, file in enumerate(files):
            data = np.genfromtxt(file, delimiter=",", names=True)
            pos = data["position_mm"]
            signals = np.column_stack([data[name] for name in "XYZ"])
            labeled, centers, scores = label_markers(pos, signals)
            fit = refine(pos, signals, labeled)
            measured = fit.points
            errors = np.linalg.norm(measured - truth[i], axis=1)
            comparisons = [np.sqrt(np.mean(np.sum((measured - target)**2, axis=1)))
                           for target in truth]
            rotation, center_error, worst_error = targeting_check(measured, poses()[i])
            separated = [f"{'XYZ'[axis]}:" + "+".join(f"M{m + 1}" for m in ids)
                         for axis, ids in fit.split]
            print(file.name, "counts", [len(c) for c in centers],
                  "geometry best/runner-up", np.round(scores[:2], 3),
                  "separated", separated or "none",
                  "pose RMS", np.round(comparisons, 3), "errors", np.round(errors, 3))
            print(f"    registered pose: rotation error {rotation:.2f} deg, "
                  f"targeting error {center_error:.2f} mm at prostate centre, "
                  f"{worst_error:.2f} mm worst over prostate")
            assert np.argmin(comparisons) == i
            for j in range(3):
                writer.writerow([file.name, f"M{j+1}", *truth[i][j], *measured[j], errors[j]])
            plot_profiles(panels, i, pos, signals, fit, truth[i])
            cases.append((f"Case {i + 1}", pos, signals, fit, truth[i]))
    for ax in panels[-1]:
        ax.set_xlabel("Position (mm)")
    panels[0, 0].set_ylim(-0.05, 1.22)
    handles, labels = panels[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=5, fontsize=8)
    fig.suptitle("Normalized MRI signal, joint model fit, localized markers "
                 "(bars) and predicted positions (triangles)")
    fig.savefig(ROOT / "results" / "profiles.png", dpi=160)
    plot_blends(cases, ROOT / "results" / "blended_peaks.png")


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
