function UR_CalibrateCamera()
%UR_CALIBRATECAMERA  Guided pixel-to-base calibration for Lab 5, Part 4.
%
%   Run this from the MATLAB desktop once the camera is mounted, the robot is
%   connected and the thresholds in lab5_settings.m find your block. It walks
%   you through five block placements (the four corners of the pick area and
%   its centre). For each one it:
%     1. waits for you to put the block down with the arm CLEAR OF THE PICK
%        AREA, then takes a picture and finds the block;
%     2. waits for you to bring the open gripper onto the block (centred, at
%        grasp height, pointing straight down) and press Enter, then reads
%        the pose of the tool flange over RTDE (readCartesianPose).
%   At the end it fits the map, prints the residuals and prints the UV, XY
%   and ref_pick_pose lines ready to paste into lab5_settings.m (TASK 4 and
%   TASK 5) and into Table 4.
%
%   When it starts, the script opens the gripper through the server program
%   (which also activates it), so you do not need the Robotiq screen.
%   The script moves the ARM only when you type go at one of its two
%   prompts: to the imaging pose before a picture, and to your Ready position
%   before a touch. Those two moves need ready_pose and imaging_pose in
%   lab5_settings.m and the server program playing. A plain Enter never moves
%   the robot, and you can always move to both poses from the pendant instead.
%
%   Tips (from the 2026-11-04 hardware run):
%     - Spread the spots over the whole area you will pick from. Points
%       that sit in one half of the picture give a map that is 10 mm off in
%       the other half.
%     - Keep every spot within comfortable reach: a spot that needs the arm
%       almost straight is fine for calibration but not for picking.
%     - Make the placement 1 touch a real "ready to grasp" pose: it is reused
%       as ref_pick_pose, which sets the pick height and gripper orientation.
%
%   Prerequisites: the support packages and the camera on USB 3, as for
%   UR_VisionPick_Lab. Reading the robot works whether the server program is
%   playing or stopped; moving it (go) needs the program playing.

    %% ====================================================================
    %  SETTINGS (edit them in lab5_settings.m, not here)
    %  ====================================================================
    s = lab5_settings();
    hsvLow      = s.hsvLow;
    hsvHigh     = s.hsvHigh;
    minAreaPx   = s.minAreaPx;
    nPlacements = 5;                   % four corners of the pick area plus its centre
    moveEndTime = 5;                   % seconds per go move at a 100% slider
    clearance   = 0.05;                % a go move is refused within this height (m) of the last touch

    %% ====================================================================
    %  CONNECT
    %  ====================================================================
    if s.useRobot
        ur = urRTDEClient(s.robotIP, 'CobotName', s.cobotName);
        q = readJointConfiguration(ur);
        fprintf('\n  Connected to %s. Joints (deg): [%s]\n', s.robotIP, ...
            join(string(round(rad2deg(q), 1)), ', '));
        % 2026-11-30 (Ryan): the script opens the gripper itself, so that nobody has to do it
        % from the Robotiq screen. The server script activates the gripper before opening it.
        fprintf('  Opening the gripper...\n');
        if ~open_gripper(ur)
            fprintf('  The gripper did not report that it opened. If it is still closed, press Play\n');
            fprintf('  on the server program (its node must be Green) and run this script again.\n');
        end
    else
        ur = [];
        fprintf('\n  useRobot is false in lab5_settings.m: no robot is connected.\n');
        fprintf('  There is no touch: the X and Y of each mark come from Table A2 (Appendix A).\n');
    end
    canMove = s.useRobot && ~any(isnan(s.ready_pose)) && ~any(isnan(s.imaging_pose));
    if canMove
        fprintf('  The arm moves only when you type go. A plain Enter never moves it.\n\n');
    else
        fprintf('  This run never moves the arm. You move it from the pendant.\n\n');
    end

    UV = nan(nPlacements, 2);
    XY = nan(nPlacements, 2);
    touchPose = nan(nPlacements, 6);

    %% ====================================================================
    %  ONE PLACEMENT AT A TIME
    %  ====================================================================
    k = 1;
    while k <= nPlacements
        fprintf('---------------------------------------------------------------\n');
        fprintf('  Placement %d of %d\n', k, nPlacements);
        fprintf('---------------------------------------------------------------\n');

        % --- 1. picture with the arm out of view ---
        if canMove
            fprintf('  Put the block at mark %d. To let the robot clear the pick area: raise the gripper,\n', k);
            fprintf('  press Play on the server program, then type go and press Enter (moves to the\n');
            a = input('  imaging pose). If the arm is already clear, just press Enter: ', 's');
            if strcmpi(strtrim(a), 'go')
                p = readCartesianPose(ur);
                if k > 1 && p(6) < touchPose(k-1, 6) + clearance
                    fprintf('  NOT MOVED: the gripper is still down at the last touch. Raise it\n');
                    fprintf('  at least 10 cm with the Z button first.\n\n');
                    continue
                end
                fprintf('  Moving to the imaging pose...\n');
                if ~move_to_joints(ur, s.imaging_pose, moveEndTime)
                    fprintf('  The robot did not arrive. Is the server program playing (Green)?\n\n');
                    continue
                end
            end
        elseif s.useRobot
            input(sprintf(['  Put the block at mark %d, move the arm clear of the pick area (Freedrive),\n' ...
                           '  then press Enter to take the picture: '], k), 's');
        else
            input(sprintf('  Press Enter to load the saved picture mark%d.png: ', k), 's');
        end
        img = lab5_picture(s, sprintf('mark%d.png', k));
        [uv, mask] = detect_block(img, hsvLow, hsvHigh, minAreaPx);
        figure(1); clf; imshow(labeloverlay(img, mask)); hold on;
        if any(isnan(uv))
            title(sprintf('Placement %d: no blob passed the threshold', k));
            fprintf('  No block found. Check the thresholds (TASK 3), the lighting,\n');
            fprintf('  and that the arm is clear of the pick area. Press Enter to try this mark again.\n');
            input('', 's');
            continue
        end
        plot(uv(1), uv(2), 'r+', 'MarkerSize', 20, 'LineWidth', 2);
        title(sprintf('Placement %d: centroid u = %.1f, v = %.1f px', k, uv));
        fprintf('  Block found at pixel (%.1f, %.1f). Check the red cross is on YOUR block.\n', uv);
        again = input('  Press Enter to keep it, or type r to retake: ', 's');
        if strcmpi(strtrim(again), 'r')
            continue
        end

        % --- 2. touch with the gripper ---
        if s.useRobot
            if canMove
                a = input(['  Type go and press Enter to send the robot to your Ready position,\n' ...
                           '  or just press Enter to move there yourself: '], 's');
                if strcmpi(strtrim(a), 'go')
                    fprintf('  Moving to Ready...\n');
                    if ~move_to_joints(ur, s.ready_pose, moveEndTime)
                        fprintf('  The robot did not arrive. Is the server program playing (Green)?\n');
                        fprintf('  Send it to Ready from the pendant instead.\n');
                    end
                end
                fprintf('  Now STOP the server program so that the pendant can move the arm.\n');
            end
            input(['  Bring the OPEN gripper onto the block with the X, Y and Z buttons only (no Freedrive): centred, at grasp\n' ...
                   '  height, pointing straight down. Do not move the block. Press Enter when it is there: '], 's');
            p = readCartesianPose(ur);
            fprintf('  Flange at X = %.4f m, Y = %.4f m, Z = %.4f m (base frame).\n\n', p(4), p(5), p(6));
        else
            % 2026-11-30 (Ryan): no robot, so no touch. The student takes X and Y from Table A2
            % and types them into s.XY of lab5_settings.m, as a robot student copies Table 4.
            p = nan(1, 6);
            fprintf('\n');
        end

        UV(k, :) = uv;
        XY(k, :) = p(4:5);
        touchPose(k, :) = p;
        k = k + 1;
    end

    %% ====================================================================
    %  FIT AND REPORT
    %  ====================================================================
    if ~s.useRobot
        fprintf('===============================================================\n');
        fprintf('  Pixel positions of the five marks\n');
        fprintf('===============================================================\n');
        fprintf('  Paste these over the five s.UV lines in TASK 4 of lab5_settings.m:\n\n');
        print_rows('UV', UV, '%7.1f %7.1f');
        fprintf('\n  There was no touch, so s.XY is yours to fill: type the X and Y of each mark\n');
        fprintf('  from Table A2 into the five s.XY rows in TASK 4 of lab5_settings.m, in the\n');
        fprintf('  same order (placement 1 is mark 1).\n');
        fprintf('  Save the file and run UR_VisionPick_Lab: it fits the map and prints the five\n');
        fprintf('  residuals and the RMS. One residual far above the others means two rows are\n');
        fprintf('  not the same mark.\n\n');
        return
    end
    [~, res_mm, rms_mm] = fit_pixel_to_base(UV, XY);
    fprintf('===============================================================\n');
    fprintf('  Calibration result\n');
    fprintf('===============================================================\n');
    for k = 1:nPlacements
        fprintf('  placement %d: pixel (%7.1f, %7.1f)  ->  XY (%.4f, %.4f) m   residual %.2f mm\n', ...
            k, UV(k, 1), UV(k, 2), XY(k, 1), XY(k, 2), res_mm(k));
    end
    fprintf('  RMS %.2f mm  %s\n\n', rms_mm, pass_word(rms_mm));
    if rms_mm >= 5
        fprintf('  The fit is poor. Usual causes: the block moved between the picture and the\n');
        fprintf('  touch, the gripper was tilted or not centred, or the arm was over the pick area.\n');
        fprintf('  Run the script again and repeat all the placements.\n\n');
    end

    % --- lines to paste into lab5_settings.m ---
    fprintf('  Paste these into lab5_settings.m (TASK 4 and TASK 5) and copy them to Table 4:\n\n');
    print_rows('UV', UV, '%7.1f %7.1f');
    print_rows('XY', XY, '%8.4f %8.4f');
    fprintf('    s.ref_pick_pose = [%.4f %.4f %.4f %.4f %.4f %.4f];   %% touch pose at placement 1\n\n', touchPose(1, :));

    % --- keep a copy next to this script for your report ---
    outFile = fullfile(fileparts(mfilename('fullpath')), 'calibration_results.txt');
    fid = fopen(outFile, 'w');
    fprintf(fid, 'UR_CalibrateCamera %s\n', char(datetime('now', 'Format', 'yyyy-MM-dd HH:mm')));
    for k = 1:nPlacements
        % sprintf, not join(string(...)): string(nan) is a missing string that fprintf rejects
        % (crashed the no-robot run on 2026-11-30).
        fprintf(fid, 'placement %d: u=%.1f v=%.1f  X=%.4f Y=%.4f  touch pose [%s]  residual %.2f mm\n', ...
            k, UV(k, 1), UV(k, 2), XY(k, 1), XY(k, 2), strtrim(sprintf('%.4f ', touchPose(k, :))), res_mm(k));
    end
    fprintf(fid, 'RMS %.2f mm\n', rms_mm);
    fclose(fid);
    fprintf('  Saved a copy to %s\n\n', outFile);
end

% -------------------------------------------------------------------------
function ok = open_gripper(ur)
%OPEN_GRIPPER  Open the gripper through the server script; false if it did not respond.
%   The same wait as waitForGripper in UR_VisionPick_Lab: the server script reports the
%   gripper action through the flag that readMotionStatus reads, so wait for the action
%   to start (up to 1.5 s) and then to finish (up to 10 s).
    ok = false;
    try
        actuateGripper(ur, 'release');
    catch
        return
    end
    t0 = tic;
    while toc(t0) < 1.5 && ~ok
        pause(0.05); ok = server_busy(ur);
    end
    t0 = tic;
    while toc(t0) < 10 && server_busy(ur)
        pause(0.05);
    end
    pause(0.3);
end

function busy = server_busy(ur)
%SERVER_BUSY  True while the server script is executing a command.
    try
        [~, state] = readMotionStatus(ur);
        busy = strcmpi(state, 'Executing');
    catch
        busy = false;
    end
end

% -------------------------------------------------------------------------
function print_rows(name, M, fmt)
%PRINT_ROWS  Print an n x 2 matrix as the s.<name> = [ ... ]; lines of lab5_settings.m.
    n = size(M, 1);
    fprintf('    s.%s = [ ', name);
    for k = 1:n
        fprintf(fmt, M(k, 1), M(k, 2));
        if k < n, fprintf(' ;   %% placement %d\n             ', k); else, fprintf(' ];  %% placement %d\n', k); end
    end
end

% -------------------------------------------------------------------------
function w = pass_word(rms_mm)
    if rms_mm < 3,      w = '(excellent)';
    elseif rms_mm < 5,  w = '(acceptable)';
    else,               w = '(POOR - repeat the calibration)';
    end
end
