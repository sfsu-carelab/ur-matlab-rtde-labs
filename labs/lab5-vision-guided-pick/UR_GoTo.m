function UR_GoTo(name)
%UR_GOTO  Send the robot to one of your stored Lab 5 poses with one joint move.
%
%   UR_GoTo('ready')      moves to s.ready_pose   (tool straight down)
%   UR_GoTo('imaging')    moves to s.imaging_pose (arm clear of the pick area)
%   UR_GoTo('place')      moves to s.place_pos    (drop-off waypoint)
%
%   INPUT:  name - 'ready', 'imaging' or 'place'
%   OUTPUT: none
%
%   The poses are read from lab5_settings.m. The server program must be
%   playing on the Teach Pendant (its node is Green). The robot moves in a
%   straight joint move from wherever it is, so if the gripper is near the
%   table or a block, raise the gripper first. The move starts only after you
%   type go.

    if nargin < 1
        error('UR_GoTo:noName', "Say where to go: UR_GoTo('ready'), UR_GoTo('imaging') or UR_GoTo('place').");
    end
    s = lab5_settings();
    switch lower(char(name))
        case 'ready',   q_deg = s.ready_pose;   label = 'your Ready position';
        case 'imaging', q_deg = s.imaging_pose; label = 'the imaging pose';
        case 'place',   q_deg = s.place_pos;    label = 'the place waypoint';
        otherwise
            error('UR_GoTo:badName', 'Unknown pose "%s". Use ready, imaging or place.', char(name));
    end
    if any(isnan(q_deg))
        fprintf('  That pose is still nan in lab5_settings.m. Fill it in, save the file, and try again.\n');
        return
    end
    if ~s.useRobot
        fprintf('  useRobot is false in lab5_settings.m, so there is no robot to move.\n');
        return
    end

    ur = urRTDEClient(s.robotIP, 'CobotName', s.cobotName);
    q0 = rad2deg(readJointConfiguration(ur));
    fprintf('\n  Robot is at   [%s] deg\n', join(string(round(q0, 1)), ', '));
    fprintf('  Target:       [%s] deg  (%s)\n', join(string(round(q_deg, 1)), ', '), label);
    fprintf('  The server program must be playing (Green). Keep your hand near the e-stop.\n');
    if ~strcmpi(strtrim(input('  Type go and press Enter to move: ', 's')), 'go')
        fprintf('  Cancelled. The robot does not move.\n');
        return
    end
    if move_to_joints(ur, q_deg, 5)
        fprintf('  Arrived at %s.\n\n', label);
    else
        fprintf(['  The robot did not arrive. Check that the server program is playing (Green),\n' ...
                 '  that no protective stop is active and that the speed slider is at 25%%.\n\n']);
    end
end
