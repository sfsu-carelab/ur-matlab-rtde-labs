function cam_match_bridge()
% Live camera view next to Bridge training frames, for matching the Lab 6 camera mount.
% Reads the camera only; the robot is not touched.
%   Left:   live 1280x720 frame, yellow = Lab 6 crop (s.crop), cross = crop centre
%   Middle: the crop squashed to 256x256 (what Octo sees), optionally ghosted with Bridge
%   Right:  the Bridge frame squashed to 256x256 (what Octo saw in training)
% Keys (click the figure first):  1-4 = choose Bridge frame,  g = ghost overlay on/off,
%   [ / ] = ghost weaker/stronger,  s = save the current frame,  q = quit.

crop = [101 1 720 720];      % lab6_settings.m s.crop  [left top width height]
here = fileparts(mfilename('fullpath'));
refs = { 'C:\Users\924414657\vla-octo\repo\data\bridge\bridge_real_eval_1.png', ...
         'C:\Users\924414657\vla-octo\repo\data\bridge\bridge_real_eval_2.png', ...
         'C:\Users\924414657\vla-octo\repo\data\bridge\bridge_sink.png', ...
         fullfile(here, 'bridge_ref', 'bridge_im_12.jpg') };
names = {'Bridge eval table 1 (SimplerEnv camera)', 'Bridge eval table 2 (SimplerEnv camera)', ...
         'Bridge sink (SimplerEnv)', 'Bridge toy kitchen 7, with WidowX'};
R = cell(size(refs));
for k = 1:numel(refs)
    R{k} = imresize(imread(refs{k}), [256 256]);
end

% Camera: the RGB stream of the RealSense (not the depth/IR ones)
cams = webcamlist;
idx = find(contains(cams, 'RealSense') & contains(cams, 'RGB'), 1);
if isempty(idx), idx = find(contains(cams, 'RealSense'), 1); end
if isempty(idx), error('No RealSense in webcamlist: %s', strjoin(cams, ' | ')); end
cam = webcam(cams{idx});
cam.Resolution = '1280x720';
fprintf('Camera: %s at %s\n', cams{idx}, cam.Resolution);
cleanup = onCleanup(@() clear('cam'));

st.ref = 1; st.ghost = true; st.alpha = 0.5; st.quit = false; st.save = false;
fig = figure('Name', 'Lab 6 camera vs Bridge', 'NumberTitle', 'off', 'Color', 'w', ...
             'Position', [50 150 1800 560], 'KeyPressFcn', @onKey);
setappdata(fig, 'st', st);

t = tiledlayout(fig, 1, 3, 'TileSpacing', 'compact', 'Padding', 'compact');
ax1 = nexttile(t, [1 1]); ax2 = nexttile(t); ax3 = nexttile(t);
img = snapshot(cam);
h1 = imshow(img, 'Parent', ax1); hold(ax1, 'on');
rectangle(ax1, 'Position', crop, 'EdgeColor', 'y', 'LineWidth', 2);
cx = crop(1) + crop(3)/2; cy = crop(2) + crop(4)/2;
plot(ax1, [cx-30 cx+30], [cy cy], 'y-', [cx cx], [cy-30 cy+30], 'y-', 'LineWidth', 1.5);
title(ax1, 'live camera, 1280 x 720, yellow = crop');
h2 = imshow(zeros(256, 256, 3, 'uint8'), 'Parent', ax2); hold(ax2, 'on');
plot(ax2, [118 138], [128 128], 'y-', [128 128], [118 138], 'y-');
h3 = imshow(R{1}, 'Parent', ax3); hold(ax3, 'on');
plot(ax3, [118 138], [128 128], 'y-', [128 128], [118 138], 'y-');
title(ax3, names{1});

while ishandle(fig)
    st = getappdata(fig, 'st');
    if st.quit, break; end
    img = snapshot(cam);
    c = img(crop(2):crop(2)+crop(4)-1, crop(1):crop(1)+crop(3)-1, :);
    p = imresize(c, [256 256]);
    if st.ghost
        show = uint8((1 - st.alpha) * double(p) + st.alpha * double(R{st.ref}));
        title(ax2, sprintf('policy view 256x256, Bridge ghost %.0f%%  (g, [ ])', 100*st.alpha));
    else
        show = p;
        title(ax2, 'policy view 256x256  (g = ghost)');
    end
    set(h1, 'CData', img); set(h2, 'CData', show); set(h3, 'CData', R{st.ref});
    title(ax3, names{st.ref});
    if st.save
        fn = fullfile(here, sprintf('cam_frame_%s.png', datestr(now, 'yyyymmdd_HHMMSS'))); %#ok<TNOW1,DATST>
        imwrite(img, fn); fprintf('Saved %s\n', fn);
        st.save = false; setappdata(fig, 'st', st);
    end
    drawnow limitrate;
end
if ishandle(fig), close(fig); end

    function onKey(src, ev)
        s = getappdata(src, 'st');
        switch ev.Character
            case {'1','2','3','4'}, s.ref = str2double(ev.Character);
            case 'g', s.ghost = ~s.ghost;
            case '[', s.alpha = max(0.1, s.alpha - 0.1);
            case ']', s.alpha = min(0.9, s.alpha + 0.1);
            case 's', s.save = true;
            case 'q', s.quit = true;
        end
        setappdata(src, 'st', s);
    end
end
