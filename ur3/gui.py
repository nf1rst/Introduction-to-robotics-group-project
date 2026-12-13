# gui.py - the window. Shows the robot state and has all the buttons.
import queue
import threading
import tkinter as tk
from tkinter import ttk

import config
import cycle
import manual
import maths
import motion
from motion import Stopped


class App:
    def __init__(self, root, robot):
        self.root = root
        self.robot = robot
        self.busy = False #True while a background task (cycle / HOME) runs
        self.messages = queue.Queue()# threads put messages here, the GUI shows them
        self.manual_buttons = []
        root.title("UR3 control")
        self.build_window()
        self.update() # start the refresh loop

    # ------------------------------------------------------------ layout
    def build_window(self):
        self.vars = {}
        for name in ["conn", "sim", "mode", "step", "joints", "tcp", "user", "world",
                     "vacuum", "gripped", "ik"]:
            self.vars[name] = tk.StringVar(value="-")

        # --- state panel ---
        state = ttk.LabelFrame(self.root, text="State")
        state.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        rows = [("Connection", "conn"), ("Simulation", "sim"), ("Mode", "mode"), ("Cycle step", "step"),
                ("Joints UR [deg]", "joints"), ("TCP base [mm, rad]", "tcp"),
                ("TCP /User [mm]", "user"), ("TCP world [mm]", "world"),
                ("Vacuum / exhaust / holding", "vacuum"), ("Gripped workpiece", "gripped"),
                ("ikStatus / toolContact", "ik")]
        for i, (label, key) in enumerate(rows):
            ttk.Label(state, text=label).grid(row=i, column=0, sticky="w")
            ttk.Label(state, textvariable=self.vars[key], width=80).grid(row=i, column=1, sticky="w")

        # --- simulation buttons ---
        simf = ttk.LabelFrame(self.root, text="Simulation")
        simf.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ttk.Button(simf, text="Play", command=self.robot.play).pack(side="left")
        ttk.Button(simf, text="Pause", command=self.robot.pause).pack(side="left")
        ttk.Button(simf, text="Stop", command=self.robot.stop_sim).pack(side="left")

        # --- manual panel ---
        man = ttk.LabelFrame(self.root, text="Manual mode")
        man.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

        self.mm = tk.StringVar(value="5")
        self.deg = tk.StringVar(value="5")
        self.frame = tk.StringVar(value="Base")
        self.own_math = tk.BooleanVar(value=True)
        ttk.Label(man, text="Step mm").grid(row=0, column=0)
        ttk.Combobox(man, textvariable=self.mm, values=["1", "5", "10"], width=4).grid(row=0, column=1)
        ttk.Label(man, text="Step deg").grid(row=0, column=2)
        ttk.Combobox(man, textvariable=self.deg, values=["1", "5"], width=4).grid(row=0, column=3)
        ttk.Label(man, text="Move axes of").grid(row=0, column=4)
        ttk.Combobox(man, textvariable=self.frame, values=["Base", "User"], width=6).grid(row=0, column=5)
        ttk.Checkbutton(man, text="own rotation math", variable=self.own_math).grid(row=0, column=6)

        for i, axis in enumerate(["X", "Y", "Z"]):
            self.add_button(man, f"-{axis}", lambda a=axis: self.on_move(a, -1), 1, i * 2)
            self.add_button(man, f"+{axis}", lambda a=axis: self.on_move(a, +1), 1, i * 2 + 1)
            self.add_button(man, f"-R{axis}", lambda a=axis: self.on_rotate(a, -1), 2, i * 2)
            self.add_button(man, f"+R{axis}", lambda a=axis: self.on_rotate(a, +1), 2, i * 2 + 1)

        self.add_button(man, "Vacuum ON", lambda: self.on_signal(self.robot.vacuum, True), 3, 0)
        self.add_button(man, "Vacuum OFF", lambda: self.on_signal(self.robot.vacuum, False), 3, 1)
        self.add_button(man, "Exhaust ON", lambda: self.on_signal(self.robot.exhaust, True), 3, 2)
        self.add_button(man, "Exhaust OFF", lambda: self.on_signal(self.robot.exhaust, False), 3, 3)
        self.add_button(man, "HOME", self.on_home, 3, 4)
        ttk.Button(man, text="STOP", command=self.on_stop).grid(row=3, column=5)   # always enabled

        # --- automatic panel ---
        auto = ttk.LabelFrame(self.root, text=f"Automatic mode (team {config.TEAM})")
        auto.grid(row=3, column=0, padx=5, pady=5, sticky="ew")
        ttk.Button(auto, text="Start", command=self.on_start).pack(side="left")
        ttk.Button(auto, text="Stop", command=self.on_stop).pack(side="left")

        # --- message line ---
        self.log_box = tk.Text(self.root, height=8, width=90)
        self.log_box.grid(row=4, column=0, padx=5, pady=5)

    def add_button(self, parent, text, command, row, col):
        b = ttk.Button(parent, text=text, command=command)
        b.grid(row=row, column=col)
        self.manual_buttons.append(b)

    # ------------------------------------------------------------ messages
    def log(self, text):
        self.messages.put(text)              # safe to call from any thread

    def sim_running(self):
        if self.robot.sim_state() != 17:
            self.log("Simulation is not running - press Play first")
            return False
        return True

    def on_move(self, axis, sign):
        if self.sim_running():
            manual.move_step(self.robot, axis, sign * float(self.mm.get()), self.frame.get())

    def on_rotate(self, axis, sign):
        if self.sim_running():
            manual.rotate_step(self.robot, axis, sign * float(self.deg.get()), self.own_math.get())

    def on_signal(self, function, value):
        if self.sim_running():
            function(value)

    def on_stop(self):
        motion.stop_event.set()              # tells the background task to stop
        try:
            self.robot.set_target(self.robot.get_tcp())# new goal = where we are now
        except Exception as e:
            self.log(f"Stop: {e}")

    def on_home(self):
        if self.sim_running():
            self.run_task(lambda: motion.go_home(self.robot), automatic=False)

    def on_start(self):
        if self.sim_running():
            self.run_task(lambda: cycle.run_cycle(self.robot, self.log), automatic=True)

    # ------------------------------------------------------------ background task
    def run_task(self, function, automatic):
        #Run 'function' in its own thread so the window does not freeze
        if self.busy:
            self.log("Robot is busy")
            return
        self.busy = True
        motion.stop_event.clear()
        if automatic:
            cycle.info["mode"] = "AUTOMATIC"

        def work():
            try:
                function()
            except Stopped:
                self.log("Stopped")
            except Exception as e:# any error becomes a message, the app does not crash
                self.log(f"ERROR: {e}")
            finally:
                cycle.info["mode"] = "MANUAL"
                self.busy = False

        threading.Thread(target=work, daemon=True).start()

    # refresh (5x per second)
    def update(self):
        r = self.robot
        try:
            state = r.sim_state()
            self.vars["sim"].set({0: "stopped", 17: "running", 8: "paused"}.get(state, str(state)))
            self.vars["conn"].set("connected")
            self.vars["mode"].set(cycle.info["mode"])
            self.vars["step"].set(cycle.info["step"])

            joints = r.get_joints_ur()
            self.vars["joints"].set("  ".join(f"{a:7.2f}" for a in joints))

            if state == 17:# script functions only work while running
                p = r.get_tcp()
                self.vars["tcp"].set("  ".join(f"{v * 1000:8.1f}" for v in p[:3]) + "   |   "
                                     + "  ".join(f"{v:6.3f}" for v in p[3:]))
                self.vars["user"].set("  ".join(f"{v:8.1f}" for v in maths.base_to_user(p)))
                self.vars["world"].set("  ".join(f"{v:8.1f}" for v in maths.base_to_world(p)))
                self.vars["ik"].set(f"{r.ik_status()} / contact={r.tool_contact()}")
            else:
                for key in ["tcp", "user", "world", "ik"]:
                    self.vars[key].set("(simulation not running)")

            self.vars["vacuum"].set(f"vacuum={r.get_signal('MB22_GripperAirIn')}  "
                                    f"exhaust={r.get_signal('MB23_GripperAirOut')}  "
                                    f"holding={r.vacuum_ok()}")
            self.vars["gripped"].set(r.get_text("grippedWorkpiece") or "(none)")
        except Exception as e:
            self.vars["conn"].set(f"problem: {e}")

        # buttons for manual mode are off during the automatic cycle
        st = "disabled" if cycle.info["mode"] == "AUTOMATIC" else "normal"
        for b in self.manual_buttons:
            b.configure(state=st)

        # show new messages
        while not self.messages.empty():
            self.log_box.insert("end", self.messages.get() + "\n")
            self.log_box.see("end")

        self.root.after(200, self.update)