function ok = b_waitForArrival(ur, readFcn, target, idx, tol)
%B_WAITFORARRIVAL  Verbatim copy of waitForArrival in UR_VisionPick_Lab.m.
    maxWait = 60;
    t0 = tic; prev = readFcn();
    while toc(t0) < maxWait
        pause(0.2);
        cur = readFcn();
        arrived = max(abs(cur(idx) - target(idx))) < tol && max(abs(cur(idx) - prev(idx))) < tol;
        if arrived && b_serverIdle(ur)
            pause(0.3);
            ok = true; return
        end
        prev = cur;
    end
    ok = false;
end
