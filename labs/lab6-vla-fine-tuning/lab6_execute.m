function [nDone, leftBox] = lab6_execute(rig, box, D, G)
%LAB6_EXECUTE  Carry out a few steps on the robot, after checking every one of them.
%
%   [nDone, leftBox] = lab6_execute(rig, box, D, G)
%
%   INPUT:  rig     - the Lab6Rig connection
%           box     - the allowed box from lab6_box
%           D       - n x 3 position change of each step, meters
%           G       - 1 x n gripper command of each step: +1 open, -1 close
%   OUTPUT: nDone   - number of steps that were carried out
%           leftBox - true when a step would have left the box in X or Y
%
%   The same function runs the steps of a recording (UR_TeleopDemos, UR_RecordDemos) and the
%   steps of the policy (UR_RunPolicy), so the robot moves in the same way when
%   it is recorded and when it is controlled. The checks, in order:
%     1. Z below or above the box is moved back to the edge of the box, so the
%        gripper never goes lower than the grasp height.
%     2. The first step that would leave the box in X or Y is not carried out,
%        nor any step after it.
%   The steps become one blended motion. Where the gripper command changes, the
%   arm stops, the gripper moves, and the motion continues.

    n = size(D, 1);
    cur = rig.readPose();
    T = cur(4:6) + cumsum(D, 1);                 % target position after each step

    for j = 1:n
        zc = min(max(T(j, 3), box.z_min), box.z_max);
        if zc ~= T(j, 3)
            T(j:end, 3) = T(j:end, 3) + (zc - T(j, 3));
        end
    end
    inBox = all(T(:, 1:2) >= box.xy_min, 2) & all(T(:, 1:2) <= box.xy_max, 2);
    nDone = find(~inBox, 1) - 1;
    if isempty(nDone), nDone = n; end
    leftBox = nDone < n;

    j0 = 1;
    while j0 <= nDone
        jg = find(G(j0:nDone) ~= rig.gripper, 1);     % first step with a new gripper command
        if isempty(jg), j1 = nDone; else, j1 = j0 + jg - 1; end
        rig.moveThrough(T(j0:j1, :));
        if ~isempty(jg)
            if G(j1) < 0, rig.grip('grip'); else, rig.grip('release'); end
        end
        j0 = j1 + 1;
    end
end
