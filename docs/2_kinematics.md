# Stage 2 | Workspace and robot kinematics

## Model and dimensions

Use the fixed home robot frame from Stage 1. Translation s follows +z, positive shaft roll θ follows the right-hand rule about +z, and L is physical needle feed along the ideal straight line from Ctr. At home all three joints are zero. At zero roll the needle travels toward −y and +z at 45°. The assignment diagram writes M4 = (0, −depth, depth). Here that coordinate depth is L/√2. A feed measured from where the needle emerges from the shaft surface has a different zero, offset by 15√2 mm. The needle’s spin about its own axis does not affect a straight tip trajectory.

Model the shaft and the 10 mm rectal wall as tangent to the spherical target in the central yz section. The shaft radius is 15 mm. Thus the sphere centre is C = (0, −55, z_c) mm, where 55 = 15 + 10 + 30. The diagram gives no numerical axial centre coordinate. Choose z_c = 55 mm so that a straight needle at zero shaft translation and roll passes through C. A different axial placement shifts both translation limits by z_c − 55 mm.

## Forward and inverse functions

Write ρ = L sin 45° = L/√2. The axial needle projection is also ρ. Rotating the radial vector (0,−ρ) through θ gives

    x = ρ sin θ
    y = −ρ cos θ
    z = s + ρ

For a desired point, invert directly:

    ρ = √(x²+y²)
    s = z − ρ
    θ = atan2(x, −y)
    L = √2 ρ

The Python interface uses degrees for roll. At ρ = 0 the roll is arbitrary and the function returns zero. These equations describe the entire ideal mechanism. The target sphere imposes the additional condition x² + (y+55)² + (z−z_c)² ≤ 900.

## Exact workspace limits

**Insertion.** The nearest and farthest radial distances are 55−30 = 25 and 55+30 = 85 mm. Both occur at z = z_c on the y axis. Multiplying by √2 gives the target insertion interval [35.355, 120.208] mm. Starting at the fully retracted home pose requires travel from 0 to 120.208 mm.

**Shaft roll.** In the xy projection the sphere is a disk of radius 30 centred 55 mm from the shaft axis. The extreme rays from the origin are tangent to that disk. The right triangle to either tangent point gives sin |θ|max = 30/55. The range is [−33.056°, +33.056°], a total rotation of 66.111°.

**Translation.** Every target obeys (ρ−55)² + (z−z_c)² ≤ 30² by the reverse triangle inequality in the xy plane. The whole bounding disk is attainable at x = 0, y = −ρ. Since s − (z_c−55) = (z−z_c) − (ρ−55), its extrema are ±30√2 by Cauchy-Schwarz. Equality occurs when (z−z_c, ρ−55) = ±(30/√2, −30/√2). Hence the exact travel is 60√2 = 84.853 mm. For the chosen home position the limits are [−42.426, +42.426] mm.

For each point in the sphere the inverse equations yield a joint triple inside these bounds, and substituting it into the forward equations reproduces the point. Each bound is attained, although arbitrary combinations of joint extrema can lead outside the sphere.

## Hand-calculated cases

Use the shared reference joints (s, θ, L) = (0, 0°, 52√2 mm). Its tip is at (0,−52,52) mm. Referencing the motion examples to this inserted pose allows shaft rotation alone to move the tip. A rotation of the fully retracted needle would leave the tip at Ctr.

| Motion from reference | Target (x,y,z), mm | s, mm | θ, deg | L, mm |
|---|---|---:|---:|---:|
| Translation only | (0,−52,62) | 10 | 0 | 52√2 |
| Rotation only | (20,−48,52) | 0 | +22.619865 | 52√2 |
| Translation and opposite rotation | (−20,−48,62) | 10 | −22.619865 | 52√2 |

For the rotated points, 20²+48² = 52², so sin |θ| = 5/13 and cos θ = 12/13. In the combined case the negative x selects the negative roll and 62−52 gives the 10 mm translation.

## Numerical checks

The inverse function returns the tabulated joints for all three targets, and the forward function returns all three targets from those joints. Both agree within 1e-12 and forward(inverse(target)) reproduces each target exactly.

To check the workspace limits, sample the prostate sphere on shells of radius 0, 10, 20 and 30 mm, with 31 polar and 60 azimuthal directions each, for 7,440 targets. Every inverse solution lies within the joint limits above. The largest round-trip error, |forward(inverse(target)) − target|, is 2.0 × 10⁻¹⁴ mm.

Authors: Serhat Yaylacam, Elisa Goncalves
