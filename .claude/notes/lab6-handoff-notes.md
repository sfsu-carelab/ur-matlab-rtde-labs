# Lab 6 rebuilt as fine-tuning of Octo: Mac session, 2026-12-03

Ryan's brief: Lab 6 hands the students the VLA of 2026-11-19 (Octo) and has them fine-tune it
for one task, picking and placing a colored block; same standard as Lab 5, with an Appendix A
that lets them do the lab offline or in simulation. He tests end to end on the robot on
2026-12-04. `lab6-hardware-checklist.md` in this folder is that test.

READ THIS FIRST: the Mac has no MATLAB. Every `.m` file in the Lab 6 folder is unlinted and
has never run. The Python side (policy, fine-tuning, simulated station) ran end to end on the
Mac, driven by `sim_lab.py` (removed from the repository on 2026-12-04; git history has it), which is a line-by-line Python mirror of
`UR_RecordDemos` and `UR_RunPolicy`. Nothing has been on the robot. The manual was written
before the code ran on hardware, against the working order in CLAUDE.md, because Ryan asked
for the lab to be ready for the hardware day; its times and expectations are estimates.

## 0. UPDATE, same evening: MATLAB was installed on the Mac and the code ran
Ryan installed MATLAB R2026b (base MATLAB only, no toolboxes) at about 18:30. With it:
- `checkcode` on all 16 `.m` files: no messages.
- `test_lab6_offline`: ALL OFFLINE LAB 6 TESTS PASS.
- The whole student workflow on the simulated station, from `matlab -batch` (typed prompts
  answered by a test-only `input.m` on the path): `lab6_view`, `UR_Where`,
  `UR_RecordDemos(10)` (10 of 10 in the square, 21 s), `UR_FineTune('sim_test')` (5.5 min the
  first time, 87 s with cached readouts; Figure 3 drawn), `UR_RunPolicy('sim_test')` six runs:
  5 in the square, twice; `UR_RunPolicy('pretrained')`: ended at the box, block not moved.
- Three changes came out of it: (1) `lab6_python.m` restarted Python, and so killed the
  simulator object, when `pyenv` reported the interpreter under another path than
  `s.pythonExe` (a link); it now remembers the path it started. (2) `UR_Where.m` no longer
  calls `eul2rotm`, so the simulated station needs no toolbox. (3) `UR_RunPolicy.m` counts a
  picture as standing still below 6 mm of total motion (was 3 mm): runs now end a few
  pictures after the block is released instead of at 40 pictures.
- On this Mac `~/Documents/MATLAB/plot.m` shadows `plot`; the test ran with `rmpath(userpath)`.
- For the Mac test, `~/vla-octo` is a link to `~/vla-octo-mac`, and `maca64/python` in it a
  link to the venv, so that the default `s.pythonExe` resolves.
STILL NEVER RUN: everything behind `s.useSim = false` (urRTDEClient, the camera, the blended
moves, the gripper), the Windows side (pyenv and MuJoCo rendering on PC 17, the `system()`
call), and `lab6_setup_python`. The sections below were written before this update.

## 1. The design, and why
- Zero-shot Octo on 2026-11-19 reached the cube and drifted; fine-tuning was the identified fix.
- Full fine-tuning of 93 M weights is hours on a lab CPU. Instead ONLY the action head is
  trained (diffusion head, 1.8 M weights). The transformer is frozen, so each recorded picture
  goes through it once and the 768-number readout is cached in the episode folder
  (`readout_cache.npz`). Training the head on cached readouts: 3000 steps in about 85 s on the
  Mac. Each picture is embedded 4 times (as recorded plus 3 crops/brightness copies).
- Demonstrations come from a scripted teacher, not teleoperation: the robot puts the block at
  a random spot of the pick area itself (so the position is known), then picks and places it
  into a fixed square while pictures and the teacher's next four steps are saved. MATLAB stays
  in the loop for everything; Python only serves the policy and trains.
- One picture per two executed steps (`s.exec_steps = 2`), four-step labels, 2 cm steps.
- Half of the motions at hover height or above end up to 12 mm beside the teacher's line
  (`s.noise`), and the teacher replans. Without this the policy closed about 2 cm beside the
  block (14/20 in simulation); with it 17 to 18/20.
- Teacher and policy steps go through the same `lab6_execute` (Z held inside the box, a step
  that leaves the box in X or Y ends the run, blended `followJointWaypoints`).
- Safety scaffolding kept: nan placeholders in `lab6_settings.m`, `lab6_check_settings`, typed
  yes before any motion, step clamp `s.max_step`, the box, q to stop.

## 2. Files
Lab folder `labs/lab6-vla-fine-tuning` (all new): `lab6_settings.m`, `Lab6Rig.m`
(robot + camera, or the simulator, behind one interface; motion code ported from the 11-19
prototype), `UR_RunPolicy.m`, `UR_RecordDemos.m`, `UR_FineTune.m`, `UR_Where.m`, `lab6_view.m`,
`test_lab6_offline.m`, `lab6_setup_python.m`, `lab6_teacher.m`, `lab6_goals.m`,
`lab6_execute.m`, `lab6_box.m`, `lab6_check_settings.m`, `lab6_load_policy.m`,
`lab6_python.m`, `lab6_policy.py`, `lab6_finetune.py`, `lab6_sim.py`, the server script, and
the manual. `demos*/`, `heads/`, `runs/` and `readout_cache.npz` are gitignored.

The Gemini-era files were removed from the repository on 2026-12-04 (git history has them).
`UR_HardwareSmokeTest.m` and the RUNBOOK still name them. NOT fixed (ask Ryan first).

Server script: the Lab 6 folder has a copy of the Lab 5 script with ONE added line,
`resetTrajectoryParameters()` before `while executingCurrentTask:` (line 306), the pending fix
for "'wayPointTimes' is not initialized" (11-19 notes, section 21). UNVERIFIED: it has not
been compiled on the pendant. The manual's "Before You Start" tells students to load it.

This folder: `build_lab6_rev1.py` + `dx.py` (manual; the Lab 5 Rev5 docx is only the donor of
styles), `make_lab6_figures.py` + `figures/` (now in `lab6-manual/`). `sim_lab.py` and `sim_results/` were removed on 2026-12-04.

## 3. Simulated station (Appendix A)
`lab6_sim.py`: MuJoCo, kinematic. UR3e from primitive shapes with the URDF kinematics (flange
pose for the 11-19 start joints matches the RTDE reading to the millimeter: 0.3563, -0.1030,
0.1794), sliding-finger gripper, 4 cm block with a geometric grasp rule, shoulder camera
1280 x 720. `s.useSim = true` routes every script to it; station values are then fixed in
`lab6_settings.m`. Needs `pip install mujoco` in the vla-octo Python (PC 17 does not have it yet).

## 4. Simulation results (Mac, final code, seed 200, 20 trials, 4 samples averaged)
40 demonstrations recorded by the scripted teacher (40/40 placed), heads trained on the first N:

| Demonstrations | Success | Val. position error | Val. gripper |
|---|---|---|---|
| pretrained | 0 of 5 | | |
| 5 | 8 of 10 | 7.3 mm | 94 % |
| 10 | 13 of 20 | 1.7 mm | 100 % |
| 20 | 18 of 20 | 2.5 mm | 99 % |
| 40 | 16 of 20 | 1.7 mm | 99 % |

(An earlier 40-demo set gave 17 of 20; 16 to 18 is the noise band.) Every failure is the same:
the gripper hovers or closes beside the block and never picks. Note that the validation error
does not rank the heads; that is what Assessment Question 2 is about. The 5-demo head
scored 8 of 10 (on those same ten spots the 10-demo head scored 7 and the 20-demo head 9), so
IN SIMULATION THE NUMBER OF DEMONSTRATIONS BARELY MATTERS BETWEEN 5 AND 40: the differences
are inside the trial-to-trial noise. Task 7 of the manual (head_5 against head_20) may
therefore show no clear difference. The manual does not promise one, but if the robot shows
the same, consider changing Task 7 to a comparison that does separate (pretrained against
fine-tuned on the same spots, or a block outside the pick area).
Times on the Mac: transformer 0.4 s per picture copy (about 25 s per episode), head training
85 s. PC 17 ran Octo at 0.2 s per step on 11-19, so expect about half.
(A GIF of eight simulated picks was in `sim_results/`, removed 2026-12-04.)

## 5. What the manual claims that hardware must confirm (edit after 12-04)
- Task 4: "one episode takes two to three minutes at 25%". Pure estimate.
- Task 5: "the whole run takes about ten minutes" for 20 episodes.
- Task 3: "after that the policy answers in about one second"; "about 40 seconds" model load.
- Task 2 sizes: pick area about 14 x 12 cm, square 8 cm, 10 cm apart, start 10 cm above the sheet.
- That 20 real demonstrations give a useful success rate at all. Simulation pictures are
  clean; the real camera is not. Fallbacks are in block 7 of the checklist.
- Appendix A: "about 20 seconds" per simulated episode, and the expected simulated success rates.
- The manual was NOT opened in Word (Word on the Mac did not answer AppleScript). Checked
  with lxml and python-docx only: 142 paragraphs, 7 tables, 6 pictures, all parts parse.

## 6. Known risks in the MATLAB code
- numpy conversions (`py.numpy.array(img)`, `double(out{'world_vector'})`) follow the 11-19
  prototype but are retyped. `test_lab6_offline` exercises all of them.
- MuJoCo offscreen rendering inside MATLAB's out-of-process Python on Windows: untested.
- `UR_FineTune` builds a `system()` command; it runs from inside the lab folder with relative
  names so the space in "2026 Thesis" should not matter.
- `s.cameraName = 'RealSense'` takes the first RGB match; PC 17 has two RealSense cameras.
- `lab6_setup_python` (standalone CPython 3.10.4, pinned packages from zip archives, weights
  from MathWorks) has never run. All four download links answer 200.
- `UR_RunPolicy` now asks for Enter before it opens a gripper that is still closed at the end.

## 7. Not done
- Paper feedback form (docx) for Lab 6. The Qualtrics import file exists
  (`feedback-forms/qualtrics/Qualtrics Import - Lab 6 Feedback.txt`, four objectives 1:1 with the manual).
- Smoke test and RUNBOOK still describe the Gemini Lab 6.
- The lab folder is still called `lab6-language-directed-pick` and the manual file
  "Lab 6 - Fine-Tuning a VLA Policy"; the title inside is "Fine-Tuning a
  Vision-Language-Action Policy for Pick and Place". Rename if Ryan wants.

## 8. Mac environment (not in git, not in Box)
`~/vla-octo-mac`: `venv` (Python 3.10, PC 17's pins plus mujoco, matplotlib), `vlapy/octo-base`
weights, `work/` with the scripts, `demos_final` (40 episodes) and the heads. About 2.4 GB of
disk was free at the end; `~/vla-octo-mac/assets` (59 MB) is unused and can be deleted.


## Update 2026-12-04: keyboard teleop is the primary recording route

- Decision (Ryan): students record their own demonstrations with `UR_TeleopDemos` on hardware
  and in simulation; `UR_RecordDemos` (scripted teacher) stays as the alternative, described at
  the end of Task 4.
- Manual rebuilt for this: Background (learning from demonstrations, Figure 3 redrawn),
  Table 1, safety warning, Part 3 / Task 4, troubleshooting, Q3, Appendix A Task 4 and the
  expected results. The Qualtrics items did not change.
- `lab6_setup_python` ran from scratch on the Mac (2.5 min, 2.9 GB) and the full Appendix A
  workflow passed on that install: 20 scripted demos, head_20 8/10, head_5 3/5, pretrained 0/2.
- UNVERIFIED in the manual: "20 careful keyboard demonstrations ... more than half of the
  trials" (Appendix A). Evidence is 10 scripted-keypress episodes (4/6). Nothing about teleop
  has run on the robot; key directions and timing are unknown there.

## Update 2026-12-04 (afternoon): end-to-end student run in MATLAB, and the repository layout

Run on the Mac (R2026b, simulated station, Python from `lab6_setup_python`), every task in manual
order, keys pressed by a scripted "student" (random X-first or Y-first order, in 30 percent of
the episodes a stop beside the block that is then corrected):

| Set | Trials at the Table A1 spots |
|---|---|
| pretrained | 0 of 3 |
| 20 keyboard episodes (+1 scripted episode left in by a test) | 9 of 10 |
| first 5 of them | 1 of 5 |
| 40 keyboard episodes (+1 scripted) | 7 of 10 |
| 21 keyboard episodes of which one was junk (wandering, block not moved) | 3 of 10 |
| 20 scripted episodes (`UR_RecordDemos`) | 4 of 5 |

- Readout pass: about 1.6 s per picture on the Mac CPU; a keyboard episode has about 19 pictures,
  so 20 episodes take about 10 minutes, plus 85 s of training.
- BUG FIXED: closing Figure 1 during a run stopped `UR_RunPolicy` with "Value must be a handle"
  in the middle of the loop. `UR_RunPolicy`, `UR_RecordDemos` and `UR_TeleopDemos` now treat a
  closed window like q (local function `show`).
- CHANGED, untested on the robot: `Lab6Rig.moveThrough` single-waypoint time (see checklist 6).
- Wording: scripted-teacher mentions in comments and messages now name `UR_TeleopDemos` first.
- Known and left: `runs/.../steps.csv` logs the commanded position of step 2 of a picture, not
  the Z-clamped one, so Z values below `s.grasp_z` can appear in the log.
- The manual was exported to PDF through Word and read page by page (17 pages): layout fine.
  Cosmetic: text slightly outside two boxes of Figure 1, crowded labels in Figure 5a.
- Repository reorganised: `labs/`, `feedback-forms/`, `.claude/notes/` only. Lab 6 folder is now
  `labs/lab6-vla-fine-tuning`, the manual `Lab 6 - Fine-Tuning a VLA Policy.docx`. The smoke
  test and its runbook were deleted at Ryan's request.

## Update 2026-12-04 (evening): the notes were pruned

At Ryan's request `.claude/notes/` now holds only what is needed to continue Lab 6: this file,
`lab6-hardware-checklist.md`, `lab6-octo-on-hardware-2026-11-19.md` (the PC 17 session with
zero-shot Octo: camera pose, measured box, server-script restart trap),
`lab6-camera-view-reference.png`, and `lab6-manual/` (the script and figures that build the
Lab 6 manual). All notes, logs and build scripts of Labs 1 to 5, the Gemini prototype and the
cross-lab sessions were deleted; they are in git history before the commit of this date.

To rebuild the Lab 6 manual (needs Python with lxml, and the Lab 5 Rev5 manual as style donor):

    cd .claude/notes/lab6-manual
    python build_lab6_rev1.py "../../../labs/lab5-vision-guided-pick/Lab 5 - Vision-Guided Pick and Place_Rev5.docx" figures "../../../labs/lab6-vla-fine-tuning/Lab 6 - Fine-Tuning a VLA Policy_Rev1.docx"

then copy the result over the unsuffixed `Lab 6 - Fine-Tuning a VLA Policy.docx`.

## Update 2026-12-04 (late): two rounds of simulated-student review of the manual

Six reviewers (agents) read the manual; changes are in `lab6-manual/build_lab6_rev1.py`.
Background cut from about 1600 to about 600 words; loss, validation and overfitting moved into
Task 5; demonstration rules and the key table moved into Part 3; Task 2 split into single
actions; Table 1 (file list) removed, so the tables are now 1 station values, 2 pretrained runs,
3 keys, 4 training numbers, 5 fine-tuning results, 6 ten trials, 7 five spots (the comments in
`lab6_settings.m` say Table 1 accordingly). No references to other labs remain (Ryan). The
scripted recorder is mentioned only in the last paragraph of Appendix A (Ryan).

Code change found by the review, `UR_TeleopDemos.m`: at the height limit the message "lowest
allowed height" almost never printed, because the measured Z is never exactly at the limit, and
every further press of s was saved as a step of a fraction of a millimeter. A clamped step
shorter than 2 mm is now refused with "The gripper is at the lowest (or highest) allowed
height. No step." Tested on the simulated station only. CHECK ON THE ROBOT in checklist block 6.

Open, for Ryan: reviewers estimate 150 to 200 minutes for the lab (20 demonstrations are 45 to
60 of them); the size of the white sheet is not stated (pick area plus square span about
28 cm); Figure 2 shows no square and no dots; who remounts the camera for Lab 6.

## Update 2026-12-04 (evening): typed task sentence, random simulated block

- Ryan: students TYPE the task sentence in the Command Window instead of editing the settings
  file, and the design must survive careless students. `lab6_ask_task.m` asks ONCE (first script
  that needs it, normally `UR_RunPolicy('pretrained')` in Task 3): rejects fewer than 3 words (a
  stray "yes"), echoes the sentence, wants y to keep it, stores it in `task_sentence.txt`
  (gitignored). After that nothing asks. The recorders reuse the sentence of the episodes already
  in the demo folder; `UR_FineTune` writes `heads/<name>_task.txt` and `UR_RunPolicy('<name>')`
  runs with it; heads from before this change have no such file and fall back to the typed
  sentence. `UR_RunPolicy(head, 'sentence')` overrides for one run and stores nothing.
  Batch runs: a first run needs the sentence and `y` before the typed yes.
- Ryan: on the simulated station `UR_RunPolicy` no longer asks for X and Y; the block goes to a
  random spot in the pick area. Table A1 is gone from the manual.
Both tested on the simulated station on the Mac only.

## Hardware session 2026-12-07, PC 17 (Ryan at the e-stop, batch motion allowed by Ryan this session)

Block 1: `git pull` (80559e2..51f70d8). 18 `.m` files (checklist said 16), 3 `.py`, 1 `.script`.
`pip install mujoco pillow` into vla-octo: mujoco 3.17.0 (+ glfw, pyopengl, websockets); pillow 12.3.0 was there.

Block 2 (batch, R2024b): `checkcode` 0 messages on all 18 files. `test_lab6_offline`: ALL OFFLINE
LAB 6 TESTS PASS in 48 s (Octo load 36 s, first pretrained answer 6.5 s). First run on Windows:
pyenv, the simulator's rendering and the policy call all work.

Camera: remounted Bridge-style, closer to the SimplerEnv pose than on 11-19 (which was steeper).
Matched against the SimplerEnv Bridge frames (`vla-octo\repo\data\bridge\bridge_real_eval_*.png`)
with a live overlay viewer (scratchpad, not in the repo); the black bench plays Bridge's wall.
Square crop kept (4:3 crop to copy Bridge's squash considered, not done). New
`lab6-camera-view-reference.png` and `figures/fig2_view.png` from this mount (manual not rebuilt yet).

Block 3: Lab 6 server script (with `resetTrajectoryParameters()`) compiles and plays Green.
The stop-mid-move restart trap is not tested yet.

Station values, found by batch tours with photos at every point (no student Task 2 walk-through):
- With this mount the 11-19 work area sat top-left, partly outside the crop. Moved the crop to
  `s.crop = [1 1 720 720]` and the work area toward -Y.
- `s.start_pose = [-4.83 -108.19 -103.29 -59.07 89.64 175.13]` (flange 0.330 -0.160 0.179),
  `s.grasp_z = 0.100` (11-19 value, not re-measured), `s.pick_area = [0.26 0.42 -0.25 -0.04]`
  (16 x 21 cm, larger than the manual's 14 x 12, Ryan), `s.target_xy = [0.34 0.06]` (on the +Y
  side; a square at -Y 0.32 is too close to the camera).
- `s.box_margin` 0.03 for this session (was 0.06).
- E-STOP: a grid-tour move from the start pose to (0.20, -0.30, 0.18) headed for the robot's base
  mount, and Ryan hit the e-stop. Single-waypoint moves are joint moves, so the path is not
  straight. Keep X >= 0.26 on the -Y side. With margin 0.06 the allowed box reached X 0.20, Y -0.31.
- The far -Y corner limits growth away from the robot: the UR3e reaches about 0.49 m.
These values live in the working copy of `lab6_settings.m` only; reset to NaN before committing.

Block 5, `UR_RunPolicy('pretrained')`, three runs (`runs/run_20261207_1438..1446`): first picture
8 s, then 0.21 s per picture (the manual says about one second). Not mirrored: +Y moves the gripper
image-left as in Bridge. The policy goes for the DRAWN SQUARE (dark outline), not the block: run 1
grabbed in the air at the square and stopped at the box edge; run 2 went to the square, then to the
block, closed on it and seemed to lift it, then drifted to X 0.45 and stopped at the box edge; run 3
went to the square (13 pictures, stopped).

Block 6, `UR_TeleopDemos`: works on the robot; Ryan says the keys are right. One episode is about
35 to 40 key presses and 80 to 100 s. UX trap: at "put the block ... press Enter" the arrow keys
are silently ignored. Ryan thought the robot was not responding and pressed Ctrl+C. Candidate
fix (ask Ryan): print "press Enter first" when another key arrives at that prompt.

Block 7, abbreviated (Ryan): `UR_FineTune('head_10')` on 10 keyboard episodes took 195 s in batch
(readout pass 100 s for 8 new episodes, 3000 steps 80 s). Final: train loss 0.009, val loss
1.86, position error 10.0 mm, gripper 70% (one validation episode, 15 windows: noisy). Earlier
`warmup` head (300 steps) proved the Windows `system()` call. `UR_RunPolicy('head_10')` about ten
runs (`runs/run_20261207_1520..1542`). Ryan: "looks like its pretty close". Six runs end near
the square (Y 0.03 to 0.08) after many closed-gripper steps; successes were not counted.
Ryan decided 10 demonstrations validate the lab: no 20-episode set, no 10-trial table today.

Not done: the stop-mid-move restart test of the server-script line, Task 7 (head_5),
`lab6_setup_python` from scratch, the manual rebuild (new Fig 2, times: about 0.2 s per
picture, 80 to 100 s per keyboard episode, about 3 min fine-tuning for 10 episodes).

Open for Ryan:
- Default `s.crop`: this mount needs left = 1 (file ships with 101).
- `s.box_margin` 0.06 lets the policy reach near the base mount on the -Y side (see the e-stop);
  0.03 was used today. Make it the default?
- The manual's pick area (14 x 12 cm) versus today's 16 x 21 cm; the square is now on the +Y side.
- Fig 2 now matches the mount but still shows no square and no dots; it could be retaken.
- Ryan's idea: continuous keyboard teleoperation, recording only while moving (Bridge-like,
  5 Hz). It is plausible with chained short moves and keeps the demo format; prototype in
  simulation if Ryan wants it.
- `UR_TeleopDemos`: say "press Enter first" when arrows arrive at the place-the-block prompt.

Defaults changed after the session (Ryan): `lab6_settings.m` `s.crop = [1 1 720 720]` (was 101;
the simulated-station crop stays 101) and `s.box_margin = 0.03` (was 0.06; the margin is not
stated in the manual). `make_lab6_figures.py` draws the Fig 2 crop at left = 1; fig2_view.png regenerated.

## For the next manual revision (Ryan, 2026-12-07)
1. Tighten the language: "demo"/"demonstration" ONLY for the human-recorded runs; "step" ONLY
   for one action within a demo. (Policy runs are "runs"/"trials", never demos; pictures are not steps.)
2. Give students a reference image from the Octo (Bridge) training set to compare against while
   mounting the camera (e.g. `vla-octo\repo\data\bridge\bridge_real_eval_1.png`, the SimplerEnv
   camera; check the licence before shipping it).
3. Give students the ghost-overlay camera tool used on 12-07 (three panels: live frame with crop,
   policy view with a Bridge frame ghosted over it, the Bridge frame; keys 1-4, g, [ ], s, q).
   Source: `.claude/notes/lab6-cam-match-bridge-prototype.m` (prototype, PC 17 paths); it must move into the lab folder, read
   `lab6_settings` (crop, camera name), and not depend on the vla-octo repo path.
Order (Ryan): continuous teleoperation first, then the manual.

## Continuous keyboard teleoperation, 2026-12-07 (afternoon, PC 17): `UR_TeleopLive.m`
Ryan's idea: hold a key to move, record only while moving, pause to plan. Built and tested on
the robot the same day. RESULT: 20 continuous demos -> head `live_20` (readout pass 4 min,
3000 steps 75 s; val position error 12.5 mm, gripper 93% on 58 windows). Six `UR_RunPolicy`
runs (`runs/run_20261207_1709..1716`): 5 of 6 put the block in or at the square (3 inside,
2 on the edge); run 4 closed at the block and opened over the square but the block ended mid-
sheet (dropped on the way). It picked at a different spot every run. Ryan: "worked like a charm".
CORRECTED: it opens at flange Z 0.097 to 0.134, i.e. 0 to 3.5 cm above grasp_z, close above
the square (an earlier note said 9 to 12 cm: that was the last row of the run, after the lift). head_10 (10 key-press demos) was "pretty close"; live_20 is clearly better.
(Not a controlled comparison: 10 vs 20 demos, different recorder.)

How it works: joint speeds via `sendSpeedJCommands` (MathWorks API, server command 3), the
Cartesian speed converted with `geometricJacobian` of `ur.RigidBodyTree` (tool keeps pointing
down), 4 cm/s (Shift 1 cm/s), every joint capped at 0.6 rad/s, each direction zeroed 0.45 s
before the allowed box edge. A step is recorded every s.step (2 cm) of travel and at every stop
(>= 5 mm); pictures every s.exec_steps steps, kept in memory and written after the demo. Same
ep_### format as UR_TeleopDemos, so UR_FineTune and UR_RunPolicy are unchanged. Stuck-key
guard: a key counts as held only while its auto-repeat keeps arriving (1.2 s).

What we learned on the way (every finding is on hardware):
1. speedJ does NOT follow the speed slider? At 100% a 0.1 rad/s command gave 5.7 deg/s; not
   checked at 25%. OPEN.
2. The MathWorks client pulses the server command register: `sharedRTDEInterface.sendSpeedJCommands`
   writes cmd 3, pauses ~0.1 s, writes cmd 0. The stock server ran each speedj in a thread with
   join, so it saw a new command only after the old one ended and often found cmd 0: stutter
   whose period equalled the command length (0.35, 0.06, 0.1 s tried).
3. A speedj in a thread stops the arm when the thread ends.
4. An idle sync() between 10 ms speedj slices drops the speed to near zero (a few mm/s).
5. Server hold must exceed MATLAB's longest gap between sends: 0.15 s stuttered, 0.25 s works.
6. MATLAB loop: two RTDE reads per pass (readJointConfiguration + readCartesianPose) made a pass
   ~0.24 s, so a picture pass (0.30 s) outran the hold: stutter every picture (~1.5 s). Fixed by
   one read per pass and the pose from `getTransform` on the same model.
7. Stopping from the KeyReleaseFcn callback (to cut coasting) interleaved with the main loop's
   sends: stop, move again, stop. Reverted. Coasting after release is about 1 cm at 4 cm/s.

Server script (`labs/lab6-vla-fine-tuning/URServerScript_Robotiq2F_PolyScopeX.script`, now the
Lab 6 copy in the repo, also on Ryan's USB as `..._Lab6.script`): programSpeedJ runs speedj
directly in 10 ms slices (no thread, no textmsg), sets output register 1 = 2 at once, and arms
`speedHold = 25`; the main loop keeps the last speed in 10 ms slices while cmd is 0 and the hold
lasts (no sync() between slices); any command other than 0 and 3 clears the hold. Movej,
waypoints and the gripper are unchanged. Compiled and played on PolyScope X; UR_RunPolicy and
UR_TeleopLive ran on it. `resetTrajectoryParameters()` before the loop is still there.

The lab-folder `UR_TeleopLive.m` is the cleaned prototype (settings, typed task sentence, typed
yes, demo folder s.demoFolder, refuses the simulated station, no diagnostics). The cleaned
version itself has NOT run yet; the prototype that ran is the same loop.

## Open items after 2026-12-07
- speedJ and the 25% slider: does the slider slow `UR_TeleopLive`? If not, 4 cm/s is the real
  speed for students; decide whether that is acceptable.
- Simulated station: `UR_TeleopLive` refuses it (Lab6Sim has no speed control). Appendix A keeps
  UR_TeleopDemos, or add a speed mode to lab6_sim.py.
- The stop/restart (`wayPointTimes`) test of the server script: still not done.
- Manual (on the Mac): continuous recording as the main route, key-press UR_TeleopDemos as the
  fallback; students load the Lab 6 server script into a Script node before the lab; Ryan's
  wording rules (demo/demonstration vs step); Bridge reference image; ghost-overlay camera tool
  (`.claude/notes/lab6-cam-match-bridge-prototype.m`); new Fig 2; measured times (pretrained
  ~0.2 s per picture after an 8 s first; key-press demo 80 to 100 s; fine-tuning 3 to 5.5 min).
- Pick area 16 x 21 cm and the square on the +Y side differ from the manual's 14 x 12 cm.
- `UR_TeleopDemos`: "press Enter first" message when arrows arrive at the place-the-block prompt.
- Accessible Qualtrics variant of the Lab 6 feedback form (old item).

Late 12-07, batch test harness (scratchpad: a stand-in `input` answering "yes" and a timer that
plays keys into figure 1): the lab-folder `UR_TeleopLive(1)` (held up, s, w; 5 steps, 4 pictures,
20 s) and `UR_TeleopDemos(1)` (4 taps; 4 steps, 3 pictures, 18 s) both ran on the robot with the
NEW server script; the two test episodes were deleted. A first attempt failed because the server
program was not playing; that also explains the earlier hang in waitForArrival.
Fix, `Lab6Rig.m` lines 80 and 156: `error()` was given vector format arguments ("Formatted
arguments must be scalar"), which hid the real messages (crop does not fit; move did not
complete). Now scalar arguments.
Wording for the manual pass: UR_TeleopDemos still says "episode" in its messages; UR_TeleopLive
says "demonstration" (Ryan's demo/step rule).
Decisions (Ryan, end of 12-07):
- Speed slider: 25% only for autonomous motion (UR_RunPolicy); recording demos at 100%. So the
  open question whether speedJ follows the slider no longer matters for UR_TeleopLive.
- The camera stays on the Lab 6 (Bridge-style) mount; Lab 5 is over.
- Restart test still open. Plan: a batch script sends a ~10 s, 5-waypoint blended
  followJointWaypoints move over the pick area; Ryan presses Stop mid-move, then Play; the script
  sends a second waypoint move. Pass = it moves; fail = pendant shows "'wayPointTimes' is not
  initialized to a value". Write the script on the Mac, run it at the next visit.

Restart test, 12-07 evening (scratchpad `restart_test.m`): Ryan pressed Stop mid-way through a
slow blended waypoint loop and then Play. The pendant showed NO error. The script waits 25 s after
detecting the stop before sending the second waypoint move; Ryan saw no motion after Play and
ended the run, so the second move was probably never sent. Result: no 'wayPointTimes' error at
restart, but a waypoint move after the restart is still unconfirmed (low priority; Ryan: "we done").
- RESTART TEST DONE (12-07, 17:40): slow 5-waypoint followJointWaypoints loop; Ryan paused and
  resumed (loop continues), then pressed Stop mid-move and Play: no pendant error, the arm stays
  where it stopped (the stopped program forgets the move). A new followJointWaypoints move then
  ran normally (62 mm, to (0.330, -0.160, 0.180)). PASS: `resetTrajectoryParameters()` before the
  main loop fixes the 11-19 "'wayPointTimes' is not initialized" trap. (A first automatic try
  was inconclusive: the script mistook a slow corner for the Stop and sent move 2 before Play.)

## Manual Rev2 (2026-12-07, Mac)

Built on Dr. Quintero's in-place edit of the Box Rev1 (his copy is kept in the lab folder's
ignored `archive/` as `..._Rev1_as_edited_by_DQ.docx`) and on his Rev1 comment list. Build:
`python3 .claude/notes/lab6-manual/build_lab6_rev2.py "labs/lab5-vision-guided-pick/Lab 5 - Vision-Guided Pick and Place_Rev5.docx" .claude/notes/lab6-manual/figures "labs/lab6-vla-fine-tuning/Lab 6 - Fine-Tuning a VLA Policy_Rev2.docx"`
(figures first: `~/vla-octo-mac/venv/bin/python make_lab6_figures.py figures ~/vla-octo-mac/work`).
The unsuffixed tracked manual is a copy of Rev2. Not yet committed, pushed or copied to Box.

What changed for students, and why (Ryan: remove work, no guessing, no text walls):
- The start pose is NOT supplied (Ryan, 12-07 evening: the robots stand in different parts of
  the room with different walls). It is measurement 1 of `UR_MeasureStation`; the manual gives
  example joint angles (-108, -103, -59, 90, 175; joint 1 by eye) as a way to get the tool
  pointing down. `UR_GoToStart` moves back to it after a typed yes (same `Lab6Rig.moveJoints`
  call that `UR_RunPolicy` makes).
- `UR_MeasureStation` (read-only) replaces the `UR_Where` runs: a map with the recommended
  layout, a live dot, a 1 cm circle at each recommended place; 5 Enter presses; plausibility
  CHECKs; prints the four lines to paste; then shows corners C and D to mark. The square is
  drawn AFTER the layout passes. Fallback in the manual if it fails: `UR_Where` by hand.
- `lab6_view` is live and lays `lab6_reference_view.png` (our station, 12-07) over the picture as
  a ghost. The Bridge frames are not shipped (the eval frames show an empty table).
- Spots 1 to 9 of the pick area (Figure 4a) replace "a new spot": tables are prefilled, and
  `UR_TeleopLive` / `UR_TeleopDemos` name the spot in the prompt (`mod(e-1, 9) + 1`).
- Wording rule applied everywhere, also in script messages: demonstration = human recording,
  step = one motion command, "training iteration" for the optimizer, run/trial = policy run.
- `lab6_ask_task` asks for yes/no; `UR_RunPolicy` and `UR_TeleopDemos` turn the simulated
  "no joint solution" error into a normal end of run / "No step" (the sim arm cannot reach the
  far corner of its own allowed box).
- Three "student" agents then traced the manual against the code (robot path, Appendix A path,
  novice read). Their findings are worked in. Their time estimate: 155 to 200 min at the robot.

No hardware session was possible before the first lab (12-08). What was done instead, on the
Mac, 12-07 evening: (a) `git diff` audit: in the scripts that move the robot (`UR_RunPolicy`,
`UR_TeleopLive`, `UR_TeleopDemos`, `Lab6Rig`, `lab6_execute`, server script) only printed text
changed, plus a try/catch that rethrows unless `rig.isSim`; (b) `UR_MeasureStation`, the live
branch of `lab6_view` and `UR_GoToStart` ran against a stand-in `Lab6Rig`/camera (tilt refusal,
5 measurements, C/D, ghost keys, nan guard); (c) a full simulated pass (`UR_Where`,
`UR_GoToStart`, `lab6_view`, pretrained runs, `UR_TeleopDemos` with played keys,
`UR_RecordDemos`, `UR_FineTune`, `UR_RunPolicy`); (d) checkcode 0 messages, offline test passes.

NOT verified on hardware (watch for these in the first lab):
1. `UR_GoToStart`: typed yes, joint move to the station's own start pose.
2. `lab6_view`: live loop rate with the real camera. The ghost is for the table edges and the
   robot base only (the manual says to ignore arm and gripper).
3. `UR_MeasureStation` with the program stopped and the pendant Move screen: 5 measurements,
   C/D circles, CHECK thresholds (start 30 to 200 mm above grasp_z, pick area >= 8 cm each way,
   square centre >= 7.5 cm from the pick area, Xmin >= 0.245, far corner <= 0.505 m).
4. `UR_TeleopLive`: the manual says s stops about 2 cm above grasp_z at 4 cm/s (the 0.45 s
   look-ahead) and Shift+s finishes to about 0.5 cm. Confirm, or change the look-ahead.
5. `UR_TeleopLive`: two motion keys at once. The manual now says one key at a time, because
   Windows auto-repeats only the last key and `is_held` drops a key after 1.2 s without repeat.
6. Spot number in the title of `UR_TeleopLive`; Backspace keeps the same number.
7. Whether the recommended layout (base-frame coordinates on the map) fits every station. The
   circles are recommendations; only the CHECK rules are enforced.

Open questions for Ryan / Dr. Quintero:
- Camera numbers: Figure 2 now says "about" 16 cm / 34 cm / 42 degrees and drops the aim point,
  because a reviewer could not reconcile "aimed 34 cm in front of the base" with the reference
  picture. The ghost is the criterion. A measured yaw would let the figure be exact again.
- Sheet size and where its near edge is (manual: "about 18 cm in front of the base centre", an
  estimate from the reference picture).
- The allowed box reaches 3 cm nearer to the base than the pick area (X = 0.23 with the
  recommended layout) and its far corner is beyond the reach of the arm; a policy step there
  ends with "No joint solution" and not with the box message. Left as is (12-07 hardware state).
- `lab6_setup_python` without admin rights on a student's Windows PC: stated in Appendix A,
  never tried outside PC 17 and the Mac.
- A station photo with the finished sheet would help Task 2; there is none yet.
- `lab6_check_settings` wants the square 5 cm outside the pick area; `UR_MeasureStation` 7.5 cm.
- Hardware-date comments remain in `UR_TeleopLive.m`, `Lab6Rig.m` and the server script.

Answers to Dr. Quintero's side questions (all in the manual now): Fig 3a dimensions are
recommended, the script shows them on the map and a 1 cm circle is the tolerance; the camera
cannot go on the opposite side (Octo's training views); s.grasp_z is per station (gripper
fingers); the setup downloads about 3 GB into `~/vla-octo` and needs no admin rights.

### Later on 12-07: stations may face any way (Ryan), no hardware session before the first lab

- Ryan: the workspace orientation will probably differ from robot to robot. So nothing in the
  manual or the scripts assumes that the sheet lies along base +X any more. Directions are
  "forward" (base toward sheet) and "left/right" as seen from behind the robot.
- New helper `lab6_station_turn(startXY)`: from the start position (which lies about 26 degrees
  right of forward) it picks the base axis that points forward (k = 0..3) and returns the 2 x 2
  quarter-turn matrix. Used by `UR_MeasureStation` (map drawn forward-up; recommended layout
  drawn as offsets from the measured start: square (+0.01, +0.22), A (-0.07, -0.09),
  B (+0.09, +0.12) as [forward left]; the "24.5 cm in front of the base" check is on the
  forward coordinate) and by `UR_TeleopLive` / `UR_TeleopDemos` (arrow keys = forward, back,
  left, right). At a +X station (PC 17, the simulator) the matrix is the identity, so the
  validated behaviour is unchanged; at other stations the key turn has never run on a robot.
  Mac test: all four orientations of a stand-in robot give the same map and plausible values.
- Limits: `s.pick_area` stays an axis-aligned rectangle in the base frame, so a sheet that is
  turned by something other than a multiple of 90 degrees gets a pick area that is turned
  against the sheet (works, looks odd). The camera must be on the right of the base as seen
  from behind the robot at every station (the ghost check enforces the view).
- Descent wording: Ryan saw the gripper reach a good lowest height with plain s on 12-07, so
  the manual now says "hold s until it stops; if the fingers are still above the block, Shift+s".
- `lab6_view`: the live loop is the same technique as the 12-07 prototype
  (`lab6-cam-match-bridge-prototype.m`, which ran on PC 17); the rewritten file itself has only
  run against a stand-in camera.


## After the first student session (2026-12-08), review on 2026-12-09

Student feedback (Ryan): "Be more specific on experimental setup for the camera" and "Better
cropping procedure/explanation". Review of Rev2 found real gaps behind both:
- Task 1 step 7 told students to match "the edges of the table and the robot base" to the ghost.
  The robot base is NOT in the reference picture (the arm enters from the top left), and table
  edges differ from station to station. They were also told to ignore the gripper. So there was
  no usable landmark.
- The reference picture was probably taken before the 12-07 start pose and layout were chosen
  (the mount was matched first, the work area was moved toward -Y afterwards), so its gripper is
  not at the start pose and it shows no square or pick-area dots.
- Figure 2 gives the SimplerEnv design numbers (16 cm, 34 cm, 42 degrees), not measurements of
  our mount; forward/back position and turn angle are missing. The start pose (0.33, -0.16) sits
  left of centre in the picture, which does not fit "27 degrees toward +Y" from Y = -0.16.
- Crop: the manual covers only "cut off at the right", by edit-save-rerun, and never shows a
  correct final view.
Done on the Mac (uncommitted): `lab6_view` slides the crop with the left/right arrow keys
(20 px, 5 with Shift), shows `s.crop = [...]` in the title and prints the line on exit. Tested
with a stand-in camera; checkcode clean.

Ryan's direction, 12-09 (supersedes "make the camera part exact"): do NOT make students line the
camera up precisely; fine-tuning on their own demonstrations absorbs small differences, and the
step should take a few minutes. The ghost is the OCTO reference image (the Bridge evaluation
table, `bridge_real_eval_1.png` of mathworks/robot-vla-simulink, originally SimplerEnv), as on
12-07: students roughly line their white sheet up with the ghost table; the gripper only "in
general". Wording such as "within the width of a finger" and "if the two pictures do not match"
was too tight and is gone. Figure 2 says "about 45 degrees", all numbers approximate.
Manual Rev3 (same build script, output name `_Rev3`): Camera Setup bullet loosened; Figure 3
keeps (a), (b) and gains (c) the Octo reference image and (d) the lined-up ghost
(`figures/fig3b_ghost.png`); Task 1 steps 6 to 9 = view, rough line-up (camera or sheet),
tighten and tape, q; the sheet is taped in Task 1 (the "18 cm" estimate is gone); Task 2 ends
with a crop step that says why a crop exists and uses the arrow keys.
Code: `lab6_view` lays `lab6_octo_view.png` (720 x 720) over the CROP panel, as the 12-07
prototype did; `lab6_reference_view.png` left the lab folder (the notes copy feeds Figure 3).
Tested with a stand-in camera only. The image is third-party: the attribution is in the
Figure 3 caption and in the help text of `lab6_view`.


Start pose by Freedrive (Ryan, 12-09): the manual no longer gives joint values for the start
pose, because the stations differ. Students Freedrive the arm to a start pose above the right
half of the sheet (30 to 35 cm from the base, fingertips about 9 cm up, fingers side by side as
seen from the camera), then hold the Smart Skill "Align Z to Nearest Axis" (Move > Smart Skills;
name from the PolyScope X handbook, Ryan called it "align to surface": confirm on the pendant)
so that the tool points straight down, then press Enter in the `UR_MeasureStation` map. The
script still refuses a tool that is more than 2 degrees off and now names the smart skill.
`lab6_station_turn` takes the base axis nearest to the start direction (the 26 degree offset is
gone), so any start pose within 45 degrees of straight ahead gives the right orientation.
Mac tests: four orientations with a stand-in robot, checkcode 0 messages, offline test passes.

Task 2 made simple (Ryan, 12-09, later the same day): "all we need is 2 things: camera in right
view and a drawn workspace (pick area plus square)". No recommended layout, no cm positions, no
map. `UR_MeasureStation` is now a plain Command Window script: it asks for seven places (start
pose, grasp height, four corners of the pick area, the square), reads the robot at each Enter
(`b` = back, `q` = stop), keeps the old plausibility CHECKs and prints the four lines. The
pick area is the rectangle inside the four corners; a CHECK refuses corners that are more than
2 cm away from a rectangle along base X and Y. Manual Task 2: Freedrive to a start pose inside
the yellow square of `lab6_view`, Align skill, then the seven places with dots, then draw the
square, `UR_GoToStart`, crop check. Figure 4a has no dimensions and is "an example"; Table 2
has no example column. Mac tests: four orientations with a stand-in robot and a stand-in
`input`, checkcode 0 messages in 22 files, offline test passes. Not run on hardware.

Demonstration places (Ryan, 12-09): `UR_TeleopLive` and `UR_TeleopDemos` no longer name a spot
for the block; students choose a new place in the pick area for every demonstration. The spots
1 to 9 of Figure 4a remain the test positions of Tables 3, 7 and 8 and an example of a good spread.

Test places free too (Ryan, 12-09): Tables 3, 7 and 8 have a column "Where the block was" in
place of numbered spots; Table 8 holds only the five trials of `head_5`, whose rate is compared
with the rate of Table 7. The circles of Figure 4a carry no numbers. The one insight to keep:
more, well varied demonstrations give a better success rate.
