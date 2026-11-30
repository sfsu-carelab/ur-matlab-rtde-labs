# 2026-11-30 (PC 17, afternoon): Lab 5 Rev4 through MATLAB and onto the robot

Working through `../2026-11-30_lab5_rev4/HARDWARE-CHECKLIST.md` with Ryan. Start state: `git pull`
brought main from `ee77032` to `51904f6` (Rev3 and Rev4 of Lab 5). PC 17 (COSE-SEC414-17), robot NIC
192.168.1.20, robot at 192.168.1.10 answers ping and TCP 30004. No desktop MATLAB was running when the
batch checks below were made.

## Block 2: lint and offline test (batch, PASS)
`checkcode` on all twelve `.m` files of the Lab 5 folder: 0 messages on every file (not even the
"unused variable ur" note the checklist allowed for). `test_vision_offline`: all six checks PASS,
"ALL OFFLINE VISION TESTS PASS". Script: `lab5_block2.m` (scratchpad, trivial).

## Block 3: offline dry run, the parts that need no input() (batch, PASS)
`block3_offline_batch.m` (copy here) built the settings structure in memory with `useCamera = false`,
`useRobot = false` (the file was not edited) and ran the same calls the scripts make:
- `lab5_picture(s, 'mark5.png')` returns 720 x 1280 x 3 uint8 and prints the OFFLINE line.
- measure_color arithmetic (5 x 5 patch, mean in RGB, then rgb2hsv) at the blob centroid of mark5:
  block h 0.02 s 0.78 v 0.67; table 80 px away: h 0.37 s 0.32 v 0.25. Matches the checklist's
  expected values.
- Default green thresholds on mark5 find a table-sized blob at (247.1, 282.6) px, which is the
  "wrong detection" the manual says to expect in Task 2 step 7.
- Thresholds `[0.97 0.47 0.39]` / `[0.07 1.00 1.00]`: exactly ONE blob in each of the ten pictures,
  areas 4238 to 4248 px. Centroids:

  | picture | u | v |
  |---|---|---|
  | mark1 | 454.8 | 240.3 |
  | mark2 | 427.8 | 350.3 |
  | mark3 | 616.8 | 377.3 |
  | mark4 | 643.8 | 268.3 |
  | mark5 | 536.8 | 309.3 |
  | pick_A | 477.8 | 274.3 |
  | pick_B | 505.8 | 330.3 |
  | pick_C | 581.8 | 311.3 |
  | pick_D | 594.8 | 343.3 |
  | pick_E | 531.8 | 288.3 |

- Fit on the five marks with the Table A2 positions: residuals 0.37 0.26 0.37 0.27 0.82 mm,
  RMS 0.46 mm. Predictions: pick_A (0.3795, -0.1398) 0.57 mm; pick_B (0.4298, -0.0992) 0.81 mm;
  pick_C (0.4007, -0.0300) 0.67 mm; pick_D (0.4298, -0.0098) 0.29 mm; pick_E (0.3854, -0.0840)
  1.06 mm. All within the "about 1 mm" of the checklist.
- The ten `s.UV` / `s.XY` lines, generated with the same fprintf formats as `UR_CalibrateCamera`,
  evaluate as MATLAB without a syntax error and reproduce the matrices (rounding 0.04 px).
- `UR_GoTo ready` with `ready_pose` still nan prints the "still nan" line and returns; `lab5_picture`
  with a missing file name raises its own error with the folder hint.

Still to do from the desktop (input() and uigetfile): `measure_color` clicks, `UR_VisionPick_Lab` with the
file chooser, `UR_CalibrateCamera` with typed `[X Y]`, and the paste into `lab5_settings.m`.

## Block 0 and Part 1: camera (batch, FINDING)
USB Webcams package is visible from this account (`which webcam` resolves under
`C:\ProgramData\MATLAB\SupportPackages\R2024b\...`). `webcamlist` returns FOUR names:

```
[1] Intel(R) RealSense(TM) Depth Camera 435i RGB
[2] Intel(R) RealSense(TM) Depth Camera 435if Depth
[3] Intel(R) RealSense(TM) Depth Camera 435if RGB
[4] Intel(R) RealSense(TM) Depth Camera 435i Depth
```

Two physical RealSense units are plugged in (Windows shows two USB parents, 3B502F7C and 16CAB558).
`capture_realsense` takes the FIRST name that contains RealSense and RGB, which today was the 435i:
1280 x 720 in 3.3 s. Its frame (`camera_435i_shoulder_mount.png`) is the Lab 6 Bridge-style shoulder
view: steeply pitched, white paper on the table, the arm and gripper in the picture, the red block.
The 435if frame (`camera_435if_wrist.png`) shows the gripper fingers at the bottom: it is the Lab 6
wrist camera. Consequences:
- Block 0 confirmed: the camera is NOT bird's-eye. It must be remounted looking down before Part 4.
- With both units plugged in, which one `capture_realsense` opens depends on enumeration order. For
  Lab 5 unplug the wrist camera (then `webcamlist` shows two names, RGB and Depth, as the manual
  describes). No code change made; ask Ryan if he wants `capture_realsense` to refuse when two
  RealSense RGB names are listed.
- The exact `webcamlist` name for the manual: `Intel(R) RealSense(TM) Depth Camera 435i RGB`.

### Remounted (Ryan, same afternoon)
Ryan put the 435i back bird's-eye and unplugged the wrist camera. `webcamlist` now lists exactly two
names (435i RGB, 435i Depth) and `capture_realsense` returns 1280 x 720 in 3.1 s. The new frame
(`camera_435i_birdseye_remounted.png`) looks straight down with the robot base at the TOP LEFT of the
picture (on 2026-11-04 it was at the top). That is fine: the affine map absorbs the rotation, and the
manual says the image axes are usually rotated against the base axes. Scale from the known flange
position (block under the gripper at X 0.356, Y -0.104, about pixel 555, 375): roughly 0.6 mm/px,
so the 25 to 45 cm ring is inside the picture. White paper still covers the table from Lab 6, with
creases; the thresholds are measured against it in Task 3 anyway. The wrist camera body and its
cable are still on the gripper and hang next to the block in that frame.

## Robot read over RTDE (batch, read only, nothing moved)
`urRTDEClient("192.168.1.10", 'CobotName', 'universalUR3e')` connects in 4.1 s, controller version
10.14.0.0, RTDE 125 Hz. Joints `[4.67, -109.19, -101.84, -60.12, 89.28, 184.34]` deg (joints 2+3+4 =
-271.2, a tool-down pose), flange `[1.5768 0.0141 -3.1225 0.3558 -0.1036 0.1782]`. `readMotionStatus`
returned `false` and `'Not Executing'` with no program known to be playing, so `serverIdle` is true in
that state and `move_to_joints` takes its "no motion in 5 s" exit, as designed. The string-typed
`s.robotIP` is accepted by `urRTDEClient` and by `fprintf` (it was already a string before Rev4).

## Block 3 from the desktop (Ryan, R2024b)
`UR_CalibrateCamera` with both switches false: all five pictures loaded, blobs at (454.9, 240.4),
(427.8, 350.4), (616.9, 377.4), (643.9, 268.4), (536.9, 309.4) (0.1 px above the batch values),
typed Table A2 positions, residuals 0.38 0.29 0.38 0.29 0.84 mm, RMS 0.48 mm, paste block printed,
"s.ref_pick_pose stays nan" line printed. THEN it crashed writing `calibration_results.txt`:

```
Error using fprintf
<missing> string element not supported.
Error in UR_CalibrateCamera (line 195)
```

Cause: with no robot `touchPose` is all nan, and `string(nan)` is a missing string, which `join`
propagates and `fprintf` refuses (reproduced in batch). The file handle stayed open. Fixed, see
below. Wording to fix on the Mac: with `useRobot = false` the first prompt still says "jog the arm
OUT of the camera view", which does not apply.

### Block 3 result with the final code (Ryan, desktop)
`UR_CalibrateCamera` offline: five pictures, two Enters each, five `s.UV` lines printed, no error.
Ryan pasted them and typed the five `s.XY` rows from Table A2. `UR_VisionPick_Lab` with mark1.png:

```
Block detected at pixel (454.9, 240.4).
Calibration residuals (mm): 0.36, 0.28, 0.37, 0.29, 0.85   RMS: 0.48 mm  (excellent)
Predicted block position: X = 0.3497 m, Y = -0.1703 m (base frame).
No robot is connected, so the pick is not run. ...
```

0.4 mm from the true position of mark 1. BLOCK 3 DONE. `lab5_settings.m` reset with `git checkout`,
`calibration_results.txt` deleted. (measure_color clicks and the earlier `UR_VisionPick_Lab`
with mark1.png were done by Ryan before the calibration run; values as in the batch section.)

## Block 4: pendant facts (Ryan at the pendant, PolyScope X 10.14, Tool I/O 24 V)
1. The pendant does NOT move the arm by hand while the server program plays: it must be paused or
   stopped first. Manual wording stands.
2. The Robotiq URCap screen opens and closes the gripper WHILE the program plays. Task 4 step 1
   ("Stop the server program, open the Robotiq screen ... then press Play again") can drop the stop
   and the Play: open the gripper from the Robotiq screen with the program playing.
3. Stop, move the arm, Play: the robot does not move on Play. Confirmed.
4. Move screen X, Y with the tool straight down agree with `readCartesianPose` elements 4, 5.
   Appendix A's URSim touch is sound.

Ryan's instructions for the manuals and these notes (2026-11-30):
- Call moving the arm by hand on the pendant FREEDRIVE, not "jog", everywhere from now on.
  Open point for Ryan: the Task 4 touch relies on the X, Y and Z buttons keeping the tool straight
  down (about 3 mm of calibration error per degree of tilt, Rev3 audit). If the touch is made in
  Freedrive, the step needs a way to square the tool again, for example typing joint 5 = 90 and
  checking joint 6 on the Joints tab before pressing Enter.
- Agreed with Dr. Quintero: the pick area can be marked on a white sheet of paper taped to the table,
  with the five marks drawn in Sharpie, as an alternative to pieces of tape on the bare table. The
  camera frame of today has that white sheet. Before You Start (materials) and Task 1 step 5 change.

## Block 5 on the robot, driven from batch (Ryan at the e-stop; rule 1 relaxed by Ryan)
Ryan: "I really don't want to do the lab myself, I just want to verify the process and code works on
the hardware" and then dropped the never-move-from-batch rule for his own sessions (CLAUDE.md rule
1 rewritten). Batch library in the scratchpad (`batchlib/`): verbatim copies of moveToJ, moveToC,
poseToJoints, waitForArrival, serverIdle, grip + waitForGripper from `UR_VisionPick_Lab.m`, plus a
box check on every Cartesian target (X 0.28..0.48, Y -0.30..0.00, Z 0.10..0.40 m). Scripts
`s1_imaging_ready_spot1.m`, `s2a_calib_spots_1_to_3.m`, `s2b_calib_spots_4_5.m`, `s3_pick_trials.m`
(copies in this folder at the end of the session).

First try of S1: `actuateGripper` failed with "'urRTDEClient' object is not able to connect with
server" while reads worked. Cause: Ryan's desktop MATLAB still held a `urRTDEClient` from block 4,
which owns the command registers. `clear ur` there, and the same script ran. WORTH A LINE IN THE
MANUAL (troubleshooting): only one MATLAB may hold the connection; `clear ur` in any other session.

S1 (slider 25 percent, EndTime 5): release 1.1 s; straight 10 cm lift 21.6 s; STUDENT
`move_to_joints` to the 2026-11-04 imaging pose `[0.95 -71.2 -33.84 -142.19 89.36 180.96]` returned
true after 20.7 s. So "about 20 seconds per move at 25 percent" is RIGHT. Picture from there
(`s1_imaging_pose_view.png`): arm fully out of view, only the base at the top left. Ready by the
manual's rule, found by a grid search on the toolbox model (J5 = 90, J6 = 180, J2+J3+J4 = -270,
flange about 26 cm up over the sheet): `[4 -108 -80 -82 90 180]`, flange (0.380, -0.105, 0.262),
tool-down pose `[1.6406 0 -3.1416 ...]`. Then above spot 1 and down to flange Z 0.105 (fingers
open around a block on the table). Ryan put the block between the fingers by hand.

S2a/S2b: the ROBOT carried the block between the five spots (grip, lift, move, lower, release), so
the touch positions are exact model positions and only the camera side has error. Slider 50 percent
for S2a (moves about 10 s), 100 percent for S2b (about 6 s). One blob at every spot (areas 5160,
4341, 4615, 5428, 4887 px: the side faces are tinted too at the outer spots). Thresholds by the
manual's rule from a live patch (block h 0.01 s 0.78 v 0.49 under the arm's shadow; sheet h 0.46
s 0.18 v 0.68): `hsvLow = [0.96 0.48 0.19]`, `hsvHigh = [0.06 1.00 1.00]`.

| spot | X | Y | u | v | residual mm |
|---|---|---|---|---|---|
| 1 | 0.31 | -0.19 | 377.1 | 403.5 | 1.31 |
| 2 | 0.45 | -0.19 | 537.4 | 395.8 | 0.85 |
| 3 | 0.45 | -0.01 | 533.7 | 200.7 | 1.35 |
| 4 | 0.31 | -0.01 | 374.7 | 204.0 | 0.82 |
| 5 | 0.38 | -0.10 | 454.7 | 299.2 | 1.50 |

RMS 1.20 mm, scale 0.877 mm/px (u) and 0.912 mm/px (v). `ref_pick_pose = [1.6406 0 -3.1416
0.3100 -0.1900 0.1050]`. Pictures `cal_spot1..5.png` and `_mask.png` here.

S3 (slider 100 percent): five vision-guided picks, batch copy of stages 1 to 4 of the student
script (same move, IK and gripper code), each trial placing the block at a new spot inside the
calibrated area so the next trial's prediction is checked against a known position:

| trial | block at | detected px | predicted | error mm | cycle s |
|---|---|---|---|---|---|
| 1 | 0.380, -0.100 | 454.7, 299.3 | 0.3793, -0.0987 | 1.4 | 41.4 |
| 2 | 0.400, -0.150 | 478.3, 353.5 | 0.3992, -0.1489 | 1.4 | 40.9 |
| 3 | 0.340, -0.050 | 410.5, 245.1 | 0.3413, -0.0480 | 2.4 | 40.8 |
| 4 | 0.430, -0.060 | 510.5, 254.8 | 0.4288, -0.0600 | 1.2 | 40.8 |
| 5 | 0.350, -0.150 | 421.9, 354.6 | 0.3498, -0.1482 | 1.8 | 40.6 |

Every grasp held (the block arrived where it was carried). Mean 1.6 mm, max 2.4 mm. Cycle of the
seven steps plus the first release: 41 s at 100 percent (model said 34 s; the 2026-11-04 runs were
36 and 27 s). Place waypoint taught at flange (0.31, -0.27, 0.145), outside the pick area toward
the operator: `place_pos = [-22.47 -121.98 -92.71 -55.31 90 153.53]`. Block left at (0.40, -0.10).
Pictures `trial1..5.png` and `_mask.png` here.

`lab5_settings.m` then filled with all of the above as a student would (ready_pose, imaging_pose,
hsvLow/High, UV, XY, ref_pick_pose, place_pos) for the desktop run of the student scripts.

### The student script itself (Ryan, desktop, slider 100 percent)
`UR_VisionPick_Lab` with the filled settings: connected, imaging pose, "Block detected at pixel
(629.4, 218.3)", residuals 1.32 0.82 1.35 0.8 1.51, RMS 1.20 (excellent), predicted X 0.5335
Y -0.0304 (the block had been moved by hand to a spot about 13 cm OUTSIDE the calibrated area,
near the reach limit), warning, typed yes, "Opening gripper...", [1/7] to [7/7], "Vision-guided
pick complete in 33.1 s". The block was picked and placed at the place waypoint. Ryan: "worked!!".
STUDENT SCRIPT VERIFIED END TO END ON HARDWARE WITH REV4 CODE.

(Ryan confirmed he had moved the block by hand before that run.)

`UR_GoTo ready` / `go`: printed the current and target joints, moved, "Arrived at your Ready
position." `UR_GoTo imaging` / `go`: "Arrived at the imaging pose." Server program STOPPED, `UR_GoTo
ready` / `go`: "The robot did not arrive. Check that the server program is playing (Green), that no
protective stop is active and that the speed slider is at 10% or more." and no MATLAB error. Ryan:
"looks like it all works!"

## Wrap-up
`lab5_settings.m` back to the shipped placeholders (checked: not in `git status`); no
`calibration_results.txt` in the lab folder; batch scripts, library and logs copied to `batch/` here;
the measured values in `lab5_values.txt`. Mask overlays kept only for cal spot 1 and trial 1 (the
rest are regenerable from the raw pictures with the thresholds above).

## Numbers to bring back (checklist)
- Seconds per move: about 20.5 at 25 percent, 10 at 50, 6 at 100 (EndTime 5).
- `webcamlist` name: `Intel(R) RealSense(TM) Depth Camera 435i RGB`.
- Pendant: no hand moves while playing (manual stands); Robotiq screen works while playing (Task 4
  step 1 simpler); Play does not move the robot; Move-screen X, Y match readCartesianPose(4:5).
- Calibration RMS 1.20 mm (robot-placed); pick errors 1.4, 1.4, 2.4, 1.2, 1.8 mm; cycle 41 s (batch,
  with the first release) and 33.1 s (student script) at 100 percent.
- URSim: NOT tested (block 7).

## Manual changes for the Mac build (Rev5), from this session
1. "Freedrive", not "jog", everywhere (Ryan). Decide what the Task 4 touch says about keeping the tool
   straight down if students use Freedrive (joint 5 = 90 check before Enter).
2. Pick area may be a white sheet taped to the table with the five marks in Sharpie (Ryan and Dr.
   Quintero). Before You Start materials and Task 1 step 5.
3. Task 4 step 1: the Robotiq screen works with the program playing; drop "Stop the server program"
   and "press Play again".
4. Appendix A Task 4, saved pictures only: the script prints the pixel positions; the student types
   the X, Y of marks 1 to 5 from Table A2 into s.XY in TASK 4 of lab5_settings.m; UR_VisionPick_Lab
   shows the residuals and RMS. No typing at prompts, no results file, no ref_pick_pose line.
5. Troubleshooting: "'urRTDEClient' object is not able to connect with server" on the first command
   while reads work = another MATLAB session holds the connection; `clear ur` there.
6. Task 6: one pick is about 35 s at 100 percent and about 2 minutes at 25 percent (confirmed order
   of magnitude: 20 s per move).
7. Figure 3a could be replaced by `s1_imaging_pose_view.png` (base at the top left, white sheet).

## Not verified this session
- `UR_CalibrateCamera` on the robot with its typed-go prompts (go to imaging pose, go to Ready,
  NOT MOVED clearance refusal, "did not arrive" inside the calibration). The calibration itself was
  made by batch with robot-placed blocks; the offline branch of the script ran on the desktop.
- `measure_color` on the live camera (ran offline only).
- Block 6 failure cases (answer other than yes, block beyond reach, stop mid-pick) and block 7 URSim.
- The Rev4 docx was not opened in Word (block 1). Rev4 is not on Box.
- A student-style calibration with hand touches (expect 2 to 4 mm RMS, not 1.2).

## Code changes
- `UR_CalibrateCamera.m` line 196: `join(string(round(touchPose(k, :), 4)), ' ')` replaced by
  `strtrim(sprintf('%.4f ', touchPose(k, :)))` for the results file; prints `NaN` for a missing
  touch pose instead of crashing. One-line comment above it. checkcode clean after the edit.
- Ryan, after the first offline run: "manually typing in the positions feels tedious and not really
  helpful for learning". First try (script reads a positions.txt and Enter accepts the value) ran
  fine but Ryan: "feels too magic-y now". FINAL: offline, Table A2 is the student's robot. With
  `useRobot = false`, `UR_CalibrateCamera` makes no touch at all: per placement it loads the picture
  ("Press Enter to load the saved picture markk.png", no more "jog the arm OUT of the camera
  view"), shows the detection, Enter keeps / r retakes. At the end it prints ONLY the five `s.UV`
  lines and tells the student to type the five `s.XY` rows from Table A2 in the same order and run
  `UR_VisionPick_Lab`, whose Stage 3 prints the residuals and RMS ("one residual far above the
  others means two rows are not the same mark"). No fit, no results file, no ref_pick_pose line in
  that mode. New local function `print_rows` prints the UV / XY paste lines (shared with the robot
  mode, output unchanged). positions.txt deleted, never committed. MANUAL (Mac build): Appendix A
  Task 4, "Saved pictures only" sentence: the script prints the pixel positions; the student types
  the X and Y of marks 1 to 5 from Table A2 into s.XY of lab5_settings.m; the residuals and RMS
  appear when UR_VisionPick_Lab runs. Table A2 unchanged.

## Open (needs Ryan at the cell)
Checklist blocks 0 (remount, unplug wrist camera), 1 (open the docx in Word), 3 desktop part, 4 to 8.
