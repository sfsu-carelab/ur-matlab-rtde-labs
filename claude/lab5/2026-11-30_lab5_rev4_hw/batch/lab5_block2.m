% Block 2 of HARDWARE-CHECKLIST.md: lint every Lab 5 .m file, then the offline vision test.
cd('C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs\labs\lab5-vision-guided-pick');
files = {'lab5_settings.m','lab5_picture.m','move_to_joints.m','UR_GoTo.m', ...
         'UR_CalibrateCamera.m','UR_VisionPick_Lab.m','measure_color.m', ...
         'capture_realsense.m','detect_block.m','fit_pixel_to_base.m', ...
         'pixel_to_base.m','test_vision_offline.m'};
total = 0;
for i = 1:numel(files)
    msgs = checkcode(files{i});
    fprintf('== checkcode %-24s %d message(s)\n', files{i}, numel(msgs));
    for j = 1:numel(msgs)
        fprintf('   L%d C%d: %s\n', msgs(j).line, msgs(j).column(1), msgs(j).message);
    end
    total = total + numel(msgs);
end
fprintf('== checkcode total: %d message(s)\n\n', total);
test_vision_offline
