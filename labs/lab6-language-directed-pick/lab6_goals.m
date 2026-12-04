function goals = lab6_goals(from_xy, to_xy, s)
%LAB6_GOALS  The goal list of one pick and place for lab6_teacher.
%
%   goals = lab6_goals(from_xy, to_xy, s)
%
%   INPUT:  from_xy - [X Y] of the block, meters
%           to_xy   - [X Y] where the block goes, meters
%           s       - the settings structure from lab6_settings
%   OUTPUT: goals   - 8 x 5 matrix, one row per goal, in order:
%                     [0 X Y Z 0]  move the flange to X Y Z
%                     [1 0 0 0 g]  gripper: g = -1 close, g = +1 open
%
%   The eight goals: above the block, down to the grasp height, close, up,
%   above the destination, down, open, up.

    from_xy = from_xy(:)';
    to_xy   = to_xy(:)';
    zg = s.grasp_z;
    zh = zg + s.hover_dz;
    zc = zg + s.carry_dz;
    zp = zg + s.place_dz;
    goals = [0 from_xy zh  0;
             0 from_xy zg  0;
             1 0 0 0      -1;
             0 from_xy zc  0;
             0 to_xy   zc  0;
             0 to_xy   zp  0;
             1 0 0 0      +1;
             0 to_xy   zc  0];
end
