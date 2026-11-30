% Live probe, read only: one frame, HSV of the red block and of the white sheet, thresholds by the
% manual's rule, blob check; current joints and flange pose.
cd('C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs\labs\lab5-vision-guided-pick');
s = lab5_settings();
img = capture_realsense();
out = 'C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\live_probe.png';
imwrite(img, out);
hsv = rgb2hsv(img);
% coarse red mask to find the block
m = (hsv(:,:,1) > 0.93 | hsv(:,:,1) < 0.07) & hsv(:,:,2) > 0.4 & hsv(:,:,3) > 0.2;
m = bwareaopen(m, 500);
st = regionprops(m, 'Centroid', 'Area', 'BoundingBox');
[~, k] = max([st.Area]);
c = round(st(k).Centroid);
fprintf('coarse red blob: %d blobs, largest %d px at (%d, %d), bbox [%s]\n', numel(st), st(k).Area, c, num2str(st(k).BoundingBox));
pt = @(r, cc) rgb2hsv(reshape(mean(mean(double(img(r-2:r+2, cc-2:cc+2, :)) / 255, 1), 2), 1, 3));
hb = pt(c(2), c(1));
fprintf('block patch (5x5 at centroid):  h = %.2f  s = %.2f  v = %.2f\n', hb);
% white sheet: sample a ring of patches 120 px from the block and take the median
offs = [120 0; -120 0; 0 120; 0 -120; 85 85; -85 85; 85 -85; -85 -85];
T = nan(8, 3);
for i = 1:8
    r = min(max(c(2) + offs(i, 2), 3), 718); cc = min(max(c(1) + offs(i, 1), 3), 1278);
    T(i, :) = pt(r, cc);
end
ht = median(T, 1);
fprintf('sheet patches (median of 8):    h = %.2f  s = %.2f  v = %.2f   (s range %.2f..%.2f, v range %.2f..%.2f)\n', ht, min(T(:,2)), max(T(:,2)), min(T(:,3)), max(T(:,3)));
% manual's rule
lo = [hb(1) - 0.05, max(hb(2) - 0.3, 0.1), max(hb(3) - 0.3, 0.1)];
hi = [hb(1) + 0.05, 1, 1];
if lo(1) < 0, lo(1) = lo(1) + 1; end
if hi(1) > 1, hi(1) = hi(1) - 1; end
fprintf('rule -> hsvLow = [%.2f %.2f %.2f]  hsvHigh = [%.2f %.2f %.2f]\n', lo, hi);
[uv, mask, st2] = detect_block(img, lo, hi, s.minAreaPx);
fprintf('detect_block with those: %d blob(s), areas [%s], centroid (%.1f, %.1f)\n', numel(st2), num2str([st2.Area]), uv);
imwrite(labeloverlay(img, mask), strrep(out, 'live_probe', 'live_probe_mask'));
% robot
ur = urRTDEClient(s.robotIP, 'CobotName', s.cobotName);
q = rad2deg(readJointConfiguration(ur));
p = readCartesianPose(ur);
fprintf('joints (deg): [%s]   sum(2:4) = %.1f\n', join(string(round(q, 1)), ', '), sum(q(2:4)));
fprintf('flange: X %.4f  Y %.4f  Z %.4f m\n', p(4), p(5), p(6));
[~, state] = readMotionStatus(ur);
fprintf('motion status: %s\n', state);
clear ur
