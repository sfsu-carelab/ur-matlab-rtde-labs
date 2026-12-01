function s = lab5_settings()
%LAB5_SETTINGS  Every value that you measure or choose in Lab 5, in one place.
%
%   s = lab5_settings()
%
%   INPUT:  none
%   OUTPUT: s - a structure with one field per setting (s.robotIP, s.hsvLow, ...)
%
%   This is the ONLY file you edit in Lab 5. The scripts UR_VisionPick_Lab,
%   UR_CalibrateCamera, UR_GoTo and measure_color all read their values from
%   here, so a value typed once is used everywhere. Save the file after
%   every change.
%
%   Values that are still nan (not a number) are placeholders. A script stops
%   with a message, before any motion, when a value that it needs is still nan.

    %% ====================================================================
    %  CONNECTION
    %  ====================================================================
    s.robotIP   = "192.168.1.10";      % TODO: the IP address of your robot
    s.cobotName = 'universalUR3e';     % 'universalUR5e', 'universalUR10e', ... on another model
    s.cameraName = 'RealSense';        % part of the camera's name as webcamlist shows it

    
    %% ====================================================================
    %  OFFLINE OPTION (Appendix A of the manual). Leave both true at the robot.
    %  ====================================================================
    s.useCamera = true;    % false = use the saved pictures in the folder offline_pictures
    s.useRobot  = true;    % false = no robot and no URSim: nothing connects and nothing moves


    %% ====================================================================
    %  TASK 2 - READY POSITION AND IMAGING POSE (joint angles, degrees)
    %  ====================================================================
    %  ready_pose:   tool pointing straight down (joint 5 = 90, joint 6 = 0,
    %                joints 2 + 3 + 4 = -270), gripper at least 15 cm above the table.
    %  imaging_pose: the arm parked clear of the pick area for the picture.
    s.ready_pose   = nan(1,6);     % TODO: [J1 J2 J3 J4 J5 J6] in degrees (Table 2, row 1)
    s.imaging_pose = nan(1,6);     % TODO: [J1 J2 J3 J4 J5 J6] in degrees (Table 2, row 2)


    %% ====================================================================
    %  TASK 3 - COLOR THRESHOLDS (HSV, each number from 0 to 1)
    %  ====================================================================
    %  Tune these until MATLAB Figure 2 shows one clean blob on your block.
    %  A red block needs a wrap-around hue band: lower limit about 0.95,
    %  upper limit about 0.05.
    s.hsvLow    = [0.25 0.35 0.25];    % TODO: lower limits [h s v] (Table 3)
    s.hsvHigh   = [0.45 1.00 1.00];    % TODO: upper limits [h s v] (Table 3)
    s.minAreaPx = 200;                 % blobs smaller than this many pixels are ignored


    %% ====================================================================
    %  TASK 4 - PIXEL-TO-BASE CALIBRATION (Table 4)
    %  ====================================================================
    %  One row per calibration placement: the pixel position of the block and
    %  the base X, Y of the tool flange with the gripper on the same block.
    %  UR_CalibrateCamera prints these ten lines ready to paste over the ten
    %  lines below.
    s.UV = [ nan nan ;               % TODO: [u v] in pixels, placement 1
             nan nan ;               % placement 2
             nan nan ;               % placement 3
             nan nan ;               % placement 4
             nan nan ];              % placement 5
    s.XY = [ nan nan ;               % TODO: [X Y] in METERS, placement 1
             nan nan ;               % placement 2
             nan nan ;               % placement 3
             nan nan ;               % placement 4
             nan nan ];              % placement 5

    
    %% ====================================================================
    %  TASK 5 - REFERENCE PICK POSE AND PLACE WAYPOINT
    %  ====================================================================
    %  ref_pick_pose: printed by UR_CalibrateCamera from your placement 1 touch.
    %                 It supplies the pick height and the gripper orientation;
    %                 the pick script replaces only its X and Y.
    %  place_pos:     the drop-off waypoint that you teach in Task 5.
    s.ref_pick_pose = nan(1,6);    % TODO: paste the printed line (radians and meters, do not edit)
    s.place_pos     = nan(1,6);    % TODO: [J1 J2 J3 J4 J5 J6] in degrees (Table 2, row 3)
end
