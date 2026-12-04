function test_lab6_offline()
%TEST_LAB6_OFFLINE  Self-test of the Lab 6 software. Needs no robot and no camera.
%
%   test_lab6_offline
%
%   INPUT:  none
%   OUTPUT: none. Prints one line per check and ends with
%           ALL OFFLINE LAB 6 TESTS PASS  when everything works.
%
%   What it checks, in order:
%     1. the scripted teacher (lab6_teacher, lab6_goals) plans a complete pick and place;
%     2. Python starts and finds the Lab 6 files;
%     3. the simulated station draws a camera picture and moves;
%     4. the allowed box stops a step that would leave it (lab6_execute);
%     5. the pretrained Octo model loads and answers one picture.
%   Check 5 takes about one minute the first time in a MATLAB session.

    s = lab6_settings();
    s.useSim = true;                                   % this test always uses the simulated station
    s.start_pose = [4.63 -109.08 -101.88 -59.64 89.74 184.59];
    s.grasp_z = 0.100;  s.pick_area = [0.30 0.44 -0.14 -0.02];  s.target_xy = [0.40 -0.24];
    s.crop = [101 1 720 720];
    fprintf('\n  Lab 6 offline self-test\n');

    % ---- 1. teacher ---------------------------------------------------------------------
    goals = lab6_goals([0.35 -0.08], s.target_xy, s);
    p = [0.356 -0.103 0.179];  g = 1;  nSteps = 0;  closes = 0;  opens = 0;
    while ~isempty(goals) && nSteps < 500
        [D, G, goals] = lab6_teacher(p, g, goals, 1, s.step);
        check(norm(D) <= s.step + 1e-9, 'a teacher step is longer than s.step');
        closes = closes + (G < g);  opens = opens + (G > g);
        p = p + D;  g = G;  nSteps = nSteps + 1;
    end
    check(isempty(goals), 'the teacher did not finish');
    check(closes == 1 && opens == 1, 'the teacher must close once and open once');
    check(norm(p - [s.target_xy, s.grasp_z + s.carry_dz]) < 1e-9, 'the teacher did not end above the square');
    fprintf('  [1/5] teacher: a pick and place takes %d steps of at most %.0f mm.  OK\n', nSteps, 1000 * s.step);

    % ---- 2. Python ----------------------------------------------------------------------
    lab6_python(s);
    pe = pyenv;
    fprintf('  [2/5] Python %s is running (%s).  OK\n', char(pe.Version), char(pe.Executable));

    % ---- 3. simulated station -------------------------------------------------------------
    rig = Lab6Rig(s);
    rig.moveJoints(s.start_pose);
    pose = rig.readPose();
    check(norm(pose(4:6) - [0.3563 -0.1030 0.1794]) < 0.002, 'the simulated start pose is not where it should be');
    full = rig.fullPicture();
    check(isequal(size(full), [720 1280 3]) && isa(full, 'uint8'), 'the simulated camera picture is not 720 x 1280 x 3 uint8');
    img = rig.picture();
    check(isequal(size(img), [720 720 3]), 'the cropped picture is not 720 x 720 x 3');
    check(std(double(img(:))) > 10, 'the simulated camera picture is blank');
    fprintf('  [3/5] simulated station: flange at (%.3f, %.3f, %.3f) m, picture %d x %d.  OK\n', pose(4:6), size(full, 2), size(full, 1));

    % ---- 4. a teacher pick in the simulator, and the box ----------------------------------
    box = lab6_box(s, pose(4:5));
    cube = [0.36 -0.08];
    rig.simPlaceCube(cube);
    rig.grip('release');
    goals = lab6_goals(cube, s.target_xy, s);
    while ~isempty(goals)
        pose = rig.readPose();
        [D, G, goals] = lab6_teacher(pose(4:6), rig.gripper, goals, 2, s.step);
        lab6_execute(rig, box, D, G);
    end
    check(rig.simCubeOnTarget(), 'the teacher did not put the simulated block in the square');
    pose = rig.readPose();
    [nDone, leftBox] = lab6_execute(rig, box, [0 0 -0.50; 0 0.50 0], [1 1]);
    after = rig.readPose();
    check(nDone == 1 && leftBox, 'a step that leaves the box in Y was not refused');
    check(abs(after(6) - box.z_min) < 0.001, 'a step below the box was not held at the grasp height');
    check(norm(after(4:5) - pose(4:5)) < 0.001, 'the refused step moved the arm');
    fprintf('  [4/5] teacher pick and place in the simulator, and the allowed box holds.  OK\n');

    % ---- 5. the pretrained policy -----------------------------------------------------------
    policy = lab6_load_policy(s, 'pretrained');
    rig.moveJoints(s.start_pose);
    t = tic;
    out = policy.step_chunk(py.numpy.array(rig.picture()), s.task, int32(1));
    D = double(out{'world_vector'});
    G = double(out{'gripper'});
    check(isequal(size(D), [4 3]) && numel(G) == 4, 'the policy did not return four steps');
    check(all(isfinite(D(:))) && max(abs(D(:))) < 0.5, 'the policy returned steps that are not plausible');
    fprintf('  [5/5] pretrained Octo answered in %.1f s, first step [%+.1f %+.1f %+.1f] mm.  OK\n', toc(t), 1000 * D(1, :));

    fprintf('\n  ALL OFFLINE LAB 6 TESTS PASS\n\n');
end

% -------------------------------------------------------------------------
function check(cond, msg)
    if ~cond
        error('test_lab6_offline:fail', 'TEST FAILED: %s.', msg);
    end
end
