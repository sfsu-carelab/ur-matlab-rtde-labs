% S2a: block at spot 1 between the open fingers. Record 1, image; carry 1->2; record 2, image;
% carry 2->3; record 3, image. Ends at the imaging pose with the block at spot 3.
addpath('C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\batchlib');
[ur, ~, out] = b_setup();
s1 = load(fullfile(out, 's1_state.mat'));
st.ready = s1.best; st.ori = s1.ori; st.imaging_pose = s1.imaging_pose;
st.zGrasp = s1.zGrasp; st.zUp = s1.zUp;
st.spots = [0.31 -0.19; 0.45 -0.19; 0.45 -0.01; 0.31 -0.01; 0.38 -0.10];
st.hsvLow = [0.96 0.48 0.19]; st.hsvHigh = [0.06 1.00 1.00];
st.UV = nan(5, 2); st.XY = nan(5, 2); st.touch = nan(5, 6);
st = b_cal_image(ur, st, 1, out);
b_cal_carry(ur, st, 1, 2);
st = b_cal_image(ur, st, 2, out);
b_cal_carry(ur, st, 2, 3);
st = b_cal_image(ur, st, 3, out);
fprintf('\nS2a done. UV so far:\n'); disp(st.UV(1:3, :));
clear ur
