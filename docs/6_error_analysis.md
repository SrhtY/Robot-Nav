# Stage 6 | Marker localization tolerance

**Result.** Use 0.44 mm as the marker-coordinate standard deviation at hundredth-millimetre precision under the selected criterion. In 20,000 independent simulated registrations at that noise level, 95.27% of worst-target placements were within the Stage 3 tolerance of 3 mm. The estimated crossing is approximately 0.4445 mm. Gaussian noise has an unbounded tail, so the criterion is statistical.

## Geometry and noise

Use the Stage 2 sphere of radius 30 mm centred at (0, −55, 55) mm in the fixed home robot frame. Register the three home markers with the Stage 1 algorithm. The true MRI and robot frames coincide. For each trial, add independent N(0, σ²) noise to all nine MRI marker coordinates, estimate the proper rigid transform, apply it to the true MRI target, and compare the resulting robot command with the true target using Euclidean distance. Perfect robot positioning is assumed. This models registration error in isolation and holds the registration marker pose fixed for the workspace analysis. Target segmentation, motion, needle bending and joint errors are outside this simulation.

Sigma is a per-coordinate standard deviation in mm. At σ = 0.44 mm, the RMS 3D localization error of a single marker is √3 σ = 0.76 mm. Success requires the 95th percentile of the 3D target error to be at most 3 mm at the limiting location.

## Identifying the target locations

A coarse-to-fine grid search is used to estimate the best and worst target locations within the prostate workspace.

First, a three-dimensional grid with 5 mm spacing is generated around the workspace centre. Points outside the spherical workspace are discarded, leaving 925 candidate targets.

For each candidate, 2,000 simulated registrations are performed using a reference marker noise standard deviation of 0.5 mm. The 95th-percentile TRE is calculated at each location. The candidates with the lowest and highest values are selected as the initial best and worst targets.

The search is then refined using a 1 mm grid extending 5 mm in each coordinate direction around each initial target. Only points within the spherical workspace are considered. The same Gaussian noise samples are reused throughout the search to ensure consistent comparisons between locations.

| Location | Initial coordinates (mm) | Refined coordinates (mm) | Simulated σ at the 3 mm crossing |
| -------- | ------------------------ | ------------------------ | -------------------------------: |
| Best     | (5, −40, 30)             | (0, −37, 31)             |                        0.6941 mm |
| Worst    | (−5, −70, 80)            | (0, −73, 79)             |                        0.4445 mm |

Both refined targets lie on the spherical workspace boundary, 30 mm from its centre.

The marker centroid is (0, −23.33, −73.33) mm, behind the target volume. A small orientation error displaces targets more strongly farther from the marker array. The precise locations also depend on direction because the marker triangle constrains rotation differently about different axes.

The grid search provides numerical estimates of the extrema rather than exact continuous solutions. The results are subject to spatial sampling resolution and Monte Carlo sampling uncertainty.

## Sweep and confirmation

The sweep uses 10,000 trials at each σ from 0 to 1.5 mm in 0.05 mm increments. It reuses the same standardized noise draws across σ and between targets.

At each noise level, the 95th-percentile TRE and the proportion of trials within the 3 mm tolerance are calculated for both targets. Linear interpolation between consecutive noise levels surrounding the 3 mm threshold estimates the maximum permissible σ.

Independent validation using 20,000 fresh noise samples produces the following results:

| σ (mm per coordinate) | Best q95 (mm) | Worst q95 (mm) | Best coverage | Worst coverage |
| --------------------: | ------------: | -------------: | ------------: | -------------: |
|                0.4000 |        1.7112 |         2.6941 |        99.98% |         97.36% |
|                0.4400 |        1.8816 |         2.9642 |        99.92% |         95.27% |
|                0.4445 |        1.9007 |         2.9944 |        99.91% |         95.04% |
|                0.6941 |        2.9719 |         4.6806 |        95.30% |         72.72% |

The estimated maximum permissible marker noise is 0.6941 mm per coordinate at the best target and 0.4445 mm per coordinate at the worst target. The worst target determines the estimated workspace-wide tolerance.

At the estimated worst-target threshold, independent validation gives a 95th-percentile TRE of 2.9944 mm and coverage of 95.04%, consistent with the selected statistical criterion. Rounding the noise tolerance down to 0.44 mm gives coverage of 95.27%.

![Targeting error versus marker localization noise](../results/tre_sweep.png)

The figure shows the 95th-percentile targeting error increasing with marker localization noise at both target locations. The worst target reaches the maximum permissible TRE of 3 mm at a lower noise level than the best target.

## Interpretation and limitations

The recommended marker localization tolerance is σ = 0.44 mm per coordinate, corresponding to a 3D RMS marker localization error of approximately 0.76 mm. The unrounded estimated threshold of 0.4445 mm corresponds to approximately 0.77 mm RMS.

The supplied scans in Stage 5 contain coordinate offsets of up to 1.7 mm. Despite these offsets, three of the four registered poses remain within the 3 mm targeting tolerance throughout the workspace. Shared marker offsets primarily produce translation errors, whereas differences between marker offsets can introduce orientation errors that increase with distance from the marker array. Case 3 produces a worst-target error of 3.81 mm.

The simulation assumes independent, zero-mean Gaussian marker noise, a fixed registration geometry and perfect robot positioning. The supplied scans may contain systematic or correlated errors that do not follow this model. The estimated extrema also depend on grid resolution and finite Monte Carlo sampling. Therefore, the calculated tolerance is a statistical estimate rather than a guarantee of successful targeting at every workspace location.

Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal
