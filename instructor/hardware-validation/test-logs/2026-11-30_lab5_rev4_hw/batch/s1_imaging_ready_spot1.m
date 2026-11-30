% S1: open the gripper, go to the 2026-11-04 imaging pose with the STUDENT move_to_joints, take a
% picture, find a Ready pose by the manual's rule, move there, then descend to calibration spot 1
% with the gripper open and stop. Ryan then puts the block between the fingers.
addpath('C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\batchlib');
[ur, s, out] = b_setup();
T = 5;                                   % EndTime per move, slider at 25 percent
imaging_pose = [0.95 -71.2 -33.84 -142.19 89.36 180.96];     % 2026-11-04 (arm out of view then)
spot1 = [0.31 -0.19];                    % calibration spot 1 (base X, Y in m)
zGrasp = 0.105;                          % flange Z with the fingers around a block on the table
zUp    = 0.205;

fprintf('\n--- gripper open (release) ---\n'); t = tic;
b_grip(ur, 'release', 0.5);
fprintf('release returned after %.1f s\n', toc(t));

fprintf('\n--- straight lift of 10 cm first (gripper is down by the block) ---\n'); t = tic;
p0 = readCartesianPose(ur);
b_moveC(ur, [p0(1:3) p0(4) p0(5) p0(6) + 0.10], T);
fprintf('lifted after %.1f s\n', toc(t));

fprintf('\n--- move_to_joints (student function) to the imaging pose ---\n'); t = tic;
ok = move_to_joints(ur, imaging_pose, T);
fprintf('move_to_joints -> %d after %.1f s\n', ok, toc(t));
if ~ok, error('did not arrive at the imaging pose'); end
q = rad2deg(readJointConfiguration(ur));
fprintf('at [%s]\n', join(string(round(q, 2)), ', '));
img = capture_realsense();
imwrite(img, fullfile(out, 's1_imaging_pose_view.png'));
fprintf('picture saved\n');

% --- Ready by the rule: J5 = 90, J6 = 180, J2+J3+J4 = -270; grid search on the toolbox model for a
%     flange about (0.38, -0.10, 0.26). J6 = 180 keeps the wrist as it is now (184).
robot = ur.RigidBodyTree; ee = robot.BodyNames{end};
best = []; bestD = inf;
for J1 = -10:2:20
    for J2 = -140:2:-80
        for J3 = -130:2:-40
            J4 = -270 - J2 - J3;
            if J4 < -170 || J4 > 0, continue; end
            qc = deg2rad([J1 J2 J3 J4 90 180]);
            Tf = getTransform(robot, qc, ee);
            d = norm(tform2trvec(Tf) - [0.38 -0.10 0.26]);
            if d < bestD, bestD = d; best = [J1 J2 J3 J4 90 180]; end
        end
    end
end
Tf = getTransform(robot, deg2rad(best), ee);
fprintf('Ready by rule: [%s]  flange (%.3f, %.3f, %.3f), %.1f mm off target\n', ...
    join(string(best), ' '), tform2trvec(Tf), bestD * 1000);

fprintf('\n--- b_moveJ to Ready ---\n'); t = tic;
b_moveJ(ur, best, T);
fprintf('arrived after %.1f s\n', toc(t));
p = readCartesianPose(ur);
fprintf('Ready flange pose [%s]\n', join(string(round(p, 4)), ' '));
ori = p(1:3);                                                 % tool-down orientation reused everywhere

fprintf('\n--- above spot 1, then down to grasp height ---\n'); t = tic;
b_moveC(ur, [ori spot1 zUp], T);
b_moveC(ur, [ori spot1 zGrasp], T);
fprintf('both moves done after %.1f s\n', toc(t));
p = readCartesianPose(ur);
fprintf('AT SPOT 1: flange [%s]\n', join(string(round(p, 4)), ' '));
fprintf('joints [%s]\n', join(string(round(rad2deg(readJointConfiguration(ur)), 2)), ', '));
save(fullfile(out, 's1_state.mat'), 'best', 'ori', 'imaging_pose', 'spot1', 'zGrasp', 'zUp');
fprintf('\nREADY FOR THE BLOCK: put it between the open fingers, sides square to the fingers.\n');
clear ur
