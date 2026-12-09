function UR_MeasureStation()
%UR_MEASURESTATION  Record the station values of Task 2 and print them for lab6_settings.m.
%
%   UR_MeasureStation
%
%   INPUT:  none
%   OUTPUT: none. Prints the four lines s.start_pose, s.grasp_z, s.pick_area
%           and s.target_xy that you paste into TASK 2 of lab6_settings.m.
%
%   The script only READS the robot. You move the gripper with the Teach
%   Pendant, with the server program stopped. The Command Window names seven
%   places, one after the other. You bring the gripper to each one and press
%   Enter:
%     1. the start pose       (tool straight down, above the sheet; you choose it)
%     2. the grasp height     (open fingers around the block)
%     3. to 6. the four corners of the pick area (you choose them)
%     7. the square           (a place outside the pick area; you choose it)
%
%   At each question you can also type  b  and Enter to go back one place, or
%   q  and Enter to stop without a result.
%
%   On the simulated station the station values are fixed, and there is nothing
%   to measure.

    s = lab6_settings();
    if s.useSim
        fprintf('  SIMULATED STATION: the station values are fixed in lab6_settings.m. There is nothing to measure.\n');
        return
    end
    rig = Lab6Rig(s, false);

    N = 7;
    what = {'THE START POSE: tool straight down, above the sheet', ...
            'THE GRASP HEIGHT: open fingers around the block, fingertips 15 mm above the sheet', ...
            'THE PICK AREA, corner 1 of 4', ...
            'THE PICK AREA, corner 2 of 4', ...
            'THE PICK AREA, corner 3 of 4', ...
            'THE PICK AREA, corner 4 of 4', ...
            'THE SQUARE: a place outside the pick area, where the block will go'};

    fprintf('\n  UR_MeasureStation only reads the robot. Stop the server program and move the gripper\n');
    fprintf('  with the Teach Pendant. At each question: Enter = record, b = one place back, q = stop.\n');

    M = nan(N, 3);                            % the recorded flange positions, robot base frame
    qStart = nan(1, 6);                       % joint angles of the start pose, degrees
    k = 1;
    while k <= N
        fprintf('\n  Place %d of %d. %s.\n', k, N, what{k});
        answer = strtrim(input('  Bring the gripper there, then press Enter: ', 's'));
        if strcmpi(answer, 'q')
            fprintf('  Stopped. Nothing was measured: run UR_MeasureStation again.\n');
            return
        elseif strcmpi(answer, 'b')
            k = max(k - 1, 1);
            continue
        end
        pose = rig.readPose();
        p = pose(4:6);
        % pose(1:3) are ZYX angles; the Z component of the tool axis is -1 when the tool points straight down
        tilt = acosd(max(-1, min(1, -cos(pose(2)) * cos(pose(3)))));
        if tilt > 2
            fprintf('  Not recorded: the tool is %.1f degrees away from pointing straight down.\n', tilt);
            fprintf('  On the Teach Pendant, tap Move, then Smart Skills, and hold the Align skill until the robot stops.\n');
            fprintf('  After that, move the gripper with the X, Y and Z buttons of the Move screen only.\n');
        elseif k == 1 && (norm(p(1:2)) < 0.25 || norm(p(1:2)) > 0.45)
            fprintf('  Not recorded: the gripper is %.0f cm from the center of the robot base. Choose a start pose\n', 100 * norm(p(1:2)));
            fprintf('  between 25 and 45 cm from it, so that the arm can reach around it.\n');
        elseif k == 2 && (p(3) < 0.05 || p(3) > 0.40)
            fprintf('  Not recorded: Z = %.3f m is not a plausible flange height for a grasp on the table.\n', p(3));
        else
            M(k, :) = p;
            if k == 1, qStart = rig.readJoints(); end
            fprintf('  Recorded: X = %.4f, Y = %.4f, Z = %.4f m.\n', p);
            k = k + 1;
        end
    end

    % ---- the result ---------------------------------------------------------------------
    grasp_z = M(2, 3);
    target  = M(7, 1:2);
    cx = sort(M(3:6, 1));  cy = sort(M(3:6, 2));
    pick    = [cx(2) cx(3) cy(2) cy(3)];      % the rectangle inside the four corners, for lab6_settings.m
    skew    = max([cx(2) - cx(1), cx(4) - cx(3), cy(2) - cy(1), cy(4) - cy(3)]);   % 0 for a true rectangle
    [~, R]  = lab6_station_turn(M(1, 1:2));   % [X; Y] = R * [forward; left]
    S       = (R' * [pick(1) pick(3); pick(2) pick(4)]')';        % two opposite corners as [forward left]
    near    = min(S(:, 1));                   % how far in front of the base the pick area begins

    ok = true;
    rise = M(1, 3) - grasp_z;                 % the start pose above the grasp height
    if rise < 0.03 || rise > s.z_travel
        fprintf('\n  CHECK: the start pose is %.0f mm above the grasp height. It must be between 30 and %.0f mm above it.\n', 1000 * rise, 1000 * s.z_travel);
        ok = false;
    end
    if skew > 0.02
        fprintf('\n  CHECK: the four corners do not form a rectangle. Between two corners, move the gripper with\n');
        fprintf('  ONE button only (X or Y), so that the sides of the pick area run along the X and Y buttons.\n');
        ok = false;
    end
    if pick(2) - pick(1) < 0.08 || pick(4) - pick(3) < 0.08
        fprintf('\n  CHECK: your pick area is %.0f cm by %.0f cm. Make it at least 8 cm in each direction.\n', 100 * (pick(2) - pick(1)), 100 * (pick(4) - pick(3)));
        ok = false;
    end
    dx = max([pick(1) - target(1), target(1) - pick(2), 0]);      % distance from the pick area to the center of the square
    dy = max([pick(3) - target(2), target(2) - pick(4), 0]);
    if hypot(dx, dy) < 0.075
        fprintf('\n  CHECK: the center of the square is %.1f cm from the edge of the pick area. It must be at least 7.5 cm\n', 100 * hypot(dx, dy));
        fprintf('  outside it, so that the square and the pick area do not touch.\n');
        ok = false;
    end
    if near < 0.245
        fprintf('\n  CHECK: the pick area begins %.0f cm in front of the robot base. Closer than 24.5 cm the arm\n', 100 * near);
        fprintf('  can run into its own base. Choose the near corners farther from the base.\n');
        ok = false;
    end
    far = max(hypot([M(3:6, 1); target(1)], [M(3:6, 2); target(2)]));
    if far > 0.505
        fprintf('\n  CHECK: one of your places is %.0f cm from the robot base. The arm reaches about 50 cm.\n', 100 * far);
        fprintf('  Choose the far corners, or the square, nearer to the base.\n');
        ok = false;
    end
    if ok
        fprintf('\n  All places are plausible. Copy these four lines into TASK 2 of lab6_settings.m,\n');
        fprintf('  in place of the four lines that are there, save the file, and fill in Table 2:\n\n');
    else
        fprintf('\n  Run UR_MeasureStation again. The values as measured (do not use them):\n\n');
    end
    fprintf('    s.start_pose = [%s];\n', strjoin(compose('%.2f', qStart), ' '));
    fprintf('    s.grasp_z    = %.4f;\n', grasp_z);
    fprintf('    s.pick_area  = [%.4f %.4f %.4f %.4f];\n', pick);
    fprintf('    s.target_xy  = [%.4f %.4f];\n\n', target);
    fprintf('  UR_MeasureStation has finished.\n\n');
end
