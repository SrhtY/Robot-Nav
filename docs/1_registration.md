# Stage 1 | MRI-to-robot registration

![Robot axes, centre, fixed markers, needle and target sphere drawn to scale](../results/frame.png)

The robot origin is Ctr. Positive z follows the shaft toward its distal end. Positive y points toward the top of the diagram. The right-handed frame satisfies x = y × z. The home needle points toward negative y and positive z in the yz plane. The scanner has its own fixed right-handed frame. At ideal home its axes and origin coincide with the robot frame. Positive active rotations follow the right-hand rule. Distances are in mm.

| Fixed marker | x | y | z |
|---|---:|---:|---:|
| M1 | 0 | -60 | -100 |
| M2 | 0 | 0 | -100 |
| M3 | 0 | -10 | -20 |

M4 moves with the needle and is reserved for needle calibration. The three fixed markers lie in a plane, but the two independent directions M2−M1 and M3−M1 and their cross product determine a full right-handed orientation.

## Estimator

Write each labeled observation as a column p in MRI and its known counterpart as q in robot coordinates. The transform acts as q = R p + t. Minimize the sum of squared 3D residuals over the three correspondences with equal weight. With p̄ and q̄ denoting centroids, form H = Σ (pᵢ−p̄)(qᵢ−q̄)ᵀ. For H = U S Vᵀ, the proper rotation is R = V diag(1,1,det(VUᵀ)) Uᵀ. This determinant correction enforces a right-handed rotation. Set t = q̄ − R p̄ so the centroids coincide. Place R and t in the top three rows of a 4 × 4 matrix with final row (0,0,0,1).

## Independent hand calculations

Each row gives the pose used to construct observations and the inverse mapping expected from the program. Lowercase coordinates are in robot space and uppercase coordinates are in MRI space.

| Test | Robot to MRI, (X,Y,Z) | MRI to robot, (x,y,z) |
|---|---|---|
| Translation | (x+10, y−20, z+30) | (X−10, Y+20, Z−30) |
| Rotation, +90° about x | (x, −z, y) | (X, Z, −Y) |
| Combined, +120° about (1,1,1) then shift (12,−8,5) | (z+12, x−8, y+5) | (Y+8, Z−5, X−12) |

Translation isolates the offset sign. Rotation isolates the axis and rotation direction. The combined test permutes all axes, so applying the translation in the wrong frame changes the result. For example, substituting M1 = (0,−60,−100) into the combined pose gives (−88,−8,−55). Applying the inverse gives (−8+8, −55−5, −88−12) = (0,−60,−100).

| Test | Observed M1 | Observed M2 | Observed M3 |
|---|---|---|---|
| Translation | (10,−80,−70) | (10,−20,−70) | (10,−30,10) |
| Rotation | (0,100,−60) | (0,100,0) | (0,20,−10) |
| Combined | (−88,−8,−55) | (−88,−8,5) | (−8,−8,−5) |

The verifier compares all 16 transform entries with hand-calculated matrices, maps every marker back into robot coordinates, and checks an off-plane point at (3,4,5) mm. The off-plane point checks the orientation perpendicular to the marker plane. All checks use absolute tolerance 1e-10 and zero relative tolerance.

All three cases pass. Every transform matches its hand-calculated matrix, and the largest marker residual after mapping back to robot coordinates is 2.0 × 10⁻¹⁴ mm (translation), 1.4 × 10⁻¹⁴ mm (rotation) and 1.4 × 10⁻¹⁴ mm (combined), which is floating-point rounding.

Authors: Serhat Yaylacam, Elisa Goncalves
