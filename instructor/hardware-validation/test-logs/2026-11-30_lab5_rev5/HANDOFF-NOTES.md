# 2026-11-30 (Mac, evening): Lab 5 manual Rev5 from the hardware session

Input: `../2026-11-30_lab5_rev4_hw/HANDOFF-NOTES.md` (PC 17, Rev4 code verified on the robot,
seven manual changes listed). Rev5 is on Box; Rev4 is in `archive/` there and in the clone.

## Build
`build_lab5_rev5.py <../2026-11-30_lab5_rev4/Lab5_Rev3_as_edited_by_DQ.docx> figures <out.docx>`
(needs `dx.py`, here). It is the Rev4 builder with the changed paragraphs replaced
(compare it with the Rev4 builder to see what changed).
Still built on Dr. Quintero's edited Rev3. Full text: `rev5_text.txt`. The build asserts that
the words "jog" and "tape mark" and em dashes do not occur. Checked: 7 tables, 7 pictures,
all XML parses, python-docx opens it. NOT opened in Word.

## What changed against Rev4
1. Freedrive, not "jog", everywhere (Ryan). The paragraph before Part 1 is now "Freedrive and
   running". Freedrive is used for moving the arm aside, clearing the pick area, lifting
   after a stop and reaching the place waypoint.
   DECISION (mine, to confirm with Ryan): the Task 4 touch does NOT use Freedrive. From
   Ready the student uses the X, Y and Z buttons of the Move screen, and the manual says why
   (a hand-guided arm does not keep the tool straight down; about 3 mm per degree). The
   alternative from the hardware notes, Freedrive plus a joint 5 = 90 check, was not taken:
   joint 5 alone does not prove the tool is vertical (joints 2+3+4 must also sum to -270).
2. Pick area marks: tape pieces, or a white sheet taped flat with the five marks drawn in
   marker (Ryan and Dr. Quintero). Before You Start, Task 1 step 5; "tape mark" is "mark"
   throughout; Task 3 clicks "the bare surface (table top or sheet)".
3. Task 4 step 1: gripper opened from the Robotiq screen with the program playing.
4. Appendix A Task 4, saved pictures only: no typed positions at prompts. The script prints
   the s.UV lines, the student types s.XY from Table A2, and UR_VisionPick_Lab prints the
   residuals. Expected RMS about 0.5 mm (pictures only), below 2 mm (URSim).
5. Troubleshooting: "'urRTDEClient' object is not able to connect with server" = another
   MATLAB session holds the connection; `clear ur` there.
6. Speed: the slider stays at 25 percent for the whole lab (Ryan, 2026-11-30 night). The
   only timing left in the manual is "about 20 seconds per arm move, about 2 minutes per
   pick" at 25 percent. The option to go to 50 percent is gone; script messages match.
7. Figure 3a is the 2026-11-30 picture (`s1_imaging_pose_view.png`, base at the top left,
   white sheet) with the calibrated area drawn at its real pixels
   (`make_lab5_figures_rev5.py`). Panels b and c are unchanged schematics; the caption says
   the base position depends on the mount.
Also: Task 1 step 2 gives the real `webcamlist` name and says to unplug a second RealSense
(the scripts open the first RGB name); "careful touches by hand typically give 2 to 4 mm".

## Code (none of it linted or run: no MATLAB on the Mac)
- Wording only: "jog" replaced in the prompts of `UR_CalibrateCamera.m` and a comment of
  `UR_GoTo.m`; prompts say "mark", "clear of the pick area", "25%".
- NEW LOGIC (Ryan: students should not open the gripper from the URCap screen):
  `UR_CalibrateCamera` opens the gripper right after connecting, through new local functions
  `open_gripper` / `server_busy` (same wait as waitForGripper in the pick script; the server
  script's release activates the gripper first). It never stops the script: if the server
  does not report the action, it prints a hint to press Play and goes on. Manual Task 4
  steps 1 and 3 changed to match. The pick script already opened the gripper after "yes".
- README: Lab 5 lines now describe the USB Webcams package, not the RealSense wrapper.

## Review pass (independent reader, manual against all twelve .m files)
No blocker. Fixed: Ctrl+C before restarting the calibration, joint 6 wording at placements
2 to 5 (the go to Ready resets joint 6), "as in Task 2, step 1", line counts, offline pick
area is 35 to 49 cm, URSim: Enter at the picture prompt. Left as is: the HSV definitions
in the objectives (Dr. Quintero's own bullets).
TO TEST ON THE ROBOT, hand on the e-stop: `UR_GoTo ready`, `go` with the server program
STOPPED ("did not arrive"), then press Play. The robot must not start moving to Ready. If
it does, the stale command must be cleared before the manual's stop-then-Play steps are safe.
Also test: `UR_CalibrateCamera` start opens a closed gripper; run it twice in a row (the
server script may skip a repeated release, which only prints the hint).

## Tested on PC 17 the same evening (after `git pull` of 9fc1d6c, Ryan at the e-stop)
- `checkcode` on `UR_CalibrateCamera.m`, `UR_GoTo.m`, `UR_VisionPick_Lab.m`, `lab5_settings.m`:
  0 messages. `test_vision_offline`: ALL PASS.
- Gripper test (program playing): the gripper was closed from batch, then `UR_CalibrateCamera` was
  started in batch twice (it dies at its first `input()` there, after the new start-up code).
  Run 1: "Opening the gripper..." and the gripper opened (Ryan watched it close, then open).
  Run 2 (already open): the server did not report the repeated release, so the hint "The gripper
  did not report that it opened. If it is still closed, press Play ..." printed and the script
  went on, as predicted above. Script `s4_gripper_open_test.m` in `batch/` here.
- Stale-command test (program STOPPED): the student `move_to_joints` to Ready returned false after
  5.4 s, arm still. Ryan then pressed Play: THE ARM STAYED STILL. A refused move does not fire on
  Play, so the manual's stop-then-Play steps are safe. Script `s5_stale_command_test.m`.
- Decision 1 above (Task 4 touch with the X, Y, Z buttons, not Freedrive): Ryan did not object.
- Rev5 docx opened in Word 365 through COM on PC 17 (read only): no repair prompt; 7 tables with
  12, 4, 5, 7, 6, 4, 11 rows; 7 inline pictures; 25 OMath objects ((u, v), (X, Y) and the affine
  equations); 21 pages, 449 paragraphs. Word's own list numbering restarts at 1 for Task 1 (5
  steps), Task 2 (8), Task 3 (8), Task 4 (10), Task 5 (3), Task 6 (6) and Appendix A (9). Text
  contains no em dash, no "jog", no "tape mark". The figures were not looked at page by page
  (no PDF renderer on the PC); the PNGs in `figures/` were checked on the Mac.

## Still open (unchanged from the hardware notes)
`UR_CalibrateCamera` typed-go prompts on the robot; block 6 failure cases; URSim (block 7,
Appendix A's URSim rows are still unverified); a student-style calibration with hand
touches; Rev5 opened in Word. README lines 34, 41 and 64 still describe the old RealSense
wrapper setup for Lab 5 (not touched: outside this task).

## 2026-12-01: Dr. Quintero edited Rev5 on Box (2026-11-30 22:58)
Wording and layout only (camera bullet "D435i or D435if", "USB 3.0", sub-bullets, the
"Freedrive and running" paragraph split into list items, labels on Task 2 steps 1 and 2),
plus blank lines in `lab5_settings.m`. His file is now the Rev5 in the clone (tracked
unsuffixed copy and ignored `_Rev5`). `build_lab5_rev5.py` no longer reproduces the manual:
build the next revision by editing HIS Rev5 docx, as Rev4 was built on his Rev3.

## 2026-12-01 (Mac): edits in Dr. Quintero's Rev5, his feedback of 2026-11-30 night
`edit_rev5_after_DQ.py <Lab5_Rev5_as_edited_by_DQ.docx> figures <out.docx>` edits HIS file
(copy here, gitignored). Still named Rev5. `rev5_text.txt` is the current text.
- His two odd spots: "Potential alternatives:" is now "Two notes on the connection:" with
  the USB 2.0 line as a plain warning; "Image Pose:" is "Imaging Pose:".
- New paragraph "Why five spots, and not two?" in Part 4 (6 unknowns, 2 equations per spot,
  3 is the minimum with zero residuals, extra spots average errors and give a check).
- Figure 3a: the example pick area is drawn wider so that the block lies inside it; caption
  says so.
- `UR_GoTo('ready')` function syntax everywhere in the manual (8 places) and in the help and
  error text of `UR_GoTo.m` (the error string is now double-quoted; NOT linted). The command
  form `UR_GoTo ready` still works.
- A Part 6 paragraph "Using this in your own project" was written and removed again (Ryan:
  not needed). The five-spots paragraph was cut to five sentences.
- RULE from Ryan (2026-12-01): the manual holds only what students need. No development
  history ("not tested in this lab", numbers from our test setup) and no equipment the lab
  does not use. Removed accordingly: the "not been tested" clause on USB-A, the
  second-RealSense sentence in Task 1 step 2, the measured scales in the new paragraph.
  INSTRUCTOR NOTE instead: a station with two RealSense cameras plugged in (PC 17 has the
  Lab 6 wrist camera) must have the second one unplugged; `capture_realsense` opens the
  first RGB name in `webcamlist`.
- Answers given to Dr. Quintero's two questions (not in the manual): D435if works unchanged
  (its RGB stream captured on PC 17 on 2026-11-30); a non-RealSense webcam needs a one-line
  change in `capture_realsense.m`, which looks for "RealSense" in the name; a wrist camera
  does not fit this lab (the calibration needs a camera that does not move).
- Any webcam (Ryan, after Dr. Quintero's question): `capture_realsense(cameraName)` now takes
  an optional name and picks the camera whose `webcamlist` name contains it (default
  'RealSense', RGB stream preferred, so the lab is unchanged). New setting
  `s.cameraName = 'RealSense'` in `lab5_settings.m`; `lab5_picture` passes it on. For another
  webcam set it to part of that camera's name. NOT linted or run; `checkcode` and one
  `capture_realsense` call on a lab PC before class. Not mentioned in the manual. The Lab 6
  folder has its own, unchanged copy of `capture_realsense.m`.

## 2026-12-01, before the lab: untested code taken back out (Ryan could not test before class)
REVERTED to the code that ran on PC 17 on 2026-11-30 (commit 80559e2): the camera-by-name
change (`capture_realsense.m`, `lab5_picture.m`, the `s.cameraName` line) and the
double-quoted error string in `UR_GoTo.m`. The executable Lab 5 code is now identical to
80559e2; the only differences are help comments in `UR_GoTo.m` (function syntax) and Dr.
Quintero's blank lines in `lab5_settings.m`. TO PUT BACK AFTER THE LAB, with a `checkcode`
and one live `capture_realsense` call: the camera-by-name change is commit 9bd4575
(`git show 9bd4575`). Until then a non-RealSense webcam is NOT supported.
