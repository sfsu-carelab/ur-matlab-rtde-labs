classdef Lab6Rig < handle
%LAB6RIG  The robot and the camera of Lab 6 behind one set of commands.
%
%   rig = Lab6Rig(s)             connect (s is the structure from lab6_settings)
%   img  = rig.picture()         the square part of the camera picture that the policy sees
%   full = rig.fullPicture()     the whole 1280 x 720 camera picture
%   pose = rig.readPose()        flange pose [thetaz thetay thetax x y z], radians and meters
%   q    = rig.readJoints()      six joint angles in degrees
%   rig.moveJoints(q_deg)        one joint move to six angles in degrees
%   rig.moveThrough(P)           move the flange through the rows of P (N x 3, meters),
%                                gripper orientation unchanged, as one blended motion
%   rig.grip('grip')             close the gripper;  rig.grip('release') opens it
%   clear rig                    release the camera and the robot connection
%
%   You do not call this file yourself. UR_RunPolicy, UR_TeleopDemos, UR_RecordDemos, UR_Where and
%   lab6_view use it, so that the same scripts work at the robot and, with
%   s.useSim = true in lab6_settings.m, on the simulated station of Appendix A.
%
%   At the robot the commands use the MathWorks support package: urRTDEClient,
%   readJointConfiguration, readCartesianPose, sendJointConfigurationAndWait,
%   followJointWaypoints, readMotionStatus and actuateGripper, and the camera
%   through webcam and snapshot of the USB Webcams support package.

    properties
        s                    % settings structure
        isSim   = false
        sim     = []         % Python object lab6_sim.Lab6Sim (simulated station)
        ur      = []         % urRTDEClient (robot)
        cam     = []         % webcam (camera, kept open)
        gripper = +1         % +1 open, -1 closed (what this session last commanded)
    end

    properties (Constant)
        jointMoveTime = 5        % s scheduled for a joint move at a 100% speed slider
        chunkVelocity = 0.3      % rad/s joint speed limit of a blended move
        chunkAccel    = 0.5      % rad/s^2
        blendRadius   = 0.01     % m at the waypoints inside a blended move
        singleMoveTime = 1.5     % s scheduled for a move with one waypoint
        gripSettle    = 0.5      % s pause after the gripper has finished
    end

    methods
        function rig = Lab6Rig(s, needCamera)
            if nargin < 2, needCamera = true; end
            rig.s = s;
            rig.isSim = logical(s.useSim);
            if rig.isSim
                lab6_python(s);
                py.importlib.import_module('lab6_sim');
                rig.sim = py.lab6_sim.Lab6Sim(s.simCubeColor, py.numpy.array(s.target_xy), '', int32(0));
                fprintf('  SIMULATED STATION: no robot and no camera are connected.\n');
            else
                rig.ur = urRTDEClient(s.robotIP, 'CobotName', s.cobotName);
                fprintf('  Connected to the robot at %s.\n', s.robotIP);
                if needCamera
                    rig.cam = Lab6Rig.openCamera(s.cameraName);
                end
            end
        end

        function delete(rig)
            rig.cam = [];
            rig.ur  = [];
            rig.sim = [];
        end

        % ---- camera -----------------------------------------------------
        function full = fullPicture(rig)
            if rig.isSim
                full = uint8(rig.sim.snapshot());
            else
                full = snapshot(rig.cam);
            end
        end

        function img = picture(rig)
            full = rig.fullPicture();
            c = rig.s.crop;
            if c(1) < 1 || c(2) < 1 || c(1) + c(3) - 1 > size(full, 2) || c(2) + c(4) - 1 > size(full, 1)
                error('Lab6Rig:crop', 's.crop = [%d %d %d %d] does not fit inside the %d x %d camera picture (lab6_settings.m).', ...
                    c(1), c(2), c(3), c(4), size(full, 2), size(full, 1));   % error() needs scalar arguments
            end
            img = full(c(2):c(2) + c(4) - 1, c(1):c(1) + c(3) - 1, :);
        end

        % ---- reading the robot -------------------------------------------
        function pose = readPose(rig)
            if rig.isSim
                pose = double(rig.sim.read_pose());
                pose = pose(:)';
            else
                pose = readCartesianPose(rig.ur);
            end
        end

        function q_deg = readJoints(rig)
            if rig.isSim
                q = double(rig.sim.read_joints());
                q_deg = rad2deg(q(:)');
            else
                q_deg = rad2deg(readJointConfiguration(rig.ur));
            end
        end

        % ---- moving the robot --------------------------------------------
        function moveJoints(rig, q_deg)
            if rig.isSim
                rig.sim.set_joints(py.numpy.array(q_deg(:)'));
                return
            end
            q = deg2rad(q_deg(:)');
            sendJointConfigurationAndWait(rig.ur, q, EndTime = rig.jointMoveTime);
            ok = rig.waitForArrival(@() readJointConfiguration(rig.ur), q, 1:6, deg2rad(0.5));
            if ~ok
                error('Lab6Rig:moveFailed', ['Joint move to [%s] deg did not complete within 60 s. Check that the server ' ...
                    'program is playing (Green) and that no protective stop is active.'], join(string(round(q_deg, 1)), ', '));
            end
        end

        function moveThrough(rig, P)
            if isempty(P), return; end
            if rig.isSim
                try
                    rig.sim.move_through(py.numpy.array(reshape(P', 1, [])));   % x y z x y z ..., row by row
                catch err
                    error('Lab6Rig:moveFailed', 'The simulated robot cannot make this move: %s', err.message);
                end
                return
            end
            cur = readCartesianPose(rig.ur);
            T = repmat(cur, size(P, 1), 1);
            T(:, 4:6) = P;                               % same gripper orientation, new position
            q0 = readJointConfiguration(rig.ur);
            [Q, T, blend] = rig.planWaypoints(T, q0);
            if isempty(Q), return; end
            if size(Q, 1) == 1
                % A short move gets a short time (about 4 cm/s at a 100% speed slider), so
                % that one key press of UR_TeleopDemos does not take as long as a long move.
                tMove = min(rig.singleMoveTime, max(0.5, norm(T(1, 4:6) - cur(4:6)) / 0.04));
                sendJointConfigurationAndWait(rig.ur, Q, EndTime = tMove);
            else
                % Hardware, 2026-11-19: followJointWaypoints takes the waypoints as COLUMNS
                % (6 x N). With a blend radius the first and the last waypoint always stop, so
                % the current joints go in as waypoint 1 and every target blends but the last.
                Qsend = [q0; Q];
                if blend > 0
                    followJointWaypoints(rig.ur, Qsend', Velocity = rig.chunkVelocity, ...
                        Acceleration = rig.chunkAccel, BlendRadius = blend);
                else
                    followJointWaypoints(rig.ur, Qsend', WaypointTimes = 0.6 * (0:size(Q, 1)), ...
                        Velocity = rig.chunkVelocity, Acceleration = rig.chunkAccel);
                end
            end
            ok = rig.waitForArrival(@() readCartesianPose(rig.ur), T(end, :), 4:6, 0.002);
            if ~ok
                % error() takes only scalar format arguments (hardware 12-07: a vector here hid this message)
                error('Lab6Rig:moveFailed', ['Move to (%.3f, %.3f, %.3f) m did not complete within 60 s. Check that the ' ...
                    'server program is playing (Green) and that no protective stop is active.'], T(end, 4), T(end, 5), T(end, 6));
            end
        end

        function grip(rig, action)
            if ~any(strcmp(action, {'grip', 'release'}))
                error('Lab6Rig:grip', 'action must be ''grip'' or ''release''.');
            end
            if rig.isSim
                rig.sim.grip(action);
            else
                actuateGripper(rig.ur, action);
                rig.waitForGripper();
                pause(rig.gripSettle);
            end
            if strcmp(action, 'grip'), rig.gripper = -1; else, rig.gripper = +1; end
        end

        % ---- simulated station only ----------------------------------------
        function simPlaceCube(rig, xy)
            %SIMPLACECUBE  Put the simulated cube on the table at xy = [X Y] (meters).
            if rig.isSim
                rig.sim.place_cube(xy(1), xy(2));
            end
        end

        function tf = simCubeOnTarget(rig)
            tf = rig.isSim && logical(rig.sim.cube_on_target());
        end
    end

    methods (Access = private)
        function [Q, T, blend] = planWaypoints(rig, T, q0)
            %PLANWAYPOINTS  Joint angles for each flange pose in T, chained from q0 so that the
            %   arm keeps its configuration. Waypoints closer than 2 mm to the one before are
            %   merged, and the blend radius is capped at 40% of the shortest segment.
            robot = rig.ur.RigidBodyTree;
            ee = robot.BodyNames{end};
            p0 = tform2trvec(getTransform(robot, q0, ee));
            keep = true(size(T, 1), 1);
            prev = p0;
            for j = 1:size(T, 1)
                if norm(T(j, 4:6) - prev) < 0.002
                    keep(j) = false;
                else
                    prev = T(j, 4:6);
                end
            end
            T = T(keep, :);
            nW = size(T, 1);
            Q = zeros(nW, 6);
            qprev = q0;
            for j = 1:nW
                Q(j, :) = Lab6Rig.poseToJoints(robot, T(j, :), qprev);
                qprev = Q(j, :);
            end
            if nW > 1
                seg = vecnorm(diff([p0; T(:, 4:6)], 1, 1), 2, 2);
                blend = min(rig.blendRadius, 0.4 * min(seg));
            else
                blend = 0;
            end
        end

        function ok = waitForArrival(rig, readFcn, target, idx, tol)
            % The speed slider stretches a move but not the wait inside the send command, so
            % the arrival is confirmed by reading the robot (hardware, 2026-11-04).
            t0 = tic; prev = readFcn();
            ok = false;
            while toc(t0) < 60
                pause(0.2);
                cur = readFcn();
                arrived = max(abs(cur(idx) - target(idx))) < tol && max(abs(cur(idx) - prev(idx))) < tol;
                if arrived && rig.serverIdle()
                    pause(0.3);
                    ok = true;
                    return
                end
                prev = cur;
            end
        end

        function idle = serverIdle(rig)
            try
                [~, state] = readMotionStatus(rig.ur);
                idle = ~strcmpi(state, 'Executing');
            catch
                idle = false;
            end
        end

        function waitForGripper(rig)
            t0 = tic; started = false;
            while toc(t0) < 1.0 && ~started
                pause(0.05); started = ~rig.serverIdle();
            end
            t0 = tic;
            while toc(t0) < 10 && ~rig.serverIdle()
                pause(0.05);
            end
            pause(0.3);
        end
    end

    methods (Static)
        function cam = openCamera(namePart)
            %OPENCAMERA  Open the camera whose webcamlist name contains namePart (its RGB
            %   stream), set 1280x720, and let the brightness settle. The camera stays open.
            if isempty(which('webcam'))
                error('Lab6Rig:noPackage', ['The USB Webcams support package is not installed. In MATLAB go to ' ...
                    'Add-Ons > Get Hardware Support Packages and install "MATLAB Support Package for USB Webcams".']);
            end
            names = webcamlist;
            k = find(contains(names, namePart, 'IgnoreCase', true) & contains(names, 'RGB', 'IgnoreCase', true), 1);
            if isempty(k), k = find(contains(names, namePart, 'IgnoreCase', true), 1); end
            if isempty(k)
                error('Lab6Rig:noCamera', 'No camera whose name contains "%s". webcamlist returned: %s', ...
                    namePart, strjoin(names, ', '));
            end
            cam = webcam(names{k});
            if any(strcmp(cam.AvailableResolutions, '1280x720'))
                cam.Resolution = '1280x720';
            end
            fprintf('  Camera "%s" open at %s.\n', names{k}, cam.Resolution);
            for n = 1:30, snapshot(cam); end
        end

        function q = poseToJoints(robot, pose, q0)
            %POSETOJOINTS  Inverse kinematics on the robot model of MATLAB, started from q0.
            ee = robot.BodyNames{end};
            ik = inverseKinematics(RigidBodyTree = robot);
            ik.SolverParameters.AllowRandomRestart = false;
            T0 = getTransform(robot, q0, ee);
            T1 = trvec2tform(pose(4:6)) * eul2tform(pose(1:3));
            n = max(1, ceil(norm(tform2trvec(T1) - tform2trvec(T0)) / 0.05));
            q = q0;
            for k = 1:n
                Tk = transformtraj(T0, T1, [0 1], k / n);
                [q, info] = ik(ee, Tk, [1 1 1 1 1 1], q);
            end
            if info.PoseErrorNorm > 1e-3
                error('Lab6Rig:ikFailed', 'No joint solution near the current pose for (%.3f, %.3f, %.3f) m.', pose(4:6));
            end
        end
    end
end
