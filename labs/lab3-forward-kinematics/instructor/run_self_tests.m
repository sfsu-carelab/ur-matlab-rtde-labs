function run_self_tests(S_list, M, p)
%RUN_SELF_TESTS  Check a student's S_list and M against known closed forms.
%
%   run_self_tests(S_list, M, p)
%
%   INPUT:
%     S_list - 6x6 matrix, each COLUMN is one screw axis S_i = [omega; v]
%     M      - 4x4 end-effector pose at the home configuration
%     p      - link length struct from ur_link_lengths (fields L1 to L6)
%
%   OUTPUT:
%     None returned. PASS or FAIL is printed for every test, and S_list
%     and M are saved to the base workspace.
%
%   INSTRUCTOR NOTE: this source file holds the expected answers. Students
%   receive only run_self_tests.p, built with
%       pcode('instructor/run_self_tests.m', '-inplace')
%   and then moved up into the lab folder (see instructor/build_pfile.m).
%
%   Every joint is exercised by at least one position or orientation check,
%   so a sign flip or a wrong v on ANY joint produces a FAIL here rather
%   than an unexplained error at the robot.

    if any(isnan(S_list(:))) || any(isnan(M(:)))
        fprintf(2, '  S_list and/or M still contain NaN - fill in PART 2 first.\n\n');
        return
    end

    L1=p.L1; L2=p.L2; L3=p.L3; L4=p.L4; L5=p.L5; L6=p.L6;
    tol = 1e-10;
    fails = 0;

    fprintf('============================================================\n');
    fprintf('  %s Forward Kinematics - Self Tests\n', p.model);
    fprintf('============================================================\n\n');

    % TEST 1: home configuration - every exponential is the identity, so T == M.
    % This is a consistency check of the chain, not a check of M itself: it passes
    % for whatever M was typed. M's position is checked by tests 2 and 3 and its
    % rotation by test 5(d).
    T1   = fk_space(S_list, M, [0 0 0 0 0 0]);
    fails = fails + report(1, 'Home (all zeros): T must equal the M you typed', M(1:3,4), T1(1:3,4), tol);

    % TEST 2: shoulder +90 deg - arm swings down to horizontal along -x.
    T2   = fk_space(S_list, M, [0 90 0 0 0 0]);
    exp2 = [-(L2+L3+L5); -(L4+L6); L1];
    fails = fails + report(2, 'Shoulder (theta2 = +90 deg)', exp2, T2(1:3,4), tol);

    % TEST 3: base +90 deg - the wrist offset swings from -y round to +x.
    T3   = fk_space(S_list, M, [90 0 0 0 0 0]);
    exp3 = [L4+L6; 0; L1+L2+L3+L5];
    fails = fails + report(3, 'Base (theta1 = +90 deg)', exp3, T3(1:3,4), tol);

    % TEST 4: shoulder +45, elbow -90 - a two-joint pose with a closed form.
    T4   = fk_space(S_list, M, [0 45 -90 0 0 0]);
    exp4 = [-(L2-L3-L5)*sqrt(2)/2; -(L4+L6); L1+(L2+L3+L5)*sqrt(2)/2];
    fails = fails + report(4, 'Shoulder +45 deg, Elbow -90 deg', exp4, T4(1:3,4), tol);

    % TEST 5: wrist joints individually, then a general pose.
    fprintf('TEST 5: Wrist joints and general pose\n');

    %  (a) wrist 1 alone swings the tool about its own axis.
    Ta   = fk_space(S_list, M, [0 0 0 90 0 0]);
    expa = [-L5; -(L4+L6); L1+L2+L3];
    fa   = subreport('  (a) Wrist 1 (theta4 = +90)', expa, Ta(1:3,4), tol);

    %  (b) wrist 2 alone swings the flange offset around its vertical axis.
    Tb   = fk_space(S_list, M, [0 0 0 0 90 0]);
    expb = [L6; -L4; L1+L2+L3+L5];
    fb   = subreport('  (b) Wrist 2 (theta5 = +90)', expb, Tb(1:3,4), tol);

    %  (c) wrist 3's axis passes through the tool point, so rotating it must
    %      NOT move the position at all. A wrong v6 fails this immediately.
    Tc   = fk_space(S_list, M, [0 0 0 0 0 90]);
    fc   = subreport('  (c) Wrist 3 (theta6 = +90): position unchanged', M(1:3,4), Tc(1:3,4), tol);

    %  (d) general pose: check the ORIENTATION. Rotations do not depend on
    %      the link lengths, so the expected matrix is the same for every UR
    %      model. It is built here from the axis directions directly: joints
    %      2, 3, 4 and 6 turn about -y, joints 1 and 5 about +z (the robot's
    %      own positive directions), and the tool frame at home is the
    %      rotation part of the key M.
    th = [30 45 -60 45 -30 60];
    Td = fk_space(S_list, M, th);
    Rhome = [-1 0 0; 0 0 -1; 0 -1 0];
    Rexp = Rz(th(1)) * Ry(-th(2)) * Ry(-th(3)) * Ry(-th(4)) * Rz(th(5)) * Ry(-th(6)) * Rhome;
    errd = norm(Td(1:3,1:3) - Rexp, 'fro');
    fd   = errd >= tol;
    fprintf('  (d) General pose [30 45 -60 45 -30 60]: orientation error %.2e  %s\n', ...
            errd, pass_fail(errd, tol));

    %  (e) reach sanity: the tool can never be further from the base axis
    %      than the arm is long.
    reach = norm(Td([1 2],4));
    lim   = L2 + L3 + L5 + L4 + L6;
    fe    = max(0, reach - lim) >= tol;
    fprintf('  (e) Reach: %.5f m (max %.5f m)  %s\n\n', ...
            reach, lim, pass_fail(max(0, reach-lim), tol));

    fails = fails + fa + fb + fc + fd + fe;

    fprintf('============================================================\n');
    if fails == 0
        fprintf('  ALL TESTS PASS - your S_list and M are consistent with the\n');
        fprintf('  robot''s geometry on every joint.\n');
    else
        fprintf(2, '  %d CHECK(S) FAILED - each failing test names the joint(s) it moved;\n', fails);
        fprintf(2, '  recheck BOTH the omega and the v of those rows of S_list. A mirrored\n');
        fprintf(2, '  position (right size, wrong sign) usually means that joint''s omega\n');
        fprintf(2, '  points the wrong way. Test 5(d) depends on every omega and on the\n');
        fprintf(2, '  rotation part of M; tests 2 and 3 check the position part of M.\n');
    end
    fprintf('============================================================\n\n');

    assignin('base', 'S_list', S_list);
    assignin('base', 'M', M);
    fprintf('S_list and M saved to the base workspace.\n');
    fprintf('You can now call:  T = fk_space(S_list, M, [t1 t2 t3 t4 t5 t6])\n');
    fprintf('with screw angles from:  theta_screw = hw2screw(theta_hw)\n\n');
end

function bad = report(n, name, expected, computed, tol)
    err = norm(computed - expected);
    fprintf('TEST %d: %s\n', n, name);
    fprintf('  Expected:  [%.5f, %.5f, %.5f]\n', expected);
    fprintf('  Computed:  [%.5f, %.5f, %.5f]\n', computed);
    fprintf('  Error:     %.2e m  %s\n\n', err, pass_fail(err, tol));
    bad = err >= tol;
end

function bad = subreport(name, expected, computed, tol)
    err = norm(computed - expected);
    fprintf('%s: expected [%.5f, %.5f, %.5f], got [%.5f, %.5f, %.5f], err %.2e  %s\n', ...
            name, expected, computed, err, pass_fail(err, tol));
    bad = err >= tol;
end

function s = pass_fail(err, tol)
    if err < tol, s = 'PASS'; else, s = '*** FAIL ***'; end
end

function R = Ry(deg)
    c = cosd(deg); s = sind(deg);
    R = [c 0 s; 0 1 0; -s 0 c];
end

function R = Rz(deg)
    c = cosd(deg); s = sind(deg);
    R = [c -s 0; s c 0; 0 0 1];
end
