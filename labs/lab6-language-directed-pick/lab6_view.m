function lab6_view()
%LAB6_VIEW  Show the camera picture and the square part of it that the policy sees.
%
%   lab6_view
%
%   INPUT:  none
%   OUTPUT: none. MATLAB Figure 2 shows the whole camera picture with the crop
%           s.crop drawn as a yellow square (left), and the crop itself (right).
%
%   Use it in Task 1 and whenever you change s.crop in lab6_settings.m. The
%   gripper at the start pose, the whole pick area and the square on the table
%   must be inside the yellow square. The robot does not move.

    s = lab6_settings();
    if s.useSim
        rig = Lab6Rig(s);
        full = rig.fullPicture();
    else
        cam = Lab6Rig.openCamera(s.cameraName);
        full = snapshot(cam);
        clear cam
    end
    c = s.crop;
    figure(2); clf;
    subplot(1, 2, 1);
    imshow(full); hold on;
    rectangle('Position', [c(1) c(2) c(3) c(4)], 'EdgeColor', 'y', 'LineWidth', 2);
    title(sprintf('camera picture, %d x %d, with s.crop', size(full, 2), size(full, 1)));
    subplot(1, 2, 2);
    if c(1) >= 1 && c(2) >= 1 && c(1) + c(3) - 1 <= size(full, 2) && c(2) + c(4) - 1 <= size(full, 1)
        imshow(full(c(2):c(2) + c(4) - 1, c(1):c(1) + c(3) - 1, :));
        title('what the policy sees');
    else
        title('s.crop does not fit inside the picture');
    end
end
