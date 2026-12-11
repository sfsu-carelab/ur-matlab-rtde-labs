function test_check_waypoints()
%TEST_CHECK_WAYPOINTS  Offline test of the student p-file ../check_waypoints.p.
%
%   test_check_waypoints()
%
%   INPUT:  none
%   OUTPUT: none returned. Errors if any case gives the wrong verdict.
%
%   Builds a valid waypoint set with a small numeric inverse kinematics on
%   the tool-down family (joint 5 = 90, joints 2+3+4 = -270), then breaks it
%   one way at a time. Run build_pfile first. Nothing talks to the robot.
    here = fileparts(mfilename('fullpath'));
    old = cd(fileparts(here)); back = onCleanup(@() cd(old));   % the lab folder, where the p-file is
    assert(exist('check_waypoints', 'file') == 6, 'check_waypoints.p not found: run build_pfile');
    for model = {'universalUR3e', 'universalUR5e', 'UR10e'}
        s = scale(model{1});
        pick   = down(30,  0.30*s, 0.05*s, model{1});
        prepk  = down(30,  0.30*s, 0.05*s + 0.08, model{1});
        place  = down(-40, 0.28*s, 0.05*s, model{1});
        prepl  = down(-40, 0.28*s, 0.05*s + 0.08, model{1});
        ready  = [0 -70 -110 -90 90 0];
        good = {ready, prepk, pick, prepk, prepl, place};
        expect(good, model{1}, true,  'valid set');
        b = good; b{4} = b{4} + [0 3 0 0 0 0];              expect(b, model{1}, false, 'Retract differs');
        b = good; b{3}(5) = 70;                             expect(b, model{1}, false, 'tilted at Pick');
        b = good; b{2}(1) = b{2}(1) + 5; b{4} = b{2};       expect(b, model{1}, false, 'Pre-Pick off to the side');
        b = good; b{2} = b{3}; b{4} = b{3};                 expect(b, model{1}, false, 'Pre-Pick not lifted');
        b = good; b{6} = down(-40, 0.28*s, 0.05*s - 0.03, model{1}); expect(b, model{1}, false, 'Place below Pick');
        b = good; b{5} = b{2}; b{6} = b{3};                 expect(b, model{1}, false, 'Place equals Pick');
        b = good; b{1} = b{3};                              expect(b, model{1}, false, 'Ready at Pick');
        b = cellfun(@deg2rad, good, 'UniformOutput', false); expect(b, model{1}, false, 'radians');
        b = good; b{3} = [b{3}(1:5) 400];                   expect(b, model{1}, false, 'angle out of range');
        b = good; b{3} = b{3}(1:5);                         expect(b, model{1}, false, 'five numbers');
    end
    try
        check_waypoints(good, 'universalXYZ'); error('test:noerr', 'unknown model accepted');
    catch e
        assert(strcmp(e.identifier, 'check_waypoints:unknownModel'));
    end
    fprintf('\nALL check_waypoints TESTS OK\n');
end

function expect(wps, model, want, label) %#ok<INUSD> wps is used inside evalc
    out = evalc('got = check_waypoints(wps, model);');
    if got ~= want, fprintf('%s', out); error('test:verdict', 'case "%s" (%s): expected %d', label, model, want); end
    fprintf('  ok  %-14s %s\n', model, label);
end

function s = scale(model)
    if contains(model, {'UR3e'}), s = 1; elseif contains(model, {'UR5e', 'UR7e'}), s = 1.6; else, s = 2.2; end
end

function q = down(base_deg, reach, height, model)
% Tool-down joint angles whose flange is at radius reach (m) and height (m).
    L = struct('universalUR3e', [0.15185 0.24355 0.2132 0.08535 0.0921], ...
               'universalUR5e', [0.1625 0.425 0.3922 0.0997 0.0996], ...
               'UR10e',         [0.1807 0.6127 0.57155 0.11985 0.11655]).(model);
    f = @(x) planar(x, L) - [reach height];
    x = fminsearch(@(x) norm(f(x))^2, [-70 -110], optimset('TolX', 1e-10, 'TolFun', 1e-14, 'MaxFunEvals', 4000));
    assert(norm(f(x)) < 1e-5, 'IK did not converge');
    q = [base_deg, x(1), x(2), -270 - x(1) - x(2), 90, 0];
end

function rz = planar(x, L)
% Radius and height of the flange for shoulder x(1), elbow x(2) (pendant deg), tool down.
    a = -x(1); b = a - x(2);                 % link angles from horizontal
    r = L(2)*cosd(a) + L(3)*cosd(b) - L(4);
    z = L(1) + L(2)*sind(a) + L(3)*sind(b) - L(5);
    rz = [r z];
end
