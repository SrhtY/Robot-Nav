import numpy as np

from error_analysis import (
    CENTER,
    RADIUS,
    errors,
    workspace_points,
    permissible_mle
)


def test_zero_noise():
    rng = np.random.default_rng(3306)
    noise = rng.standard_normal((100, 3, 3))

    targets = workspace_points()

    tre = errors(0, noise, targets)

    np.testing.assert_allclose(tre, 0, rtol=0, atol=1e-10)


def test_workspace_points():
    targets = workspace_points()

    assert len(targets) == 925

    distances = np.linalg.norm(targets - CENTER, axis=1)

    assert np.all(distances <= RADIUS + 1e-10)


def test_threshold_interpolation():
    sigmas = np.array([0.0, 0.4, 0.5, 0.6])
    q95 = np.array([0.0, 2.4, 3.6, 4.8])

    result = permissible_mle(sigmas, q95)

    np.testing.assert_allclose(result, 0.45)

# Author: Akshay Kapal