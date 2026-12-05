CISC/CMPE 330 · Assignment report

# MRI-guided robotic focal laser ablation of prostate cancer

**Authors:** Serhat Yaylacam, Elisa Goncalves, Akshay Kapal

**Code:** https://github.com/SrhtY/Robot-Nav

This report covers every task in the assignment. Each stage below gives the design, the equations, the ground-truth tests and the results. The Python code that produces every number and figure is in the repository above.

## Where each task is answered

| Assignment section | Report stage | Code | Main result |
|---|---|---|---|
| MRI-to-robot transform | Stage 1 | registration.py | Translation, rotation and combined test cases recovered to rounding error |
| Workspace | Stage 2 | kinematics.py | Translation ±42.43 mm, roll ±33.06°, insertion 35.36 to 120.21 mm |
| Robot kinematics | Stage 2 | kinematics.py | Hand cases exact; 7,440 round trips within 2.0 × 10⁻¹⁴ mm |
| Maximum targeting error | Stage 3 | coverage_figure.py | maxTRE = 3.0 mm |
| Needle calibration | Stage 4 | calibration.py | 45.00000000° and 0.0010000000 d² mm recovered; 2.50 mm at 50 mm |
| Marker localization | Stage 5 | localization.py | Correct pose for all four scans; every marker within 2.3 mm |
| Targeting error simulation | Stage 6 | error_analysis.py | Estimated best (0, −37, 31) and worst (0, −73, 79) mm; maxMLE σ = 0.44 mm |
| Targeting phantom test | Stage 7 | targeting_demo.py | Joint settings, marker predictions and 3D views for T1, T2 and T3 |

## Reproducing the results

With Python 3 installed, run these commands from the repository root. The tests cover registration, kinematics, needle calibration, marker localization and targeting error analysis. The batch run regenerates every number and figure in results/, and the last command rebuilds this report from docs/.

    python -m pip install -r requirements.txt
    python -m pytest
    python demo_flow.py --batch
    python build_report.py

Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal
