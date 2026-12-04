% S3: five vision-guided picks, batch copy of UR_VisionPick_Lab stages 1-4 with the calibration from
% cal_state.mat. The block starts at spot 5. Each trial places the block at a new spot inside the
% calibrated area, so the next trial's prediction can be compared with a known position.
% Ends by teaching a place waypoint outside the pick area and parking at the imaging pose.
addpath('C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\batchlib');
[ur, s, out] = b_setup();
c = load(fullfile(out, 'cal_state.mat')); st = c.st;
T = 5; approach_dz = 0.10; gripSettle = 0.5;
ref = st.touch(1, :);                                   % ref_pick_pose
P = [0.40 -0.15; 0.34 -0.05; 0.43 -0.06; 0.35 -0.15; 0.40 -0.10];   % drop spots, 3 cm inside the edges
truth = st.spots(5, :);                                 % where the block is now
R = nan(5, 7);                                          % pred X, pred Y, true X, true Y, err mm, cycle s, area
for k = 1:5
    fprintf('\n===== trial %d: block should be at (%.3f, %.3f) =====\n', k, truth);
    b_moveJ(ur, st.imaging_pose, T);
    img = capture_realsense();
    imwrite(img, fullfile(out, sprintf('trial%d.png', k)));
    [uv, mask, blobs] = detect_block(img, st.hsvLow, st.hsvHigh, s.minAreaPx);
    imwrite(labeloverlay(img, mask), fullfile(out, sprintf('trial%d_mask.png', k)));
    if any(isnan(uv)), error('trial %d: no block detected', k); end
    tgt = pixel_to_base(st.A, uv);
    err = norm(tgt - truth) * 1000;
    fprintf('detected (%.1f, %.1f) px, %d blob(s), area %d -> predicted (%.4f, %.4f), true (%.4f, %.4f), error %.1f mm\n', ...
        uv, numel(blobs), max([blobs.Area]), tgt, truth, err);
    pick_pose = ref; pick_pose(4:5) = tgt;
    pre_pose = pick_pose; pre_pose(6) = pre_pose(6) + approach_dz;
    t0 = tic;
    b_grip(ur, 'release', gripSettle);
    b_moveC(ur, pre_pose, T);                          % [1/7]
    b_moveC(ur, pick_pose, T);                         % [2/7]
    b_grip(ur, 'grip', gripSettle);                    % [3/7]
    b_moveC(ur, pre_pose, T);                          % [4/7]
    b_moveC(ur, [st.ori P(k, :) st.zUp], T);           % [5/7] place, here a Cartesian spot
    b_moveC(ur, [st.ori P(k, :) st.zGrasp], T);
    b_grip(ur, 'release', gripSettle);                 % [6/7]
    b_moveC(ur, [st.ori P(k, :) st.zUp], T);
    cyc = toc(t0);
    fprintf('trial %d placed at (%.3f, %.3f), cycle %.1f s\n', k, P(k, :), cyc);
    R(k, :) = [tgt truth err cyc max([blobs.Area])];
    truth = P(k, :);
end
fprintf('\n=== trials: predX predY trueX trueY err_mm cycle_s area ===\n'); disp(R);
fprintf('mean error %.1f mm, max %.1f mm\n', mean(R(:, 5)), max(R(:, 5)));

% --- place waypoint for lab5_settings: outside the pick area toward the operator (-Y), 4 cm up
placeXY = [0.31 -0.27];
b_moveC(ur, [st.ori placeXY st.zUp], T);
b_moveC(ur, [st.ori placeXY 0.145], T);
qp = rad2deg(readJointConfiguration(ur));
pp = readCartesianPose(ur);
fprintf('\nplace waypoint: joints [%s]  flange (%.4f, %.4f, %.4f)\n', join(string(round(qp, 2)), ', '), pp(4:6));
b_moveC(ur, [st.ori placeXY st.zUp], T);
b_moveJ(ur, st.imaging_pose, T);
st.trials = R; st.place_pos = round(qp, 2); st.P = P;
save(fullfile(out, 'cal_state.mat'), 'st');
fprintf('parked at the imaging pose; block at (%.3f, %.3f)\n', truth);
clear ur
