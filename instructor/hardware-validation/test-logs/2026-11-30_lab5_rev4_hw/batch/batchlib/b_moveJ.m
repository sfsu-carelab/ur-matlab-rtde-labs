function b_moveJ(ur, q_deg, endTime)
%B_MOVEJ  Verbatim copy of moveToJ in UR_VisionPick_Lab.m (2026-11-30 batch verification).
    q = deg2rad(q_deg);
    sendJointConfigurationAndWait(ur, q, EndTime = endTime);
    ok = b_waitForArrival(ur, @() readJointConfiguration(ur), q, 1:6, deg2rad(0.5));
    if ~ok
        error('UR_VisionPick_Lab:moveFailed', ...
            ['Joint move to [%s] deg did not complete. Check that the server ' ...
             'script node is running (green) and no protective stop is active.'], ...
            join(string(q_deg), ', '));
    end
end
