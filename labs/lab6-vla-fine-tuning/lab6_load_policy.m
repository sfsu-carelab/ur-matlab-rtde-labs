function policy = lab6_load_policy(s, head)
%LAB6_LOAD_POLICY  The Octo policy, with the pretrained action head or one of yours.
%
%   policy = lab6_load_policy(s, 'pretrained')   Octo as it was downloaded
%   policy = lab6_load_policy(s, 'my_head')      Octo with heads/my_head.npz, written by UR_FineTune
%
%   INPUT:  s      - the settings structure from lab6_settings
%           head   - 'pretrained', or the name that you gave to UR_FineTune
%   OUTPUT: policy - the Python object lab6_policy.Lab6Policy
%
%   The model is loaded once per MATLAB session (about 40 seconds) and kept, so a
%   second run starts within a few seconds. The first two pictures of a session
%   take several seconds each while Python compiles the model; after that a
%   picture takes about half a second.

    persistent P key
    here = fileparts(mfilename('fullpath'));
    lab6_python(s);
    newKey = [char(s.pythonExe) '|' char(s.octoDir)];
    alive = false;
    if ~isempty(P) && strcmp(key, newKey)
        try
            P.reset();
            alive = true;
        catch
            alive = false;
        end
    end
    if ~alive
        if ~isfile(fullfile(s.octoDir, 'config.json'))
            error('lab6_load_policy:noModel', ['The pretrained model was not found in\n  %s\nRun lab6_setup_python once ' ...
                'on this PC, or correct s.octoDir in lab6_settings.m.'], s.octoDir);
        end
        fprintf('  Loading Octo (about 40 seconds the first time in a MATLAB session)...\n');
        t = tic;
        py.importlib.import_module('lab6_policy');
        P = py.lab6_policy.Lab6Policy(s.octoDir);
        key = newKey;
        fprintf('  Octo loaded in %.0f s.\n', toc(t));
    end
    if strcmpi(head, 'pretrained')
        P.use_pretrained();
    else
        file = fullfile(here, 'heads', [char(head) '.npz']);
        if ~isfile(file)
            error('lab6_load_policy:noHead', 'There is no fine-tuned head called "%s" (looked for %s). Run UR_FineTune(''%s'') first.', ...
                char(head), file, char(head));
        end
        P.load_head(file);
    end
    fprintf('  Action head: %s\n', char(P.head_name));
    policy = P;
end
