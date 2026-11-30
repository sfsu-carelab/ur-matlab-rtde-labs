function UR_CalibrateCamera()
%UR_CALIBRATECAMERA  Guided pixel-to-base calibration for Lab 5, Part 4.
%
%   Run this from the MATLAB desktop once the camera is mounted, the robot is
%   connected and the thresholds in lab5_settings.m find your block. It walks
%   you through five block placements (the four corners of the pick area and
%   its centre). For each one it:
%     1. waits for you to put the block down with the arm OUT OF THE CAMERA
%        VIEW, then takes a picture and finds the block;
%     2. waits for you to jog the open gripper onto the block (centred, at
%        grasp height, pointing straight down) and press Enter, then reads
%        the pose of the tool flange over RTDE (readCartesianPose).
%   At the end it fits the map, prints the residuals and prints the UV, XY
%   and ref_pick_pose lines ready to paste into lab5_settings.m (TASK 4 and
%   TASK 5) and into Table 4.
%
%   The script moves the robot ONLY when you type go at one of its two
%   prompts: to the imaging pose before a picture, and to your Ready position
%   before a touch. Those two moves need ready_pose and imaging_pose in
%   lab5_settings.m and the server program playing. A plain Enter never moves
%   the robot, and you can always jog to both poses by hand instead.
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
    else
        ur = [];
        fprintf('\n  useRobot is false in lab5_settings.m: no robot is connected.\n');
        fprintf('  You will type the base X and Y of each mark instead of touching it (Appendix A).\n');
    end
    canMove = s.useRobot && ~any(isnan(s.ready_pose)) && ~any(isnan(s.imaging_pose));
    if canMove
        fprintf('  The robot moves only when you type go. A plain Enter never moves it.\n\n');
    else
        fprintf('  This run never moves the robot. You jog it from the pendant.\n\n');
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
            fprintf('  Put the block at spot %d. To let the robot clear the picture: jog straight up,\n', k);
            fprintf('  press Play on the server program, then type go and press Enter (moves to the\n');
            a = input('  imaging pose). If the arm is already clear, just press Enter: ', 's');
            if strcmpi(strtrim(a), 'go')
                p = readCartesianPose(ur);
                if k > 1 && p(6) < touchPose(k-1, 6) + clearance
                    fprintf('  NOT MOVED: the gripper is still down at the last touch. Jog straight up\n');
                    fprintf('  at least 10 cm with the Z button first.\n\n');
                    continue
                end
                fprintf('  Moving to the imaging pose...\n');
                if ~move_to_joints(ur, s.imaging_pose, moveEndTime)
                    fprintf('  The robot did not arrive. Is the server program playing (Green)?\n\n');
                    continue
                end
            end
        else
            input(sprintf(['  Put the block at spot %d, jog the arm OUT of the camera view,\n' ...
                           '  then press Enter to take the picture: '], k), 's');
        end
        img = lab5_picture(s, sprintf('mark%d.png', k));
        [uv, mask] = detect_block(img, hsvLow, hsvHigh, minAreaPx);
        figure(1); clf; imshow(labeloverlay(img, mask)); hold on;
        if any(isnan(uv))
            title(sprintf('Placement %d: no blob passed the threshold', k));
            fprintf('  No block found. Check the thresholds (TASK 3), the lighting,\n');
            fprintf('  and that the arm is out of view. Press Enter to try this spot again.\n');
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
                           '  or just press Enter to jog there yourself: '], 's');
                if strcmpi(strtrim(a), 'go')
                    fprintf('  Moving to Ready...\n');
                    if ~move_to_joints(ur, s.ready_pose, moveEndTime)
                        fprintf('  The robot did not arrive. Is the server program playing (Green)?\n');
                        fprintf('  Jog to Ready by hand instead.\n');
                    end
                end
                fprintf('  Now STOP the server program so that you can jog.\n');
            end
            input(['  Jog the OPEN gripper onto the block with X, Y and Z only: centred, at grasp\n' ...
                   '  height, pointing straight down. Do not move the block. Press Enter when it is there: '], 's');
            p = readCartesianPose(ur);
            fprintf('  Flange at X = %.4f m, Y = %.4f m, Z = %.4f m (base frame).\n\n', p(4), p(5), p(6));
        else
            xy = input(sprintf('  Type the base X and Y of mark %d in meters, as [X Y] (Table A1): ', k));
            if ~isnumeric(xy) || numel(xy) ~= 2
                fprintf('  Expected two numbers in square brackets, for example [0.3500 -0.0500].\n\n');
                continue
            end
            p = [nan nan nan xy(1) xy(2) nan];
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
        fprintf('  touch, the gripper was tilted or not centred, or the arm was in the picture.\n');
        fprintf('  Run the script again and repeat all the placements.\n\n');
    end

    % --- lines to paste into lab5_settings.m ---
    fprintf('  Paste these into lab5_settings.m (TASK 4 and TASK 5) and copy them to Table 4:\n\n');
    fprintf('    s.UV = [ ');
    for k = 1:nPlacements
        fprintf('%7.1f %7.1f', UV(k, 1), UV(k, 2));
        if k < nPlacements, fprintf(' ;   %% placement %d\n             ', k); else, fprintf(' ];  %% placement %d\n', k); end
    end
    fprintf('    s.XY = [ ');
    for k = 1:nPlacements
        fprintf('%8.4f %8.4f', XY(k, 1), XY(k, 2));
        if k < nPlacements, fprintf(' ;   %% placement %d\n             ', k); else, fprintf(' ];  %% placement %d\n', k); end
    end
    if s.useRobot
        fprintf('    s.ref_pick_pose = [%.4f %.4f %.4f %.4f %.4f %.4f];   %% touch pose at placement 1\n\n', touchPose(1, :));
    else
        fprintf('\n  (No robot: there is no touch pose, so s.ref_pick_pose stays nan.)\n\n');
    end

    % --- keep a copy next to this script for your report ---
    outFile = fullfile(fileparts(mfilename('fullpath')), 'calibration_results.txt');
    fid = fopen(outFile, 'w');
    fprintf(fid, 'UR_CalibrateCamera %s\n', char(datetime('now', 'Format', 'yyyy-MM-dd HH:mm')));
    for k = 1:nPlacements
        fprintf(fid, 'placement %d: u=%.1f v=%.1f  X=%.4f Y=%.4f  touch pose [%s]  residual %.2f mm\n', ...
            k, UV(k, 1), UV(k, 2), XY(k, 1), XY(k, 2), join(string(round(touchPose(k, :), 4)), ' '), res_mm(k));
    end
    fprintf(fid, 'RMS %.2f mm\n', rms_mm);
    fclose(fid);
    fprintf('  Saved a copy to %s\n\n', outFile);
end

% -------------------------------------------------------------------------
function w = pass_word(rms_mm)
    if rms_mm < 3,      w = '(excellent)';
    elseif rms_mm < 5,  w = '(acceptable)';
    else,               w = '(POOR - repeat the calibration)';
    end
end
