function st = b_cal_image(ur, st, k, out)
%B_CAL_IMAGE  Block is at spot k between the open fingers: record the touch pose, lift, go to the
%   imaging pose, take the picture, detect. Leaves the robot at the imaging pose.
    T = 5;
    p = readCartesianPose(ur);
    st.touch(k, :) = p;  st.XY(k, :) = p(4:5);
    fprintf('\n[spot %d] touch pose [%s]\n', k, join(string(round(p, 4)), ' '));
    t = tic;
    b_moveC(ur, [st.ori st.spots(k, :) st.zUp], T);
    b_moveJ(ur, st.imaging_pose, T);
    fprintf('[spot %d] lift + imaging pose in %.1f s\n', k, toc(t));
    img = capture_realsense();
    imwrite(img, fullfile(out, sprintf('cal_spot%d.png', k)));
    [uv, mask, blobs] = detect_block(img, st.hsvLow, st.hsvHigh, 200);
    imwrite(labeloverlay(img, mask), fullfile(out, sprintf('cal_spot%d_mask.png', k)));
    st.UV(k, :) = uv;
    fprintf('[spot %d] %d blob(s), areas [%s], centroid (%.1f, %.1f)\n', k, numel(blobs), num2str([blobs.Area]), uv);
    save(fullfile(out, 'cal_state.mat'), 'st');
end
