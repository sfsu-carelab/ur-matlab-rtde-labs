function task = lab6_ask_task(s, demoDir)
%LAB6_ASK_TASK  The sentence that tells the policy what to do. Asks for it once.
%
%   task = lab6_ask_task(s)            the sentence that you typed
%   task = lab6_ask_task(s, demoDir)   the sentence of the demonstrations in demoDir,
%                                      if there are any; otherwise as above
%
%   INPUT:  s       - the settings structure from lab6_settings (s.task is the suggestion)
%           demoDir - optional, the folder with the recorded episodes
%   OUTPUT: task    - the sentence, as text
%
%   The first time, you type the sentence in the Command Window and confirm it.
%   It is stored in the file task_sentence.txt in the lab folder, and from then
%   on the scripts use it without asking. To type it again, delete that file.
%
%   You do not call this file yourself. UR_RunPolicy, UR_TeleopDemos and
%   UR_RecordDemos call it.

    if nargin > 1                            % new demonstrations get the sentence of the ones that are there
        ep = dir(fullfile(demoDir, 'ep_*'));
        ep = ep([ep.isdir]);
        if ~isempty(ep) && isfile(fullfile(demoDir, ep(end).name, 'task.txt'))
            task = strtrim(fileread(fullfile(demoDir, ep(end).name, 'task.txt')));
            fprintf('  Task (the sentence of your earlier demonstrations): "%s"\n', task);
            return
        end
    end

    file = fullfile(fileparts(mfilename('fullpath')), 'task_sentence.txt');
    if isfile(file)
        task = strtrim(fileread(file));
        if ~isempty(task)
            fprintf('  Task: "%s"\n', task);
            return
        end
    end

    fprintf('\n  Tell the policy what to do: type one short sentence and press Enter.\n');
    fprintf('  Suggested, with the color of your block:  %s\n', s.task);
    while true
        task = strtrim(input('  Task sentence: ', 's'));
        if numel(strsplit(task)) < 3
            fprintf('  That is not a task. Type a whole sentence, like the suggested one.\n');
            continue
        end
        fprintf('  You typed: "%s"\n', task);
        ok = strtrim(input('  Is this what the robot should do? Type y to keep it, n to type it again: ', 's'));
        if any(strcmpi(ok, {'y', 'yes'})), break; end
    end
    fid = fopen(file, 'w');
    fprintf(fid, '%s\n', task);
    fclose(fid);
    fprintf('  Task: "%s"   (stored; the scripts will not ask again)\n', task);
end
