% S4: Rev5 UR_CalibrateCamera opens the gripper at start. Close the gripper from batch first, then
% run the student script in batch: it should print "Opening the gripper..." and open it, then die at
% its first input() (batch cannot answer prompts). Run it a second time for the repeated release.
addpath('C:\Users\924414~1\AppData\Local\Temp\claude\1c3be747f919928a\910c95f5-ff43-41a4-8413-37418d69c1d7\scratchpad\batchlib');
[ur, ~, ~] = b_setup();
fprintf('--- closing the gripper from batch ---\n'); t = tic;
b_grip(ur, 'grip', 0.5);
fprintf('closed after %.1f s\n', toc(t));
clear ur
for run = 1:2
    fprintf('\n--- UR_CalibrateCamera in batch, run %d (expect "Opening the gripper..." then an input error) ---\n', run);
    t = tic;
    try
        UR_CalibrateCamera
    catch e
        fprintf('stopped after %.1f s with: %s\n', toc(t), e.message);
    end
end
