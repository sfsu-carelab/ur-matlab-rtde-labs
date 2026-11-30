function ok = move_to_joints(ur, q_deg, endTime)
%MOVE_TO_JOINTS  One joint move to six angles in degrees, confirmed by reading the robot.
%
%   ok = move_to_joints(ur, q_deg, endTime)
%
%   INPUT:  ur      - the urRTDEClient connection
%           q_deg   - 1 x 6 target joint angles in degrees, joint 1 to joint 6
%           endTime - seconds scheduled for the move at a 100% speed slider
%   OUTPUT: ok      - true when the robot has arrived, false when it did not
%                     start moving or did not arrive within 60 seconds
%
%   Used by UR_GoTo and UR_CalibrateCamera. It is the same move that
%   UR_VisionPick_Lab makes (moveToJ in that file), except that it returns
%   false instead of stopping with an error, and that it gives up early when
%   the robot has not moved at all, which means that the server program is
%   not playing.

    q = deg2rad(q_deg);
    qStart = readJointConfiguration(ur);
    sendJointConfigurationAndWait(ur, q, EndTime = endTime);

    % The speed slider stretches the move but not the wait inside the call above, so the
    % call can return while the robot is still travelling (hardware, 2026-11-04). Confirm
    % the arrival by reading the joints, as UR_VisionPick_Lab does.
    tol = deg2rad(0.5);
    t0 = tic; prev = readJointConfiguration(ur);
    ok = false;
    while toc(t0) < 60
        pause(0.2);
        cur = readJointConfiguration(ur);
        arrived = max(abs(cur - q)) < tol && max(abs(cur - prev)) < tol;
        if arrived && serverIdle(ur)
            pause(0.3);
            ok = true;
            return
        end
        if toc(t0) > 5 && max(abs(cur - qStart)) < tol
            return      % no motion at all: the server program is not playing
        end
        prev = cur;
    end
end

function idle = serverIdle(ur)
%SERVERIDLE  True unless the server script is still executing a motion command.
    try
        [~, state] = readMotionStatus(ur);
        idle = ~strcmpi(state, 'Executing');
    catch
        idle = false;
    end
end
