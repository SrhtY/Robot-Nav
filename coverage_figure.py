from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Circle


OUT = Path(__file__).resolve().parent / "results"

ABLATION_RADIUS = 12.0 / 2
LESION_RADIUS = 6.0 / 2

MAX_TRE = ABLATION_RADIUS - LESION_RADIUS

def panel(ax, offset):
    """Draw lesion coverage for a given targeting error."""

    lesion = Circle(
        (0, 0),
        LESION_RADIUS,
        color="royalblue",
        alpha=0.4,
        label="Lesion"
    )

    ablation = Circle(
        (offset, 0),
        ABLATION_RADIUS,
        color="orange",
        alpha=0.25,
        label="Ablation"
    )

    ax.add_patch(ablation)
    ax.add_patch(lesion)

    # Mark the intended target and actual needle tip
    ax.plot(0, 0, "bo")
    ax.plot(offset, 0, "o", color="darkorange")

    # Show the distance between the centres
    ax.plot(
        [0, offset],
        [0, 0],
        color="black",
        linestyle="--"
    )

    ax.text(
        offset / 2,
        0.5,
        f"{offset:g} mm",
        ha="center"
    )

        # Check whether the entire lesion is covered
    covered = offset + LESION_RADIUS <= ABLATION_RADIUS

    if covered:
        status = "Complete coverage"
    else:
        status = "Incomplete coverage"

    ax.set_title(f"Error = {offset:g} mm\n{status}")

    ax.set_xlim(-7, 11)
    ax.set_ylim(-7, 7)
    ax.set_aspect("equal")

    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.legend()
    ax.grid(alpha=0.2)

def main():
    OUT.mkdir(exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(10, 5))

    panel(axes[0], MAX_TRE)
    panel(axes[1], MAX_TRE + 1)

    fig.suptitle(
        f"Maximum Targeting Error = {MAX_TRE:g} mm"
    )

    fig.tight_layout()
    fig.savefig(OUT / "coverage.png", dpi=180)
    plt.close(fig)

    print(f"Maximum targeting error: {MAX_TRE:g} mm")


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal