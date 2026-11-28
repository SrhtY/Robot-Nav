"""Reproduce Stage 2 ground truth checks and sample the largest prostate."""
from math import acos, cos, dist, pi, sin, sqrt
from kinematics import forward, inverse, workspace_limits
import numpy as np


def test_kinematics():
    # Independent joint values from a 5-12-13 triangle. Hold insertion fixed.
    roll = 22.61986494804043
    length = 52 * sqrt(2)
    cases = [
        ("Translation only", (0, -52, 62), (10, 0, length)),
        ("Rotation only", (20, -48, 52), (0, roll, length)),
        ("Combined", (-20, -48, 62), (10, -roll, length)),
    ]
    center = (0, -55, 55)
    for name, target, expected in cases:
        assert dist(target, center) <= 30
        np.testing.assert_allclose(inverse(*target), expected, rtol=0, atol=1e-12)
        np.testing.assert_allclose(forward(*expected), target, rtol=0, atol=1e-12)
        error = dist(forward(*inverse(*target)), target)
        print(f"{name}: PASS, round-trip error {error:.3g} mm")

    limits = workspace_limits()
    print(limits)
    worst = 0
    count = 0
    for radius in (0, 10, 20, 30):
        for i in range(31):
            polar = acos(1 - 2 * i / 30)
            for j in range(60):
                angle = 2 * pi * j / 60
                point = (radius * sin(polar) * cos(angle),
                         -55 + radius * sin(polar) * sin(angle),
                         55 + radius * cos(polar))
                joints = inverse(*point)
                for value, (low, high) in zip(joints, limits.values()):
                    assert low - 1e-10 <= value <= high + 1e-10
                worst = max(worst, dist(forward(*joints), point))
                count += 1
    assert worst < 1e-10
    print(f"{count} sampled configurations: largest round-trip error {worst:.3g} mm")


if __name__ == "__main__":
    test_kinematics()

# Authors: Serhat Yaylacam, Elisa Goncalves
