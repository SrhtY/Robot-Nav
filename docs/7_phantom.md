# Stage 7 | Phantom targeting

The robot home frame coincides with MRI. Each target is approached independently from home. Translation s follows +z, shaft roll follows the right-hand rule around +z, and insertion is the straight-line distance from the robot centre. Apply the Stage 2 inverse equations to each lesion centre.

| Target in MRI (mm) | Translation (mm) | Shaft roll (deg) | Insertion (mm) |
|---|---:|---:|---:|
| T1 (−10, −50, 55) | +4.01 | −11.31 | 72.11 |
| T2 (+10, −60, 55) | −5.83 | +9.46 | 86.02 |
| T3 (+10, −55, 40) | −15.90 | +10.30 | 79.06 |

For each fixed marker m, the predicted MRI position is Rz(roll)m + (0,0,s). Insertion moves the needle independently of the marker-bearing shaft. The marker positions are therefore the same immediately before and after insertion if the shaft holds its pose.

| Pose | M1 (x, y, z), mm | M2 (x, y, z), mm | M3 (x, y, z), mm |
|---|---|---|---|
| Home | (0, −60, −100) | (0, 0, −100) | (0, −10, −20) |
| T1 | (−11.77, −58.83, −95.99) | (0, 0, −95.99) | (−1.96, −9.81, −15.99) |
| T2 | (9.86, −59.18, −105.83) | (0, 0, −105.83) | (1.64, −9.86, −25.83) |
| T3 | (10.73, −59.03, −115.90) | (0, 0, −115.90) | (1.79, −9.84, −35.90) |

## MRI verification sequence

1. Identify the target on the cross-sectional image. Set translation and shaft roll with the needle retracted.
2. Acquire the three frequency-encoded profiles. Localize and label M1 through M3, compare their MRI coordinates to the row for this target and register them to recover the observed shaft pose. Inspect individual residuals and the resulting predicted trajectory. Recheck alignment if inconsistent.
3. With the shaft held fixed, insert to the calculated depth. Acquire a new cross-sectional MRI image showing the tip and lesion. Measure their 3D centre separation in the same frame and apply the 3 mm coverage criterion from Stage 3.
4. In the simulation, the home view contains the retracted tip at Ctr. In all three inserted views the orange tip ring coincides with the corresponding lesion cross. The shaft spans shown are illustrative. Forward kinematics reproduces each target within 1e−10 mm per coordinate and registration recovers each commanded shaft pose. These checks use an ideal straight trajectory. The assignment supplies no post-insertion MRI images for an experimental error measurement.

![Home and three inserted configurations](../results/configurations.png)
Authors: Serhat Yaylacam, Elisa Goncalves
