"""Draw the robot frame, fixed markers, needle and workspace geometry to scale."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Rectangle
import numpy as np
from kinematics import CENTER_RADIUS, PROSTATE_RADIUS, workspace_limits
from registration import ROBOT_MARKERS

OUT = Path(__file__).resolve().parent / "results"
SHAFT_RADIUS, WALL = 15, 10
CENTER_Z = 55
INK, SHAFT, TISSUE, NEEDLE, MARKER = "#24334a", "#c9d3df", "#e7c9a9", "#cf5427", "#2f6db5"


def axes_arrows(ax, origin, right, up, labels, size=22):
    for direction, label in zip((right, up), labels):
        end = np.add(origin, np.multiply(direction, size))
        ax.annotate("", end, origin, arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.4})
        ax.text(*(end + np.multiply(direction, 5)), label, color=INK, ha="center",
                va="center", fontsize=10, weight="bold")


def side_view(ax):
    """Section through the yz plane, looking along +x (x points into the page)."""
    ax.add_patch(Rectangle((-160, -SHAFT_RADIUS - WALL), 260, WALL, color=TISSUE, alpha=.6, lw=0))
    ax.text(-150, -SHAFT_RADIUS - WALL / 2, "rectal wall 10 mm", va="center", fontsize=7.5)
    ax.add_patch(FancyBboxPatch((-125, -SHAFT_RADIUS), 165, 2 * SHAFT_RADIUS,
                                boxstyle="round,pad=0,rounding_size=15", color=SHAFT, lw=0))
    ax.text(-60, 8, "shaft, Ø 30 mm", fontsize=7.5, ha="center")
    ax.add_patch(Circle((CENTER_Z, -CENTER_RADIUS), PROSTATE_RADIUS, fill=False, ls="--",
                        color="#46988f", lw=1.2))
    ax.text(CENTER_Z, -CENTER_RADIUS - PROSTATE_RADIUS - 6, "prostate, R = 30 mm\n"
            f"centre (0, −{CENTER_RADIUS}, {CENTER_Z})", ha="center", va="top", fontsize=7.5)
    m1, m2, _ = ROBOT_MARKERS
    ax.plot([m2[2], m1[2]], [m2[1], m1[1]], color="#7a8696", lw=3, solid_capstyle="butt")
    for i, (x, y, z) in enumerate(ROBOT_MARKERS, 1):
        ax.add_patch(Circle((z, y), 2.5, color=MARKER, zorder=4))
        left = i == 3
        ax.text(z + (-5 if left else 5), y + (5 if i == 2 else 0), f"M{i} ({x:g}, {y:g}, {z:g})",
                fontsize=8, color=MARKER, va="center", ha="right" if left else "left", zorder=5)
    reach = (CENTER_RADIUS + PROSTATE_RADIUS) * np.sqrt(2)
    ax.plot([0, reach / np.sqrt(2)], [0, -reach / np.sqrt(2)], color=NEEDLE, lw=2)
    depth = 40
    ax.add_patch(Circle((depth, -depth), 2.5, color=NEEDLE, zorder=4))
    ax.text(depth + 5, -depth + 2, "M4 (0, −d, d)\ncalibration only", fontsize=7.5,
            color=NEEDLE, va="bottom")
    ax.add_patch(Arc((0, 0), 46, 46, theta1=-45, theta2=0, color=NEEDLE, lw=1.2))
    ax.text(26, -9, "α = 45°", color=NEEDLE, fontsize=8.5)
    axes_arrows(ax, (0, 0), (1, 0), (0, 1), ("z", "y"))
    ax.plot(0, 0, "o", ms=9, mfc="white", mec=INK, zorder=6)
    ax.plot(0, 0, "x", ms=6, color=INK, zorder=7)
    ax.text(-5, 7, "Ctr", ha="right", fontsize=9, color=INK)
    ax.text(-5, 2, "(x into page)", ha="right", fontsize=7, color=INK)
    ax.set(xlim=(-160, 100), ylim=(-100, 35), xlabel="z (mm)", ylabel="y (mm)",
           title="Side view, yz plane: F_rob = F_MRI at home")


def end_view(ax):
    """Cross-section looking along −z from the distal end (x right, y up)."""
    half = workspace_limits()["roll_deg"][1]
    ax.add_patch(Circle((0, 0), SHAFT_RADIUS + WALL, color=TISSUE, alpha=.6, lw=0))
    ax.add_patch(Circle((0, 0), SHAFT_RADIUS, color=SHAFT, lw=0))
    ax.add_patch(Circle((0, -CENTER_RADIUS), PROSTATE_RADIUS, fill=False, ls="--",
                        color="#46988f", lw=1.2))
    for sign in (-1, 1):
        theta = np.radians(sign * half)
        ray = 95 * np.array([np.sin(theta), -np.cos(theta)])
        ax.plot([0, ray[0]], [0, ray[1]], color=NEEDLE, lw=1, ls=":")
    ax.plot([0, 0], [0, -95], color=NEEDLE, lw=2)
    ax.add_patch(Arc((0, 0), 70, 70, theta1=-90 - half, theta2=-90 + half, color=NEEDLE, lw=1.2))
    ax.text(0, -44, f"roll ±{half:.1f}°", ha="center", color=NEEDLE, fontsize=8,
            bbox={"fc": "white", "ec": "none", "pad": 1})
    ax.annotate("", (12, 12), (17, -3), arrowprops={
        "arrowstyle": "-|>", "color": INK, "connectionstyle": "arc3,rad=0.4"})
    ax.text(20, 8, "+θ", fontsize=8, color=INK)
    axes_arrows(ax, (0, 0), (1, 0), (0, 1), ("x", "y"), size=20)
    ax.plot(0, 0, "o", ms=9, mfc="white", mec=INK, zorder=6)
    ax.plot(0, 0, ".", ms=5, color=INK, zorder=7)
    ax.text(-3, -6, "z out of page", ha="right", fontsize=7, color=INK)
    ax.set(xlim=(-60, 60), ylim=(-100, 35), xlabel="x (mm)",
           title="End view, xy plane, looking along −z")


def main():
    fig, (side, end) = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained",
                                    gridspec_kw={"width_ratios": [2.2, 1]})
    side_view(side)
    end_view(end)
    for ax in (side, end):
        ax.set_aspect("equal")
        ax.grid(alpha=.25)
    fig.suptitle("Robot frame, fixed markers and needle at home (to scale)")
    fig.savefig(OUT / "frame.png", dpi=180)
    print("Fixed markers in the robot frame (mm):")
    for i, point in enumerate(ROBOT_MARKERS, 1):
        print(f"M{i}: {tuple(float(v) for v in point)}")
    distances = {f"M{i}M{j}": float(np.linalg.norm(ROBOT_MARKERS[i - 1] - ROBOT_MARKERS[j - 1]))
                 for i, j in ((1, 2), (1, 3), (2, 3))}
    print("Intermarker distances (mm):", {k: round(v, 3) for k, v in distances.items()})


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
