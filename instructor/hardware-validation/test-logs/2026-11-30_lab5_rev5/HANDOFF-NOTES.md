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

## Still open (unchanged from the hardware notes)
`UR_CalibrateCamera` typed-go prompts on the robot; block 6 failure cases; URSim (block 7,
Appendix A's URSim rows are still unverified); a student-style calibration with hand
touches; Rev5 opened in Word. README lines 34, 41 and 64 still describe the old RealSense
wrapper setup for Lab 5 (not touched: outside this task).
