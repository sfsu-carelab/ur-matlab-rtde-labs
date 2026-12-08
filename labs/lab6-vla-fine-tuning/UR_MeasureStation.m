function UR_MeasureStation()
%UR_MEASURESTATION  Guide you through the station values of Task 2 and print them for lab6_settings.m.
%
%   UR_MeasureStation
%
%   INPUT:  none
%   OUTPUT: none. Prints the four lines s.start_pose, s.grasp_z, s.pick_area
%           and s.target_xy that you paste into TASK 2 of lab6_settings.m.
%
%   The script only READS the robot. You move the gripper with the Move screen
%   of the Teach Pendant, with the server program stopped. MATLAB Figure 4
%   shows a map of the table from above, as seen from behind the robot, with
%   the gripper as a blue dot that follows the robot. For each of the five
%   measurements you bring the gripper to the place that the title of the map
%   names, and press Enter in the figure window:
%     1. the start pose     (tool straight down, above the sheet)
%     2. the grasp height   (open fingers around the block)
%     3. the square         (gripper over the place where the block goes)
%     4. pick area corner A (the near corner on the right)
%     5. pick area corner B (the far corner on the left)
%   After measurement 1 the map shows the recommended layout around your start
%   pose (dashed), and an orange circle at the recommended place of the next
%   measurement. When the five measurements are plausible, the map shows the
%   other two corners of the pick area, C and D, so that you can mark them.
%
%   Keys (click the figure window first):
%     Enter       record the measurement that the title names
%     Backspace   go back one measurement and take it again
%     q           stop without a result. Closing the figure window does the same.
%
%   On the simulated station the station values are fixed, and there is nothing
%   to measure.

    s = lab6_settings();
    if s.useSim
        fprintf('  SIMULATED STATION: the station values are fixed in lab6_settings.m. There is nothing to measure.\n');
        return
    end
    rig = Lab6Rig(s, false);

    % The recommended layout (Figure 4 of the manual), as distances from the start position,
    % meters: [forward left]. Forward is from the robot base toward the sheet.
    recSquare = [ 0.01  0.22];                % center of the square
    recA      = [-0.07 -0.09];                % pick area corner A: near, right
    recB      = [ 0.09  0.12];                % pick area corner B: far, left
    half      = 0.04;                         % half the side of the drawn square
    orange    = [0.85 0.33 0.1];
    green     = [0.2 0.55 0.2];
    what = {'START POSE: tool straight down, above the sheet, fingertips about 9 cm above it', ...
            'GRASP HEIGHT: open fingers around the block, fingertips 15 mm above the sheet', ...
            'THE SQUARE: gripper over the place where the block goes (dashed square)', ...
            'PICK AREA CORNER A: the near corner on the right', ...
            'PICK AREA CORNER B: the far corner on the left'};

    % ---- the map: forward upward, left to the left, as seen from behind the robot --------
    fig = figure(4); clf;
    set(fig, 'Name', 'Lab 6 station map', 'NumberTitle', 'off');
    setappdata(fig, 'key', '');
    set(fig, 'KeyPressFcn', @(~, e) setappdata(fig, 'key', e.Key));
    ax = axes(fig); hold(ax, 'on'); axis(ax, 'equal'); grid(ax, 'on');
    set(ax, 'XDir', 'reverse');
    xlim(ax, [-0.42 0.42]); ylim(ax, [-0.10 0.60]);
    xlabel(ax, 'left  <--   (m)   -->  right'); ylabel(ax, 'forward from the robot base (m)');
    plot(ax, 0, 0, 'o', 'MarkerSize', 22, 'MarkerFaceColor', [0.6 0.6 0.6], 'MarkerEdgeColor', [0.3 0.3 0.3]);
    text(ax, 0, -0.06, 'robot base', 'HorizontalAlignment', 'center', 'Color', [0.4 0.4 0.4]);
    th = linspace(0, 2 * pi, 60);
    ring = 0.01 * [cos(th); sin(th)];                             % a circle of 1 cm radius
    hGoal = plot(ax, nan, nan, '-', 'Color', orange, 'LineWidth', 1.5);    % recommended place of this measurement
    hDot  = plot(ax, nan, nan, 'o', 'MarkerSize', 9, 'MarkerFaceColor', [0 0.3 0.8], 'MarkerEdgeColor', 'w');
    hTxt  = text(ax, 0.40, 0.585, '', 'FontName', 'FixedWidth', 'VerticalAlignment', 'top', 'FontSize', 8);
    hBtn  = text(ax, 0.40, 0.555, '', 'VerticalAlignment', 'top', 'FontSize', 8, 'Color', [0.4 0.4 0.4]);
    hMark = gobjects(1, 5);
    hRec  = gobjects(0);                      % the recommended layout, drawn after measurement 1

    fprintf('\n  UR_MeasureStation only reads the robot. Stop the server program and move the gripper\n');
    fprintf('  with the Move screen of the Teach Pendant. The blue dot on the map is the gripper.\n');
    fprintf('  Click the map once. Then: Enter = record, Backspace = one measurement back, q = stop.\n');

    M = nan(5, 3);                            % the five recorded flange positions, robot base frame
    qStart = nan(1, 6);                       % joint angles of the start pose, degrees
    R = eye(2);                               % [X; Y] = R * [forward; left]; known after measurement 1
    where = nan(5, 2);                        % recommended place of each measurement, [forward left]
    k = 1;
    announced = 0;
    while k <= 5
        if ~ishandle(fig)
            fprintf('  The map was closed. Nothing was measured: run UR_MeasureStation again.\n');
            return
        end
        if announced ~= k
            fprintf('\n  Measurement %d of 5. %s.\n  Bring the gripper there, then press Enter in the map.\n', k, what{k});
            if k == 1
                delete(hRec); hRec = gobjects(0);
                R = eye(2);
                set(hBtn, 'String', '');
            end
            if k <= 2
                title(ax, {sprintf('Measurement %d of 5.  %s', k, what{k}), 'Then press Enter'}, 'FontSize', 8);
                set(hGoal, 'XData', nan, 'YData', nan);
            else
                title(ax, {sprintf('Measurement %d of 5.  %s', k, what{k}), 'Bring the blue dot into the orange circle (the recommended place), then press Enter'}, 'FontSize', 8);
                set(hGoal, 'XData', where(k, 2) + ring(2, :), 'YData', where(k, 1) + ring(1, :));
            end
            announced = k;
        end
        pose = rig.readPose();
        p = pose(4:6);
        st = (R' * p(1:2)')';                 % [forward left] of the gripper
        % pose(1:3) are ZYX angles; the Z component of the tool axis is -1 when the tool points straight down
        tilt = acosd(max(-1, min(1, -cos(pose(2)) * cos(pose(3)))));
        set(hDot, 'XData', st(2), 'YData', st(1));
        set(hTxt, 'String', sprintf('gripper   X = %6.3f   Y = %6.3f   Z = %6.3f m', p));
        drawnow limitrate;

        key = getappdata(fig, 'key');
        setappdata(fig, 'key', '');
        switch key
            case 'q'
                fprintf('  Stopped. Nothing was measured: run UR_MeasureStation again.\n');
                return
            case 'backspace'
                if k > 1
                    k = k - 1;
                    if isgraphics(hMark(k)), delete(hMark(k)); end
                    M(k, :) = nan;
                end
            case 'return'
                if tilt > 2
                    fprintf('  Not recorded: the tool is %.1f degrees away from pointing straight down.\n', tilt);
                    fprintf('  On the Joints tab of the Move screen, set joint 5 to 90 and change joint 4 until joints 2 + 3 + 4\n');
                    fprintf('  add up to -270. After that, move the gripper with the X, Y and Z buttons only.\n');
                elseif k == 1 && (norm(p(1:2)) < 0.25 || norm(p(1:2)) > 0.45)
                    fprintf('  Not recorded: the gripper is %.0f cm from the center of the robot base. The start pose must be\n', 100 * norm(p(1:2)));
                    fprintf('  between 25 and 45 cm from it, above the sheet.\n');
                elseif k == 2 && (p(3) < 0.05 || p(3) > 0.40)
                    fprintf('  Not recorded: Z = %.3f m is not a plausible flange height for a grasp on the table.\n', p(3));
                else
                    M(k, :) = p;
                    fprintf('  Recorded: X = %.4f, Y = %.4f, Z = %.4f m.\n', p);
                    if k == 1
                        qStart = rig.readJoints();
                        [~, R] = lab6_station_turn(p(1:2));
                        st = (R' * p(1:2)')';
                        where = [st; nan nan; st + recSquare; st + recA; st + recB];
                        hRec = draw_recommended(ax, where, half, green);
                        names = {'up', 'to the left', 'down', 'to the right'};
                        bx = R' * [1; 0];  by = R' * [0; 1];      % base +X and +Y as [forward; left]
                        ix = find([bx(1) == 1, bx(2) == 1, bx(1) == -1, bx(2) == -1]);
                        iy = find([by(1) == 1, by(2) == 1, by(1) == -1, by(2) == -1]);
                        set(hBtn, 'String', sprintf('On this map the pendant button X+ moves the dot %s, and Y+ moves it %s.', names{ix}, names{iy}));
                        fprintf('  On the map, the pendant button X+ moves the blue dot %s, and Y+ moves it %s.\n', names{ix}, names{iy});
                    end
                    hMark(k) = plot(ax, st(2), st(1), '+', 'Color', orange, 'MarkerSize', 12, 'LineWidth', 2);
                    k = k + 1;
                end
        end
        pause(0.1);
    end

    % ---- the result ---------------------------------------------------------------------
    grasp_z = M(2, 3);
    target  = M(3, 1:2);
    pick    = [min(M(4:5, 1)) max(M(4:5, 1)) min(M(4:5, 2)) max(M(4:5, 2))];     % base frame, for lab6_settings.m
    S       = (R' * M(:, 1:2)')';             % the five positions as [forward left]
    pickS   = [min(S(4:5, 1)) max(S(4:5, 1)) min(S(4:5, 2)) max(S(4:5, 2))];
    set(hGoal, 'XData', nan, 'YData', nan);
    rectangle(ax, 'Position', [pickS(3) pickS(1) max(pickS(4) - pickS(3), 0.001) max(pickS(2) - pickS(1), 0.001)], ...
        'EdgeColor', green, 'LineWidth', 2);
    rectangle(ax, 'Position', [S(3, 2) - half S(3, 1) - half 2 * half 2 * half], 'EdgeColor', [0.45 0.45 0.45], 'LineWidth', 2);
    title(ax, 'Your station (solid) and the recommended layout (dashed)', 'FontSize', 9);

    ok = true;
    rise = M(1, 3) - grasp_z;                 % the start pose above the grasp height
    if rise < 0.03 || rise > s.z_travel
        fprintf('\n  CHECK: the start pose is %.0f mm above the grasp height. It must be between 30 and %.0f mm above it.\n', 1000 * rise, 1000 * s.z_travel);
        fprintf('  Run UR_MeasureStation again.\n');
        ok = false;
    end
    if pickS(2) - pickS(1) < 0.08 || pickS(4) - pickS(3) < 0.08
        fprintf('\n  CHECK: your pick area is %.0f cm by %.0f cm. Corners A and B must be diagonally opposite,\n', 100 * (pickS(2) - pickS(1)), 100 * (pickS(4) - pickS(3)));
        fprintf('  at least 8 cm apart forward and sideways. Run UR_MeasureStation again.\n');
        ok = false;
    end
    dx = max([pick(1) - target(1), target(1) - pick(2), 0]);      % distance from the pick area to the center of the square
    dy = max([pick(3) - target(2), target(2) - pick(4), 0]);
    if hypot(dx, dy) < 0.075
        fprintf('\n  CHECK: the center of the square is %.1f cm from the edge of the pick area. It must be at least 7.5 cm,\n', 100 * hypot(dx, dy));
        fprintf('  so that the square and the pick area do not touch. Run UR_MeasureStation again.\n');
        ok = false;
    end
    if pickS(1) < 0.245
        fprintf('\n  CHECK: the pick area begins %.0f cm in front of the robot base. Closer than 24.5 cm the arm\n', 100 * pickS(1));
        fprintf('  can run into its own base. Move corner A away from the base and run UR_MeasureStation again.\n');
        ok = false;
    end
    far = max(hypot([pick(1) pick(1) pick(2) pick(2) target(1)], [pick(3) pick(4) pick(3) pick(4) target(2)]));
    if far > 0.505
        fprintf('\n  CHECK: a corner of your layout is %.0f cm from the robot base. The arm reaches about 50 cm.\n', 100 * far);
        fprintf('  Move the far corner toward the base and run UR_MeasureStation again.\n');
        ok = false;
    end
    if ok
        fprintf('\n  All five measurements are plausible. Copy these four lines into TASK 2 of lab6_settings.m,\n');
        fprintf('  in place of the four lines that are there, save the file, and fill in Table 2:\n\n');
    else
        fprintf('\n  The values as measured (do not use them; run UR_MeasureStation again):\n\n');
    end
    fprintf('    s.start_pose = [%s];\n', strjoin(compose('%.2f', qStart), ' '));
    fprintf('    s.grasp_z    = %.4f;\n', grasp_z);
    fprintf('    s.pick_area  = [%.4f %.4f %.4f %.4f];\n', pick);
    fprintf('    s.target_xy  = [%.4f %.4f];\n\n', target);
    if ~ok, return; end

    % ---- the other two corners of the pick area, to mark on the sheet -------------------
    C = [pickS(1) pickS(4)];  D = [pickS(2) pickS(3)];            % [forward left]: near left, far right
    plot(ax, C(2) + ring(2, :), C(1) + ring(1, :), '-', 'Color', orange, 'LineWidth', 1.5);
    plot(ax, D(2) + ring(2, :), D(1) + ring(1, :), '-', 'Color', orange, 'LineWidth', 1.5);
    text(ax, C(2) + 0.02, C(1) - 0.02, 'C', 'Color', orange, 'FontWeight', 'bold', 'HorizontalAlignment', 'center');
    text(ax, D(2) - 0.02, D(1) + 0.02, 'D', 'Color', orange, 'FontWeight', 'bold', 'HorizontalAlignment', 'center');
    title(ax, {'Your station (solid). Now mark the corners C and D on the sheet:', 'bring the blue dot into each orange circle and make a dot. Then press Enter.'}, 'FontSize', 9);
    fprintf('  The map now shows the other two corners of the pick area, C and D. Bring the gripper over each one\n');
    fprintf('  and mark it on the sheet. Press Enter in the map when both are marked.\n');
    setappdata(fig, 'key', '');
    while ishandle(fig) && ~any(strcmp(getappdata(fig, 'key'), {'return', 'q'}))
        pose = rig.readPose();
        st = (R' * pose(4:5)')';
        set(hDot, 'XData', st(2), 'YData', st(1));
        set(hTxt, 'String', sprintf('gripper   X = %6.3f   Y = %6.3f   Z = %6.3f m', pose(4:6)));
        drawnow limitrate;
        pause(0.1);
    end
    if ishandle(fig), title(ax, 'Your station (solid) and the recommended layout (dashed)', 'FontSize', 9); end
    fprintf('  UR_MeasureStation has finished.\n\n');
end

% -------------------------------------------------------------------------
function h = draw_recommended(ax, where, half, green)
%DRAW_RECOMMENDED  Draw the recommended square and pick area (dashed) around the start position.
    A = where(4, :);  B = where(5, :);  T = where(3, :);          % [forward left]
    h(1) = rectangle(ax, 'Position', [A(2) A(1) B(2) - A(2) B(1) - A(1)], 'EdgeColor', green, 'LineStyle', '--', 'LineWidth', 1.2);
    h(2) = text(ax, (A(2) + B(2)) / 2, B(1) + 0.035, 'recommended pick area', 'HorizontalAlignment', 'center', 'Color', green, 'FontSize', 8);
    h(3) = rectangle(ax, 'Position', [T(2) - half T(1) - half 2 * half 2 * half], 'EdgeColor', [0.4 0.4 0.4], 'LineStyle', '--', 'LineWidth', 1.2);
    h(4) = text(ax, T(2), T(1) + half + 0.035, 'recommended square', 'HorizontalAlignment', 'center', 'Color', [0.4 0.4 0.4], 'FontSize', 8);
    h(5) = text(ax, A(2) - 0.02, A(1) - 0.02, 'A', 'Color', green, 'FontWeight', 'bold', 'HorizontalAlignment', 'center');
    h(6) = text(ax, B(2) + 0.02, B(1) + 0.02, 'B', 'Color', green, 'FontWeight', 'bold', 'HorizontalAlignment', 'center');
end
