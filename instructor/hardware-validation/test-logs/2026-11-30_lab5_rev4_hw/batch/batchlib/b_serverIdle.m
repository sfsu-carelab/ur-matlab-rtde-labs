function idle = b_serverIdle(ur)
%B_SERVERIDLE  Verbatim copy of serverIdle in UR_VisionPick_Lab.m.
    try
        [~, state] = readMotionStatus(ur);
        idle = ~strcmpi(state, 'Executing');
    catch
        idle = false;
    end
end
