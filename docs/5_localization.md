# Stage 5 | MRI marker localization

The measurements support the filenames. Case 3 is a +30° x tilt followed by a +30° rotation around scanner y. Case 4 is the same x tilt followed by a +15° rotation around scanner z. The PDF assigns those second rotations to the opposite case numbers.

## From three projections to a labeled marker

A frequency-encoding gradient makes resonance frequency vary with position along its axis. The scanner has already converted the frequency bins to position_mm. An X peak supplies an x coordinate but does not say which Y and Z peaks belong to the same marker. Different markers can share one projected coordinate.

1. Smooth each profile with a Gaussian of one sample standard deviation. Estimate the baseline by the median and background variation by 1.4826 times the median absolute deviation of the smoothed profile. Require a peak at least four background deviations above baseline, prominence of at least four deviations or 0.04 (whichever is larger), and minimum spacing of four samples. Use the baseline-subtracted raw signal within ±3 mm for a weighted centre. These settings apply to the supplied normalized 1 mm profiles.
2. Enumerate assignments of the resolved centres to M1, M2 and M3 on each axis. Every centre must be used. A centre may serve multiple markers. Score the resulting 3D triplets by the RMS discrepancy in the three intermarker distances against the known shaft geometry. Keep assignments within one sampling interval (1 mm RMS) of the best score. This explicitly accommodates reflections that preserve distances and small changes of ordering caused by measurement error.
3. Break ambiguities using relative peak areas. Within ±4 mm of each peak, sum the positive signal above baseline and normalize by the total area on that axis. For each candidate, fit one nonnegative relative signal contribution per marker. At a shared peak the contributions add. Choose the candidate that best accounts for the observed areas across all axes. This assumes relative coil sensitivities are reasonably consistent within one acquisition.
4. For a pair sharing a peak on an axis with a separate isolated reference peak, test whether two shifted copies of the isolated profile fit better than a single copy. Fix their relative strengths from the area fit and try both initial orderings. Split only with at least a 50% reduction in squared residual, at least 1 mm separation, and a competing fit cost over 15% higher. Otherwise report the shared centre. These are practical criteria for these scans. A reported shared coordinate is an estimate at the available resolution.

## Validation

The localizer receives only the sampled positions and three signals. Pose labels enter in validate.py after reconstruction. For home coordinates m, the four predictions are m, Rx(30°)m, Ry(30°)Rx(30°)m, and Rz(15°)Rx(30°)m. These are right-handed rotations about fixed scanner axes applied to column vectors. The comparison statistic is the square root of the mean squared Euclidean position error across the three markers, in mm.

| Input | Resolved X/Y/Z peak counts | RMS error for filename pose | RMS error for other disputed pose |
|---|---|---:|---:|
| Case 1 | 1/3/2 | 1.685 | |
| Case 2 | 1/2/3 | 2.639 | |
| Case 3 | 3/2/3 | 1.681 | 39.715 |
| Case 4 | 2/2/3 | 2.641 | 41.330 |

The X data alone provide an independent check. In Case 3 the resolved centres are −56.93, −41.82 and −11.92 mm; the Y-rotation pose predicts −58.30, −43.30 and −11.16 mm. In Case 4 the isolated X peak is −11.72 mm and the other centre is +1.77 mm. The Z-rotation pose predicts M2 at −12.94 mm, with M1 and M3 near zero. The two disputed poses therefore give visibly different X signatures.

The listed errors include localization uncertainty and unresolved or imperfectly separated peaks. In particular, the Y profiles of the tilted cases contain overlapping M1 and M3 signals. No assumed pose is used to fill a missing coordinate. The full numeric comparison is in marker_errors.csv. The plot shows raw profiles and detected centres before pair refinement.

## Coordinates by marker

All coordinates and errors below are in mm.

| Case | Marker | Predicted (x, y, z) | Measured (x, y, z) | 3D error |
|---|---|---|---|---:|
| 1 | M1 | (0.00, -60.00, -100.00) | (1.35, -60.26, -98.86) | 1.79 |
| 1 | M2 | (0.00, 0.00, -100.00) | (1.35, -0.17, -98.86) | 1.78 |
| 1 | M3 | (0.00, -10.00, -20.00) | (1.35, -10.43, -19.65) | 1.46 |
| 2 | M1 | (0.00, -1.96, -116.60) | (1.37, -2.00, -114.93) | 2.17 |
| 2 | M2 | (0.00, 50.00, -86.60) | (1.37, 49.61, -85.75) | 1.66 |
| 2 | M3 | (0.00, 1.34, -22.32) | (1.37, -2.00, -21.71) | 3.67 |
| 3 | M1 | (-58.30, -1.96, -100.98) | (-56.93, -2.18, -99.34) | 2.15 |
| 3 | M2 | (-43.30, 50.00, -75.00) | (-41.82, 49.71, -74.26) | 1.68 |
| 3 | M3 | (-11.16, 1.34, -19.33) | (-11.92, 0.92, -18.80) | 1.01 |
| 4 | M1 | (0.51, -1.89, -116.60) | (1.67, -2.14, -114.93) | 2.05 |
| 4 | M2 | (-12.94, 48.30, -86.60) | (-11.72, 48.30, -85.73) | 1.50 |
| 4 | M3 | (-0.35, 1.29, -22.32) | (3.42, 1.30, -21.74) | 3.81 |
Author: Serhat Yaylacam
