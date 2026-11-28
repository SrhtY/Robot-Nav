"""Verify independently calculated MRI observations and inverse transforms."""
import numpy as np
from registration import ROBOT_MARKERS, mri_to_robot

CASES = [
    ("Translation", [[10,-80,-70],[10,-20,-70],[10,-30,10]],
     [[1,0,0,-10],[0,1,0,20],[0,0,1,-30],[0,0,0,1]], [13,-16,35]),
    ("Rotation", [[0,100,-60],[0,100,0],[0,20,-10]],
     [[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]], [3,-5,4]),
    ("Combined", [[-88,-8,-55],[-88,-8,5],[-8,-8,-5]],
     [[0,1,0,8],[0,0,1,-5],[1,0,0,-12],[0,0,0,1]], [17,-5,9]),
]


def test_registration():
    for name, measured, expected, probe in CASES:
        transform = mri_to_robot(measured)
        np.testing.assert_allclose(transform, expected, rtol=0, atol=1e-10)
        recovered = (transform[:3, :3] @ np.array(measured).T).T + transform[:3, 3]
        residual = np.linalg.norm(recovered - ROBOT_MARKERS, axis=1).max()
        np.testing.assert_allclose(recovered, ROBOT_MARKERS, rtol=0, atol=1e-10)
        np.testing.assert_allclose(transform @ [*probe, 1], [3,4,5,1], rtol=0, atol=1e-10)
        print(f"{name}: PASS, largest marker residual {residual:.3e} mm")
        print(np.round(transform, 8))


if __name__ == "__main__":
    test_registration()

# Authors: Serhat Yaylacam, Elisa Goncalves
