function UR_GoToStart()
%UR_GOTOSTART  Move the robot to the start pose of Lab 6 with one joint move.
%
%   UR_GoToStart
%
%   INPUT:  none
%   OUTPUT: none. The robot moves to s.start_pose (lab6_settings.m) after you
%           type yes. The gripper is not opened or closed.
%
%   It replaces typing six joint angles on the Teach Pendant. Like every move
%   from MATLAB it needs the server program playing (Green).
%
%   SAFETY: the move is a joint move, so the gripper does not travel in a
%   straight line. Before you type yes, check that the arm is clear of the
%   table, the camera and people. Speed slider at 25%, hand near the e-stop.

    s = lab6_settings();
    if any(isnan(s.start_pose))
        fprintf('  s.start_pose is not filled in (lab6_settings.m).\n');
        return
    end
    rig = Lab6Rig(s, false);
    q = rig.readJoints();
    fprintf('\n  The robot is at   [%s] deg.\n', strjoin(compose('%.2f', q), ' '));
    fprintf('  The start pose is [%s] deg.\n', strjoin(compose('%.2f', s.start_pose), ' '));
    if ~rig.isSim
        fprintf('\n  WARNING: the robot will move to the start pose with one joint move.\n');
        fprintf('  The arm is clear of the table and the camera, everyone is out of reach of the arm,\n');
        fprintf('  the speed slider is at 25%%. Keep your hand near the e-stop.\n');
        if ~strcmpi(strtrim(input('  Type "yes" to move: ', 's')), 'yes')
            fprintf('  Cancelled. The robot does not move.\n');
            return
        end
    end
    rig.moveJoints(s.start_pose);
    pose = rig.readPose();
    fprintf('  The robot is at the start pose. Flange position: X = %.3f, Y = %.3f, Z = %.3f m.\n\n', pose(4:6));
end
