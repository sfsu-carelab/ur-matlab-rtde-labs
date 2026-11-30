function [ur, s, out] = b_setup()
%B_SETUP  Connect, print state, define the session folders and the fixed poses.
    cd('C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs\labs\lab5-vision-guided-pick');
    out = 'C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs\instructor\hardware-validation\test-logs\2026-11-30_lab5_rev4_hw';
    s = lab5_settings();
    ur = urRTDEClient(s.robotIP, 'CobotName', s.cobotName);
    q = rad2deg(readJointConfiguration(ur));
    p = readCartesianPose(ur);
    [~, st] = readMotionStatus(ur);
    fprintf('[%s] joints [%s]  flange X %.4f Y %.4f Z %.4f  server: %s\n', ...
        char(datetime('now', 'Format', 'HH:mm:ss')), join(string(round(q, 2)), ', '), p(4), p(5), p(6), st);
end
