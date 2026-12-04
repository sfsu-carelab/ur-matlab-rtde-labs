function lab6_python(s)
%LAB6_PYTHON  Start the Python of Lab 6 for this MATLAB session, if it is not running yet.
%
%   lab6_python(s)
%
%   INPUT:  s - the settings structure from lab6_settings
%   OUTPUT: none
%
%   MATLAB runs Python in a separate process (pyenv, OutOfProcess) and keeps it
%   running between scripts, so the policy is loaded only once per session.
%   This function selects the Python named in s.pythonExe and makes the Lab 6
%   folder visible to it. The scripts call it for you.

    here = fileparts(mfilename('fullpath'));
    if ~isfile(s.pythonExe)
        error('lab6_python:noPython', ['Python was not found at\n  %s\nRun lab6_setup_python once on this PC, ' ...
            'or correct s.pythonExe in lab6_settings.m.'], s.pythonExe);
    end
    pe = pyenv;
    if pe.Status == "Loaded" && ~strcmpi(char(pe.Executable), char(s.pythonExe))
        if pe.ExecutionMode == "OutOfProcess"
            terminate(pyenv);
        else
            error('lab6_python:otherPython', ['This MATLAB session already runs a different Python (%s). ' ...
                'Restart MATLAB and run the script again.'], char(pe.Executable));
        end
    end
    pe = pyenv;
    if pe.Status ~= "Loaded"
        pyenv(Version = s.pythonExe, ExecutionMode = "OutOfProcess");
    end
    P = py.sys.path;
    if double(P.count(here)) == 0
        P.insert(int32(0), here);
    end
end
