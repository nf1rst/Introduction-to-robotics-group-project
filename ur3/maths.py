import math
import numpy as np


def base_to_world(p):
    x, y, z = p[0] * 1000, p[1] * 1000, p[2] * 1000
    return [-199.88 - y, 150.09 + x, 216.97 + z]


def base_to_user(p):
    x, y, z = p[0] * 1000, p[1] * 1000, p[2] * 1000
    return [-229.88 - y, 530.09 + x, 26.97 + z]


def user_step_to_base(axis, mm):
    """A move of 'mm' along a /User axis -> the same move as a change of the base x, y, z (metres).
    User X = -base Y, User Y = +base X, User Z = +base Z."""
    m = mm / 1000
    if axis == "X":
        return [0, -m, 0]
    if axis == "Y":
        return [m, 0, 0]
    return [0, 0, m]


def rotvec_to_matrix(v):
    """Rodrigues formula: axis * angle -> 3x3 matrix."""
    v = np.array(v, dtype=float)
    angle = np.linalg.norm(v)
    if angle < 1e-9:
        return np.eye(3)
    k = v / angle
    K = np.array([[0, -k[2], k[1]],
                  [k[2], 0, -k[0]],
                  [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(angle) * K + (1 - math.cos(angle)) * (K @ K)


def matrix_to_rotvec(R):
    """3x3 matrix -> axis * angle."""
    angle = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    if angle < 1e-9:
        return [0.0, 0.0, 0.0]
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    if angle > math.pi - 1e-6:
        B = (R + np.eye(3)) / 2
        i = int(np.argmax(np.diag(B)))
        axis = B[:, i] / math.sqrt(B[i, i])
        if np.dot(axis, v) < 0:
            axis = -axis
    else:
        axis = v / (2 * math.sin(angle))
    return list(axis * angle)


def rotate_about_base_axis(pose, axis_name, angle_rad):
    """Turn the TCP around a base axis (X, Y or Z) that passes through the TCP."""
    axis = {"X": [1, 0, 0], "Y": [0, 1, 0], "Z": [0, 0, 1]}[axis_name]
    R = rotvec_to_matrix(pose[3:6])
    R_turn = rotvec_to_matrix(np.array(axis) * angle_rad)
    new_rotvec = matrix_to_rotvec(R_turn @ R)    
    return list(pose[:3]) + new_rotvec