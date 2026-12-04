# 2026-11-30 (Mac session): Lab 5 manual Rev4, settings file, go moves, offline option

Dr. Quintero edited Rev3 in place on Box (2026-11-29) and sent a list of points. Ryan asked
for a Rev4 that answers them, plus a way to do the lab (or finish it) in URSim. Nothing here
was linted or run in MATLAB (none on the Mac) and nothing was run on the robot or in URSim.
`HARDWARE-CHECKLIST.md` in this folder is the list for the lab PC.

## Manual
`build_lab5_rev4.py` (needs `dx.py`, here) edits Dr. Quintero's file,
`Lab5_Rev3_as_edited_by_DQ.docx` (his Box copy, kept here), so his wording stays wherever a
paragraph did not have to change. Full text: `rev4_text.txt`. Figures: `figures/`, made by
`make_lab5_figures_rev4.py`.
- Objectives: his three HSV sub-bullets kept, corrected to what `rgb2hsv` returns (hue is the
  0 to 360 degree angle divided by 360; saturation and value 0 to 1, not 100).
- Figures renumbered: 3 camera view (new, in Part 1, with acceptable / not acceptable arm
  positions), 4 HSV (hue wheel in degrees and 0 to 1, replaces the old bar figure and the
  third-party cylinder picture he pasted in), 5 detection with the mask and its real blobs
  (new middle panel), 6 calibration, 7 sequence.
- Both yellow highlights resolved: hue scale; "robot functions of Lab 4" replaced by a
  sentence that names the five functions.
- Standalone: Ready rule, server-program rebuild, Tool I/O fix, stop recovery and power-down
  are now stated in place instead of "as in Lab 4".
- Before You Start: USB-C / USB-A and how to recognise USB 3; any tape works; "both states"
  sentence rewritten. Part 1: a setup list before Task 1; steps 2 and 3 made explicit; the
  block is placed in step 3. Part 2: links may be in the picture, nothing over the pick area.
- Task 3: "two colors", the crosshair clicks and "channel" explained. Part 4: paragraph on
  why the gripper model and TCP do not enter the calculation.
- Appendix A (new): offline with saved pictures, with or without URSim; Tables A1, A2.

## Code (labs/lab5-vision-guided-pick)
- NEW `lab5_settings.m`: every student value in one file (TASK 2 to 5 sections, the nan
  placeholders, plus `useCamera` / `useRobot`). The scripts no longer hold values, and the
  "copy the thresholds into UR_CalibrateCamera" step is gone. Printed paste lines now start
  with `s.`.
- NEW `UR_GoTo.m` (`UR_GoTo ready|imaging|place`, moves after a typed `go`) and
  `move_to_joints.m` (copy of the verified moveToJ wait, returns false instead of erroring,
  gives up after 5 s without any motion). Answers "a function instead of jogging back and
  forth".
- `UR_CalibrateCamera.m`: reads the settings; two optional `go` prompts per placement (to the
  imaging pose before the picture, to Ready before the touch). A plain Enter never moves the
  robot; a `go` to the imaging pose is refused while the flange is within 5 cm of the last
  touch height; a failed move does not end the script. With `useRobot = false` the touch is
  typed as `[X Y]`. THE SCRIPT CAN NOW MOVE THE ROBOT (only on a typed go).
- `UR_VisionPick_Lab.m`: top section replaced by reading the settings; picture through
  `lab5_picture`; with `useRobot = false` it stops after the predicted X, Y. Motion code
  untouched.
- NEW `lab5_picture.m` (camera, or a PNG from `offline_pictures`), `measure_color.m` uses it.
- NEW `offline_pictures/` (10 PNG, 12 MB): the real 2026-11-04 frame with the real red block
  cut out and pasted at known base positions through the 2026-11-04 calibration
  (`make_offline_pictures.py`; contact sheet here). Checked in Python: one blob in each,
  fit RMS 0.47 mm, prediction errors 0.3 to 1.0 mm.
- NEW `URServerScript_URSim_NoGripper.script`: the PolyScope X server script with the four
  Robotiq calls in grip and release replaced by `sleep(1.0)`. Never loaded anywhere.
- `URServerScript_Robotiq2F_PolyScopeX.script` copied into the Lab 5 folder (standalone).

## Answers to Dr. Quintero's closing questions
- Offline / URSim: Appendix A. URSim over RTDE is unverified (checklist block 7); the
  pictures-only route needs MATLAB alone.
- Tape: five marks are needed, colored tape is not. Any tape with pen numbers works.
- .p files: none needed. Lab 5 withholds no solution; students enter measured values only.

## Not verified
Everything in the checklist. In particular: the camera is probably still on the Lab 6
Bridge-style mount; jogging while a program plays; `readMotionStatus` behaviour with the
program stopped (move_to_joints relies on "no motion in 5 s"); URSim.
