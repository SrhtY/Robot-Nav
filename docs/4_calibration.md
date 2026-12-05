# Stage 4 | Needle calibration from MRI markers

## Motion and observations

Begin with coincident MRI and robot frames and the tip at Ctr. At each of the shaft settings below, insert from 0 to 60 mm in 1.25 mm steps. Retract to zero before changing the shaft setting and repeat with the same initial spin phase. Translation is along +z. Positive shaft roll follows the right-hand rule about +z.

| Sweep | Translation (mm) | Shaft roll (degrees) |
|---|---:|---:|
| 1 | 0 | 0 |
| 2 | 10 | 0 |
| 3 | 10 | 20 |
| 4 | 10 | −20 |

The step is one quarter of the 5 mm spin pitch. Sampling every full turn alone would observe only one bending direction. Multiple shaft settings test whether the estimator removes shaft motion. There are 49 marker acquisitions per sweep, giving 196 observations in total.

## Simulation

Depth d denotes physical insertion along the ideal central trajectory measured from Ctr, following Stage 2. In the shaft frame use unit direction u = (0, −sin α, cos α), transverse unit vector v = (1,0,0), and w = u × v. With φ = 2πd/5, the simulated tip is

    M4(d) = d u + 0.001 d² (v cos φ + w sin φ).

Both transverse vectors are perpendicular to u, so the prescribed sideways displacement has magnitude 0.001 d² mm. M1 through M3 use the assignment's fixed shaft coordinates. Transform all four points into MRI coordinates using the commanded shaft roll and translation. The CSV contains the resulting noiseless observations.

## Recovery using the observations

### 1. Registration and needle origin

At each acquisition, register M1 through M3 using Stage 1 and transform M4 back into the moving shaft frame. Subtract the average retracted tip position to express each observed tip relative to the needle origin. The estimator receives only marker observations and insertion depth, with a known spin pitch of 5 mm.

### 2. Central trajectory estimation

The observed tip position p at insertion depth d is modelled as the sum of forward insertion and two rotating lateral displacement components:

    p(d) = d u + d² cos(φ) a + d² sin(φ) b

where u is the unknown central direction and a and b are unknown bending component vectors. The spin phase is calculated as φ = 2πd/5.

Since the insertion depths and spin phases are known, this can be expressed as a linear least-squares problem AX = P. Each row of the design matrix A contains:

    [d, d² cos(φ), d² sin(φ)]

The rows of P contain the observed tip coordinates, and the rows of X contain the unknown vectors u, a and b.

Solve the system using `np.linalg.lstsq()`. Normalize the first row of the solution to obtain the central unit direction u. The needle angle relative to the shaft's central axis is calculated as arccos(u_z).

### 3. Lateral deflection estimation

For each observed tip position p, calculate its projection onto the recovered central axis:

    q = (p · u) u

The lateral deflection is the magnitude of the perpendicular displacement:

    δ = ‖p − q‖

This gives the measured lateral deflection at each insertion depth.

### 4. Quadratic coefficient estimation

Fit the measured lateral deflections to the quadratic model δ = k d² using least squares through the origin:

    k = Σ(d² δ) / Σ(d⁴)

The recovered coefficient and individual deflections are then compared against the prescribed simulation parameters.

## Results and scope

| Quantity | Prescribed | Recovered |
|---|---:|---:|
| Central angle | 45° | 45.00000000° |
| Quadratic coefficient | 0.001 /mm | 0.0010000000 /mm |
| Lateral deflection at 50 mm | 2.5 mm | 2.50000000 mm |

The largest absolute deflection error across the 196 observations was 2.84 × 10⁻¹⁴ mm, which is consistent with floating-point rounding. The figure shows agreement between the recovered deflections and the prescribed quadratic curve across all insertion depths.

A second simulation using 37° and 0.0007 /mm verified that the estimator responds to changes in both unknown parameters. An additional test using a straight needle with zero bending verified that the central angle can still be recovered when there is no lateral deflection.

The estimator assumes a known spin pitch, repeatable initial spin phase, quadratic bending and sufficient independent observations across different spin phases. These tests demonstrate numerical recovery under the ideal, noise-free simulation. Performance under marker localization noise or other bending models has not been evaluated.

![Recovered deflection and prescribed curve](../results/deflection.png)

Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal