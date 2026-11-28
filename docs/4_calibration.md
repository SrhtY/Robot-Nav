# Stage 4 | Needle calibration from MRI markers

## Motion and observations

Begin with coincident MRI and robot frames and the tip at Ctr. At each of the shaft settings below, insert from 0 to 60 mm in 1.25 mm steps. Retract to zero before changing the shaft setting and repeat with the same initial spin phase. Translation is along +z. Positive shaft roll follows the right-hand rule about +z.

| Sweep | Translation (mm) | Shaft roll (degrees) |
|---|---:|---:|
| 1 | 0 | 0 |
| 2 | 10 | 0 |
| 3 | 10 | 20 |
| 4 | 10 | −20 |

The step is one quarter of the 5 mm spin pitch. Sampling every full turn alone would observe only one bending plane. Multiple shaft settings test whether the estimator removes shaft motion. There are 49 marker acquisitions per sweep.

## Simulation

Depth d denotes physical insertion along the ideal central trajectory measured from Ctr, following Stage 2. In the shaft frame use unit direction u = (0, −sin α, cos α), transverse unit vector v = (1,0,0), and w = u × v. With φ = 2πd/5, the simulated tip is

    M4(d) = d u + 0.001 d² (v cos φ + w sin φ).

Both transverse vectors are perpendicular to u, so the prescribed sideways displacement has magnitude 0.001 d² mm. M1 through M3 use the assignment’s fixed shaft coordinates. Transform all four points into MRI coordinates using the commanded shaft roll and translation. The CSV contains the resulting noiseless observations.

## Recovery using the observations

1. At each acquisition, register M1 through M3 using Stage 1 and transform M4 back into the moving shaft frame. Subtract the average retracted tip position. The estimator receives only marker observations and insertion depth.
2. Group tip vectors by spin phase. Within a single group the bending direction repeats. The vectors at different depths lie in a plane spanned by the unknown central axis and that group's lateral direction. Fit each plane through the retracted origin. Its unit normal is the right singular vector of the tip matrix associated with the smallest singular value.
3. The central axis is perpendicular to every fitted normal. Stack the four unit normals as rows, take the right singular vector with the smallest singular value, and orient it toward the inserted tip. The angle to the shaft is arccos(u_z). This step estimates the axis before fitting any quadratic coefficient.
4. For each observed tip vector p, compute its perpendicular distance δ = ‖p × u‖. Fit δ = k d² through zero by least squares, giving k = Σ(d² δ)/Σ(d⁴). Compare both the individual distances and the fitted coefficient with ground truth.

## Results and scope

| Quantity | Prescribed | Recovered |
|---|---:|---:|
| Central angle | 45° | 45.00000000° |
| Quadratic coefficient | 0.001 /mm | 0.0010000000 /mm |
| Lateral deflection at 50 mm | 2.5 mm | 2.50000000 mm |

The largest absolute error across the 196 observations was 5 × 10⁻¹⁴ mm, which is floating-point rounding. The figure overlays all sweeps, which coincide after registration. A second simulation using 37° and 0.0007 /mm verified that the estimator responds to changes in both unknowns. The estimator assumes repeatable spin phase, measurable bending and a fixed bending direction at each spin phase. These tests quantify numerical recovery for the ideal simulation.

![Recovered deflection and prescribed curve](../results/deflection.png)

Authors: Serhat Yaylacam, Elisa Goncalves
