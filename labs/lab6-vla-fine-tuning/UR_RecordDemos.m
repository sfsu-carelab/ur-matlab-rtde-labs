function UR_RecordDemos(nEpisodes)
%UR_RECORDDEMOS  Record demonstrations of the pick and place for fine-tuning.
%
%   UR_RecordDemos(10)      records 10 demonstrations and adds them to the demo folder
%   UR_RecordDemos          records 5
%
%   INPUT:  nEpisodes - how many demonstrations to record in this run
%   OUTPUT: none. Each demonstration (an episode) becomes a folder ep_001,
%           ep_002, ... inside s.demoFolder, with one picture per policy step
%           (frame_01.png, ...), a table steps.csv and the sentence in task.txt.
%
%   FOR THE SIMULATED STATION ONLY (s.useSim = true, Appendix A of the manual). On
%   the robot, record with UR_TeleopLive.
%
%   The robot records by itself. You put the block in the square once. For every
%   episode the robot then
%     1. carries the block from the square to a random spot in the pick area,
%     2. goes back to the start pose,
%     3. picks the block up and puts it in the square, while this script saves,
%        before every motion, the camera picture and the steps that come next.
%   Step 3 is the demonstration. The motion is planned by lab6_teacher, which
%   knows where the block is because the robot put it there. The policy will
%   later see only the pictures.
%
%   Press q in the figure window to stop after the current episode. The start
%   of the script waits for a typed yes.
%
%   Your values are read from lab6_settings.m.

    if nargin < 1, nEpisodes = 5; end
    s = lab6_settings();
    if ~s.useSim                             % scripted recording is for the simulated station only
        fprintf('UR_RecordDemos records on the simulated station only (Appendix A of the manual).\n');
        fprintf('On the robot, record with UR_TeleopDemos.\n');
        return;
    end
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

    rig = Lab6Rig(s);
    fprintf('\n  %d demonstrations will be recorded as ep_%03d to ep_%03d in the folder %s.\n', ...
        nEpisodes, first, first + nEpisodes - 1, s.demoFolder);
    s.task = lab6_ask_task(s, demoDir);      % typed once; later demonstrations get the same sentence
    if rig.isSim
        rig.simPlaceCube(s.target_xy);
    else
        fprintf('\n  Put the block in the center of the square, with its sides parallel to the sides of the square.\n');
        fprintf('  WARNING: the robot will then move on its own for about %d minutes.\n', ceil(nEpisodes * 2.5));
        fprintf('  Keep everyone out of reach of the arm. Speed slider at 25%%. Keep your hand near the e-stop.\n');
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
    box   = lab6_box(s, home(1:2));
    if home(3) < s.grasp_z + 0.03 || home(3) > box.z_max
        fprintf('  The start pose is %.0f mm above the grasp height; it must be between 30 and %.0f mm above it. Check s.start_pose and s.grasp_z.\n', ...
            1000 * (home(3) - s.grasp_z), 1000 * s.z_travel);
        return
    end

    fig = figure(1); clf;
    setappdata(fig, 'key', '');
    set(fig, 'KeyPressFcn', @(~, e) setappdata(fig, 'key', e.Key));
    fprintf('  Recording. Click the figure window and press q to stop after the current recording.\n');

    cells = [];                              % the pick area is used evenly: a 3 x 3 grid, in random order
    nSaved = 0;
    for e = first:first + nEpisodes - 1
        % ---- 1. the robot puts the block at a new random spot -------------------------
        if isempty(cells), cells = randperm(9); end
        c = cells(1); cells(1) = [];
        cx = mod(c - 1, 3); cy = floor((c - 1) / 3);
        a = s.pick_area;
        cube = [a(1) + (cx + rand) * (a(2) - a(1)) / 3, a(3) + (cy + rand) * (a(4) - a(3)) / 3];
        fprintf('  Recording %d: moving the block to X = %.3f, Y = %.3f m...\n', e, cube);
        run_goals(rig, box, lab6_goals(s.target_xy, cube, s), s);

        % ---- 2. back to a start position, a little different every time ---------------
        p0 = home + (2 * rand(1, 3) - 1) .* [0.03 0.03 0.02];
        cur = rig.readPose();
        rig.moveThrough([cur(4:5) p0(3); p0]);

        % ---- 3. the demonstration ------------------------------------------------------
        tmp = fullfile(demoDir, sprintf('incomplete_%03d', e));
        if isfolder(tmp), rmdir(tmp, 's'); end
        mkdir(tmp);
        goals = lab6_goals(cube, s.target_xy, s);
        rows = zeros(0, 5 + 4 * H);
        k = 0;
        while ~isempty(goals) && k < 60
            k = k + 1;
            img = rig.picture();
            imwrite(img, fullfile(tmp, sprintf('frame_%02d.png', k)));
            pose = rig.readPose();
            p = pose(4:6);
            g = rig.gripper;
            [D4, G4] = lab6_teacher(p, g, goals, H, s.step);            % what the teacher does next: the label
            rows(end + 1, :) = [k, p, g, reshape([D4, G4']', 1, [])]; %#ok<AGROW>
            [De, Ge, goalsAfter] = lab6_teacher(p, g, goals, s.exec_steps, s.step);
            % Deliberate error: half of the time, while the gripper travels at hover height
            % or above, the motion ends up to s.noise beside the teacher's line. The teacher
            % plans again from where the arm really is, so the demonstrations also show how
            % to come back from a small error. Without this the policy never sees one.
            pEnd = p + sum(De, 1);
            if s.noise > 0 && all(Ge == g) && pEnd(3) >= s.grasp_z + s.hover_dz - 0.001 && rand < 0.5
                De(end, 1:2) = De(end, 1:2) + (2 * rand(1, 2) - 1) * s.noise;
            end
            show(fig, img, sprintf('recording %d, picture %d   [q stops after this recording]', e, k));
            lab6_execute(rig, box, De, Ge);
            goals = goalsAfter;
        end

        fid = fopen(fullfile(tmp, 'steps.csv'), 'w');
        fprintf(fid, 'picture,x,y,z,gripper,dx1,dy1,dz1,g1,dx2,dy2,dz2,g2,dx3,dy3,dz3,g3,dx4,dy4,dz4,g4\n');
        for r = 1:size(rows, 1)
            fprintf(fid, '%d', rows(r, 1));
            fprintf(fid, ',%.6f', rows(r, 2:end));
            fprintf(fid, '\n');
        end
        fclose(fid);
        fid = fopen(fullfile(tmp, 'task.txt'), 'w');
        fprintf(fid, '%s\n', s.task);
        fclose(fid);
        movefile(tmp, fullfile(demoDir, sprintf('ep_%03d', e)));
        nSaved = nSaved + 1;
        if rig.isSim
            fprintf('  Recording %d saved: %d pictures. Block in the square: %s\n', e, k, yesno(rig.simCubeOnTarget()));
        else
            fprintf('  Recording %d saved: %d pictures.\n', e, k);
        end
        if ~ishandle(fig) || strcmp(getappdata(fig, 'key'), 'q')
            fprintf('  Stopped by the user (q in the figure window, or the window was closed).\n');
            break
        end
    end

    fprintf('  Returning to the start pose.\n');
    rig.moveJoints(s.start_pose);
    n = numel(dir(fullfile(demoDir, 'ep_*')));
    fprintf('\n  %d recordings made in this run. The folder %s now holds %d.\n', nSaved, s.demoFolder, n);
    fprintf('  If the block was not grasped or not put in the square in a recording, delete the folder of that recording.\n\n');
end

% -------------------------------------------------------------------------
function run_goals(rig, box, goals, s)
%RUN_GOALS  Let the teacher work through a goal list without recording (used to move the block).
    while ~isempty(goals)
        pose = rig.readPose();
        [D, G, goals] = lab6_teacher(pose(4:6), rig.gripper, goals, 4, s.step);
        lab6_execute(rig, box, D, G);
    end
end

function w = yesno(tf)
    if tf, w = 'yes'; else, w = 'NO'; end
end

function show(fig, img, txt)
%SHOW  Draw the picture in the figure window, if the window is still open.
    if ~ishandle(fig), return; end
    figure(fig); imshow(img); title(txt); drawnow;
end
