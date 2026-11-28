"""Draw why a 12 mm ablation covers a 6 mm lesion only when the tip misses by at most 3 mm."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

OUT = Path(__file__).resolve().parent / "results"
ABLATION_RADIUS = 12.0 / 2
LESION_RADIUS = 6.0 / 2
MAX_TRE = ABLATION_RADIUS - LESION_RADIUS
INK, ABLATION, LESION, MISS = "#24334a", "#cf5427", "#2f6db5", "#b8322a"


def panel(ax, offset):
    tip = np.array([offset, 0.0])
    ax.add_patch(Circle(tip, ABLATION_RADIUS, color=ABLATION, alpha=.15, lw=0))
    ax.add_patch(Circle(tip, ABLATION_RADIUS, fill=False, color=ABLATION, lw=1.5))
    ax.add_patch(Circle((0, 0), LESION_RADIUS, color=LESION, alpha=.25, lw=0))
    ax.add_patch(Circle((0, 0), LESION_RADIUS, fill=False, color=LESION, lw=1.5))
    # Shade the part of the lesion the ablation misses, if any.
    x, y = np.meshgrid(np.linspace(-4, 4, 801), np.linspace(-4, 4, 801))
    missed = (x**2 + y**2 <= LESION_RADIUS**2) & ((x - offset)**2 + y**2 > ABLATION_RADIUS**2)
    if missed.any():
        ax.contourf(x, y, missed, levels=[.5, 1.5], colors=[MISS])
    far = np.array([-LESION_RADIUS, 0.0])
    ax.plot(*far, "o", color=LESION, ms=4)
    ax.annotate("", far, tip, arrowprops={"arrowstyle": "<->", "color": INK, "lw": 1})
    ax.text((far[0] + tip[0]) / 2, 0.45, f"d + 3 = {offset + LESION_RADIUS:g} mm",
            ha="center", fontsize=8.5, color=INK)
    ax.plot(0, 0, "x", color=LESION, ms=7, mew=2)
    ax.plot(*tip, "o", color=ABLATION, ms=6)
    ax.text(0, -0.9, "target", ha="center", fontsize=8, color=LESION)
    ax.text(tip[0], -0.9, "tip", ha="center", fontsize=8, color=ABLATION)
    ax.text(tip[0], ABLATION_RADIUS + 0.4, "ablation, Ø 12 mm", ha="center",
            fontsize=8, color=ABLATION)
    ax.text(0, -LESION_RADIUS - 0.8, "lesion, Ø 6 mm", ha="center", fontsize=8, color=LESION)
    covered = offset + LESION_RADIUS <= ABLATION_RADIUS
    ax.set_title(f"Targeting error d = {offset:g} mm: "
                 + ("lesion fully covered" if covered else "lesion edge missed"),
                 color=INK if covered else MISS, fontsize=10)
    ax.set(xlim=(-7.5, 11), ylim=(-7.5, 7.5), xlabel="mm")
    ax.set_aspect("equal")
    ax.grid(alpha=.2)


def main():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
    panel(axes[0], MAX_TRE)
    panel(axes[1], MAX_TRE + 1)
    fig.suptitle("Single-placement coverage: d + 3 mm ≤ 6 mm, so maxTRE = 3 mm")
    fig.savefig(OUT / "coverage.png", dpi=180)
    print(f"Coverage: ({ABLATION_RADIUS * 2:g} - {LESION_RADIUS * 2:g}) / 2 = "
          f"{MAX_TRE:g} mm maximum tip displacement.")


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
