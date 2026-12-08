function UR_FineTune(name, nEpisodes, trainSteps)
%UR_FINETUNE  Fine-tune the action head of Octo on your recorded demonstrations.
%
%   UR_FineTune('my_head')            uses every demonstration in the demo folder
%   UR_FineTune('head_10', 10)        uses only the first 10 demonstrations
%   UR_FineTune('head_long', 20, 6000)   20 demonstrations, 6000 training iterations instead of 3000
%
%   INPUT:  name       - a name for the result, letters, digits and _ only
%           nEpisodes  - (optional) use only the first nEpisodes demonstrations
%           trainSteps - (optional) number of training iterations, default 3000
%   OUTPUT: none. Writes heads/<name>.npz (the new action head) and
%           heads/<name>_log.csv (the training log), and plots the log.
%
%   The training itself is the Python program lab6_finetune.py, which this
%   function starts and whose messages appear in the Command Window. It has
%   two parts:
%     1. every recorded picture goes once through the pretrained transformer,
%        about half a second per picture; the result is stored inside each
%        demonstration folder (ep_001, ...), so a demonstration is only
%        processed the first time;
%     2. the action head is trained on those results, about one minute.
%   One demonstration in six is kept aside for validation and is never trained on.
%
%   Run the result with UR_RunPolicy('my_head').

    if nargin < 1
        error('UR_FineTune:noName', 'Give the result a name, for example UR_FineTune(''my_head'').');
    end
    name = char(name);
    if isempty(regexp(name, '^\w+$', 'once')) || strcmpi(name, 'pretrained')
        error('UR_FineTune:badName', 'The name may contain only letters, digits and _, and it cannot be "pretrained".');
    end
    if nargin < 2 || isempty(nEpisodes), nEpisodes = 0; end
    if nargin < 3, trainSteps = 3000; end
    s = lab6_settings();
    here = fileparts(mfilename('fullpath'));
    demoDir = fullfile(here, s.demoFolder);
    nHave = numel(dir(fullfile(demoDir, 'ep_*')));
    if nHave < 2
        fprintf('  The folder %s holds %d demonstrations. Record at least 2 first (Task 4).\n', s.demoFolder, nHave);
        return
    end
    if ~isfile(s.pythonExe)
        error('UR_FineTune:noPython', 'Python was not found at %s. Run lab6_setup_python, or correct s.pythonExe in lab6_settings.m.', s.pythonExe);
    end
    if ~isfolder(fullfile(here, 'heads')), mkdir(fullfile(here, 'heads')); end

    % The command is run from inside the Lab 6 folder, so that the script, the demo
    % folder and the result are given as short names without spaces.
    cmd = sprintf('%s lab6_finetune.py --octo %s --demos %s --out %s --steps %d --max-episodes %d', ...
        quoted(s.pythonExe), quoted(s.octoDir), quoted(s.demoFolder), quoted(fullfile('heads', [name '.npz'])), ...
        round(trainSteps), round(nEpisodes));
    if ispc && sum(cmd == '"') > 2
        cmd = ['"' cmd '"'];                 % Windows: several quoted parts need one more pair around all
    end
    fprintf('\n  Starting the training. This takes a few minutes; the messages below come from Python.\n\n');
    oldDir = cd(here);
    backToOldDir = onCleanup(@() cd(oldDir));
    status = system(cmd, '-echo');
    if status ~= 0
        fprintf('\n  The training stopped with an error (see the messages above).\n');
        return
    end

    ep = dir(fullfile(demoDir, 'ep_*'));     % the head is run with the sentence of its demonstrations
    ep = ep([ep.isdir]);
    copyfile(fullfile(demoDir, ep(1).name, 'task.txt'), fullfile(here, 'heads', [name '_task.txt']));

    L = readmatrix(fullfile(here, 'heads', [name '_log.csv']), 'NumHeaderLines', 1);
    figure(3); clf;
    subplot(1, 2, 1);
    semilogy(L(:, 1), L(:, 2), '-o', L(:, 1), L(:, 3), '-s', 'LineWidth', 1.2, 'MarkerSize', 4);
    grid on; xlabel('training iteration'); ylabel('loss (no unit)'); legend('training', 'validation', 'Location', 'northeast');
    title(sprintf('Loss of "%s"', strrep(name, '_', '\_')));
    subplot(1, 2, 2);
    plot(L(:, 1), L(:, 4), '-s', 'LineWidth', 1.2, 'MarkerSize', 4);
    grid on; xlabel('training iteration'); ylabel('position error on validation pictures (mm per step)');
    title('How far the predicted steps are from the recorded ones');
    fprintf('\n  Final values:  training loss %.3f   validation loss %.3f   position error %.1f mm   gripper correct %.0f%%\n', ...
        L(end, 2), L(end, 3), L(end, 4), L(end, 5));
    fprintf('  Run it with:  UR_RunPolicy(''%s'')\n\n', name);
end

% -------------------------------------------------------------------------
function q = quoted(p)
%QUOTED  Put double quotes around a path only when it contains a space.
    p = char(p);
    if any(p == ' '), q = ['"' p '"']; else, q = p; end
end
