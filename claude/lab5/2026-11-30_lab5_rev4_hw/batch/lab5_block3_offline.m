% Block 3 of HARDWARE-CHECKLIST.md, the parts that need no input(): saved pictures through
% lab5_picture / detect_block with the checklist thresholds, Table A2 fit, pick predictions,
% and the HSV that measure_color would print at the block centroid and on the table.
cd('C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs\labs\lab5-vision-guided-pick');
s = lab5_settings();
fprintf('settings as shipped: useCamera=%d useRobot=%d hsvLow=[%s] hsvHigh=[%s] IP=%s\n', ...
    s.useCamera, s.useRobot, num2str(s.hsvLow), num2str(s.hsvHigh), s.robotIP);
s.useCamera = false; s.useRobot = false;          % in memory only, file untouched
hsvLow = [0.97 0.47 0.39]; hsvHigh = [0.07 1.00 1.00];

% --- measure_color equivalent on mark5.png: 5x5 patch at the blob centroid, and on the table
img = lab5_picture(s, 'mark5.png');
fprintf('mark5.png size: %d x %d x %d, class %s\n', size(img,1), size(img,2), size(img,3), class(img));
[uv5, mask5, st5] = detect_block(img, hsvLow, hsvHigh, s.minAreaPx);
pt = @(r,c) rgb2hsv(reshape(mean(mean(double(img(r-2:r+2, c-2:c+2, :))/255, 1), 2), 1, 3));
hb = pt(round(uv5(2)), round(uv5(1)));
ht = pt(round(uv5(2)) + 80, round(uv5(1)) + 80);
fprintf('block patch at centroid:  h = %.2f  s = %.2f  v = %.2f\n', hb);
fprintf('table patch (+80,+80 px): h = %.2f  s = %.2f  v = %.2f\n', ht);

% --- default (green) thresholds on mark5: what Task 2 step 7 would show
uvd = detect_block(img, s.hsvLow, s.hsvHigh, s.minAreaPx);
fprintf('default green thresholds on mark5.png -> uv = [%s]\n', num2str(uvd, '%.1f '));

% --- detection on all ten pictures with the checklist thresholds
names = {'mark1','mark2','mark3','mark4','mark5','pick_A','pick_B','pick_C','pick_D','pick_E'};
UVall = nan(10, 2);
for i = 1:10
    im = lab5_picture(s, [names{i} '.png']);
    [uv, mask, st] = detect_block(im, hsvLow, hsvHigh, s.minAreaPx);
    UVall(i, :) = uv;
    fprintf('%-7s  blobs %d  largest area %d px  centroid (%.1f, %.1f)\n', ...
        names{i}, numel(st), max([st.Area]), uv);
end

% --- Table A2 fit on the five marks, prediction on the five picks
XYmark = [0.3500 -0.1700; 0.4600 -0.1700; 0.4600 0.0200; 0.3500 0.0200; 0.4050 -0.0750];
XYpick = [0.3800 -0.1400; 0.4300 -0.1000; 0.4000 -0.0300; 0.4300 -0.0100; 0.3850 -0.0850];
[A, res_mm, rms_mm] = fit_pixel_to_base(UVall(1:5, :), XYmark);
fprintf('\nfit residuals (mm): %s   RMS %.2f mm\n', num2str(res_mm', '%.2f '), rms_mm);
for i = 1:5
    p = pixel_to_base(A, UVall(5 + i, :));
    e = norm(p - XYpick(i, :)) * 1000;
    fprintf('%-7s predicted (%.4f, %.4f)  true (%.4f, %.4f)  error %.2f mm\n', ...
        names{5 + i}, p, XYpick(i, :), e);
end

% --- the paste lines, exactly as UR_CalibrateCamera prints them, evaluated as MATLAB
txt = sprintf('    s.UV = [ ');
for k = 1:5
    txt = [txt sprintf('%7.1f %7.1f', UVall(k, 1), UVall(k, 2))];
    if k < 5, txt = [txt sprintf(' ;   %% placement %d\n             ', k)]; else, txt = [txt sprintf(' ];  %% placement %d\n', k)]; end
end
txt = [txt sprintf('    s.XY = [ ')];
for k = 1:5
    txt = [txt sprintf('%8.4f %8.4f', XYmark(k, 1), XYmark(k, 2))];
    if k < 5, txt = [txt sprintf(' ;   %% placement %d\n             ', k)]; else, txt = [txt sprintf(' ];  %% placement %d\n', k)]; end
end
fprintf('\n--- paste block as printed ---\n%s--- end ---\n', txt);
s2 = struct();
eval(strrep(txt, 's.', 's2.'));
UV5 = UVall(1:5, :);
fprintf('paste block evaluates: UV %dx%d, XY %dx%d, max |dUV| %.3f\n', size(s2.UV), size(s2.XY), max(abs(s2.UV(:) - UV5(:))));

% --- UR_GoTo and lab5_picture guard paths that need no robot
UR_GoTo ready
try
    lab5_picture(s, 'nothere.png');
catch e
    fprintf('lab5_picture missing-file error OK: %s\n', e.message);
end
