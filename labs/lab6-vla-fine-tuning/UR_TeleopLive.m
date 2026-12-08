function UR_TeleopLive(nDemos)
%UR_TELEOPLIVE  Record demonstrations by driving the robot continuously from the keyboard.
%
%   UR_TeleopLive(10)       records 10 demonstrations and adds them to the demo folder
%   UR_TeleopLive           records 5
%
%   INPUT:  nDemos - how many demonstrations to record in this run
%   OUTPUT: none. Each demonstration becomes a folder ep_001, ep_002, ... inside
%           s.demoFolder, in the same format as UR_TeleopDemos: the camera pictures
%           (frame_01.png, ...), a table steps.csv and the sentence in task.txt.
%
%   You are the demonstrator. For every demonstration you put the block somewhere in the
%   pick area, then you drive the gripper to the block, pick it up and put it in the
%   square. The gripper moves while you HOLD a key and stops when you let go, so you
%   can pause at any time to plan the next move. Nothing is recorded while the gripper
%   stands still. While it moves, a step is recorded every s.step of travel, and a
%   picture is saved before every s.exec_steps steps.
%
%   Click the figure window first, then use these keys:
%     up / down arrow      hold: move forward / back (away from / toward the robot base)
%     left / right arrow   hold: move left / right, as seen from behind the robot
%     w / s                hold: move up / down
%     Shift (held)         slow motion
%     space                close or open the gripper
%     Enter                the block is in the square: save this demonstration
%     Backspace            throw this demonstration away and record it again
%     q                    stop (the demonstration in progress is not saved); closing
%                          the figure window does the same
%   UR_TeleopDemos records the same demonstrations with one step per key press.
%
%   NEEDS the Lab 6 server script URServerScript_Robotiq2F_PolyScopeX.script from this
%   folder, playing in a Script Code node on the Teach Pendant. The motion is sent as joint
%   speeds (sendSpeedJCommands); that script keeps each speed for a quarter of a
%   second only, so the arm stops by itself if MATLAB stops sending.
%
%   SAFETY: the robot moves only while you hold a key, and after a demonstration when it
%   returns to the start pose. The gripper cannot go below the grasp height or leave the
%   allowed box. The start of the script waits for a typed yes. Keep your hand near the
%   e-stop.
%
%   Your values are read from lab6_settings.m.

    if nargin < 1, nDemos = 5; end
    s = lab6_settings();
    if ~lab6_check_settings(s), return; end
    if s.useSim
        fprintf('  UR_TeleopLive drives the real robot only. On the simulated station use UR_TeleopDemos.\n');
        return
    end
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

    H = 4;                       % the policy predicts four steps per picture
    vFast = 0.04;                % m/s while a key is held
    vSlow = 0.01;                % m/s with Shift
    tCmd = 0.1;                  % s, life of one speed command
    accel = 0.8;                 % rad/s^2
    qdMax = 0.6;                 % rad/s, cap on every joint
    minStep = 0.005;             % m, shorter moves at a stop are not recorded as a step

    rig = Lab6Rig(s);
    ur = rig.ur;
    robot = ur.RigidBodyTree;
    ee = robot.BodyNames{end};
    stopper = onCleanup(@() stop_arm(ur));
    fprintf('\n  %d demonstrations will be recorded as ep_%03d to ep_%03d in the folder %s.\n', ...
        nDemos, first, first + nDemos - 1, s.demoFolder);
    s.task = lab6_ask_task(s, demoDir);
    fprintf('\n  WARNING: the robot moves while you HOLD a key in the figure window.\n');
    fprintf('  Keep everyone out of reach of the arm. Keep your hand near the e-stop.\n');
    if ~strcmpi(strtrim(input('  Type "yes" to start: ', 's')), 'yes')
        fprintf('  Cancelled. The robot does not move.\n');
        return
    end

    fprintf('  Moving to the start pose and opening the gripper...\n');
    rig.moveJoints(s.start_pose);
    rig.grip('release');
    pose0 = rig.readPose();
    home = pose0(4:6);
    [~, keyTurn] = lab6_station_turn(home(1:2));   % which base axis points from the base toward the sheet
    box = lab6_box(s, home(1:2));

    fig = figure(1); clf;
    setappdata(fig, 'held', containers.Map());
    setappdata(fig, 'released', containers.Map());
    setappdata(fig, 'clock', tic);
    setappdata(fig, 'tap', '');
    setappdata(fig, 'shift', false);
    set(fig, 'KeyPressFcn', @(~, e) key_down(fig, e), 'KeyReleaseFcn', @(~, e) key_up(fig, e));
    fprintf('  Keys: HOLD arrows = forward, back, left, right, HOLD w/s = up/down, Shift = slow, space = gripper, Enter = save, Backspace = again, q = stop.\n');

    e = first;
    nSaved = 0;
    quit = false;
    while e < first + nDemos && ~quit
        % ---- 1. the block goes to a new spot ------------------------------------------
        spot = mod(e - 1, 9) + 1;            % the spots 1 to 9 of the pick area, in turn (Figure 4a of the manual)
        show(fig, rig.picture(), sprintf('demonstration %d: put the block near spot %d of the pick area, step back, press Enter', e, spot));
        fprintf('  Demonstration %d: put the block near spot %d of the pick area, step back, then press Enter in the figure window.\n', e, spot);
        if strcmp(wait_tap(fig, {'return', 'q'}), 'q'), break; end

        % ---- 2. a start position, a little different every time -----------------------
        rig.moveThrough(home + (2 * rand(1, 3) - 1) .* [0.03 0.03 0.02]);

        % ---- 3. the demonstration: hold a key to move -----------------------------------
        tmp = fullfile(demoDir, sprintf('incomplete_%03d', e));
        if isfolder(tmp), rmdir(tmp, 's'); end
        mkdir(tmp);
        steps = zeros(0, 4);                 % every step: [dx dy dz gripper]
        pics = zeros(0, 5);                  % every picture: [steps before it, x, y, z, gripper]
        frames = {};                         % the pictures, written to disk after the demonstration
        pose = rig.readPose();
        last = pose(4:6);                    % position at the last recorded step
        save_pic(last);
        outcome = '';
        moving = false;
        tShow = tic;
        while isempty(outcome)
            if ~ishandle(fig), outcome = 'quit'; break; end
            tap = getappdata(fig, 'tap');
            setappdata(fig, 'tap', '');
            switch tap
                case 'return',    outcome = 'save';  continue
                case 'backspace', outcome = 'again'; continue
                case 'q',         outcome = 'quit';  continue
                case 'space'
                    stop_arm(ur); moving = false;
                    pause(0.3);
                    pose = rig.readPose();
                    if norm(pose(4:6) - last) >= minStep, add_step(pose(4:6) - last, rig.gripper); last = pose(4:6); end
                    if rig.gripper > 0, rig.grip('grip'); else, rig.grip('release'); end
                    add_step([0 0 0], rig.gripper);
                    pose = rig.readPose();
                    last = pose(4:6);
                    continue
            end

            d = [is_held(fig, 'uparrow') - is_held(fig, 'downarrow'), ...
                 is_held(fig, 'leftarrow') - is_held(fig, 'rightarrow'), ...
                 is_held(fig, 'w') - is_held(fig, 's')];
            % One robot read per pass; the position comes from the same robot model that
            % readCartesianPose uses. (Hardware 2026-12-07: a second read made each pass so
            % slow that the server's quarter-second hold ran out and the motion stuttered.)
            q = readJointConfiguration(ur);
            p = tform2trvec(getTransform(robot, q, ee));
            vel = [0 0 0];
            if any(d)
                d(1:2) = (keyTurn * d(1:2)')';   % arrow keys are forward/back/left/right of the station
                if getappdata(fig, 'shift'), sp = vSlow; else, sp = vFast; end
                vel = sp * d / norm(d);
                ahead = p + vel * 0.45;          % stop each direction before the box edge
                if ahead(1) < box.xy_min(1) || ahead(1) > box.xy_max(1), vel(1) = 0; end
                if ahead(2) < box.xy_min(2) || ahead(2) > box.xy_max(2), vel(2) = 0; end
                if ahead(3) < box.z_min || ahead(3) > box.z_max, vel(3) = 0; end
            end
            if any(vel)
                J = geometricJacobian(robot, q, ee);           % rows 1-3 turning, 4-6 moving
                qd = (J \ [0 0 0 vel]')';                      % the tool keeps pointing down
                if max(abs(qd)) > qdMax, qd = qd * qdMax / max(abs(qd)); end
                sendSpeedJCommands(ur, qd, EndTime = tCmd, Acceleration = accel);
                moving = true;
            elseif moving
                stop_arm(ur); moving = false;
                pause(0.3);
                pose = rig.readPose(); p = pose(4:6);
                if norm(p - last) >= minStep, add_step(p - last, rig.gripper); last = p; end
            end

            nPicsBefore = size(pics, 1);
            if moving && norm(p - last) >= s.step       % one step per s.step of travel
                add_step(p - last, rig.gripper); last = p;
            end
            % Never a saved picture and a display refresh in the same pass, and fewer refreshes
            % while moving, so that the speed commands follow each other quickly enough.
            if size(pics, 1) > nPicsBefore
                tShow = tic;
            elseif toc(tShow) > 0.3 + 0.4 * moving
                show(fig, rig.picture(), sprintf('demonstration %d, step %d   [hold keys to move; Enter saves, Backspace again, q stops]', ...
                    e, size(steps, 1)));
                tShow = tic;
            end
            pause(0.01);
        end
        stop_arm(ur);

        % ---- 4. save, repeat or stop ---------------------------------------------------
        if strcmp(outcome, 'save') && size(steps, 1) >= H
            n = size(steps, 1);
            if pics(end, 1) ~= n                      % a last picture, after the last step
                pose = rig.readPose();
                pics(end + 1, :) = [n, pose(4:6), rig.gripper]; %#ok<AGROW>
                frames{end + 1} = rig.picture(); %#ok<AGROW>
            end
            for r = 1:numel(frames)
                imwrite(frames{r}, fullfile(tmp, sprintf('frame_%02d.png', r)));
            end
            padded = [steps; repmat([0 0 0 steps(end, 4)], H, 1)];        % after the last step: stand still
            fid = fopen(fullfile(tmp, 'steps.csv'), 'w');
            fprintf(fid, 'picture,x,y,z,gripper,dx1,dy1,dz1,g1,dx2,dy2,dz2,g2,dx3,dy3,dz3,g3,dx4,dy4,dz4,g4\n');
            for r = 1:size(pics, 1)
                next4 = padded(pics(r, 1) + (1:H), :);                    % the four steps made after this picture
                fprintf(fid, '%d', r);
                fprintf(fid, ',%.6f', [pics(r, 2:5), reshape(next4', 1, [])]);
                fprintf(fid, '\n');
            end
            fclose(fid);
            fid = fopen(fullfile(tmp, 'task.txt'), 'w');
            fprintf(fid, '%s\n', s.task);
            fclose(fid);
            movefile(tmp, fullfile(demoDir, sprintf('ep_%03d', e)));
            fprintf('  Demonstration %d saved: %d steps, %d pictures.\n', e, n, size(pics, 1));
            nSaved = nSaved + 1;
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

    function add_step(dp, g)
        steps(end + 1, :) = [dp, g];
        if mod(size(steps, 1), s.exec_steps) == 0, save_pic(last + dp); end   % last is updated after the call
    end

    function save_pic(pos)
        % Kept in memory: writing a picture file here paused the speed commands too long.
        pics(end + 1, :) = [size(steps, 1), pos, rig.gripper];
        frames{end + 1} = rig.picture();
    end
end

% -------------------------------------------------------------------------
function stop_arm(ur)
%STOP_ARM  Send joint speed zero.
    try
        sendSpeedJCommands(ur, zeros(1, 6), EndTime = 0.2, Acceleration = 1.5);
    catch
    end
end

function key_down(fig, e)
%KEY_DOWN  Remember when a motion key was last pressed (or auto-repeated); other keys are taps.
    setappdata(fig, 'shift', any(strcmp(e.Modifier, 'shift')));
    if any(strcmp(e.Key, {'uparrow', 'downarrow', 'leftarrow', 'rightarrow', 'w', 's'}))
        h = getappdata(fig, 'held');
        h(e.Key) = toc(getappdata(fig, 'clock')); %#ok<NASGU>  (containers.Map is a handle)
    elseif ~any(strcmp(e.Key, {'shift', 'control', 'alt', 'command'}))
        setappdata(fig, 'tap', e.Key);
    end
end

function key_up(fig, e)
%KEY_UP  Remember when a key was released.
    setappdata(fig, 'shift', any(strcmp(e.Modifier, 'shift')));
    r = getappdata(fig, 'released');
    r(e.Key) = toc(getappdata(fig, 'clock')); %#ok<NASGU>  (containers.Map is a handle)
end

function tf = is_held(fig, key)
%IS_HELD  A key is held if it was pressed after its last release and its auto-repeat is still
%   arriving. The second condition stops the arm if a release is ever missed.
    h = getappdata(fig, 'held');
    r = getappdata(fig, 'released');
    if ~isKey(h, key) || toc(getappdata(fig, 'clock')) - h(key) > 1.2
        tf = false;
        return
    end
    tf = ~isKey(r, key) || r(key) < h(key);
end

function k = wait_tap(fig, keys)
%WAIT_TAP  Wait until one of the given keys is pressed in the figure window.
    setappdata(fig, 'tap', '');
    k = '';
    while ishandle(fig) && ~any(strcmp(k, keys))
        pause(0.03);
        k = getappdata(fig, 'tap');
    end
    if ~ishandle(fig), k = 'q'; end
    setappdata(fig, 'tap', '');
end

function show(fig, img, txt)
%SHOW  Draw the picture in the figure window (updating the image is faster than redrawing it).
    if ~ishandle(fig), return; end
    him = getappdata(fig, 'him');
    if isempty(him) || ~isvalid(him)
        set(0, 'CurrentFigure', fig);
        him = imshow(img);
        setappdata(fig, 'him', him);
    else
        set(him, 'CData', img);
    end
    title(him.Parent, txt);
    drawnow limitrate;
end
