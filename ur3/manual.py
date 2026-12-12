import math
import maths

AXES = {"X": 0, "Y": 1, "Z": 2}


def move_step(robot, axis, mm, frame="Base"):
    """Move the TCP by 'mm' along X, Y or Z of the Base (or User) system."""
    pose = robot.get_target() # start from the TARGET, not the measured pose (gravity sag)
    if frame == "User":
        delta = maths.user_step_to_base(axis, mm)
    else:
        delta = [0, 0, 0]
        delta[AXES[axis]] = mm / 1000
    for i in range(3):
        pose[i] += delta[i]
    robot.set_target(pose)


def rotate_step(robot, axis, degrees, own_math=True):
    """Rotate the TCP around a Base axis through the TCP."""
    pose = robot.get_target()
    angle = math.radians(degrees)
    if own_math:
        new_pose = maths.rotate_about_base_axis(pose, axis, angle)
    else:
        vector = [0, 0, 0]
        vector[AXES[axis]] = 1
        new_pose = robot.rotate_with_scene(pose, vector, angle)
    robot.set_target(new_pose)