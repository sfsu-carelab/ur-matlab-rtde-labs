function s = lab6_settings()
%LAB6_SETTINGS  Every value that you measure or choose in Lab 6, in one place.
%
%   s = lab6_settings()
%
%   INPUT:  none
%   OUTPUT: s - a structure with one field per setting (s.robotIP, s.task, ...)
%
%   This is the ONLY file you edit in Lab 6. Every script of the lab reads its
%   values from here (Table 1 of the manual lists the scripts). Save the file
%   after every change.
%
%   Values that are still nan (not a number) are placeholders. A script stops
%   with a message, before any motion, when a value that it needs is still nan.

    %% ====================================================================
    %  CONNECTION
    %  ====================================================================
    s.robotIP    = "192.168.1.10";     % TODO: the IP address of your robot
    s.cobotName  = 'universalUR3e';    % 'universalUR5e', 'universalUR10e', ... on another model
    s.cameraName = 'RealSense';        % part of the camera name that webcamlist shows


    %% ====================================================================
    %  PYTHON (the policy runs in Python, MATLAB calls it)
    %  ====================================================================
    %  pythonExe: the Python that has Octo installed.  octoDir: the folder of
    %  the pretrained model. The two lines below are where lab6_setup_python
    %  puts them. Change them only if yours are somewhere else.
    home = char(java.lang.System.getProperty('user.home'));
    if ispc
        s.pythonExe = fullfile(home, 'vla-octo', 'win64', 'python', 'python.exe');
    else
        s.pythonExe = fullfile(home, 'vla-octo', computer('arch'), 'python', 'bin', 'python3.10');
    end
    s.octoDir = fullfile(home, 'vla-octo', 'vlapy', 'octo-base');


    %% ====================================================================
    %  SIMULATED STATION (Appendix A of the manual). Leave false at the robot.
    %  ====================================================================
    s.useSim = false;      % true = simulated robot and camera: nothing connects, nothing moves
    s.simCubeColor = 'red';    % color of the simulated block: red, green, blue, yellow, orange or teal


    %% ====================================================================
    %  THE TASK
    %  ====================================================================
    %  You TYPE the task sentence in the Command Window, once, the first time a
    %  script needs it. This line is only the suggestion that is shown then.
    %  Your sentence goes to the policy with every picture, and it is stored
    %  with every demonstration.
    s.task = 'pick up the red block and put it in the square';


    %% ====================================================================
    %  TASK 2 - STATION VALUES
    %  ====================================================================
    %  UR_MeasureStation guides you through the measurements and prints the four
    %  lines to paste here:
    %  start_pose: joint angles in degrees. Tool pointing straight down, above the
    %              middle of the pick area, fingertips about 9 cm above the table.
    %              UR_GoToStart moves the robot back to it.
    %  grasp_z:    flange Z in METERS with the open fingers around the block,
    %              fingertips about 15 mm above the table.
    %  pick_area:  the rectangle in which the block may lie, as flange X and Y
    %              in METERS: [Xmin Xmax Ymin Ymax].
    %  target_xy:  flange X and Y in METERS with the gripper over the center of
    %              the square.
    s.start_pose = nan(1,6);       % TODO: [J1 J2 J3 J4 J5 J6] in degrees (Table 2)
    s.grasp_z    = nan;            % TODO: meters (Table 2)
    s.pick_area  = nan(1,4);       % TODO: [Xmin Xmax Ymin Ymax] in meters (Table 2)
    s.target_xy  = nan(1,2);       % TODO: [X Y] in meters (Table 2)


    %% ====================================================================
    %  THE PART OF THE PICTURE THAT THE POLICY SEES (Task 2, last step)
    %  ====================================================================
    %  A square cut out of the 1280 x 720 camera picture: [left top width height]
    %  in PIXELS. The gripper at the start pose, the pick area and the square
    %  must all be inside it. lab6_view shows it.
    s.crop = [1 1 720 720];


    %% ====================================================================
    %  HOW THE POLICY IS RUN (UR_RunPolicy)
    %  ====================================================================
    s.exec_steps   = 2;        % steps executed per picture, 1 to 4 (the policy predicts 4)
    s.n_samples    = 4;        % action samples that are averaged per picture
    s.max_step     = 0.03;     % longest allowed single step, meters
    s.max_pictures = 40;       % a run ends after this many pictures at the latest
    s.box_margin   = 0.03;    % the arm may leave the pick area and the square by this much, meters
    s.z_travel     = 0.20;     % the flange may rise this far above grasp_z, meters


    %% ====================================================================
    %  HOW DEMONSTRATIONS ARE RECORDED (UR_TeleopLive, UR_TeleopDemos, UR_RecordDemos)
    %  ====================================================================
    s.demoFolder = 'demos';    % folder (inside the Lab 6 folder) that holds ep_001, ep_002, ...
    s.step       = 0.02;       % length of one step of a demonstration, meters
    s.hover_dz   = 0.06;       % UR_RecordDemos only: arrive this far above grasp_z before the descent
    s.carry_dz   = 0.07;       % UR_RecordDemos only: carry the block this far above grasp_z
    s.place_dz   = 0.003;      % UR_RecordDemos only: release it this far above grasp_z
    s.noise      = 0.012;      % UR_RecordDemos only: size of its deliberate sideways errors, meters


    %% ====================================================================
    %  The simulated station has its own station values. Do not edit.
    %  ====================================================================
    if s.useSim
        s.start_pose = [4.63 -109.08 -101.88 -59.64 89.74 184.59];
        s.grasp_z    = 0.100;
        s.pick_area  = [0.30 0.44 -0.14 -0.02];
        s.target_xy  = [0.40 -0.24];
        s.crop       = [101 1 720 720];
    end
end
