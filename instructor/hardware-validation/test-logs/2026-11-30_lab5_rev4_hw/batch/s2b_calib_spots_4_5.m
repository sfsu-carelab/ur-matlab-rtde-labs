% S2b: robot at the imaging pose, block at spot 3. Carry 3->4; record 4, image; carry 4->5;
% record 5, image; fit and print the paste lines. Ends at the imaging pose, block at spot 5.
addpath('C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\batchlib');
[ur, ~, out] = b_setup();
c = load(fullfile(out, 'cal_state.mat')); st = c.st;
b_cal_carry(ur, st, 3, 4);
st = b_cal_image(ur, st, 4, out);
b_cal_carry(ur, st, 4, 5);
st = b_cal_image(ur, st, 5, out);

[A, res_mm, rms_mm] = fit_pixel_to_base(st.UV, st.XY);
fprintf('\n=== calibration ===\n');
for k = 1:5
    fprintf('spot %d: pixel (%7.1f, %7.1f) -> XY (%.4f, %.4f)  residual %.2f mm\n', k, st.UV(k, :), st.XY(k, :), res_mm(k));
end
fprintf('RMS %.2f mm\n', rms_mm);
fprintf('scale: %.3f mm/px (u), %.3f mm/px (v)\n', norm(A(:, 1)) * 1000, norm(A(:, 2)) * 1000);
fprintf('\n    s.UV = [ ');
for k = 1:5, fprintf('%7.1f %7.1f', st.UV(k, :)); if k < 5, fprintf(' ;\n             '); else, fprintf(' ];\n'); end, end
fprintf('    s.XY = [ ');
for k = 1:5, fprintf('%8.4f %8.4f', st.XY(k, :)); if k < 5, fprintf(' ;\n             '); else, fprintf(' ];\n'); end, end
fprintf('    s.ref_pick_pose = [%.4f %.4f %.4f %.4f %.4f %.4f];\n', st.touch(1, :));
fprintf('    s.ready_pose    = [%s];\n', join(string(st.ready), ' '));
fprintf('    s.imaging_pose  = [%s];\n', join(string(st.imaging_pose), ' '));
st.A = A; st.res_mm = res_mm; st.rms_mm = rms_mm;
save(fullfile(out, 'cal_state.mat'), 'st');
clear ur
