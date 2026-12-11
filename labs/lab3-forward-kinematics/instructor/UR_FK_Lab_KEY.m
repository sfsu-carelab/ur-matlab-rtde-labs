function UR_FK_Lab_KEY(model)
%UR_FK_LAB_KEY  INSTRUCTOR SOLUTION for UR_FK_Lab.
%
%   Same file as UR_FK_Lab.m with PART 2 filled in.  The screw axes and the
%   home pose are written in terms of the link lengths, so this one answer
%   is correct for every robot in the family:
%
%       UR_FK_Lab_KEY("UR3e"), UR_FK_Lab_KEY("UR5e"), UR_FK_Lab_KEY("UR10e"), ...
%
%   INPUT:  model - string with the robot model (default "UR3e"), see
%                   ur_link_lengths
%   OUTPUT: none returned; prints the self-test results and saves S_list
%           and M to the base workspace
%
%   Verified against the Universal Robots DH model for all eight supported
%   models (run test_all_models).

    arguments
        model (1,1) string = "UR3e"
    end

    p  = ur_link_lengths(model);
    L1 = p.L1;  L2 = p.L2;  L3 = p.L3;
    L4 = p.L4;  L5 = p.L5;  L6 = p.L6;

    fprintf('\n  Robot model: %s\n', p.model);
    fprintf('  L1=%.5f  L2=%.5f  L3=%.5f  L4=%.5f  L5=%.5f  L6=%.5f  (m)\n\n', ...
            L1, L2, L3, L4, L5, L6);

    %% PART 2 - SOLUTION -------------------------------------------------
    %
    %  The omega of every joint is the robot's own positive direction (the
    %  red arrows of Figure 1, the same sense the Teach Pendant counts in).
    %
    %  Joint 1 turns about the vertical base axis through the origin, so
    %  omega = +z and q = 0, giving v = 0.
    %
    %  Joints 2, 3, 4 and 6 are the parallel horizontal axes.  All four point
    %  along -y; each q is the height of that joint on the base axis, and
    %  v = -omega x q collapses to [+q_z, 0, 0].
    %
    %  Joint 5 turns about a vertical axis offset by -L4 in y, and its
    %  positive sense is +z, so v = [-L4, 0, 0].
    %
    S_list = [ ...
        0,  0, 1,              0, 0, 0;   % S1  (base)
        0, -1, 0,             L1, 0, 0;   % S2  (shoulder)
        0, -1, 0,          L1+L2, 0, 0;   % S3  (elbow)
        0, -1, 0,       L1+L2+L3, 0, 0;   % S4  (wrist 1)
        0,  0, 1,            -L4, 0, 0;   % S5  (wrist 2)
        0, -1, 0,    L1+L2+L3+L5, 0, 0;   % S6  (wrist 3)
        ].';   % transpose so each COLUMN is one screw axis
    %  At the upright home pose the tool z-axis points along -y, the tool
    %  y-axis along -z and the tool x-axis along -x, hence the rotation
    %  below (det R = +1).  The flange sits L4+L6 out along -y and
    %  L1+L2+L3+L5 up along +z.
    M = [ ...
        -1,  0,  0,            0; ...
         0,  0, -1,     -(L4+L6); ...
         0, -1,  0,  L1+L2+L3+L5; ...
         0,  0,  0,            1];

    %% PART 3 -------------------------------------------------------------
    run_self_tests(S_list, M, p);
end
