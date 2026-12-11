function ok = check_waypoints(wps, cobotName)
%CHECK_WAYPOINTS  Check the six Lab 4 waypoints before the robot moves.
%
%   ok = check_waypoints(wps, cobotName)
%
%   INPUT:
%     wps       - 1x6 cell array of 1x6 joint-angle vectors in DEGREES, as
%                 the Teach Pendant shows them, in this order:
%                 {ready, pre_pick, pick, retract, pre_place, place}
%     cobotName - robot model as passed to urRTDEClient, for example
%                 'universalUR3e' (or just 'UR3e')
%
%   OUTPUT:
%     ok        - true if every check passes, false otherwise. PASS or FAIL
%                 is printed for every check, with the measured value.
%
%   EXAMPLE:
%     ok = check_waypoints({ready_pos, pre_pick_pos, pick_pos, ...
%                           retract_pos, pre_place_pos, place_pos}, 'universalUR3e');
%
%   INSTRUCTOR NOTE: students receive only check_waypoints.p, built with
%   instructor/build_pfile.m. The check uses the forward kinematics of
%   Lab 3 (robot's own joint directions, theta_home = [0 -90 0 -90 0 0]),
%   so it also works as a reference solution of that lab and is not handed
%   out as readable source. It never talks to the robot.
%
%   Tolerances (edit here, then rebuild the p-file):
    tolSame   = 1.0;     % deg, Retract must equal Pre-Pick joint by joint
    tolTilt   = 5.0;     % deg, tool axis away from straight down
    tolXY     = 5.0;     % mm, approach point sideways offset from its target
    minLift   = 20;      % mm, approach point at least this far above its target
    maxLift   = 200;     % mm, and at most this far
    tolPlaceZ = 10;      % mm, Place height relative to Pick height
    minApart  = 50;      % mm, Pick to Place distance in the table plane
    minReady  = 100;     % mm, Ready at least this far above Pick

    names = {'Ready', 'Pre-Pick', 'Pick', 'Retract', 'Pre-Place', 'Place'};
    fails = 0;
    fprintf('============================================================\n');
    fprintf('  Waypoint Check (nothing moves during this check)\n');
    fprintf('============================================================\n');

    % ---- 1. format and range --------------------------------------------
    good = iscell(wps) && numel(wps) == 6;
    msg = '';
    if good
        for k = 1:6
            q = wps{k};
            if ~(isnumeric(q) && isequal(size(q), [1 6]) && all(isfinite(q)))
                good = false; msg = sprintf('%s is not six numbers', names{k}); break
            elseif any(abs(q) > 360)
                good = false; msg = sprintf('%s has an angle beyond +/-360 deg', names{k}); break
            end
        end
    else
        msg = 'expected six waypoints';
    end
    if good
        allq = vertcat(wps{:});
        if max(abs(allq(:))) < 2*pi
            good = false; msg = 'all angles are below 6.3: these look like RADIANS, enter DEGREES';
        end
    end
    fails = fails + line_out(1, 'Six waypoints, six angles each, in degrees', good, msg);
    if ~good
        ok = false; finish(fails); return
    end

    % ---- forward kinematics of every waypoint ---------------------------
    L = link_lengths(cobotName);
    p = zeros(3, 6); tilt = zeros(1, 6);
    for k = 1:6
        T = fk(wps{k}, L);
        p(:, k) = T(1:3, 4) * 1000;                         % flange position, mm
        tilt(k) = acosd(max(-1, min(1, -T(3, 3))));         % tool z against straight down
    end
    iR = 1; iPP = 2; iP = 3; iRt = 4; iPL = 5; iL = 6;

    % ---- 2. Retract equals Pre-Pick --------------------------------------
    d = max(abs(wps{iRt} - wps{iPP}));
    fails = fails + line_out(2, 'Retract has the same joint angles as Pre-Pick', d <= tolSame, ...
        sprintf('largest difference %.2f deg (limit %.1f)', d, tolSame));

    % ---- 3. tool points down ---------------------------------------------
    [worst, kw] = max(tilt);
    fails = fails + line_out(3, 'Gripper points straight down at every waypoint', worst <= tolTilt, ...
        sprintf('largest tilt %.1f deg at %s (limit %.0f)', worst, names{kw}, tolTilt));

    % ---- 4, 5. approach points directly above their targets --------------
    fails = fails + above(4, 'Pre-Pick', 'Pick',  p(:, iPP), p(:, iP));
    fails = fails + above(5, 'Pre-Place', 'Place', p(:, iPL), p(:, iL));

    % ---- 6. Place at the height of Pick ----------------------------------
    dz = p(3, iL) - p(3, iP);
    fails = fails + line_out(6, 'Place is at the same height as Pick', abs(dz) <= tolPlaceZ, ...
        sprintf('Place is %+.1f mm relative to Pick (limit +/-%.0f)', dz, tolPlaceZ));

    % ---- 7. Pick and Place are different spots ---------------------------
    dxy = norm(p(1:2, iL) - p(1:2, iP));
    fails = fails + line_out(7, 'Pick and Place are different locations', dxy >= minApart, ...
        sprintf('%.0f mm apart (at least %.0f)', dxy, minApart));

    % ---- 8. Ready is above the work --------------------------------------
    dz = p(3, iR) - p(3, iP);
    fails = fails + line_out(8, 'Ready is well above Pick', dz >= minReady, ...
        sprintf('%.0f mm above Pick (at least %.0f)', dz, minReady));

    ok = fails == 0;
    finish(fails);

    function bad = above(n, upName, downName, pu, pd)
        off  = norm(pu(1:2) - pd(1:2));
        lift = pu(3) - pd(3);
        pass = off <= tolXY && lift >= minLift && lift <= maxLift;
        bad = line_out(n, sprintf('%s is directly above %s', upName, downName), pass, ...
            sprintf('%.1f mm sideways (limit %.0f), %.0f mm higher (%.0f to %.0f)', ...
                    off, tolXY, lift, minLift, maxLift));
    end
end

% -------------------------------------------------------------------------
function bad = line_out(n, what, pass, detail)
    if pass, tag = 'PASS'; else, tag = '*** FAIL ***'; end
    fprintf('  %d. %-48s %s\n', n, what, tag);
    if ~isempty(detail), fprintf('       %s\n', detail); end
    bad = ~pass;
end

function finish(fails)
    fprintf('============================================================\n');
    if fails == 0
        fprintf('  ALL CHECKS PASS.\n');
    else
        fprintf('  %d CHECK(S) FAILED. The robot will not move. Correct the waypoint\n', fails);
        fprintf('  named above in TASK 5 (and in Table 3), then run the script again.\n');
    end
    fprintf('============================================================\n\n');
end

function L = link_lengths(cobotName)
    name = regexprep(char(cobotName), '^universal', '', 'ignorecase');
    %          L1        L2        L3        L4        L5        L6     (meters)
    T = { ...
      'UR3e' , 0.15185 , 0.24355 , 0.21320 , 0.13105 , 0.08535 , 0.09210 ; ...
      'UR5e' , 0.16250 , 0.42500 , 0.39220 , 0.13330 , 0.09970 , 0.09960 ; ...
      'UR7e' , 0.16250 , 0.42500 , 0.39220 , 0.13330 , 0.09970 , 0.09960 ; ...
      'UR10e', 0.18070 , 0.61270 , 0.57155 , 0.17415 , 0.11985 , 0.11655 ; ...
      'UR12e', 0.18070 , 0.61270 , 0.57155 , 0.17415 , 0.11985 , 0.11655 ; ...
      'UR16e', 0.18070 , 0.47840 , 0.36000 , 0.17415 , 0.11985 , 0.11655 ; ...
      'UR20' , 0.23630 , 0.86200 , 0.72870 , 0.20100 , 0.15930 , 0.15430 ; ...
      'UR30' , 0.23630 , 0.63700 , 0.50370 , 0.20100 , 0.15930 , 0.15430 };
    idx = find(strcmpi(T(:, 1), name), 1);
    if isempty(idx)
        error('check_waypoints:unknownModel', ...
              'Unknown robot model ''%s''. Supported: %s.', char(cobotName), strjoin(T(:, 1).', ', '));
    end
    L = [T{idx, 2:7}];
end

function T = fk(theta_hw, L)
% Space-frame product of exponentials, Lab 3 convention.
    th = deg2rad(theta_hw - [0 -90 0 -90 0 0]);
    L1 = L(1); L2 = L(2); L3 = L(3); L4 = L(4); L5 = L(5); L6 = L(6);
    S = [0  0 1  0            0 0;
         0 -1 0  L1           0 0;
         0 -1 0  L1+L2        0 0;
         0 -1 0  L1+L2+L3     0 0;
         0  0 1 -L4           0 0;
         0 -1 0  L1+L2+L3+L5  0 0];
    M = [-1 0 0 0; 0 0 -1 -(L4+L6); 0 -1 0 L1+L2+L3+L5; 0 0 0 1];
    T = eye(4);
    for i = 1:6
        w = S(i, 1:3); v = S(i, 4:6);
        T = T * expm([0 -w(3) w(2) v(1); w(3) 0 -w(1) v(2); -w(2) w(1) 0 v(3); 0 0 0 0] * th(i));
    end
    T = T * M;
end
