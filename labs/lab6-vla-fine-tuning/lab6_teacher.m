function [D, G, goals] = lab6_teacher(p, g, goals, n, step)
%LAB6_TEACHER  The next n steps of the scripted pick and place, from where the gripper is now.
%
%   [D, G, goals] = lab6_teacher(p, g, goals, n, step)
%
%   INPUT:  p     - 1 x 3 flange position now [X Y Z], meters
%           g     - gripper now: +1 open, -1 closed
%           goals - list of what is still to do, one row per goal (see lab6_goals)
%           n     - number of steps to plan
%           step  - longest step, meters
%   OUTPUT: D     - n x 3 position change of each step, meters
%           G     - 1 x n gripper command of each step: +1 open, -1 close
%           goals - the goals that are left after these n steps
%
%   This is the teacher of the demonstrations. It knows where the block is,
%   because the robot put it there, and walks in a straight line from goal to
%   goal in steps of at most "step". A step that closes or opens the gripper
%   does not move the arm. When no goal is left, the steps are zero.

    D = zeros(n, 3);
    G = zeros(1, n);
    for j = 1:n
        if ~isempty(goals) && goals(1, 1) == 1          % a gripper goal
            g = goals(1, 5);
            goals(1, :) = [];
        elseif ~isempty(goals)                          % a move goal
            d = goals(1, 2:4) - p;
            dist = norm(d);
            if dist <= step
                D(j, :) = d;
                goals(1, :) = [];
            else
                D(j, :) = step * d / dist;
            end
            p = p + D(j, :);
        end
        G(j) = g;
    end
end
