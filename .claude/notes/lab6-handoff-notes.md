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
