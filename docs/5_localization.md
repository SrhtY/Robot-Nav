# Stage 5 | MRI marker localization

The measurements support the filenames. Case 3 is a +30° x tilt followed by a +30° rotation around scanner y. Case 4 is the same x tilt followed by a +15° rotation around scanner z. The PDF assigns those second rotations to the opposite case numbers.

## From three projections to a labeled marker

A frequency-encoding gradient makes resonance frequency vary with position along its axis. The scanner has already converted the frequency bins to position_mm. An X peak supplies an x coordinate but does not say which Y and Z peaks belong to the same marker. Different markers can share one projected coordinate.

1. Smooth each profile with a Gaussian of one sample standard deviation. Estimate the baseline by the median and background variation by 1.4826 times the median absolute deviation of the smoothed profile. Require a peak at least four background deviations above baseline, prominence of at least four deviations or 0.04 (whichever is larger), and minimum spacing of four samples. Use the baseline-subtracted raw signal within ±3 mm for a weighted centre. These settings apply to the supplied normalized 1 mm profiles.
2. Enumerate assignments of the resolved centres to M1, M2 and M3 on each axis. Every centre must be used. A centre may serve multiple markers. Score the resulting 3D triplets by the RMS discrepancy in the three intermarker distances against the known shaft geometry. Keep assignments within one sampling interval (1 mm RMS) of the best score. This explicitly accommodates reflections that preserve distances and small changes of ordering caused by measurement error.
3. Break ambiguities using relative peak areas. Within ±4 mm of each peak, sum the positive signal above baseline and normalize by the total area on that axis. For each candidate, fit one nonnegative relative signal contribution per marker. At a shared peak the contributions add. Choose the candidate that best accounts for the observed areas across all axes. This assumes relative coil sensitivities are reasonably consistent within one acquisition.
4. Refine all nine coordinates with one least-squares fit of the three profiles together. Model each marker as a uniform 5 mm sphere. Its projection onto any axis is proportional to R² − u² for |u| < R = 2.5 mm, integrated over each 1 mm sample. Give each marker one amplitude shared by its X, Y and Z peaks, and each profile one baseline. The same marker seen by the same coil produces the same total signal in every projection. In the supplied scans a simple window sum of peak area agrees across X, Y and Z within 8 to 24 percent, and that sum also collects background noise. This sharing is what resolves an overlap. A marker that is isolated on one axis fixes its share of a blended peak on another, so the remaining signal must belong to its partner.
5. Decide which blended peaks to separate with the Bayesian information criterion, BIC = n ln(RSS/n) + k ln n, over all n = 750 samples. Fit every combination of shared peaks either kept together or separated, starting the separated markers on either side of the peak in every order. Separating a peak adds one coordinate per extra marker, so it must reduce n ln RSS by at least ln 750 ≈ 6.6 per added parameter. The combination with the lowest BIC is reported. Noise therefore cannot split a single peak, while a real offset that changes the peak's shape is resolved.

## Validation

The localizer receives only the sampled positions and three signals. Pose labels enter in localization_demo.py after reconstruction. For home coordinates m, the four predictions are m, Rx(30°)m, Ry(30°)Rx(30°)m, and Rz(15°)Rx(30°)m. These are right-handed rotations about fixed scanner axes applied to column vectors. The comparison statistic is the square root of the mean squared Euclidean position error across the three markers, in mm.

| Input | Resolved X/Y/Z peak counts | Peaks separated by the fit | RMS error for filename pose | RMS error for other disputed pose |
|---|---|---|---:|---:|
| Case 1 | 1/3/2 | none | 1.634 | |
| Case 2 | 1/2/3 | Y: M1 and M3 | 1.722 | |
| Case 3 | 3/2/3 | Y: M1 and M3 | 1.686 | 39.695 |
| Case 4 | 2/2/3 | X and Y: M1 and M3 | 1.584 | 41.195 |

The X data alone provide an independent check. In Case 3 the resolved centres are −56.93, −41.82 and −11.92 mm; the Y-rotation pose predicts −58.30, −43.30 and −11.16 mm. In Case 4 the isolated X peak is −11.72 mm and the other centre is +1.77 mm. The Z-rotation pose predicts M2 at −12.94 mm, with M1 and M3 near zero. The two disputed poses therefore give visibly different X signatures.

In Case 1 all three markers share x = 0 and M1 and M2 share z = −100 mm. The criterion keeps both peaks whole, as it should. In the tilted cases M1 and M3 lie 3.3 mm apart in y. Their blended Y peak has a long shoulder from the weaker M3, and the fit separates it. In Case 4 the same pair is also 0.9 mm apart in x. That peak is lopsided enough for the criterion to separate it too. The tests repeat both situations with synthetic profiles of known positions and recover every marker within 0.5 mm.

![Blended peaks separated by the joint fit](../results/blended_peaks.png)

### Registration check

Localization serves registration, so register each set of localized markers with Stage 1 and compare the result with the known pose. A robot point p lies at pose(p) in MRI, and a perfect registration returns p. The table gives the residual rotation, and the resulting targeting error at the prostate centre and worst over the whole Stage 2 prostate sphere.

| Input | Rotation error (deg) | Error at prostate centre (mm) | Worst error over prostate (mm) |
|---|---:|---:|---:|
| Case 1 | 0.03 | 1.58 | 1.59 |
| Case 2 | 0.03 | 1.61 | 1.62 |
| Case 3 | 1.34 | 3.13 | 3.81 |
| Case 4 | 0.64 | 1.07 | 1.41 |

Before the joint fit the method split blended peaks by matching shifted copies of a template, with fixed thresholds. It left the Case 2 Y peak whole and split the Case 4 X peak in the wrong order. M3 was then 3.67 and 3.81 mm from its prediction. Registering those markers tilted the recovered pose by 1.44° and 1.79°, and the worst targeting errors over the prostate were 4.80 and 6.89 mm. Both exceed the Stage 3 limit of 3 mm. With the joint fit they fall to 1.62 and 1.41 mm.

The remaining errors come from the scans themselves. Even isolated peaks are offset from their predictions by up to 1.7 mm per axis, mostly toward +x and +z. That is well above the 0.44 mm standard deviation that Stage 6 allows. In Cases 1, 2 and 4 the offsets are largely shared by all three markers, so registration absorbs them as a translation and the target error stays near 1 to 1.6 mm. In Case 3 they differ between markers, which tilts the recovered pose by 1.34°. Its worst target then misses by 3.81 mm, beyond the 3 mm limit.

![Profiles, fitted model and localized markers for all four cases](../results/profiles.png)

## Coordinates by marker

All coordinates and errors below are in mm.

| Case | Marker | Predicted (x, y, z) | Measured (x, y, z) | 3D error |
|---|---|---|---|---:|
| 1 | M1 | (0.00, -60.00, -100.00) | (1.31, -60.10, -98.83) | 1.76 |
| 1 | M2 | (0.00, 0.00, -100.00) | (1.31, -0.04, -98.83) | 1.76 |
| 1 | M3 | (0.00, -10.00, -20.00) | (1.31, -10.24, -19.73) | 1.36 |
| 2 | M1 | (0.00, -1.96, -116.60) | (1.32, -2.29, -114.94) | 2.15 |
| 2 | M2 | (0.00, 50.00, -86.60) | (1.32, 49.60, -85.96) | 1.52 |
| 2 | M3 | (0.00, 1.34, -22.32) | (1.32, 0.85, -22.18) | 1.41 |
| 3 | M1 | (-58.30, -1.96, -100.98) | (-56.88, -2.26, -99.32) | 2.20 |
| 3 | M2 | (-43.30, 50.00, -75.00) | (-41.83, 49.70, -74.27) | 1.67 |
| 3 | M3 | (-11.16, 1.34, -19.33) | (-11.92, 1.02, -18.86) | 0.95 |
| 4 | M1 | (0.51, -1.89, -116.60) | (2.03, -2.21, -114.95) | 2.27 |
| 4 | M2 | (-12.94, 48.30, -86.60) | (-11.73, 48.30, -85.94) | 1.38 |
| 4 | M3 | (-0.35, 1.29, -22.32) | (0.17, 0.86, -22.19) | 0.69 |

The full numeric comparison is in marker_errors.csv.

Authors: Serhat Yaylacam, Elisa Goncalves
