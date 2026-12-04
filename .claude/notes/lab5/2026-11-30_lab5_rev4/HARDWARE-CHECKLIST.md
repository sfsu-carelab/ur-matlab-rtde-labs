# Lab 5 Rev4: hardware check before the Tuesday lab

Work through it in order. Blocks 1 to 3 need no robot. Budget about 3 hours in total.
Nothing in Rev4 has been through MATLAB or on the robot: the Mac has no MATLAB.
This list replaces `../2026-11-25_lab5_rev3/MONDAY-CHECKLIST.md`.

## 0. Camera mount (do this first, it can sink the whole lab)
- [ ] The camera was remounted Bridge-style for Lab 6 on 2026-11-19 (robot's right shoulder,
      34 cm up, pitched 42 degrees). Lab 5 needs it looking DOWN at the table from above, as on
      2026-11-04. Remount it bird's-eye, or confirm that it already is. A steeply pitched
      camera breaks the affine map (expect RMS well over 5 mm).
- [ ] Camera on the supplied cable in a USB-C port (what the manual tells students; all
      stations have USB-C). USB-A on USB 3 is mentioned only as an untested alternative.

## 1. Get the files and open the manual (10 min)
- [ ] On PC 17: `git pull`. `labs/lab5-vision-guided-pick` now has 12 `.m` files, two
      `.script` files and the folder `offline_pictures` (10 PNGs).
- [ ] Open `Lab 5 - Vision-Guided Pick and Place.docx` in Word and page through it. Check:
      equations in the Background, every numbered list restarts at 1 (Task 2, Task 4 and
      Appendix A were rebuilt), Table 1 (11 rows), Table 2 (3 rows), Figures 3, 4, 5 are the
      new ones, Tables A1 and A2 in the appendix.

## 2. Code that has never run (15 min, no robot)
- [ ] `checkcode` on `lab5_settings.m`, `lab5_picture.m`, `move_to_joints.m`, `UR_GoTo.m`,
      `UR_CalibrateCamera.m`, `UR_VisionPick_Lab.m`, `measure_color.m`: expect 0 messages
      (an "unused variable ur" note in the no-robot branch is harmless).
- [ ] `test_vision_offline`: ALL OFFLINE VISION TESTS PASS.

## 3. Offline dry run, saved pictures only (15 min, no robot, proves Appendix A and the settings file)
- [ ] In `lab5_settings.m`: `s.useCamera = false; s.useRobot = false;`
- [ ] `measure_color`: shows `mark5.png`; click block then table. Expect about
      block h 0.02, s 0.77, v 0.69 and table h 0.37, s 0.30, v 0.27.
- [ ] Put `hsvLow = [0.97 0.47 0.39]`, `hsvHigh = [0.07 1.00 1.00]` in TASK 3. Run
      `UR_VisionPick_Lab`, choose `mark1.png` in the file window: one tinted block, red cross
      on it, stops at "Calibration table not complete".
- [ ] `UR_CalibrateCamera`: at each touch type the X, Y of Table A2 (for example
      `[0.3500 -0.1700]`). Expect RMS about 0.5 mm. Paste the ten `s.UV` / `s.XY` lines
      over the placeholders in `lab5_settings.m`: it must run with no syntax error.
- [ ] `UR_VisionPick_Lab` with `pick_A.png`: predicted X, Y within about 1 mm of
      0.3800, -0.1400, then "No robot is connected, so the pick is not run".
- [ ] Set both switches back to `true` and the placeholders back to nan (or `git checkout
      labs/lab5-vision-guided-pick/lab5_settings.m`).

## 4. Pendant facts the manual assumes (10 min)
- [ ] With the server program playing, try to jog: the manual says the pendant does not jog
      while a program plays.
- [ ] With the server program playing, can the Robotiq screen open and close the gripper?
      (Task 4 step 1 says stop first; simplify it if not needed.)
- [ ] Stop, jog, press Play again: the robot must not move on Play.
- [ ] Move screen with the tool straight down: X, Y agree with MATLAB `readCartesianPose`
      elements 4, 5 (Appendix A relies on this for the URSim touch).

## 5. Walk the manual as a student (about 90 min)
Follow the steps literally and note anything you had to guess.
- [ ] Part 1 setup list and Task 1: `webcamlist` name contains RealSense and RGB; the two
      typed lines show the picture; tape a pick area 15 x 20 cm, 25 to 45 cm from the base
      center, five numbered marks, all visible.
- [ ] Task 2: Ready and imaging pose into `lab5_settings.m`. NEW: `UR_GoTo ready` then `go`,
      `UR_GoTo imaging` then `go`. Time one move at 25 percent (manual says about 20 s).
- [ ] NEW failure path: stop the server program, `UR_GoTo ready`, `go`. Expect "The robot
      did not arrive..." within about 15 s and no MATLAB error.
- [ ] Task 3: `measure_color`, limits by the rule, one clean blob at the center and at all
      four corners.
- [ ] Task 4, NEW flow: placement 1 plain Enter; `go` to Ready; stop program; jog X/Y/Z onto
      the block; Enter; jog up; move block; Play; `go` to the imaging pose. Check each of:
  - [ ] `go` to Ready and `go` to the imaging pose both move the robot and the script goes on;
  - [ ] with the gripper still down at the block, `go` prints NOT MOVED and does not move;
  - [ ] with the program stopped, `go` reports "did not arrive" and the script survives
        (placements already recorded are kept);
  - [ ] RMS (expect 2 to 4 mm) and the eleven pasted lines run.
- [ ] Task 5: place waypoint about 4 cm above the table, third row of Table 2.
- [ ] Task 6: first pick at 25 percent. "Opening gripper..." prints and the gripper opens
      before [1/7]. Then five picks; note the offsets and the cycle time at 25 and 50 percent.

## 6. Failure cases, two minutes each
- [ ] Gripper left closed, then a pick: it opens before descending.
- [ ] Any answer other than `yes`: no motion.
- [ ] Block beyond about 54 cm: "No joint solution" and no motion.
- [ ] Stop the program mid-pick: MATLAB errors within about a minute; follow the manual's
      recovery (jog up, open the gripper, Play, rerun).

## 7. URSim (20 min, decides how much of Appendix A students can use)
- [ ] Which URSim do the students have from Lab 1, and can MATLAB reach it? Set
      `s.robotIP` to it and run `ur = urRTDEClient(ip, 'CobotName', 'universalUR3e');
      rad2deg(readJointConfiguration(ur))`.
- [ ] Load `URServerScript_URSim_NoGripper.script` as a Script Code node in URSim and press
      Play. It must compile and turn Green (it is the PolyScope X script with the four
      Robotiq calls replaced by a 1 s wait; never run on anything).
- [ ] `UR_GoTo ready` moves the simulated arm.
- [ ] With `s.useCamera = false`, one calibration touch by Move-screen X, Y (Table A2) and
      one full offline pick with `pick_A.png`.
- [ ] If URSim cannot be reached over RTDE or cannot load a script file: tell students to use
      the third row of Table A1 (saved pictures only), which block 3 already proved.

## 8. Before Tuesday
- [ ] `lab5_settings.m` back to the nan placeholders, default thresholds, both switches true.
- [ ] Delete `calibration_results.txt` from the lab folder.
- [ ] Every student PC: `git pull` (or copy the folder), USB Webcams package visible
      (`webcamlist` works), camera on USB 3.
- [ ] Per station: ruler, pen, masking tape (any color that is not the block's), one block.
- [ ] Qualtrics Lab 5 re-import (five objectives) if not done after Rev3.
- [ ] Commit and push anything changed on the PC, with notes on what differed from the manual.

## Numbers to bring back (they go into the manual)
Seconds per move at 25 percent; the exact `webcamlist` name; the three pendant answers of
block 4; calibration RMS; five grasp offsets; whether URSim works over RTDE.
