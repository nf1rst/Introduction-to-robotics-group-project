# robot.py - the ONLY file that talks to CoppeliaSim.
# Other files call these simple methods and never use "sim" directly.
import math
import threading
from coppeliasim_zmqremoteapi_client import RemoteAPIClient
import config


class Robot:
    def __init__(self):
        # The GUI thread and the cycle thread both use the robot,
        # so we use a lock: only one call to the simulator at a time.
        self.lock = threading.RLock()
        client = RemoteAPIClient("localhost", config.PORT)
        self.sim = client.require("sim")
        sim = self.sim

        # Check that the correct scene tab is active
        self.ik = sim.getObject("/UR3/ik_tcp", {"noError": True})
        if self.ik == -1:
            raise RuntimeError("Open the scene 'Industrijska robotika - projekt.ttt' in CoppeliaSim")

        self.robot = sim.getObject("/UR3")
        self.base = sim.getObject("/UR3/base")
        self.ik_target = sim.getObject("/UR3/base/ik_target")
        self.joints = [sim.getObject(f"/UR3/joint{i}") for i in range(1, 7)]

    # ---------- simulation control ----------
    def sim_state(self):          # 0 = stopped, 17 = running, 8 = paused
        with self.lock:
            return self.sim.getSimulationState()

    def sim_time(self):
        with self.lock:
            return self.sim.getSimulationTime()

    def play(self):
        with self.lock:
            self.sim.startSimulation()

    def pause(self):
        with self.lock:
            self.sim.pauseSimulation()

    def stop_sim(self):
        with self.lock:
            self.sim.stopSimulation()

    # ---------- TCP pose ----------
    def _call(self, name, *args):
        with self.lock:
            return self.sim.callScriptFunction(name, self.ik, *args)

    def set_target(self, pose):
        #Send a new goal [x,y,z,rx,ry,rz] (base system). Returns immediately
        self._call("setTargetUR", pose)

    def get_tcp(self):
        #Real (measured) TCP pose. A bit lower than the target because of gravity
        return self._call("getTcpUR")

    def get_target(self):
        #The pose we asked for (IK target). Manual steps start from this
        with self.lock:
            pose = self.sim.getObjectPose(self.ik_target, self.base)
        return self._call("poseToUr", pose)

    def rotate_with_scene(self, pose, axis, angle):
        #Rotate pose around a base axis through the TCP using the scene's functions
        p7 = self._call("urToPose", pose)
        with self.lock:
            p7 = self.sim.rotateAroundAxis(p7, axis, p7[0:3], angle)
        return self._call("poseToUr", p7)

    def get_joints_ur(self):
        # Six joint angles in degrees, in the UR convention
        angles = []
        with self.lock:
            for joint, offset in zip(self.joints, config.JOINT_OFFSETS):
                a = math.degrees(self.sim.getJointPosition(joint)) - offset
                angles.append((a + 180) % 360 - 180)   # keep between -180 and 180
        return angles

    def set_signal(self, name, value):
        with self.lock:
            self.sim.setBoolProperty(self.robot, "customData." + name, value)

    def get_signal(self, name):
        with self.lock:
            return self.sim.getBoolProperty(self.robot, "customData." + name)

    def get_text(self, name):
        with self.lock:
            return self.sim.getStringProperty(self.robot, "customData." + name)

    def vacuum(self, on):
        self.set_signal("MB22_GripperAirIn", on)

    def exhaust(self, on):
        self.set_signal("MB23_GripperAirOut", on)

    def vacuum_ok(self):          # True = gripper is holding a workpiece
        return self.get_signal("BG22_VacuumOK")

    def tool_contact(self):       # True = something is touching
        return self.get_signal("toolContact")

    def ik_status(self):          # "ok", "out of reach", "ik off" or ""
        return self.get_text("ikStatus")