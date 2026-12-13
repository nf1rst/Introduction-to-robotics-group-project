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

If CoppeliaSim and the needed file is not prepared before runing the main.py script, the process will have to be manually killed wiht `taskkill /IM python.exe /F`

### Using the application 

#### Simulation control 

Once started, a window containing the controls will open 

To start working and moving the robot, press Play under Simulation - this start the simulation in Coppelia. Without this the console will print the instructions to start the simulation first 

The simulation can be paused and resumed by pressing Pause and resumed by clicking Play again

The simulation can be stopped by pressing Stop - the robot then returns to the home position

#### Robot control - automatic 

To instruct the robot to execute pick and place with the work pieces specifies in the config.py, make sure the simulation is running and then press Start under Automatic Mode

The robot will mode the 3 selected work pieces to their place in the other buffer and then stop 

#### Robot control - manual 

To manually move the robot, the user can choose the magnitude of movement and rotation (1, 5, 10) and the coordinate system in which the changes will be applied

The vacuum and the exhaust can be manually turn on and off to grab things (state of the equipment can be seen in the top part of the screen)

Clicking the HOME button under Manual Mode will move the robot back into HOME position

## UR3 documentation

For GUI Tkinter was used for simplicity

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

## 2. Robot.py

#### 1.1 Simulation control

| Function name  | Description | Params|
|-------|-----|-----|
| sim_state | Returns the current state of the simulation (0=stopped, 8=pause, 17=running)| x|
| sim_time | Returns the internal simulation time  | x|
| play | Starts the simulation  | x|
| pause | Pauses the simulation  | x|
| stop_sim | Stops the simulation  | x|
| play | Starts the simulation  | x|

#### 2.2 TCP pose 

| Function name  | Description | Params |
|-------|-----| -----| 
| _call | Calls existing script functions (internal)| name, *args|
| set_target | Sets a new target to reach   | pose|
| get_tcp | Gets the TCP pose  | x|
| get_target | Get the IK target pose (for manual steps)  | x|
| rotate_with_scene | Rotates the pose around a base axis through the TCP using scene  | pose, axis,angle|

#### 2.3  Joints 


| Function name  | Description | Params |
|-------|-----|-----|
| get_joints_ur | Gets six joint angles | x|
| set_signal | Sets signals (internal)   | name, value|
| get_signal | Gets Gets the signal (internal) | name| 
| get_text | Get text (internal) | name |
| vacuum | Gripper air in (pick up) | on  | 
| exhaust | Gripper air out (let go) | on  | 
| vacuum_ok | If true, gripper is holding a workpiece | x  |
| tool_contact | If true, somethig is touching| x  | 
| ik_status | Returns: ok, out of react, ik off or " " | x  | 

## 3. Motion

| Function name  | Description | Params |
|-------|-----|-----|
| wait_sim_seconds | Wait using simulation time  | robot, seconds |
| distance | Returns distance in meters | a,b |
| move_to | Moves robot to a pose, check is optional  | robot, pose, check=None|
| go_to_home | Return robot to home position | robot|

## 4. Cycle 

| Function name  | Description | Params |
|-------|-----|-----|
| step | Logs the steps for terminal output | text, log=None |
| move_workpiece | Moves the workpiece from buffer1 to buffer2 (internal) | robot, number, src, dest |
| run_cycle | Checks the vacuum state,  moves the workpiece and returns home  | robot, log|


## 5. Manual.py

| Function name  | Description | Params |
|-------|-----|-----|
| move_step | Move TCP by mm along X, Y or Z of the base or user system|  robot, axis, mm, frame="Base"|
| rotate_step | Rotates the TCP around a Base axis through the TCP   | robot, axis, degrees, own_math=True |
| user_step_to_base | ? | axis, point| 
