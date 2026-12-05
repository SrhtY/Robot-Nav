"""Reproduce all numerical outputs and credit the generated files."""
import os
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, PngImagePlugin

ROOT = Path(__file__).resolve().parent
AUTHORS = "Serhat Yaylacam, Elisa Goncalves, Akshay Kapal"
CREDIT = f"Authors: {AUTHORS}"
STRIP = 26  # Height in pixels of the credit strip added below each figure.


def credit_output(path):
    """Add the credit to a generated file, replacing any earlier credit."""
    if path.suffix == ".png":
        with Image.open(path) as img:
            author = img.info.get("Author")
            if author == AUTHORS:
                return
            # A figure credited under an earlier author list already has a strip.
            figure = img.crop((0, 0, img.width, img.height - STRIP)) if author else img
            result = Image.new("RGB", (figure.width, figure.height + STRIP), "white")
            result.paste(figure.convert("RGB"))
            ImageDraw.Draw(result).text((12, figure.height + 5), CREDIT, fill="#24334a")
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Author", AUTHORS)
        result.save(path, pnginfo=metadata)
    else:
        # Work on bytes so the line endings written by each script are preserved.
        lines = path.read_bytes().rstrip(b"\r\n").split(b"\n")
        while lines and lines[-1].strip().lstrip(b"# ").startswith((b"Author: ", b"Authors: ")):
            lines.pop()
        prefix = "# " if path.suffix == ".csv" else ""
        path.write_bytes(b"\n".join([*lines, (prefix + CREDIT).encode()]) + b"\n")


def main(stage="all"):
    environment = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    scripts = [
        ("frame", "frame_figure.py"),
        ("registration", "tests/test_registration.py"),
        ("kinematics", "tests/test_kinematics.py"),
        ("coverage", "coverage_figure.py"),
        ("calibration", "calibration_demo.py"),
        ("localization", "localization_demo.py"),
        ("error_analysis", "error_analysis.py"),
        ("phantom", "targeting_demo.py"),
    ]
    for name, script in scripts:
        if stage not in ("all", name):
            continue
        output = subprocess.check_output([sys.executable, script], cwd=ROOT,
                                         text=True, env=environment)
        (folder / f"{name}.txt").write_text(output, encoding="utf-8")
        print(f"{name} passed")
    for path in folder.iterdir():
        if path.is_file():
            credit_output(path)


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
