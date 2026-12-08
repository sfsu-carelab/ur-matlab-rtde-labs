function lab6_view()
%LAB6_VIEW  Live camera picture, the square part of it that the policy sees, and the reference view.
%
%   lab6_view
%
%   INPUT:  none
%   OUTPUT: none. MATLAB Figure 2 shows, live:
%             left   the whole camera picture with the crop s.crop drawn as a
%                    yellow square, and over it, half transparent, the
%                    reference view lab6_reference_view.png (the "ghost");
%             right  the content of the yellow square, which is what the
%                    policy sees.
%
%   Use it in Task 1 to check the camera position: with the robot at the start
%   pose, the live picture and the ghost must lie on top of each other. Use it
%   again in Task 2 to check that the pick area and the square are inside the
%   yellow square. The robot does not move.
%
%   Keys (click the figure window first):
%     g       ghost on or off
%     [ ]     ghost weaker or stronger
%     q       stop. Closing the figure window does the same.
%   The Command Window is busy until you stop the view.
%
%   On the simulated station (s.useSim = true) the figure shows one picture of
%   the simulated camera, without a ghost.

    s = lab6_settings();
    c = s.crop;
    here = fileparts(mfilename('fullpath'));
    if s.useSim
        rig = Lab6Rig(s);
        full = rig.fullPicture();
        cam = [];
    else
        cam = Lab6Rig.openCamera(s.cameraName);
        full = snapshot(cam);
    end
    fits = c(1) >= 1 && c(2) >= 1 && c(1) + c(3) - 1 <= size(full, 2) && c(2) + c(4) - 1 <= size(full, 1);

    ref = [];
    refFile = fullfile(here, 'lab6_reference_view.png');
    if ~s.useSim && isfile(refFile)
        ref = imread(refFile);
        if size(ref, 1) ~= size(full, 1) || size(ref, 2) ~= size(full, 2) || size(ref, 3) ~= 3
            ref = [];                        % the ghost needs a picture of the same size as the camera picture
        end
    end

    fig = figure(2); clf;
    setappdata(fig, 'key', '');
    set(fig, 'KeyPressFcn', @(~, e) setappdata(fig, 'key', e.Character));
    ax1 = subplot(1, 2, 1);
    h1 = imshow(full); hold on;
    rectangle('Position', [c(1) c(2) c(3) c(4)], 'EdgeColor', 'y', 'LineWidth', 2);
    ax2 = subplot(1, 2, 2);
    if fits
        h2 = imshow(full(c(2):c(2) + c(4) - 1, c(1):c(1) + c(3) - 1, :));
        title(ax2, 'what the policy sees');
    else
        h2 = [];
        title(ax2, 's.crop does not fit inside the picture');
    end
    if s.useSim
        title(ax1, sprintf('simulated camera picture, %d x %d, with s.crop', size(full, 2), size(full, 1)));
        return
    end

    ghost = ~isempty(ref);
    alpha = 0.5;
    fprintf('  Live view. Click the figure window, then: g = ghost on/off, [ and ] = ghost weaker/stronger, q = stop.\n');
    while ishandle(fig)
        key = getappdata(fig, 'key');
        setappdata(fig, 'key', '');
        switch key
            case 'g', ghost = ~ghost && ~isempty(ref);
            case '[', alpha = max(0.1, alpha - 0.1);
            case ']', alpha = min(0.9, alpha + 0.1);
            case 'q', break
        end
        full = snapshot(cam);
        if ghost
            set(h1, 'CData', uint8((1 - alpha) * double(full) + alpha * double(ref)));
            title(ax1, sprintf('live camera picture with the reference view as a ghost (%.0f%%)   [g  [  ]  q]', 100 * alpha));
        else
            set(h1, 'CData', full);
            title(ax1, 'live camera picture, yellow = s.crop   [g = ghost, q = stop]');
        end
        if fits
            set(h2, 'CData', full(c(2):c(2) + c(4) - 1, c(1):c(1) + c(3) - 1, :));
        end
        drawnow limitrate;
    end
    clear cam
    if ishandle(fig)
        title(ax1, 'lab6\_view has stopped. Run it again for a live picture.');
    end
    fprintf('  lab6_view has stopped.\n');
end
