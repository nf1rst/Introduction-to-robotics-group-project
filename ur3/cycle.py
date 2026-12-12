import config
from motion import (move_to, wait_sim_seconds, RobotError, EmptyPocket, PocketFull)

info = {"mode": "MANUAL", "step": "-"}


def step(text, log=None):
    info["step"] = text


def move_workpiece(robot, number, src, dst):
    pick_up = config.pose_up("Buffer1", src)
    pick_down = config.pose_down("Buffer1", src)
    place_up = config.pose_up("Buffer2", dst)
    place_down = config.pose_down("Buffer2", dst)
    name = f"WP{number} B1 Pos{src} -> B2 Pos{dst}"

    step(f"{name}: 1 above Buffer1")
    move_to(robot, pick_up)

    step(f"{name}: 2 down to pick")
    move_to(robot, pick_down)

    step(f"{name}: 3 vacuum on")
    robot.vacuum(True)
    wait_sim_seconds(robot, 0.5)
    if not robot.vacuum_ok(): # nothing was picked up
        robot.vacuum(False)
        move_to(robot, pick_up)
        raise EmptyPocket(f"Buffer1 Pos{src} is empty - skipping")

    step(f"{name}: 4 up with workpiece")
    move_to(robot, pick_up)
    if not robot.vacuum_ok():
        raise RobotError("Workpiece lost while lifting")

    step(f"{name}: 5 above Buffer2")
    move_to(robot, place_up)
    if not robot.vacuum_ok():
        raise RobotError("Workpiece lost while moving")

    step(f"{name}: 6 down to place")

    def collision_check():
        if robot.tool_contact():
            raise PocketFull(f"Buffer2 Pos{dst} is full (collision)")

    try:
        move_to(robot, place_down, check=collision_check)
    except PocketFull:
        move_to(robot, place_up)
        raise

    step(f"{name}: 7 release")
    robot.vacuum(False)
    robot.exhaust(True)
    wait_sim_seconds(robot, 0.5)
    robot.exhaust(False)
    if robot.vacuum_ok():
        raise RobotError("Workpiece did not drop")

    step(f"{name}: 8 up")
    move_to(robot, place_up)


def run_cycle(robot, log):
    if robot.get_signal("MB22_GripperAirIn"):
        raise RobotError("Vacuum is on. Start only with an empty gripper.")

    step("Down from HOME to approach height")
    move_to(robot, config.with_z(config.HOME, config.APPROACH_Z))

    for number, (src, dst) in enumerate(config.JOBS, start=1):
        try:
            move_workpiece(robot, number, src, dst)
        except EmptyPocket as e:
            log(str(e))

    step("Back to HOME")
    move_to(robot, config.with_z(config.HOME, config.APPROACH_Z))
    move_to(robot, config.HOME)
    step("Done")
    log("Cycle finished")