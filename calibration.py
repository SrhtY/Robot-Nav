"""Needle calibration from labeled MRI points and the insertion encoder."""
import numpy as np
from registration import mri_to_robot

PITCH = 5.0


def calibrate(depth, markers):
    """Return the central unit vector, perpendicular distances and quadratic coefficient.

    depth has shape (n,) in mm. markers has shape (n,4,3), ordered M1 to M4.
    Depth is sampled on quarter turns, starting at a repeatable zero phase.
    """
    depth = np.asarray(depth, dtype=float)
    markers = np.asarray(markers, dtype=float)
    if depth.ndim != 1 or markers.shape != (len(depth), 4, 3):
        raise ValueError("Expected one depth and four 3D markers per observation.")
    if not np.isfinite(markers).all() or not np.isfinite(depth).all() or (depth < 0).any():
        raise ValueError("Coordinates and depths must be finite, and depths nonnegative.")
    quarter_turn = depth / (PITCH / 4)
    if not np.allclose(quarter_turn, quarter_turn.round(), atol=1e-8, rtol=0):
        raise ValueError("Depths must fall on quarter-turn increments.")
    tips = []
    for points in markers:
        frame = mri_to_robot(points[:3])
        tips.append(frame[:3, :3] @ points[3] + frame[:3, 3])
    tips = np.array(tips)
    if not (depth == 0).any():
        raise ValueError("A retracted observation is required to locate the tip origin.")
    tips -= tips[depth == 0].mean(axis=0)
    phase = quarter_turn.round().astype(int) % 4
    normals = []
    for group in range(4):
        samples = tips[(phase == group) & (depth > 0)]
        if len(samples) < 3 or np.linalg.matrix_rank(samples, tol=1e-9) < 2:
            raise ValueError("Each spin phase needs measurable bending at several depths.")
        _, _, vt = np.linalg.svd(samples, full_matrices=False)
        normals.append(vt[-1])
    if np.linalg.matrix_rank(normals, tol=1e-9) < 2:
        raise ValueError("At least two independent bending planes are required.")
    _, _, vt = np.linalg.svd(normals, full_matrices=False)
    axis = vt[-1]
    if np.dot(tips[depth.argmax()], axis) < 0:
        axis = -axis
    lateral = np.linalg.norm(np.cross(tips, axis), axis=1)
    squared_depth = depth ** 2
    coefficient = np.dot(squared_depth, lateral) / np.dot(squared_depth, squared_depth)
    return axis, lateral, coefficient

# Authors: Serhat Yaylacam, Elisa Goncalves
