function test_all_models()
%TEST_ALL_MODELS  Cross-check the PoE solution against UR's own DH model.
%
%   Runs every supported robot through both formulations at 300 random
%   joint configurations and reports the worst-case pose disagreement.
%   Also verifies the screw2hw / hw2screw angle conversion.
%
%   INPUT:  none
%   OUTPUT: none returned; prints one row per model and ALL MODELS PASS

    models = ["UR3e","UR5e","UR7e","UR10e","UR12e","UR16e","UR20","UR30"];
    home   = [0, -90, 0, -90, 0, 0];
    rng(0);

    fprintf('\n%-8s %14s %14s\n', 'Model', 'max |PoE-DH|', 'home TCP z (m)');
    fprintf('%s\n', repmat('-', 1, 40));

    worst = 0;
    for m = models
        p = ur_link_lengths(m);
        [S, M] = poe_from_lengths(p);
        e = 0;
        for k = 1:300
            ts = (rand(1,6) - 0.5) * 180;
            e  = max(e, norm(fk_space(S, M, ts) - dh_fk(p, screw2hw(ts, home))));
        end
        Th = fk_space(S, M, [0 0 0 0 0 0]);
        fprintf('%-8s %14.3e %14.4f\n', m, e, Th(3,4));
        worst = max(worst, e);
    end

    % round-trip the angle conversion
    ts = [12 -34 56 -78 21 -43];
    rt = max(abs(hw2screw(screw2hw(ts, home), home) - ts));

    fprintf('%s\n', repmat('-', 1, 40));
    fprintf('worst pose error across all models: %.3e m\n', worst);
    fprintf('screw2hw/hw2screw round-trip error: %.3e deg\n', rt);
    if worst < 1e-12 && rt < 1e-12
        fprintf('ALL MODELS PASS\n\n');
    else
        fprintf(2, 'FAILED\n\n');
    end
end

function [S, M] = poe_from_lengths(p)
    L1=p.L1; L2=p.L2; L3=p.L3; L4=p.L4; L5=p.L5; L6=p.L6;
    S = [0  0 1            0 0 0;
         0 -1 0           L1 0 0;
         0 -1 0        L1+L2 0 0;
         0 -1 0     L1+L2+L3 0 0;
         0  0 1          -L4 0 0;
         0 -1 0  L1+L2+L3+L5 0 0].';
    M = [-1 0 0 0; 0 0 -1 -(L4+L6); 0 -1 0 L1+L2+L3+L5; 0 0 0 1];
end

function T = dh_fk(p, th_deg)
% Universal Robots' own DH table: d1 = L1, a2 = -L2, a3 = -L3, d4 = L4,
% d5 = L5, d6 = L6 (a2 and a3 negative as UR publishes them). This is an
% independent model: it shares nothing with the screw axes above.
    DH = [    0, p.L1,  pi/2;
          -p.L2,    0,     0;
          -p.L3,    0,     0;
              0, p.L4,  pi/2;
              0, p.L5, -pi/2;
              0, p.L6,     0];
    th = deg2rad(th_deg);
    T  = eye(4);
    for i = 1:6
        a = DH(i,1); d = DH(i,2); al = DH(i,3);
        ct = cos(th(i)); st = sin(th(i)); ca = cos(al); sa = sin(al);
        T = T * [ct, -st*ca,  st*sa, a*ct;
                 st,  ct*ca, -ct*sa, a*st;
                  0,     sa,     ca,    d;
                  0,      0,      0,    1];
    end
end
