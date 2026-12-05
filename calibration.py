"""Estimate needle angle and lateral deflection from MRI markers."""

import numpy as np
from registration import mri_to_robot

PITCH = 5.0


def calibrate(depth, markers):
    """Return the central unit vector, lateral deflections and quadratic coefficient."""

    depth = np.asarray(depth, dtype=float)
    markers = np.asarray(markers, dtype=float)

    # Validate the input observations
    if depth.ndim != 1 or markers.shape != (len(depth), 4, 3):
        raise ValueError("Expected one depth and four 3D markers per observation.")

    if not np.isfinite(depth).all() or not np.isfinite(markers).all():
        raise ValueError("Depths and marker coordinates must be finite.")

    if (depth < 0).any():
        raise ValueError("Insertion depths must be nonnegative.")

    if not (depth == 0).any():
        raise ValueError("A retracted observation is required.")

    # Transform each observed needle tip into the robot frame
    tips = []

    for points in markers:
        transform = mri_to_robot(points[:3])

        rotation = transform[:3, :3]
        translation = transform[:3, 3]

        tip = rotation @ points[3] + translation
        tips.append(tip)

    tips = np.array(tips)

    # Express tip positions relative to the needle origin
    origin = tips[depth == 0].mean(axis=0)
    tips = tips - origin

    # Calculate the needle spin angle at each depth
    phase = 2 * np.pi * depth / PITCH

    # Construct the least-squares design matrix
    A = np.column_stack((
        depth,
        depth**2 * np.cos(phase),
        depth**2 * np.sin(phase)
    ))

    if np.linalg.matrix_rank(A) < 3:
        raise ValueError("Insufficient independent observations for calibration.")

    # Estimate central direction and bending components
    solution = np.linalg.lstsq(A, tips, rcond=None)[0]

    # Extract + normalize central needle direction
    axis = solution[0]
    axis = axis / np.linalg.norm(axis)

    # Project each tip onto central needle axis
    projections = np.outer(tips @ axis, axis)

    # Calculate perpendicular distances from axis
    lateral = np.linalg.norm(tips - projections, axis=1)

    # Fit lateral deflection to the model delta = k * depth^2
    squared_depth = depth**2

    coefficient = (
        np.dot(squared_depth, lateral)
        / np.dot(squared_depth, squared_depth)
    )

    return axis, lateral, coefficient


# Authors: Serhat Yaylacam, Elisa Goncalves, Akshay Kapal
