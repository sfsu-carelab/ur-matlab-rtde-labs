# Lab 6 Rev1: hardware check, 2026-12-04

Work through it in order. Blocks 1 to 3 need no robot motion. Budget about 3.5 hours.
The MATLAB code was linted and run end to end on the SIMULATED station on the Mac (R2026b,
evening of 12-03). What has never run is the robot and camera half of `Lab6Rig.m`, and
anything on Windows. Block 2 repeats the simulated run on PC 17 for that reason.

## 0. Camera mount (do this first)
- [ ] The camera has been bird's-eye for Lab 5 since 2026-11-30. Lab 6 needs it back
      Bridge-style: robot's right shoulder, about 16 cm to -Y of the base, 34 cm above the
      table, pitched about 42 degrees down, aimed about 34 cm in front of the base
      (2026-11-19 notes, section 18; compare with `../2026-11-19_lab6_octo/primary_bridge2.png`).
- [ ] UNPLUG the wrist camera (second RealSense on PC 17), or set `s.cameraName = '435i RGB'`
      to whichever name `webcamlist` shows for the shoulder camera. `s.cameraName = 'RealSense'`
      takes the first RGB match.
- [ ] White sheet taped flat in front of the robot. One 4 cm block (red), marker, ruler.

## 1. Files and Python (15 min)
- [ ] `git pull` on PC 17. `labs/lab6-vla-fine-tuning` has 16 `.m` files, 3 `.py`
      files and one `.script`. The Gemini files are gone from it (now under
      `.claude/notes/lab6/2026-11-16_lab6_vla/gemini_lab6_code`).
- [ ] The vla-octo Python lacks two packages the lab needs. In a terminal:
      `C:\Users\924414657\vla-octo\win64\python\python.exe -m pip install mujoco pillow`
      (pillow is probably there already). This is what `lab6_setup_python` would install;
      do NOT run the full installer on PC 17 unless you want to test it (block 8).
- [ ] Open the manual `Lab 6 - Fine-Tuning a VLA Policy.docx` in Word and page
      through it: 6 figures, 7 tables (1 to 6 and A1), every numbered list restarts at 1,
      no stray formatting. It was never opened in Word (Word on the Mac did not answer).

## 2. Code that has never run (30 min, no robot)
- [ ] `checkcode` on every `.m` file in the folder. Fix what it finds.
- [ ] `test_lab6_offline`: must end with ALL OFFLINE LAB 6 TESTS PASS. This is the big one:
      it proves pyenv, the simulator's OpenGL rendering under Windows, the numpy conversions,
      the teacher, the box and the policy call. If the simulator cannot draw (OpenGL error),
      note the message; the robot path does not need the simulator.
- [ ] Set `s.useSim = true`. `lab6_view`, `UR_Where`, `UR_RunPolicy('pretrained')` (Enter for
      a random spot; q stops it), `UR_RecordDemos(3)`, `UR_FineTune('sim_test')`,
      `UR_RunPolicy('sim_test')`. Three episodes will not pick reliably; the point is that
      every script runs, the training prints its lines live and Figure 3 appears.
      Note the times: one simulated episode, the readout pass per picture, the 3000 steps.
- [ ] Windows quoting: `UR_FineTune` runs `system()` from inside the lab folder. The folder
      path has a space ("2026 Thesis") but the command uses only relative names; the Python
      path has none. If it fails, the printed command is the thing to look at.
- [ ] Set `s.useSim = false`. Delete `demos`, `heads`, `runs`.

## 3. Server script (10 min)
- [ ] Load `labs/lab6-vla-fine-tuning/URServerScript_Robotiq2F_PolyScopeX.script` into
      the Script Code node. It is the Lab 5 script plus `resetTrajectoryParameters()` before
      `while executingCurrentTask:` (line 306). Press Play: it must compile and turn Green.
      If it does not compile, go back to the Lab 5 script and remove the second bullet of
      "Before You Start" from the manual.
- [ ] If it compiles, test the trap it fixes: start `UR_RecordDemos(1)` later in block 5,
      stop the PROGRAM on the pendant in the middle of a blended move, press Play again. Before
      the fix this gave "'wayPointTimes' is not initialized to a value".

## 4. Task 1 and Task 2 as a student (30 min)
- [ ] `lab6_view`: camera opens, yellow square drawn.
- [ ] Task 2 literally. Reference values from 2026-11-19, for comparison only:
      start pose `[4.63 -109.08 -101.88 -59.64 89.74 184.59]` (flange 0.356, -0.103, 0.179),
      `s.grasp_z` about 0.100 (open tips touch the table at 0.0849).
- [ ] Check the wording of each step against what the pendant really shows (Move screen,
      X/Y/Z buttons with the tool down). Is "joint 6 so that the camera sees both fingers
      side by side" enough to find J6 = 184.59, or does the manual need a number?
- [ ] Is a 14 x 12 cm pick area with the square 10 cm beside it inside the crop AND inside
      the reach at the start pose height? Adjust the sizes in the manual if not.

## 5. Task 3, pretrained (15 min, ROBOT MOVES)
- [ ] `UR_RunPolicy('pretrained')` three times. Expect what 11-19 showed: it approaches the
      block and drifts, no grasp. Check: typed yes, start pose move, picture window, printed
      steps, q stops, box stop message, return to start, the closed-gripper prompt at the end.
- [ ] Note seconds per picture (manual says "about one second" after the first two).

## 6. Task 4, keyboard recording (60 min, ROBOT MOVES ON KEY PRESSES)
- [ ] PRIMARY route in the manual. `UR_TeleopDemos` has run only on the simulated station.
      Simulation, scripted "student" with human-like variation: 20 episodes gave 9 of 10,
      40 gave 7 of 10, 5 gave 1 of 5; one saved junk episode in a set of 21 gave 3 of 10.
- [ ] FIRST, check the speed of one key press. `Lab6Rig.moveThrough` now schedules a short
      single move for max(0.5 s, distance / 4 cm/s), 1.5 s at most (changed 12-04, UNTESTED on
      the robot; before, every key press was scheduled for 1.5 s, about 6 s at a 25% slider).
      One 2 cm key press should take about 2 s at 25%. This also shortens the single-waypoint
      moves of the policy and of `UR_RecordDemos`. To go back: replace `tMove` by
      `rig.singleMoveTime` in `Lab6Rig.m`.
- [ ] `UR_TeleopDemos(2)`. Do the keys match what you see? Up = +X (away from the base),
      left = +Y, w/s = up/down, space = gripper, Enter = save, Backspace = again, q = stop,
      Shift = 5 mm. Is the "put the block, press Enter" prompt clear, and is a hand ever in
      the workspace when the robot moves? Closing Figure 1 must stop the script cleanly.
- [ ] TIME one episode (about 35 to 40 key presses). The manual gives no time for Task 4 yet.
- [ ] Then `UR_TeleopDemos(10)` twice, to 20 episodes, spread over the pick area.

## 6b. Backup route: scripted recording (ROBOT MOVES ON ITS OWN)
- [ ] `UR_RecordDemos(2)`: block carried from the square to the pick area, return to a
      jittered start, pick, place. Time one episode. Does the block creep over many cycles?
      Does the deliberate sideways error (up to 12 mm, at hover height) ever hit anything?
- [ ] If keyboard heads fail on hardware, record 20 scripted episodes into a fresh `demos`
      folder (rename the keyboard one to `demos_keyboard`) and compare.

## 7. Tasks 5 to 7 (45 min)
- [ ] `UR_FineTune('head_20')`: note the time of each part and the final values.
      Simulation gave a position error of about 2 mm and gripper agreement above 95 percent.
- [ ] `UR_RunPolicy('head_20')` ten trials, Table 5. THIS IS THE RESULT THAT DECIDES THE LAB.
      Simulation: see HANDOFF-NOTES.md for the success rates by number of demonstrations.
      The real camera adds lighting and noise, so expect less than in simulation.
- [ ] `UR_FineTune('head_5', 5)` and five trials (Task 7).
- [ ] If head_20 is poor: record 20 more, fine-tune `head_40`, try `s.n_samples = 8`,
      try 6000 training steps (`UR_FineTune('head_long', 0, 6000)`).

## 8. Optional
- [ ] `lab6_setup_python` on a PC or account that has no `vla-octo` folder (15 min, 3 GB). It
      installs from zip archives, so it needs no git. Never run so far.
- [ ] Appendix A on a Mac with MATLAB: the installer has `maca64` and `maci64` cases, untested.

## 9. Before you leave
- [ ] Fill the measured times and the real success rates into the manual (they are marked
      in HANDOFF-NOTES.md), commit, push.
- [ ] Decide whether the camera stays Bridge-style or goes back to bird's-eye for Lab 5.
