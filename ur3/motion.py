import math
import threading
import time
import config


class RobotError(Exception):
    pass


class Stopped(RobotError):
    pass


class EmptyPocket(RobotError):
    pass


class PocketFull(RobotError):
    pass


stop_event = threading.Event()


def wait_sim_seconds(robot, seconds):
    """Wait using SIMULATION time (the simulation runs faster than real time)."""
    start = robot.sim_time()
    while robot.sim_time() - start < seconds:
        if stop_event.is_set():
            raise Stopped("Stopped")
        time.sleep(0.02)


def distance(a, b):
    return math.dist(a[:3], b[:3])# only x, y, z (metres)


def move_to(robot, pose, check=None):
    """Send ONE target, then wait until the TCP is within 2 mm.
    'check' is an optional function that is called while waiting (e.g. collision check)."""
    robot.set_target(pose)
    start = robot.sim_time()
    while True:
        if stop_event.is_set():
            raise Stopped("Stopped")
        if robot.sim_state() != 17:
            raise RobotError("Simulation is not running")
        if robot.ik_status() == "out of reach":
            raise RobotError("Target is out of reach")
        if check:
            check()
        if distance(robot.get_tcp(), pose) < config.REACHED_DIST:
            return
        if robot.sim_time() - start > config.MOVE_TIMEOUT:
            raise RobotError("Target not reached in 10 s")
        time.sleep(0.05)


def go_home(robot):
    """First straight up to HOME height, then to HOME (never sideways when low)."""
    pose = robot.get_target()
    move_to(robot, config.with_z(pose, config.HOME[2]))
    move_to(robot, config.HOME)