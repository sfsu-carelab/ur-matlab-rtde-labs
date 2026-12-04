function task = lab6_ask_task(s)
%LAB6_ASK_TASK  Ask in the Command Window for the sentence that tells the policy what to do.
%
%   task = lab6_ask_task(s)
%
%   INPUT:  s    - the settings structure from lab6_settings (s.task is the suggested sentence)
%   OUTPUT: task - the sentence that you typed, as text
%
%   The first time, you type the sentence. It is remembered in the file
%   task_sentence.txt in the lab folder, so in every later run you only press
%   Enter to use the same sentence again. The policy was fine-tuned with the
%   sentence of your demonstrations: use the same one for the whole lab.
%
%   You do not call this file yourself. UR_RunPolicy, UR_TeleopDemos and
%   UR_RecordDemos call it.

    file = fullfile(fileparts(mfilename('fullpath')), 'task_sentence.txt');
    last = '';
    if isfile(file), last = strtrim(fileread(file)); end

    if isempty(last)
        fprintf('\n  Tell the policy what to do: type one short sentence and press Enter.\n');
        fprintf('  Suggested, with the color of your block:  %s\n', s.task);
        task = '';
        while isempty(task)
            task = strtrim(input('  Task sentence: ', 's'));
        end
    else
        fprintf('\n  Your task sentence: "%s"\n', last);
        task = strtrim(input('  Press Enter to use it again, or type a new sentence: ', 's'));
        if isempty(task), task = last; end
    end

    fid = fopen(file, 'w');
    fprintf(fid, '%s\n', task);
    fclose(fid);
    fprintf('  Task: "%s"\n', task);
end
