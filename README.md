# MRI Robot Navigation

This is a Python simulation of MRI-guided prostate phantom targeting for third assignment of CISC 330 at Queen’s University. The project estimates robot pose from MRI markers, computes needle trajectories, and measures how localization error affects targeting.

![Home configuration and three simulated needle placements](results/configurations.png)

## Run the project

With Python installed, run these commands from the repository root.

```shell
python -m pip install -r requirements.txt
python demo_flow.py
```

The default demo is a seven-stage terminal walkthrough. Press Enter to advance or q to exit. Close each figure window to return to the terminal. Choose a tip displacement, MRI case, marker noise level and phantom target at the prompts. The walkthrough reads the saved noise sweep, so you can present it without waiting for another simulation. On a headless Agg backend the terminal prints each figure path.

To regenerate results without prompts or windows, use `python demo_flow.py --batch`. To regenerate one stage, use a command such as `python demo_flow.py --stage localization`. Run `python demo_flow.py --help` for all stage names.

Run the test suite with `python -m pytest`. It covers registration, kinematics, needle calibration, targeting error analysis, and marker localization on synthetic profiles and on the four supplied scans.

The report is built from the write-ups in [docs](docs/). After editing them or regenerating results, rebuild it with `python build_report.py`.

## Explore the implementation

| Task | Implementation | Output or derivation |
|---|---|---|
| MRI registration | [registration.py](registration.py) and [frame_figure.py](frame_figure.py) | [Frame and validation cases](docs/1_registration.md) |
| Robot workspace and kinematics | [kinematics.py](kinematics.py) | [Joint limits](docs/2_kinematics.md) |
| Lesion coverage | [coverage_figure.py](coverage_figure.py) and [geometric derivation](docs/3_coverage.md) | [Maximum tip displacement of 3 mm](results/coverage.png) |
| Needle calibration | [calibration.py](calibration.py) | [Deflection curve](results/deflection.png) |
| MRI signal localization | [localization.py](localization.py) | [Four scans](reference/), [profile fits](results/profiles.png) and [separated peaks](results/blended_peaks.png) |
| Noise propagation | [error_analysis.py](error_analysis.py) | [Targeting error sweep](results/tre_sweep.png) |
| Phantom targeting | [targeting_demo.py](targeting_demo.py) | [Joint settings and marker predictions](results/predictions.csv) |

The [full assignment report](FINAL_REPORT.pdf) contains all seven derivations and results. Its [first page](docs/0_overview.md) maps each assignment section to the stage that answers it.

Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal
