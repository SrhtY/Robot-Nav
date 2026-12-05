"""Recover the needle angle and quadratic bending from simulated MRI marker observations."""
import numpy as np
from calibration import calibrate
from calibration_demo import simulate


def test_recovers_prescribed_needle():
    settings, markers = simulate(45, 0.001)
    depth = settings[:, 2]
    axis, lateral, coefficient = calibrate(depth, markers)
    angle = np.rad2deg(np.arccos(np.clip(axis[2], -1, 1)))
    np.testing.assert_allclose([angle, coefficient], [45, 0.001], rtol=0, atol=1e-10)
    np.testing.assert_allclose(lateral, 0.001 * depth**2, rtol=0, atol=1e-10)
    np.testing.assert_allclose(lateral[depth == 50], 2.5, rtol=0, atol=1e-10)


def test_responds_to_other_needles():
    # A different angle and bending law guards against returning nominal values.
    settings, markers = simulate(37, 0.0007)
    axis, _, coefficient = calibrate(settings[:, 2], markers)
    angle = np.rad2deg(np.arccos(np.clip(axis[2], -1, 1)))
    np.testing.assert_allclose([angle, coefficient], [37, 0.0007], rtol=0, atol=1e-10)

def test_straight_needle():
    settings, markers = simulate(45, 0)
    depth = settings[:, 2]

    axis, lateral, coefficient = calibrate(depth, markers)
    angle = np.rad2deg(np.arccos(np.clip(axis[2], -1, 1)))

    np.testing.assert_allclose(angle, 45, rtol=0, atol=1e-10)
    np.testing.assert_allclose(coefficient, 0, rtol=0, atol=1e-10)
    np.testing.assert_allclose(lateral, 0, rtol=0, atol=1e-10)


if __name__ == "__main__":
    test_recovers_prescribed_needle()
    test_responds_to_other_needles()
    test_straight_needle()

# Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal
