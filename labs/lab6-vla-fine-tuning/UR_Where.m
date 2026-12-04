function UR_Where()
%UR_WHERE  Print where the robot is now, in the form that lab6_settings.m needs.
%
%   UR_Where
%
%   INPUT:  none
%   OUTPUT: none. Prints the six joint angles in degrees, the position of the
%           tool flange in meters, and how far the tool is from pointing
%           straight down.
%
%   Use it in Task 2: bring the robot to a pose with the Teach Pendant, run
%   UR_Where, and copy the numbers into TASK 2 of lab6_settings.m. Reading the
%   robot works whether the server program is playing or stopped. Nothing moves.

    s = lab6_settings();
    rig = Lab6Rig(s, false);
    q = rig.readJoints();
    pose = rig.readPose();
    % pose(1:3) are ZYX angles, as readCartesianPose returns them. The Z component of the
    % tool axis is cos(thetay)*cos(thetax); it is -1 when the tool points straight down.
    tilt = acosd(max(-1, min(1, -cos(pose(2)) * cos(pose(3)))));
    fprintf('\n  Joint angles (deg):   [%s]\n', strjoin(compose('%.2f', q), ' '));
    fprintf('  Flange position (m):  X = %.4f   Y = %.4f   Z = %.4f\n', pose(4:6));
    fprintf('  Tool is %.1f degrees away from pointing straight down.', tilt);
    if tilt > 2
        fprintf('  (More than 2 degrees: set joint 5 = 90 and joints 2 + 3 + 4 = -270.)');
    end
    fprintf('\n\n  Lines to copy, whichever one this pose is for:\n');
    fprintf('    s.start_pose = [%s];\n', strjoin(compose('%.2f', q), ' '));
    fprintf('    s.grasp_z    = %.4f;\n', pose(6));
    fprintf('    X = %.4f, Y = %.4f   (a corner of s.pick_area, or s.target_xy = [%.4f %.4f];)\n\n', pose(4:5), pose(4:5));
end
