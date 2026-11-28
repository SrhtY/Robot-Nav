# Stage 6 | Marker localization tolerance

**Result.** Use 0.44 mm as the marker-coordinate standard deviation at hundredth-millimetre precision under the selected criterion. In 60,000 fresh simulated registrations at that noise level, 95.28% of worst-target placements were within the Stage 3 tolerance of 3 mm. The estimated crossing is approximately 0.445 mm. Gaussian noise has an unbounded tail, so the criterion is statistical.

## Geometry and noise

Use the Stage 2 sphere of radius 30 mm centred at (0, −55, 55) mm in the fixed home robot frame. Register the three home markers with the Stage 1 algorithm. The true MRI and robot frames coincide. For each trial, add independent N(0, σ²) noise to all nine MRI marker coordinates, estimate the proper rigid transform, apply it to the true MRI target, and compare the resulting robot command with the true target using Euclidean distance. Perfect robot positioning is assumed. This models registration error in isolation and holds the registration marker pose fixed for the workspace analysis. Target segmentation, motion, needle bending and joint errors are outside this simulation.

Sigma is a per-coordinate standard deviation in mm. At σ = 0.44 mm, the RMS 3D localization error of a single marker is √3 σ = 0.76 mm. Success requires the 95th percentile of the 3D target error to be at most 3 mm at the limiting location.

## Identifying the target locations

Let c be the marker centroid, b_i the centred marker vectors, and G = Σ[(b_iᵀ b_i)I − b_i b_iᵀ]. For equal isotropic marker errors, the linearized translation error at c has covariance σ²I/3. The linearized rotational covariance is σ²G⁻¹ from least squares on the centred marker displacements. Centring decouples translation and rotation. For a target p and A representing the cross product with p−c, its error covariance is

    C(p) = σ² [ I/3 + A G⁻¹ Aᵀ ].

To locate the extrema of the same percentile used for acceptance, set σ = 1. Along a uniformly sampled direction u in the covariance eigenbasis, the norm of a standard normal vector is chi distributed with three degrees of freedom. Its transformed radius has scale √(Σ λᵢuᵢ²), where λᵢ are the covariance eigenvalues. Integrate the resulting conditional CDF over the sphere and solve for its 95th percentile. Minimize and maximize this quantity over the solid prostate sphere from seven starts, checking integration convergence with a finer angular grid. These are numerical extrema of the small-error model. The final sweep uses full rigid registrations at the selected locations.

| Location | Robot coordinates (mm) | Linearized q95 per mm of σ | Simulated σ at the 3 mm crossing |
|---|---|---:|---:|
| Best | (0.00, −39.46, 29.34) | 4.264 | 0.709 mm |
| Worst | (0.00, −74.79, 77.55) | 6.743 | 0.446 mm |

The marker centroid is (0, −23.33, −73.33) mm, behind the target volume. A small orientation error displaces targets more strongly farther from the marker array. The precise locations also depend on direction because the marker triangle constrains rotation differently about different axes.

## Sweep and confirmation

The sweep uses 20,000 trials at each σ from 0 to 1.5 mm in 0.05 mm increments. It reuses the same standardized noise draws across σ and between targets. Root finding refines the empirical percentile crossings. Independent draws then check the worst-target threshold.

| σ (mm per coordinate) | Best q95 (mm) | Worst q95 (mm) | Worst-target coverage |
|---:|---:|---:|---:|
| 0 | 0 to numerical precision | 0 to numerical precision | 100% |
| 0.440 | 1.885 | 2.972 | 95.28% |
| 0.446 | 1.911 | 3.013 | 94.89% |
| 0.500 | 2.143 | 3.377 | 91.05% |

At σ = 0.44 mm, a distribution-free 95% order-statistic interval for the worst-target q95 was [2.952, 2.989] mm. At 0.446 mm it was [2.992, 3.030] mm. This sampling uncertainty motivates reporting a practical tolerance of 0.44 mm. Scanner bias, correlations, anisotropy or changes to marker geometry would require a new error model.

![95th-percentile TRE across the marker noise sweep](../results/tre_sweep.png)

## Comparison with the supplied scans

The best and worst locations differ by a factor of 1.6 in tolerable σ. Targets near the marker array are least sensitive, because a rotation error moves a point in proportion to its distance from the marker centroid. Targets deep and distal in the prostate are most sensitive. Placing markers farther apart, or closer to the prostate, would raise the tolerance.

The four supplied scans show per-axis marker offsets of up to 1.7 mm, well above 0.44 mm, yet three of the four registered poses stay within 3 mm. Their offsets are largely common to all markers, a correlated error this independent Gaussian model does not describe. A common shift translates every target equally and is not amplified by the lever arm. In Case 3 the offsets differ between markers and the worst target misses by 3.81 mm, as Stage 5 reports. The independent model is therefore conservative for a common bias, but it is the right model for the marker-to-marker scatter that tilts the pose.

Authors: Serhat Yaylacam, Elisa Goncalves
