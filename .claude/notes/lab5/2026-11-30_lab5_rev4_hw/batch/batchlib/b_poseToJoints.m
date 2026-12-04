function q = b_poseToJoints(ur, pose, q0)
%B_POSETOJOINTS  Verbatim copy of poseToJoints in UR_VisionPick_Lab.m.
    robot = ur.RigidBodyTree;
    ee    = robot.BodyNames{end};
    ik    = inverseKinematics(RigidBodyTree = robot);
    ik.SolverParameters.AllowRandomRestart = false;
    T0 = getTransform(robot, q0, ee);
    T1 = trvec2tform(pose(4:6)) * eul2tform(pose(1:3));            % toolbox pose convention
    n  = max(1, ceil(norm(tform2trvec(T1) - tform2trvec(T0)) / 0.05));
    q  = q0;
    for k = 1:n
        Tk = transformtraj(T0, T1, [0 1], k / n);
        [q, info] = ik(ee, Tk, [1 1 1 1 1 1], q);
    end
    if info.PoseErrorNorm > 1e-3
        error('UR_VisionPick_Lab:ikFailed', ...
            ['No joint solution near the current pose for x = %.3f, y = %.3f, z = %.3f ' ...
             '(pose error %.2g). Is the target within reach and inside the calibrated area?'], ...
            pose(4), pose(5), pose(6), info.PoseErrorNorm);
    end
end
