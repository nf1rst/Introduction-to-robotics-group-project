import tkinter as tk
from robot import Robot
from gui import App

try:
    robot = Robot()
except Exception as e:
    raise SystemExit(f"Could not connect: {e}")

root = tk.Tk()
App(root, robot)
root.mainloop()