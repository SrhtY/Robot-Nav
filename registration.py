"""Rigid registration of the three labeled end-effector markers, in millimetres."""
import numpy as np

ROBOT_MARKERS = np.array([[0., -60., -100.], [0., 0., -100.], [0., -10., -20.]])


def mri_to_robot(mri_markers):
    """Return F_robot<-MRI for homogeneous column vectors. Rows are M1, M2, M3."""
    observed = np.asarray(mri_markers, dtype=float)
    if observed.shape != (3, 3) or not np.isfinite(observed).all():
        raise ValueError("Supply three finite MRI coordinates for each of M1, M2 and M3.")

    mri_center = observed.mean(axis=0)
    robot_center = ROBOT_MARKERS.mean(axis=0)
    centered = observed - mri_center
    if np.linalg.matrix_rank(centered) < 2:
        raise ValueError("Three distinct, noncollinear markers are required.")

    covariance = centered.T @ (ROBOT_MARKERS - robot_center)
    u, _, vt = np.linalg.svd(covariance)
    correction = np.eye(3)
    correction[-1, -1] = np.linalg.det(vt.T @ u.T)
    rotation = vt.T @ correction @ u.T
    transform = np.eye(4)
    transform[:3, :3] = rotation
    transform[:3, 3] = robot_center - rotation @ mri_center
    return transform

# Authors: Serhat Yaylacam, Elisa Goncalves
