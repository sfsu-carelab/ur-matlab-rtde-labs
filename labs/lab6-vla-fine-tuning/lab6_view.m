function lab6_view()
%LAB6_VIEW  Live camera picture, the square part of it that the policy sees, and the Octo reference image.
%
%   lab6_view
%
%   INPUT:  none
%   OUTPUT: none. MATLAB Figure 2 shows, live:
%             left   the whole camera picture with the crop s.crop drawn as a
%                    yellow square;
%             right  the content of the yellow square, which is what the
%                    policy sees, and over it, half transparent, the Octo
%                    reference image lab6_octo_view.png (the "ghost"): a table
%                    seen from the kind of camera position that Octo was
%                    trained with.
%
%   Use it in Task 1 to place the camera: your white sheet should lie roughly
%   where the table of the ghost is. Use it again in Task 2 to check that the
%   pick area and the square are inside the yellow square. The robot does not
%   move.
%
%   The reference image is a camera view of the Bridge evaluation table from
%   SimplerEnv, as distributed with mathworks/robot-vla-simulink.
%
%   Keys (click the figure window first):
%     left / right arrow   slide the yellow square (the crop) to the left or right,
%                          20 pixels per press, 5 with Shift. The title shows the
%                          line s.crop = [...] for lab6_settings.m, and the same
%                          line is printed when you stop.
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
    refFile = fullfile(here, 'lab6_octo_view.png');
    if ~s.useSim && fits && isfile(refFile)
        ref = imread(refFile);
        if size(ref, 1) ~= c(4) || size(ref, 2) ~= c(3) || size(ref, 3) ~= 3
            ref = [];                        % the ghost needs a picture of the same size as the crop (720 x 720)
        end
    end

    fig = figure(2); clf;
    setappdata(fig, 'key', '');
    setappdata(fig, 'shift', false);
    set(fig, 'KeyPressFcn', @(~, e) key_down(fig, e));
    ax1 = subplot(1, 2, 1);
    h1 = imshow(full); hold on;
    hBox = rectangle('Position', [c(1) c(2) c(3) c(4)], 'EdgeColor', 'y', 'LineWidth', 2);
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
    title(ax1, 'live camera picture, yellow square = s.crop');
    alpha = 0.5;
    c0 = c;
    fprintf('  Live view. Click the figure window, then: left/right arrow = slide the yellow square,\n');
    fprintf('  g = ghost on/off, [ and ] = ghost weaker/stronger, q = stop.\n');
    while ishandle(fig)
        key = getappdata(fig, 'key');
        setappdata(fig, 'key', '');
        switch key
            case 'g', ghost = ~ghost && ~isempty(ref);
            case '[', alpha = max(0.1, alpha - 0.1);
            case ']', alpha = min(0.9, alpha + 0.1);
            case 'q', break
            case {'leftarrow', 'rightarrow'}                  % slide the crop; it must stay inside the picture
                if fits
                    stepPx = 20;
                    if getappdata(fig, 'shift'), stepPx = 5; end
                    if strcmp(key, 'leftarrow'), stepPx = -stepPx; end
                    c(1) = min(max(c(1) + stepPx, 1), size(full, 2) - c(3) + 1);
                    set(hBox, 'Position', [c(1) c(2) c(3) c(4)]);
                    title(ax2, sprintf('what the policy sees     s.crop = [%d %d %d %d];', c));
                end
        end
        full = snapshot(cam);
        set(h1, 'CData', full);
        if fits
            part = full(c(2):c(2) + c(4) - 1, c(1):c(1) + c(3) - 1, :);
            if ghost, part = uint8((1 - alpha) * double(part) + alpha * double(ref)); end
            set(h2, 'CData', part);
        end
        if ghost
            xlabel(ax2, sprintf('with the Octo reference image as a ghost (%.0f%%)', 100 * alpha));
        else
            xlabel(ax2, 'ghost off (g switches it on)');
        end
        drawnow limitrate;
    end
    clear cam
    if ishandle(fig)
        title(ax1, 'lab6\_view has stopped. Run it again for a live picture.');
    end
    fprintf('  lab6_view has stopped.\n');
    if any(c ~= c0)
        fprintf('\n  You moved the yellow square. To keep it, replace the line s.crop in lab6_settings.m by\n\n');
        fprintf('    s.crop = [%d %d %d %d];\n\n', c);
        fprintf('  and save the file.\n');
    end
end

% -------------------------------------------------------------------------
function key_down(fig, e)
%KEY_DOWN  Remember the key: its name for the arrow keys, its character for the others.
    setappdata(fig, 'shift', any(strcmp(e.Modifier, 'shift')));
    if any(strcmp(e.Key, {'leftarrow', 'rightarrow'}))
        setappdata(fig, 'key', e.Key);
    else
        setappdata(fig, 'key', e.Character);
    end
end
