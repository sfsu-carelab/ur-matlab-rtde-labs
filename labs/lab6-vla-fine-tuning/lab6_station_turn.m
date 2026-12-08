function [k, R] = lab6_station_turn(startXY)
%LAB6_STATION_TURN  Find in which direction the sheet lies, as seen from the robot base.
%
%   [k, R] = lab6_station_turn(startXY)
%
%   INPUT:  startXY - flange X and Y at the start pose, meters, robot base frame
%   OUTPUT: k       - 0, 1, 2 or 3: the sheet lies along base +X, +Y, -X or -Y
%           R       - 2 x 2 matrix that turns a direction of the station into a
%                     direction of the robot base: [X; Y] = R * [forward; left]
%
%   "Forward" is from the robot base toward the sheet, and "left" is to the
%   left for a person who stands behind the robot and faces the sheet. The
%   start pose lies forward of the base and a little to the right (about 26
%   degrees), so its direction tells which base axis points forward. When the
%   sheet lies along base +X, k is 0 and R changes nothing.
%
%   You do not call this file yourself. UR_MeasureStation and the recording
%   scripts call it.

    ang = atan2d(startXY(2), startXY(1)) + 26;      % direction of "forward" in the base frame, degrees
    k = mod(round(ang / 90), 4);
    c = [1 0 -1 0];  sn = [0 1 0 -1];               % cosine and sine of k quarter turns, exact
    R = [c(k + 1) -sn(k + 1); sn(k + 1) c(k + 1)];
end
