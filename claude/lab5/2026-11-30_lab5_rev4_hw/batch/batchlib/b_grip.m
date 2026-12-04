function b_grip(ur, action, settleTime)
%B_GRIP  Verbatim copy of grip + waitForGripper in UR_VisionPick_Lab.m.
    actuateGripper(ur, action);
    t0 = tic; started = false;
    while toc(t0) < 1.0 && ~started
        pause(0.05); started = ~b_serverIdle(ur);
    end
    t0 = tic;
    while toc(t0) < 10 && ~b_serverIdle(ur)
        pause(0.05);
    end
    pause(0.3);
    pause(settleTime);
end
