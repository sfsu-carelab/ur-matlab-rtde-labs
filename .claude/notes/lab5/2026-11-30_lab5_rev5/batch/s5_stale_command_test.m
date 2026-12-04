% S5: with the server program STOPPED, send the student move_to_joints to Ready. Expect false after
% about 5 s. Ryan then presses Play and watches whether the robot executes the stale command.
addpath('C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\batchlib');
[ur, ~, ~] = b_setup();
ready = [4 -108 -80 -82 90 180];
fprintf('--- move_to_joints to Ready with the program stopped ---\n'); t = tic;
ok = move_to_joints(ur, ready, 5);
fprintf('move_to_joints -> %d after %.1f s\n', ok, toc(t));
q = rad2deg(readJointConfiguration(ur));
[~, st] = readMotionStatus(ur);
fprintf('joints now [%s]  server: %s\n', join(string(round(q, 1)), ', '), st);
fprintf('NOW: Ryan presses Play, hand on the e-stop, and reports whether the robot moves.\n');
clear ur
