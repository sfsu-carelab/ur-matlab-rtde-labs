function ok = lab6_check_settings(s)
%LAB6_CHECK_SETTINGS  True when the station values of Task 2 are filled in and plausible.
%
%   ok = lab6_check_settings(s)
%
%   INPUT:  s  - the settings structure from lab6_settings
%   OUTPUT: ok - false, with a printed reason, when a script must not move the robot

    ok = false;
    if any(isnan(s.start_pose)) || isnan(s.grasp_z) || any(isnan(s.pick_area)) || any(isnan(s.target_xy))
        fprintf('  The station values are not complete (TASK 2 in lab6_settings.m): fill them in, save the file, and run again.\n');
        return
    end
    if s.pick_area(1) >= s.pick_area(2) || s.pick_area(3) >= s.pick_area(4)
        fprintf('  s.pick_area must be [Xmin Xmax Ymin Ymax] with Xmin < Xmax and Ymin < Ymax (lab6_settings.m).\n');
        return
    end
    if s.grasp_z < 0.05 || s.grasp_z > 0.40
        fprintf('  s.grasp_z = %.3f m is not a plausible flange height for a grasp on the table. It is in METERS (lab6_settings.m).\n', s.grasp_z);
        return
    end
    if max(abs([s.pick_area s.target_xy])) > 1
        fprintf('  s.pick_area and s.target_xy are in METERS, for example 0.35, not 350 (lab6_settings.m).\n');
        return
    end
    inX = s.target_xy(1) > s.pick_area(1) - 0.05 && s.target_xy(1) < s.pick_area(2) + 0.05;
    inY = s.target_xy(2) > s.pick_area(3) - 0.05 && s.target_xy(2) < s.pick_area(4) + 0.05;
    if inX && inY
        fprintf('  The square (s.target_xy) must lie at least 5 cm outside the pick area (lab6_settings.m).\n');
        return
    end
    if s.exec_steps < 1 || s.exec_steps > 4 || s.exec_steps ~= round(s.exec_steps)
        fprintf('  s.exec_steps must be 1, 2, 3 or 4 (lab6_settings.m).\n');
        return
    end
    ok = true;
end
