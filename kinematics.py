"""Ideal robot kinematics. Distances are mm and shaft roll is in degrees."""
from math import asin, atan2, cos, degrees, hypot, isfinite, radians, sin, sqrt

SIN_45 = 1 / sqrt(2)
CENTER_RADIUS = 15 + 10 + 30
PROSTATE_RADIUS = 30


def forward(translation, roll, insertion):
    """Return (x, y, z) in the fixed home robot frame."""
    if not all(map(isfinite, (translation, roll, insertion))) or insertion < 0:
        raise ValueError("Joint values must be finite and insertion nonnegative.")
    angle = radians(roll)
    projection = insertion * SIN_45
    return (projection * sin(angle), -projection * cos(angle), translation + projection)


def inverse(x, y, z):
    """Return (translation, roll, insertion). On the shaft axis choose roll zero."""
    if not all(map(isfinite, (x, y, z))):
        raise ValueError("Target coordinates must be finite.")
    radius = hypot(x, y)
    roll = degrees(atan2(x, -y)) if radius else 0.0
    return (z - radius, roll, radius / SIN_45)


def workspace_limits(center_z=55.0):
    """Smallest coordinate-wise joint intervals covering the spherical target."""
    if not isfinite(center_z):
        raise ValueError("The axial centre coordinate must be finite.")
    half_roll = degrees(asin(PROSTATE_RADIUS / CENTER_RADIUS))
    middle = center_z - CENTER_RADIUS
    half_travel = sqrt(2) * PROSTATE_RADIUS
    return {
        "translation_mm": (middle - half_travel, middle + half_travel),
        "roll_deg": (-half_roll, half_roll),
        "insertion_mm": ((CENTER_RADIUS - PROSTATE_RADIUS) / SIN_45,
                         (CENTER_RADIUS + PROSTATE_RADIUS) / SIN_45),
    }

# Authors: Serhat Yaylacam, Elisa Goncalves
