function UR_RunPolicy(head, task)
%UR_RUNPOLICY  Let the Octo policy control the robot: picture in, motion out, repeat.
%
%   UR_RunPolicy('pretrained')    Octo as it was downloaded
%   UR_RunPolicy('my_head')       Octo with the action head that UR_FineTune('my_head') wrote
%
%   UR_RunPolicy('my_head', 'pick up the blue block and put it in the square')
%                                 the same, with another sentence for this one run
%
%   INPUT:  head - 'pretrained', or the name that you gave to UR_FineTune
%           task - optional: a task sentence for this run only. Without it the
%                  pretrained policy gets the sentence that you typed the first
%                  time, and a fine-tuned head the sentence of its demonstrations.
%   OUTPUT: none. Every run is saved in a new folder runs/run_<date>_<time>
%           with the pictures that the policy saw and a table steps.csv.
%
%   The loop, once per picture:
%     1. take a picture and cut out the square part that the policy sees;
%     2. give the picture and your task sentence to the policy, which answers
%        with the next four steps (position change and gripper command);
%     3. carry out the first s.exec_steps of them with lab6_execute, which
%        keeps the flange inside the allowed box;
%     4. repeat until the policy stops moving, s.max_pictures is reached, or
%        you press q in the figure window.
%
%   SAFETY: the motion comes from a neural network. Every step is shortened to
%   s.max_step, the flange cannot go below the grasp height, and the run ends
%   when a step would leave the box in X or Y. The first move waits for a typed
%   yes. Speed slider at 25%, hand near the e-stop for the whole run.
%
%   Your values are read from lab6_settings.m.

    if nargin < 1
        error('UR_RunPolicy:noHead', 'Say which action head to use: UR_RunPolicy(''pretrained'') or UR_RunPolicy(''my_head'').');
    end
    s = lab6_settings();
    if ~lab6_check_settings(s), return; end
    here = fileparts(mfilename('fullpath'));

    policy = lab6_load_policy(s, head);
    rig = Lab6Rig(s);
    headTask = fullfile(here, 'heads', [char(head) '_task.txt']);
    if nargin > 1 && ~isempty(task)          % a sentence for this run only
        s.task = strtrim(char(task));
        fprintf('  Task for this run only: "%s"\n', s.task);
    elseif isfile(headTask)                  % a fine-tuned head runs with the sentence of its demonstrations
        s.task = strtrim(fileread(headTask));
        fprintf('  Task (the sentence of the demonstrations of %s): "%s"\n', char(head), s.task);
    else
        s.task = lab6_ask_task(s);           % typed once and then remembered
    end

    if rig.isSim
        a = s.pick_area;
        xy = [a(1) + rand * (a(2) - a(1)), a(3) + rand * (a(4) - a(3))];   % a random spot in the pick area
        rig.simPlaceCube(xy);
        fprintf('  The simulated block is at X = %.3f, Y = %.3f m.\n', xy);
    else
        fprintf('\n  WARNING: the robot will move to positions that a neural network chooses.\n');
        fprintf('  The block is in the pick area, everyone is out of reach of the arm, the speed slider is at 25%%.\n');
        fprintf('  Keep your hand near the e-stop for the whole run.\n');
        if ~strcmpi(strtrim(input('  Type "yes" to start: ', 's')), 'yes')
            fprintf('  Cancelled. The robot does not move.\n');
            return
        end
    end

    fprintf('  Moving to the start pose and opening the gripper...\n');
    rig.moveJoints(s.start_pose);
    rig.grip('release');
    pose0 = rig.readPose();
    box = lab6_box(s, pose0(4:5));
    fprintf('  Allowed box: X %.3f to %.3f, Y %.3f to %.3f, Z %.3f to %.3f m.\n', ...
        box.xy_min(1), box.xy_max(1), box.xy_min(2), box.xy_max(2), box.z_min, box.z_max);

    runDir = fullfile(here, 'runs', ['run_' char(datetime('now', 'Format', 'yyyyMMdd_HHmmss'))]);
    mkdir(runDir);
    fid = fopen(fullfile(runDir, 'steps.csv'), 'w');
    fprintf(fid, 'picture,step,policy_s,x,y,z,dx,dy,dz,gripper,gripper_raw,executed\n');
    closeLog = onCleanup(@() fclose(fid));

    fig = figure(1); clf;
    setappdata(fig, 'key', '');
    set(fig, 'KeyPressFcn', @(~, e) setappdata(fig, 'key', e.Key));
    fprintf('  Running. Click the figure window and press q to stop after the current picture. Closing the window also stops the run.\n');

    n = s.exec_steps;
    quiet = 0;                                   % pictures in a row with almost no motion
    reason = sprintf('%d pictures reached', s.max_pictures);
    for k = 1:s.max_pictures
        % ---- 1. observe ---------------------------------------------------------------
        img = rig.picture();
        pose = rig.readPose();

        % ---- 2. ask the policy --------------------------------------------------------
        t = tic;
        out = policy.step_chunk(py.numpy.array(img), s.task, int32(s.n_samples));
        tPolicy = toc(t);
        D    = double(out{'world_vector'});      % 4 x 3 position change per step, meters
        G    = double(out{'gripper'});           % 4 values, +1 open, -1 close
        Graw = double(out{'gripper_raw'});       % 4 values, 0 = close ... 1 = open
        D = D(1:n, :);  G = G(1:n);  Graw = Graw(1:n);
        G = G(:)';  Graw = Graw(:)';

        % ---- 3. limit every step, then carry the steps out -----------------------------
        for j = 1:n
            len = norm(D(j, :));
            if len > s.max_step
                D(j, :) = D(j, :) * (s.max_step / len);
            end
        end
        show(fig, img, sprintf('picture %d   motion [%+.0f %+.0f %+.0f] mm   gripper %s   [q stops]', ...
            k, 1000 * sum(D, 1), openclose(G(end))));
        imwrite(img, fullfile(runDir, sprintf('frame_%02d.png', k)));
        fprintf('  picture %2d  (%.1f s)', k, tPolicy);
        for j = 1:n
            fprintf('   step %d: [%+5.1f %+5.1f %+5.1f] mm %s', j, 1000 * D(j, :), openclose(G(j)));
        end
        fprintf('\n');
        if ~ishandle(fig) || strcmp(getappdata(fig, 'key'), 'q')
            reason = 'stopped by the user (q in the figure window, or the window was closed)';
            break
        end

        gripperBefore = rig.gripper;
        try
            [nDone, leftBox] = lab6_execute(rig, box, D, G);
        catch err
            if ~(rig.isSim && strcmp(err.identifier, 'Lab6Rig:moveFailed')), rethrow(err); end
            reason = 'the simulated arm cannot reach the position that the policy asked for';
            break
        end
        p = pose(4:6);
        for j = 1:n
            fprintf(fid, '%d,%d,%.2f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d,%.3f,%d\n', ...
                k, j, tPolicy, p, D(j, :), G(j), Graw(j), j <= nDone);
            p = p + D(j, :);
        end
        if leftBox
            reason = 'a step would have left the allowed box';
            break
        end

        % ---- 4. has the policy stopped moving? -----------------------------------------
        if norm(sum(D, 1)) < 0.006 && rig.gripper == gripperBefore      % under 6 mm in total: standing still
            quiet = quiet + 1;
        else
            quiet = 0;
        end
        if quiet >= 3
            reason = 'the policy has stopped moving';
            break
        end
    end

    fprintf('  Run ended after %d pictures: %s.\n', k, reason);
    if rig.isSim
        fprintf('  Simulated block in the square: %s\n', yesno(rig.simCubeOnTarget()));
        img = rig.picture();
        show(fig, img, 'after the run');
        imwrite(img, fullfile(runDir, 'after.png'));
    end
    fprintf('  Pictures and steps of this run: %s\n', runDir);
    fprintf('  Returning to the start pose.\n');
    rig.moveJoints(s.start_pose);
    if rig.gripper < 0
        if ~rig.isSim
            input('  The gripper is still closed. Press Enter to open it (a block that it holds drops onto the table): ', 's');
        end
        rig.grip('release');
    end
    fprintf('\n');
end

% -------------------------------------------------------------------------
function w = openclose(g)
    if g > 0, w = 'open'; else, w = 'CLOSE'; end
end

function w = yesno(tf)
    if tf, w = 'yes'; else, w = 'NO'; end
end

function show(fig, img, txt)
%SHOW  Draw the picture in the figure window, if the window is still open.
    if ~ishandle(fig), return; end
    figure(fig); imshow(img); title(txt); drawnow;
end
