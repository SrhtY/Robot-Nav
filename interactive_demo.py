"""Terminal-guided MRI robot demonstration with figures and live calculations."""
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from kinematics import forward, inverse, workspace_limits
from registration import mri_to_robot, ROBOT_MARKERS

RESULTS = Path(__file__).resolve().parent / "results"


def ask(prompt):
    response = input(prompt).strip()
    if response.lower() == "q":
        raise EOFError
    return response


def choose(prompt, options, default):
    while True:
        value = ask(prompt) or default
        if value in options:
            return value
        print("Choose one of " + ", ".join(options) + ".")


def show(filename, title):
    path = RESULTS / filename
    if plt.get_backend().lower() == "agg":
        print(f"Figure available at {path}")
        return
    fig, ax = plt.subplots(figsize=(11, 8))
    ax.imshow(plt.imread(path))
    ax.set_title(title)
    ax.axis("off")
    fig.tight_layout()
    print("Close the figure to continue.", flush=True)
    plt.show(block=True)
    plt.close(fig)


def rows(filename):
    with (RESULTS / filename).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(line for line in stream if not line.startswith("#")))


def main():
    print("MRI ROBOT NAVIGATION | Guided demonstration")
    print("Press Enter at each stage to continue, or type q at any prompt to exit.")
    ask("\n1. MRI registration | Press Enter to align the marker frames. ")
    offset = [10, -20, 30]
    print("Translate all three home markers by (10, -20, 30) mm in MRI.")
    print("Recovered MRI-to-robot transform:")
    print(np.round(mri_to_robot(ROBOT_MARKERS + offset), 4))
    show("frame.png", "Robot frame and fixed markers")

    ask("\n2. Workspace and kinematics | Press Enter to see the joint limits. ")
    for joint, (low, high) in workspace_limits().items():
        print(f"{joint}: {low:.2f} to {high:.2f}")
    print("The phantom stage lets you choose a target and check its joint settings.")

    ask("\n3. Lesion coverage | Press Enter to test a placement. ")
    while True:
        try:
            miss = float(ask("Enter a tip displacement in mm [3]: ") or 3)
            if np.isfinite(miss) and miss >= 0:
                break
        except ValueError:
            pass
        print("Enter a finite nonnegative distance.")
    print(f"Farthest lesion point: {miss + 3:g} mm from tip. Ablation radius: 6 mm.")
    print("Entire lesion covered." if miss <= 3 else "Lesion extends beyond ablation.")
    show("coverage.png", "Ablation and lesion spheres at 3 mm and 4 mm targeting error")

    ask("\n4. Needle calibration | Press Enter to inspect the recovered curve. ")
    print((RESULTS / "calibration.txt").read_text().split("Authors:")[0].strip())
    show("deflection.png", "Measured needle deflection against insertion depth")

    ask("\n5. Marker localization | Press Enter to inspect a scan. ")
    case = choose("Select MRI case 1, 2, 3 or 4 [3]: ", list("1234"), "3")
    for row in rows("marker_errors.csv"):
        if row["case"].startswith(f"Case-{case}-"):
            coordinates = tuple(round(float(row["obs_" + axis]), 2) for axis in "xyz")
            print(f"{row['marker']}: {coordinates} mm, error {float(row['error_mm']):.2f} mm")
    show("profiles.png", f"MRI frequency profiles | selected case {case}, row {case}")

    ask("\n6. Targeting error | Press Enter to explore the saved noise sweep. ")
    sweep = rows("sweep.csv")
    while True:
        try:
            sigma = float(ask("Marker noise per coordinate, 0 to 1.50 mm [0.45]: ") or .45)
            if 0 <= sigma <= 1.5:
                break
        except ValueError:
            pass
        print("Enter a value between 0 and 1.50.")
    sample = min(sweep, key=lambda row: abs(float(row["sigma_mm"]) - sigma))
    print(f"Nearest simulated σ: {float(sample['sigma_mm']):.2f} mm")
    for name in ("best", "worst"):
        print(f"{name.capitalize()} target: 95th-percentile error "
              f"{float(sample[name+'_q95_mm']):.3f} mm, coverage "
              f"{float(sample[name+'_coverage']):.2%}")
    show("tre_sweep.png", "Registration noise and targeting error")

    ask("\n7. Phantom targeting | Press Enter to position the simulated needle. ")
    options = {row["pose"]: row for row in rows("predictions.csv") if row["pose"] != "Home"}
    target = choose("Select T1, T2 or T3 [T1]: ", options, "T1")
    point = [round(float(options[target]["tip_"+a+"_mm"])) for a in "xyz"]
    joints = inverse(*point)
    print(f"{target} at {point} mm: translation {joints[0]:.2f} mm, "
          f"roll {joints[1]:.2f}°, insertion {joints[2]:.2f} mm.")
    print("Verified tip (mm):", np.round(forward(*joints), 3))
    show("configurations.png", f"Home and inserted phantom views | selected target {target}")
    print("Demonstration complete.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nWalkthrough closed.")

# Authors: Serhat Yaylacam, Elisa Goncalves
