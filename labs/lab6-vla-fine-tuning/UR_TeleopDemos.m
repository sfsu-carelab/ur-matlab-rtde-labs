function UR_TeleopDemos(nEpisodes)
%UR_TELEOPDEMOS  Record demonstrations of the pick and place by driving the robot from the keyboard.
%
%   UR_TeleopDemos(10)      records 10 demonstrations and adds them to the demo folder
%   UR_TeleopDemos          records 5
%
%   INPUT:  nEpisodes - how many demonstrations to record in this run
%   OUTPUT: none. Each demonstration becomes a folder ep_001,
%           ep_002, ... inside s.demoFolder, with the camera pictures
%           (frame_01.png, ...), a table steps.csv and the sentence in task.txt.
%
%   You are the demonstrator. For every demonstration you put the block somewhere in the
%   pick area, and then you drive the gripper to the block, pick it up and put
%   it in the square. Every key press is one step. The script saves a picture
%   before every s.exec_steps steps, together with the four steps that you
%   made next. Those four steps are what the policy learns to predict from the
%   picture.
%
%   Click the figure window first, then use these keys:
%     up / down arrow      one step forward / back (away from / toward the robot base)
%     left / right arrow   one step left / right, as seen from behind the robot
%     w / s                one step up / down
%     space                close or open the gripper
%     Enter                the block is in the square: save this demonstration
%     Backspace            throw this demonstration away and record it again
%     q                    stop (the demonstration in progress is not saved); closing the
%                          figure window does the same
%   A step is s.step long. Hold Shift for a short step of 5 mm.
%
%   SAFETY: the robot moves only when you press a key, and after a demonstration
%   when it returns to the start pose. Every step is checked by lab6_execute:
%   the gripper cannot go below the grasp height or leave the allowed box. The
%   start of the script waits for a typed yes. Hand near the e-stop.
%
%   Your values are read from lab6_settings.m.

    if nargin < 1, nEpisodes = 5; end
    s = lab6_settings();
    if ~lab6_check_settings(s), return; end
    here = fileparts(mfilename('fullpath'));
    demoDir = fullfile(here, s.demoFolder);
    if ~isfolder(demoDir), mkdir(demoDir); end
    old = dir(fullfile(demoDir, 'ep_*'));
    old = old([old.isdir]);
    first = 1;
    for k = 1:numel(old)
        v = sscanf(old(k).name, 'ep_%d');
        if ~isempty(v), first = max(first, v + 1); end
    end
    H = 4;                                   % the policy predicts four steps per picture
    fine = 0.005;                            % length of a short step (Shift), meters
    maxSteps = 150;                          % a demonstration ends after this many steps at the latest

    rig = Lab6Rig(s);
    fprintf('\n  %d demonstrations will be recorded as ep_%03d to ep_%03d in the folder %s.\n', ...
        nEpisodes, first, first + nEpisodes - 1, s.demoFolder);
    s.task = lab6_ask_task(s, demoDir);      % typed once; later demonstrations get the same sentence
    if ~rig.isSim
        fprintf('\n  WARNING: the robot moves when you press a key in the figure window.\n');
        fprintf('  Keep everyone out of reach of the arm. Keep your hand near the e-stop.\n');
        if ~strcmpi(strtrim(input('  Type "yes" to start: ', 's')), 'yes')
            fprintf('  Cancelled. The robot does not move.\n');
            return
        end
    end

    fprintf('  Moving to the start pose and opening the gripper...\n');
    rig.moveJoints(s.start_pose);
    rig.grip('release');
    pose0 = rig.readPose();
    home  = pose0(4:6);
    [~, keyTurn] = lab6_station_turn(home(1:2));   % which base axis points from the base toward the sheet
    box   = lab6_box(s, home(1:2));
    if home(3) < s.grasp_z + 0.03 || home(3) > box.z_max
        fprintf('  The start pose is %.0f mm above the grasp height; it must be between 30 and %.0f mm above it. Check s.start_pose and s.grasp_z.\n', ...
            1000 * (home(3) - s.grasp_z), 1000 * s.z_travel);
        return
    end

    fig = figure(1); clf;
    setappdata(fig, 'key', '');
    setappdata(fig, 'shift', false);
    set(fig, 'KeyPressFcn', @(~, e) key_down(fig, e));
    fprintf('  Keys: arrows = forward, back, left, right, w/s = up/down, space = gripper, Enter = save, Backspace = again, q = stop. Shift = 5 mm step.\n');

    cells = [];                              % the simulated block uses the pick area evenly, as a 3 x 3 grid
    nSaved = 0;
    e = first;
    quit = false;
    while e < first + nEpisodes && ~quit
        % ---- 1. the block goes to a new spot ------------------------------------------
        if rig.isSim
            if isempty(cells), cells = randperm(9); end
            c = cells(1); cells(1) = [];
            cx = mod(c - 1, 3); cy = floor((c - 1) / 3);
            a = s.pick_area;
            rig.simPlaceCube([a(1) + (cx + rand) * (a(2) - a(1)) / 3, a(3) + (cy + rand) * (a(4) - a(3)) / 3]);
        else
            spot = mod(e - 1, 9) + 1;        % the spots 1 to 9 of the pick area, in turn (Figure 4a of the manual)
            show(fig, rig.picture(), sprintf('demonstration %d: put the block near spot %d of the pick area, step back, press Enter', e, spot));
            fprintf('  Demonstration %d: put the block near spot %d of the pick area, step back, then press Enter in the figure window.\n', e, spot);
            key = '';
            while ~any(strcmp(key, {'return', 'q'}))
                key = next_key(fig);
            end
            if strcmp(key, 'q'), break; end
        end

        % ---- 2. a start position, a little different every time -----------------------
        p0 = home + (2 * rand(1, 3) - 1) .* [0.03 0.03 0.02];
        rig.moveThrough(p0);

        % ---- 3. the demonstration: one key, one step ----------------------------------
        tmp = fullfile(demoDir, sprintf('incomplete_%03d', e));
        if isfolder(tmp), rmdir(tmp, 's'); end
        mkdir(tmp);
        steps = zeros(0, 4);                 % every step that was made: [dx dy dz gripper]
        pics  = zeros(0, 5);                 % every saved picture: [number of steps before it, x, y, z, gripper]
        outcome = '';
        while isempty(outcome)
            img = rig.picture();
            pose = rig.readPose();
            p = pose(4:6);
            n = size(steps, 1);
            if mod(n, s.exec_steps) == 0 && (isempty(pics) || pics(end, 1) ~= n)
                pics(end + 1, :) = [n, p, rig.gripper]; %#ok<AGROW>
                imwrite(img, fullfile(tmp, sprintf('frame_%02d.png', size(pics, 1))));
            end
            show(fig, img, sprintf('demonstration %d, step %d   [Enter saves, Backspace again, q stops]', e, n));
            if n >= maxSteps
                fprintf('  %d steps reached. This demonstration is thrown away.\n', maxSteps);
                outcome = 'again';
                break
            end

            key = next_key(fig);
            len = s.step;
            if ishandle(fig) && getappdata(fig, 'shift'), len = fine; end
            d = [0 0 0];
            g = rig.gripper;
            switch key
                case 'uparrow',    d(1:2) = len * keyTurn(:, 1)';     % forward, away from the robot base
                case 'downarrow',  d(1:2) = -len * keyTurn(:, 1)';
                case 'leftarrow',  d(1:2) = len * keyTurn(:, 2)';     % left, seen from behind the robot
                case 'rightarrow', d(1:2) = -len * keyTurn(:, 2)';
                case 'w',          d(3) = +len;
                case 's',          d(3) = -len;
                case 'space',      g = -g;
                case 'return',     outcome = 'save';  continue
                case 'backspace',  outcome = 'again'; continue
                case 'q',          outcome = 'quit';  continue
                otherwise,         continue
            end
            d(3) = min(max(p(3) + d(3), box.z_min), box.z_max) - p(3);     % the same Z limits as lab6_execute
            if norm(d) < 0.002 && g == rig.gripper       % nothing left to move: the robot does not resolve less than 2 mm
                if key == 's'
                    fprintf('  The gripper is at the lowest allowed height. No step.\n');
                else
                    fprintf('  The gripper is at the highest allowed height. No step.\n');
                end
                continue
            end
            try
                [~, leftBox] = lab6_execute(rig, box, d, g);
            catch err
                if ~(rig.isSim && strcmp(err.identifier, 'Lab6Rig:moveFailed')), rethrow(err); end
                fprintf('  The simulated arm cannot reach that position. No step.\n');
                continue
            end
            if leftBox
                fprintf('  That step would leave the allowed box. No step.\n');
                continue
            end
            steps(end + 1, :) = [d, g]; %#ok<AGROW>
        end

        % ---- 4. save, repeat or stop ---------------------------------------------------
        if strcmp(outcome, 'save') && size(steps, 1) >= H
            n = size(steps, 1);
            if pics(end, 1) ~= n                      % a last picture, after the last step: the task is done
                pose = rig.readPose();
                pics(end + 1, :) = [n, pose(4:6), rig.gripper]; %#ok<AGROW>
                imwrite(rig.picture(), fullfile(tmp, sprintf('frame_%02d.png', size(pics, 1))));
            end
            padded = [steps; repmat([0 0 0 steps(end, 4)], H, 1)];        % after the last step: stand still
            fid = fopen(fullfile(tmp, 'steps.csv'), 'w');
            fprintf(fid, 'picture,x,y,z,gripper,dx1,dy1,dz1,g1,dx2,dy2,dz2,g2,dx3,dy3,dz3,g3,dx4,dy4,dz4,g4\n');
            for r = 1:size(pics, 1)
                next4 = padded(pics(r, 1) + (1:H), :);                    % the four steps made after this picture: the label
                fprintf(fid, '%d', r);
                fprintf(fid, ',%.6f', [pics(r, 2:5), reshape(next4', 1, [])]);
                fprintf(fid, '\n');
            end
            fclose(fid);
            fid = fopen(fullfile(tmp, 'task.txt'), 'w');
            fprintf(fid, '%s\n', s.task);
            fclose(fid);
            movefile(tmp, fullfile(demoDir, sprintf('ep_%03d', e)));
            nSaved = nSaved + 1;
            if rig.isSim
                fprintf('  Demonstration %d saved: %d steps, %d pictures. Block in the square: %s\n', ...
                    e, n, size(pics, 1), yesno(rig.simCubeOnTarget()));
            else
                fprintf('  Demonstration %d saved: %d steps, %d pictures.\n', e, n, size(pics, 1));
            end
            e = e + 1;
        else
            if strcmp(outcome, 'save')
                fprintf('  Fewer than %d steps: nothing to save.\n', H);
            elseif strcmp(outcome, 'again')
                fprintf('  Demonstration %d thrown away. It will be recorded again.\n', e);
            end
            if isfolder(tmp), rmdir(tmp, 's'); end
            quit = strcmp(outcome, 'quit');
        end

        % ---- 5. back to the start pose, gripper open ----------------------------------
        if rig.gripper < 0, rig.grip('release'); end
        cur = rig.readPose();
        rig.moveThrough([cur(4:5) home(3); home]);
    end

    fprintf('  Returning to the start pose.\n');
    rig.moveJoints(s.start_pose);
    n = numel(dir(fullfile(demoDir, 'ep_*')));
    fprintf('\n  %d demonstrations recorded in this run. The folder %s now holds %d.\n', nSaved, s.demoFolder, n);
    fprintf('  If the block was not put in the square in a demonstration, delete the folder of that demonstration.\n\n');
end

% -------------------------------------------------------------------------
function key_down(fig, e)
%KEY_DOWN  Remember the key that was pressed in the figure window, and whether Shift was held.
    if any(strcmp(e.Key, {'shift', 'control', 'alt', 'command'})), return; end
    setappdata(fig, 'shift', any(strcmp(e.Modifier, 'shift')));
    setappdata(fig, 'key', e.Key);
end

function key = next_key(fig)
%NEXT_KEY  Wait for the next key press in the figure window. Keys pressed during a motion are ignored.
    if ~ishandle(fig), key = 'q'; return; end
    setappdata(fig, 'key', '');
    while ishandle(fig) && isempty(getappdata(fig, 'key'))
        pause(0.02);
    end
    if ishandle(fig), key = getappdata(fig, 'key'); else, key = 'q'; end
end

function w = yesno(tf)
    if tf, w = 'yes'; else, w = 'NO'; end
end

function show(fig, img, txt)
%SHOW  Draw the picture in the figure window, if the window is still open.
    if ~ishandle(fig), return; end
    figure(fig); imshow(img); title(txt); drawnow;
end
