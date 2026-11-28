"""Reproduce all numerical outputs and credit the generated files."""
import os
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, PngImagePlugin

ROOT = Path(__file__).resolve().parent
CREDIT = "Author: Serhat Yaylacam"


def credit_output(path):
    if path.suffix == ".png":
        with Image.open(path) as img:
            if img.info.get("Author") == "Serhat Yaylacam":
                return
            result = Image.new("RGB", (img.width, img.height + 26), "white")
            result.paste(img.convert("RGB"))
            ImageDraw.Draw(result).text((12, img.height + 5), CREDIT, fill="#24334a")
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Author", "Serhat Yaylacam")
        result.save(path, pnginfo=metadata)
    else:
        raw = path.read_bytes()
        if not raw.rstrip().endswith(CREDIT.encode()):
            prefix = "# " if path.suffix == ".csv" else ""
            with path.open("ab") as stream:
                if raw and not raw.endswith(b"\n"):
                    stream.write(b"\n")
                stream.write((prefix + CREDIT + "\n").encode())


def main(stage="all"):
    environment = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    scripts = [
        ("frame", "frame_figure.py"),
        ("registration", "tests/test_registration.py"),
        ("kinematics", "tests/test_kinematics.py"),
        ("calibration", "calibration_demo.py"),
        ("localization", "localization_demo.py"),
        ("error_analysis", "error_analysis.py"),
        ("phantom", "targeting_demo.py"),
    ]
    if stage in ("all", "coverage"):
        print("Coverage: (12 - 6) / 2 = 3 mm maximum tip displacement.")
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

# Author: Serhat Yaylacam
