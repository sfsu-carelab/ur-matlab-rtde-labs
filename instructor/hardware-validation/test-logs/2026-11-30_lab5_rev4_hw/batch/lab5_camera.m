% Camera check (checklist block 0 and Part 1): package visible, camera listed, one frame.
cd('C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs\labs\lab5-vision-guided-pick');
fprintf('which webcam: %s\n', which('webcam'));
try
    names = webcamlist;
    fprintf('webcamlist (%d):\n', numel(names));
    for i = 1:numel(names), fprintf('  [%d] %s\n', i, names{i}); end
catch e
    fprintf('webcamlist FAILED: %s\n', e.message);
    return
end
t = tic;
try
    img = capture_realsense();
    fprintf('capture_realsense: %d x %d in %.1f s\n', size(img, 2), size(img, 1), toc(t));
    out = 'C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\camera_now.png';
    imwrite(img, out);
    fprintf('saved %s\n', out);
catch e
    fprintf('capture_realsense FAILED after %.1f s: %s\n', toc(t), e.message);
end
