## UR3 

Task: Moving 3 selected Workpieces from Buffer1 to Buffer2 - location of the drop off depends on the assigned group   

The UR3 robot uses a vacuum gripper for pick and place  

The application has two work modes: automatic and manual 

## Starting the application 

1. Inside the ur3 folder create a virtual environment with `python -m venv .venv`

2. Enter the virual environment with `source .venv/bin/activate` on Linux and `.venv\Scripts\activate` on Windows

3. Run `pip install -r requirements.txt`

4. Open CoppeliaSim and import Industrijska_robotika_-_projekt.ttt to an active scene

5. Run `python main.py`

## UR3 documentation

## 1. Maths.py 

#### Coordinate systems - input in meters, output in milimeters

| Function name  | Description | Params |
|-------|-----|-----|
| base_to_world | From base to world coordinate system | point|
| base_to_user | From base to user coordinate system   | point |
| user_step_to_base | ? | axis, point| 

#### Rotation vector <-> Rotation Matrix

| Function name  | Description | Params |
|-------|-----|-----|
| rotvec_to_matrix | From rot vector to rot matrix (axis*angle -> 3x3 matrix) | rotVector |
| matrix_to_rotvec | From rot matrix to rot vector (3x3 matrix -> angle*axis) | rotMtrix |
| rotate_about_base_axis | Turns the TCP around the base axis(X, Y or Z) | pose, axis_name, angle_rad| 