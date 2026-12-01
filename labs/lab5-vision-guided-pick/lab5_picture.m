function img = lab5_picture(s, name)
%LAB5_PICTURE  One color picture for Lab 5: from the camera, or a saved one.
%
%   img = lab5_picture(s)         camera picture, or a saved picture that you choose
%   img = lab5_picture(s, name)   camera picture, or the saved picture called name
%
%   INPUT:  s    - the settings structure from lab5_settings
%           name - (optional) file name inside the folder offline_pictures,
%                  for example 'mark1.png'. Only used when s.useCamera is false.
%   OUTPUT: img  - H x W x 3 uint8 RGB picture
%
%   With s.useCamera = true this is capture_realsense(s.cameraName). With
%   s.useCamera = false (Appendix A of the manual) no camera is needed: the
%   picture is read from the folder offline_pictures next to this file. If
%   no name is given, a window opens in which you choose the picture.

    if s.useCamera
        img = capture_realsense(s.cameraName);
        return
    end

    folder = fullfile(fileparts(mfilename('fullpath')), 'offline_pictures');
    if nargin < 2
        [f, p] = uigetfile(fullfile(folder, '*.png'), 'Choose a saved camera picture');
        if isequal(f, 0)
            error('lab5_picture:cancelled', 'No picture was chosen.');
        end
        file = fullfile(p, f);
    else
        file = fullfile(folder, name);
    end
    if ~isfile(file)
        error('lab5_picture:noFile', ...
            'Saved picture not found: %s. Check that the folder offline_pictures is in the Lab 5 folder.', file);
    end
    img = imread(file);
    fprintf('  OFFLINE: using the saved picture %s\n', file);
end
