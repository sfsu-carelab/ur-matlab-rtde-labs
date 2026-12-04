function box = lab6_box(s, start_xy)
%LAB6_BOX  The box that the flange must stay inside while a script moves the robot.
%
%   box = lab6_box(s, start_xy)
%
%   INPUT:  s        - the settings structure from lab6_settings
%           start_xy - [X Y] of the flange at the start pose, meters
%   OUTPUT: box      - structure with fields xy_min, xy_max (1 x 2) and z_min, z_max, meters
%
%   In X and Y the box is the smallest rectangle around the pick area, the
%   square and the start pose, made larger by s.box_margin on every side. In Z
%   it reaches from the grasp height up to s.z_travel above it. The policy can
%   ask for any motion; lab6_execute only carries out what stays in this box.

    xs = [s.pick_area(1:2) s.target_xy(1) start_xy(1)];
    ys = [s.pick_area(3:4) s.target_xy(2) start_xy(2)];
    box.xy_min = [min(xs) min(ys)] - s.box_margin;
    box.xy_max = [max(xs) max(ys)] + s.box_margin;
    box.z_min  = s.grasp_z;
    box.z_max  = s.grasp_z + s.z_travel;
end
