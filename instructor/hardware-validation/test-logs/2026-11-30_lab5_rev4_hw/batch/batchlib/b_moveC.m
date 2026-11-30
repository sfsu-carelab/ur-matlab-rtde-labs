function b_moveC(ur, pose, endTime)
%B_MOVEC  Verbatim copy of moveToC in UR_VisionPick_Lab.m, plus a box check on the target.
    b_check_target(pose);
    q0 = readJointConfiguration(ur);
    q  = b_poseToJoints(ur, pose, q0);
    sendJointConfigurationAndWait(ur, q, EndTime = endTime);
    ok = b_waitForArrival(ur, @() readCartesianPose(ur), pose, 4:6, 0.002);   % position within 2 mm
    if ~ok
        error('UR_VisionPick_Lab:moveFailed', ...
            ['Cartesian move to x = %.3f, y = %.3f, z = %.3f did not complete. ' ...
             'If the target is outside the calibrated area or the reach of the ' ...
             'robot, recheck your calibration (TASK 4).'], pose(4), pose(5), pose(6));
    end
end

function b_check_target(pose)
%B_CHECK_TARGET  Refuse any Cartesian target outside the agreed box over the sheet.
%   X 0.28..0.48 m, Y -0.30..0.00 m, Z 0.100..0.40 m (flange). Room: x > -0.18, y < 0.06 (2026-11-06).
    X = pose(4); Y = pose(5); Z = pose(6);
    if X < 0.28 || X > 0.48 || Y < -0.30 || Y > 0.00 || Z < 0.100 || Z > 0.40
        error('batch:box', 'REFUSED: target (%.3f, %.3f, %.3f) is outside the batch box.', X, Y, Z);
    end
end
