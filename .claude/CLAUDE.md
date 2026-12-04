# UR e-series MATLAB + RTDE teaching labs - project handoff

You are picking up work that earlier Claude Code sessions did with Ryan: on his Mac
(2026-10-28), on lab PC COSE-SEC414-21 (2026-10-28 and 2026-11-04), then on lab PC
COSE-SEC414-17 (2026-11-04 afternoon, two USB-C ports, plugged into the robot). Read this
file fully, then read the three handoff notes files listed under "Current state", before
touching anything.

THE WORKING FOLDER IS the git clone `C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs`
(origin = the GitHub mirror below, branch main). It is the ONLY copy on the lab PC; the old
Box-layout `Labs` folder was retired on 2026-11-06. Sync flow agreed with Ryan that day:
push from the lab PC to GitHub; Ryan pulls on his Mac; Ryan rsyncs the working tree (minus
`.git`) into Box from the Mac. GitHub, this clone and Box share one folder layout.

Git on this PC: portable MinGit at `C:\Users\924414657\AppData\Local\Programs\MinGit\cmd` and
gh at `C:\Users\924414657\AppData\Local\Programs\gh\bin`, both on the user PATH (a shell
opened before 2026-11-06 needs the full paths). gh is logged in as ryantcullen over HTTPS and
is git's credential helper, so `git push` just works.

## What this is
Six teaching labs for a UR e-series cobot (UR3e in the lab) driven from MATLAB over RTDE,
for Ryan's SFSU MSME thesis and an ASEE 2026 paper. Students run the `.m` scripts from the
MATLAB desktop; the manuals are the `.docx` files in each lab folder. Public mirror:
https://github.com/sfsu-carelab/ur-matlab-rtde-labs

Folder layout (reorganised 2026-12-04). The repository holds only three things:
- `labs/lab1-teach-pendant-and-safety/` ... `labs/lab6-vla-fine-tuning/`: each lab is
  self-contained: the manual, the student files, and whatever accompanies them (Lab 5:
  `camera-setup/`, `offline_pictures/`). `labs/<lab>/instructor/` exists only where an
  instructor needs it (Labs 3 and 4: the p-file sources, key and solutions, mostly ignored).
- `feedback-forms/` (was `assessment/`): `paper-forms/` and `qualtrics/`.
- `.claude/`: everything of ours in one place: this file, `settings.json`, and
  `.claude/notes/`, OUR logs and notes, nothing a student or instructor needs. One folder per lab
  (`.claude/notes/lab3/` ... `.claude/notes/lab6/`) with the dated session folders (handoff notes, logs,
  the scripts that build the manuals and figures), and `.claude/notes/cross-lab/` for the sessions
  that covered several labs (2026-10-28, 2026-11-04).
Removed on 2026-12-04 at Ryan's request: `UR_HardwareSmokeTest.m` and its RUNBOOK (git history
has them). No smoke tests or other development tooling outside `.claude/notes/`.

Some material lives in the working tree on
the lab PC and in Box but is gitignored so it never reaches the public mirror: every
`archive/` folder, `*_Rev<n>.docx` and `.pdf` old manual revisions, the Lab 3 answer key
`UR_FK_Lab_KEY.m`, `test_all_models.m`, `run_self_tests.m`, the Lab 4 `check_waypoints.m` and its test, and the instructor solutions
docx inside any `instructor/` folder (for Lab 3: `labs/lab3-forward-kinematics/instructor/`),
the Quanser
`QArm Lab 11 - Visual Servoing/` folder inside lab6, `gemini_api_key.txt` and
`calibration_results.txt`. Ignored files do not travel through git: they were copied to Box
once by hand and only change if someone edits them. Never force-add them.

| Lab | Folder | Code | Status (2026-11-04) |
|---|---|---|---|
| 1 Teach pendant and safety | `labs/lab1-teach-pendant-and-safety` | none | taught before |
| 2 MATLAB + RTDE setup | `labs/lab2-matlab-rtde-setup` | snippet in the manual | connect/read verified on hardware 2026-10-28 |
| 3 Forward kinematics (PoE) | `labs/lab3-forward-kinematics` | `UR_FK_Lab.m` + helpers, `run_self_tests.p` (source, key and solutions in `instructor/`, ignored) | manual at Rev3 (2026-11-09, built on Dr. Quintero's Rev2): screw axes now use the ROBOT'S OWN joint directions, lengths named L1 to L6, Part 4 is jog-and-compare. Checked offline only (all 8 models vs UR DH model, and the 2026-11-06 robot measurements reproduce to 1.2 mm); NOT yet re-run on the robot or opened in Word. See test-logs/2026-11-09_lab3_rev3 |
| 4 Pick and place | `labs/lab4-pick-and-place` | `UR_PickPlace_Lab.m`, `check_waypoints.p` (source and test in `instructor/`, ignored; rebuild with `instructor/build_pfile.m`) | MATLAB half VERIFIED ON HARDWARE 2026-11-16 (PC 17, UR3e): Task 4 readout, eight waypoint checks PASS on real taught poses, full eleven-step run at a 100 percent slider picked and placed the cube, cycle time 30.4 s. Manual at Rev4 (2026-11-16): Ready position is a RULE (joint 5 = 90, joint 6 = 0, joints 2+3+4 = -270, joints 1 to 3 chosen to clear the group's walls), Move Here is in the 3D tab of the left sidebar, Robotiq screen under Application > URCaps, plus eight wording fixes from a three-persona simulated-student review and a check of every pendant name against the PolyScope X 10.12 handbook (all match). Rev3 (Dr. Quintero's feedback: Timer nodes, tic/toc, `moveEndTime` 3 s, Table 4 with X/Y/Z, server script in the lab folder). NOT verified: 25 and 50 percent runs, Part 2 on the pendant (node names, Variable tab, Gripper and Timer nodes). See test-logs/2026-11-16_lab4_hw |
| 5 Vision-guided pick | `labs/lab5-vision-guided-pick` | `lab5_settings.m` (the only student-edited file), `UR_VisionPick_Lab.m`, `UR_CalibrateCamera.m`, `UR_GoTo.m`, `measure_color.m` + helpers, `offline_pictures/` | REV4 CODE VERIFIED ON HARDWARE 2026-11-30 (PC 17, UR3e, camera remounted bird's-eye with the base at the top left): lint clean, offline tests pass, Appendix A saved-pictures path run on the desktop, calibration RMS 1.20 mm with robot-placed blocks, five batch picks 1.2 to 2.4 mm, `UR_VisionPick_Lab` picked and placed from the desktop in 33 s at 100 percent, `UR_GoTo` moves and its stopped-program message OK. Two code changes that day: the no-robot calibration no longer asks for typed positions (student fills s.XY from Table A2, pick script shows residuals) and a string(nan) crash in the results file fixed. Manual at Rev5 (2026-11-30 evening, Mac, on Box; Dr. Quintero edited it on Box that night, wording only, and HIS file is the current Rev5, so build any later revision on it): the seven changes of that session ("Freedrive" not "jog", white sheet + marker marks, Task 4 step 1, Appendix A Task 4, clear ur, timings, Figure 3a from the new camera view); the Task 4 touch stays on the X, Y, Z buttons, NOT Freedrive (see test-logs/2026-11-30_lab5_rev5). Slider stays at 25 percent for the whole lab (no other speeds in the manual). `UR_CalibrateCamera` now OPENS THE GRIPPER when it starts (new `open_gripper`, students no longer use the Robotiq screen). Rev5 code checked on PC 17 the same evening: lint clean, offline tests pass, the gripper opens at the start of `UR_CalibrateCamera` (a repeated open only prints the hint), and a move refused while the program is stopped does NOT fire on Play (see the Rev5 notes). Rev5 docx opened in Word via COM: tables, figures, equations and list restarts all as built. NOT verified: `UR_CalibrateCamera` typed-go prompts on the robot, block 6 failure cases, URSim (block 7). |
| 6 Fine-tuning a VLA policy | `labs/lab6-vla-fine-tuning` | `lab6_settings.m` (the only student-edited file), `UR_RunPolicy.m`, `UR_TeleopDemos.m` (primary demo recorder, keyboard), `UR_RecordDemos.m` (scripted backup), `UR_FineTune.m`, `UR_Where.m`, `lab6_view.m`, `test_lab6_offline.m`, `lab6_setup_python.m` + helpers, and the Python side `lab6_policy.py`, `lab6_finetune.py`, `lab6_sim.py` | REBUILT 2026-12-03 on the Mac (Ryan: hand students the Octo policy and have them fine-tune it for one pick and place). Students run the pretrained policy, let the robot record demonstrations by itself with a scripted teacher, fine-tune ONLY the action head on cached transformer readouts (minutes on CPU), and measure the success rate. Appendix A is a MuJoCo simulated station behind `s.useSim = true`. Manual Rev1 written. LINT CLEAN AND THE WHOLE WORKFLOW RAN IN MATLAB R2026b ON THE SIMULATED STATION ON THE MAC (12-03 evening: offline test passes, record, fine-tune, 5 of 6 fine-tuned runs place the block). NOTHING HAS BEEN ON THE ROBOT OR ON WINDOWS: the robot and camera half of `Lab6Rig.m` has never run. Next: `test-logs/2026-12-03_lab6_rev1/HARDWARE-CHECKLIST.md`. The Gemini code moved to `test-logs/2026-11-16_lab6_vla/gemini_lab6_code`; `UR_HardwareSmokeTest.m` and the RUNBOOK still refer to it (not yet updated). History: test-logs/2026-11-19_lab6_octo (zero-shot Octo on hardware), 2026-11-16_lab6_vla (Gemini) |

Hardware check of Lab 3: `.claude/notes/lab3/UR_FK_Lab3_Verify.m`.

## Current state and next steps
Read, in order:
1. `.claude/notes/cross-lab/2026-10-28_183517/HANDOFF-NOTES.md`
   (CobotName fix, readCartesianPose is the MODEL's FK not the pendant TCP, gripper stubs in
   the stock URServerScript, speed slider vs EndTime timeout).
2. `.claude/notes/cross-lab/2026-11-04_session/HANDOFF-NOTES.md`
   (camera decision and the USB 2 cable finding, what is still open).
3. `.claude/notes/cross-lab/2026-11-04_PC17_session/HANDOFF-NOTES.md`
   (PC 17: network OK, smoke test layout fix, folder consolidation, webcam package install
   state, Lab 5 progress).
4. `.claude/notes/lab3/2026-11-06_lab3_session/HANDOFF-NOTES.md`
   (Lab 3 verified on hardware at 6 poses, robot TCP read from port 30002, ROOM GEOMETRY
   AND KEEP-OUT BOX after an e-stop, simulated-student review of the manual, proposed
   fixes).
5. `.claude/notes/lab3/2026-11-09_lab3_rev3/HANDOFF-NOTES.md`
   (Mac session: Dr. Quintero's review, Lab 3 Rev3, convention switch, p-file, what is
   still unverified).
6. `.claude/notes/lab4/2026-11-13_lab4_rev2/HANDOFF-NOTES.md`
   (Mac session: Lab 4 manual Rev2, script comment changes, simulated run, open items).
7. `.claude/notes/lab4/2026-11-16_lab4_hw/HANDOFF-NOTES.md`
   (PC 17: Lab 4 MATLAB half run on the robot, measured waypoints, Ready rule, Rev4 docx
   patched in place without Python, what is still unverified on the pendant).
8. `.claude/notes/lab6/2026-11-16_lab6_vla/HANDOFF-NOTES.md`,
   `pi0_feasibility.md` and `vla_matlab_in_loop_plan.md` (PC 17: Gemini live from MATLAB,
   key-file crash, 429 limit, camera moved since 11-04, VLM calibration script, Lab 6
   tabled; Mac: MATLAB-in-the-loop SmolVLA plan, Ryan's requirement that MATLAB stays in
   the control loop and Python is for training and serving only).
9. `.claude/notes/lab6/2026-11-19_lab6_octo/HANDOFF-NOTES.md`
   (PC 17: the MathWorks File Exchange VLA item is Octo/RT-1-X through pyenv; its Python
   environment was built at `C:\Users\924414657\vla-octo` and Octo runs from R2024b with no
   Simulink; `UR_VLA_Octo_Prototype.m` closed-loop script; ten hardware runs with Ryan in the
   afternoon, the camera-placement finding, the measured box, the server-script restart
   trap; section 23 is the day summary and the next-steps list).

10. `.claude/notes/lab5/2026-11-25_lab5_rev3/HANDOFF-NOTES.md`
   (Mac: Lab 5 manual Rev3, the simulated-hardware and simulated-student audits, the
   gripper-open line added to the pick script, what must still be linted and run on a lab PC).

11. `.claude/notes/lab5/2026-11-30_lab5_rev4/HANDOFF-NOTES.md`
   (Mac: Lab 5 Rev4 after Dr. Quintero's review, the settings file, go moves, offline
   pictures and URSim option; `HARDWARE-CHECKLIST.md` there is the next thing to run).

Ryan's working order, agreed 2026-11-04: make Lab 5 work end to end on hardware, THEN update
its manual; make Lab 6 work, THEN update its docs. No manual edits before the code runs.
Do one step at a time and report; do not fan out into side edits (other labs,
manuals) without asking first.

12. `.claude/notes/lab5/2026-11-30_lab5_rev4_hw/HANDOFF-NOTES.md`
   (PC 17, afternoon: checklist blocks 2 to 5 done, Rev4 code verified on the robot from batch
   with Ryan at the e-stop, two code changes, the Rev5 manual change list, what is still open).

13. `.claude/notes/lab5/2026-11-30_lab5_rev5/HANDOFF-NOTES.md`
   (Mac: Lab 5 Rev5 built from the hardware notes and put on Box; the Freedrive decision).

14. `.claude/notes/lab6/2026-12-03_lab6_rev1/HANDOFF-NOTES.md`
   (Mac: Lab 6 rebuilt as head-only fine-tuning of Octo, the simulated station, simulation
   results, everything that is unverified; `HARDWARE-CHECKLIST.md` there is the next thing to run).

NEXT (written 2026-11-30 night, after the PC checks of Rev5): the open Lab 5 items are block 6
failure cases, block 7 URSim, `UR_CalibrateCamera`'s typed-go prompts on the robot, a
student-style calibration by hand touches (expect 2 to 4 mm RMS). Then Lab 6.

Next PC checklist, before anything else:
- Static IP on the robot NIC (IT sets it; robot 192.168.1.10, PC 192.168.1.11 on PC 21,
  192.168.1.20 on PC 17). Check `ping` and TCP 30004. The code and runbook now say
  192.168.1.10; the manuals may still say 192.168.0.20 (doc fix for later).
- UR support package installed (Add-Ons, no admin). CobotName must be `universalUR3e`.
- "MATLAB Support Package for USB Webcams" installed (Add-Ons, no admin) BY THE ACCOUNT THAT
  OWNS `C:\ProgramData\MATLAB\SupportPackages\R2024b\appdata\*.json` (on PC 17 that is the
  account that installed the UR package on 2026-11-03). From any other account the installer
  lays the files down but cannot update those read-only registry files, so the package stays
  invisible to MATLAB and to the Add-On Manager (found 2026-11-04 on PC 17, see the PC17
  notes). Session-only workaround: `addpath(<...>\toolbox\matlab\webcam\supportpackages)`.
- Camera on a USB 3 cable/port: `webcamlist` shows "...435i RGB", `snapshot` returns a frame.
  On a USB 2 cable the camera enumerates, lists modes, and never delivers a frame (both in
  MATLAB and in Windows' own capture path). That was the 2026-11-04 blocker.
- Gemini key as the only line of `labs/lab6-vla-fine-tuning/gemini_api_key.txt`, then
  `test_vlm_offline` Part 2 from batch.
- Pendant: `URServerScript_Robotiq2F_PolyScopeX.script` (gripper calls enabled, PolyScope X
  names rq_close_and_wait / rq_open_and_wait) loaded and playing. The plain
  `URServerScript_Robotiq2F.script` uses PolyScope 5 names and does not compile on PolyScope X.
  Speed slider at 100 percent, or at least 50, and left alone during timed moves.

## Hard rules
1. **You move the robot from a batch command only when Ryan has said so in the current
   session** (rule relaxed by Ryan on 2026-11-30: he is at the e-stop, the slider is at 25
   percent and the safety planes are set). Announce what the next batch script will move
   before you run it, one motion script at a time, and never from a background command.
   Without that go-ahead, scripts that move the robot (`UR_PickPlace_Lab`, `UR_VisionPick_Lab`, and in Lab 6
   `UR_RunPolicy`, `UR_TeleopDemos`, `UR_RecordDemos`) are run by Ryan from
   the MATLAB desktop with the e-stop in hand. Lint (`checkcode`), the offline tests
   (`test_vision_offline`, `test_lab6_offline`), `UR_FK_Lab_KEY`, camera captures and robot
   reads are always fine in batch. `input()` does not work in batch mode. This relaxation is for Ryan's own
   verification sessions; the student scripts keep every prompt and confirmation.
   Note: a batch MATLAB that opens the camera while the desktop MATLAB holds it will hang;
   only one process can own the camera.
2. **Do not remove the safety scaffolding** in the student scripts: NaN placeholders that
   stop the script until filled, the typed "yes" confirmation, EndTime-parameterized moves,
   `xy_in_calibrated_area` in Lab 6. If a check gets in the way, ask Ryan.
3. **Keep the MathWorks API as the labs use it**: `urRTDEClient(ip, 'CobotName', 'universalUR3e')`,
   `readJointConfiguration`, `readCartesianPose` (1x6 `[thetaz thetay thetax x y z]`, ZYX
   Euler radians and metres, computed from the MODEL at the live joint angles, not the
   pendant TCP), `sendJointConfigurationAndWait(ur, q_rad, EndTime=t)`,
   `sendCartesianPoseAndWait(ur, pose, EndTime=t)`, `actuateGripper(ur, 'grip'|'release')`.
   No force read exists. Do not introduce ROS, Python-RTDE, or URScript sockets;
   `executeURScriptCommand` halts the URServerScript and breaks RTDE motion.
4. **Edit student-facing code conservatively and only after asking.** Fixes found on hardware
   go in as the smallest change that works, with a one-line comment saying what was observed,
   and the same note in the handoff file. No silent fallbacks or workarounds in student code:
   if a lab needs a package, the lab requires it openly.
5. **Never put the Gemini API key in any file other than `labs/lab6-vla-fine-tuning/gemini_api_key.txt`**,
   and never upload that file anywhere (it is in the mirror's `.gitignore`).
   `setenv('GEMINI_API_KEY', ...)` in MATLAB is the alternative.
6. No em dashes in any text you write for the manuals or questionnaires (Ryan's rule).
7. Git: never add a Co-Authored-By line. Commit as ryantcullen (already in `.git/config`).
   PC 17 has MinGit and gh on the user PATH (see top of this file); other lab PCs may not,
   in which case install the same way (user folder, no admin) rather than staging zips.

## Facts you need
- Robot: UR3e, PolyScope X, RTDE enabled, `URServerScript` loaded as a Script Code node and
  PLAYING (green) before MATLAB can command it (Lab 2 manual). The stock script's gripper
  functions are stubs; use `labs/lab2-matlab-rtde-setup/URServerScript_Robotiq2F_PolyScopeX.script`
  (the non-PolyScopeX file, now in `.claude/notes/cross-lab/`, keeps the PolyScope 5 names and fails to compile on this robot).
  Internet (campus wired NIC or Wi-Fi) and the robot link must be up at the same time for Lab 6.
- Lab 3 conventions (CHANGED 2026-11-09, Rev3): the PoE screw axes point the way the robot
  itself counts positive (joints 1 and 5 about +z, joints 2, 3, 4, 6 about -y), so
  `theta_hw = theta_screw + theta_home` with `theta_home = [0 -90 0 -90 0 0]` and NO sign
  flip; `jointSignConvention.m` is gone. `hw2screw`/`screw2hw` apply the offset. Link lengths
  are `L1`..`L6` (fields of `ur_link_lengths(model)`; UR calls them d1 a2 a3 d4 d5 d6).
  Students get `run_self_tests.p`; edit `instructor/run_self_tests.m` and rebuild with
  `instructor/build_pfile.m`. Handoff notes dated before 2026-11-09 use the old convention
  (+y / -z axes, sign vector [1 -1 -1 -1 -1 -1], names d1 a2 ...). Verified on hardware
  2026-10-28: the model base frame is the robot base frame and the orientation matches ZYX Euler.
- Lab 5 since Rev4: students edit ONLY `lab5_settings.m`; `UR_CalibrateCamera` can move the
  robot, but only on a typed `go`.
- Lab 5: fixed imaging pose (with a fixed bird's-eye camera, any pose that keeps the arm out
  of view), affine pixel-to-base calibration from four TCP-touched points (`fit_pixel_to_base`,
  RMS under 3 mm excellent, over 5 mm redo), HSV detection with a hue wrap for red, pick via
  `sendCartesianPoseAndWait` using a taught reference pose with only X and Y replaced.
  `capture_realsense.m` now uses the USB Webcams support package (`webcam`, RGB sensor as a
  UVC camera, pinned to 1280x720). The RealSense SDK wrapper is no longer used.
- Lab 6: `gemini_generate.m` is a plain `webwrite` to
  `https://generativelanguage.googleapis.com/v1beta/models/<model>:generateContent` with the
  `x-goog-api-key` header; default model `gemini-robotics-er-2-preview`. Points come back as
  `[y, x]` normalized 0-1000; `vlm_point` converts to pixels. VERIFIED 2026-11-16: the model
  answers generateContent and accepts both `thinkingBudget` and `thinkingLevel`. On 404, the
  model id changed; check https://ai.google.dev/gemini-api/docs/models. Keys are now 53
  characters starting `AQ.`; the key file MUST be one line (a second line or a blank line
  crashes MATLAB inside webwrite, no catchable error). Free tier returns HTTP 429 after
  about ten calls in a minute. No model fine-tuning exists or is needed; the calibration
  (now `UR_CalibrateCamera_VLM` inside Lab 6) is what turns pixels into base X,Y.
- VLA with actions (Octo) on PC 17, 2026-11-19: `C:\Users\924414657\vla-octo\win64\python\python.exe`
  is a standalone CPython 3.10.4 with TF 2.15, JAX 0.4.23 (CPU), flax, octo (pinned
  commit) and the MathWorks `vlapy` wrapper plus `octo-base` weights in
  `C:\Users\924414657\vla-octo\vlapy`. Built exactly as `installPythonEnv.m` of
  github.com/mathworks/robot-vla-simulink does, plus `tensorflow-metadata==1.14.0`
  (protobuf 3.20.3) or `import octo` fails. From MATLAB:
  `pyenv(Version=<that exe>, ExecutionMode="OutOfProcess")`, insert `vlapy` into
  `py.sys.path`, `py.importlib.import_module("octoModel")`,
  `m = py.octoModel.OctoInference()`, `a = m.step(py.numpy.array(img), task)`;
  `a{2}{'world_vector'}` (m), `a{2}{'rot_axangle'}` (rad), `a{2}{'gripper'}` (+1 open,
  -1 close). Load about 6 s, first two steps 7 s (JAX compile), then 0.2 s. The folder is
  2.9 GB, not in git, not in Box; the notes have the rebuild recipe. Two MATLAB processes
  can each start their own Python; the camera rule (one owner) still applies. An
  OutOfProcess Python keeps the modules it first imported until `terminate(pyenv)`; the
  prototype starts a fresh one every run. `octoChunk.py` (whole 4-step chunk, optional
  wrist image, n-sample averaging, raw gripper) lives next to `octoModel.py` with a copy in
  the 2026-11-19 test-logs folder. The vlapy wrapper seeds JAX with 0 on every new object:
  pass `init_rng=i` to get different samples.
- Octo hardware facts (2026-11-19): the policy only tracks the object from a Bridge-style
  camera (robot's right shoulder, 16 cm to -Y of the base, 34 cm above the table, pitched
  42 deg down, aimed 34 cm in front of the base; the mount is in place). The square crop in
  the prototype is tied to that pose; re-pick it on a fresh frame if the camera moves. The
  server script must see command 0 after a program restart before any waypoint command
  (a run cut short leaves the register at 6: "'wayPointTimes' is not initialized"); the
  recovery is in the notes, section 21, and the one-line permanent fix is pending.
- MATLAB on these PCs: R2024b Update 5 at `C:\Program Files\MATLAB\R2024b\bin`. Batch:
  `matlab -batch "cd('<folder>'); test_vlm_offline"`. Every batch log starts with a harmless
  Quanser QUARC `startup.m` error block. Python: the `python` on PATH is the Microsoft Store
  stub, but PC 17 has Anaconda 3 (Python 3.12.7) at `C:\ProgramData\anaconda3\python.exe`
  (lxml present, no python-docx or pypdf; `pip install --target <folder> <pkg>` works
  without admin). Found 2026-11-16. The docx manuals can also be patched without Python:
  unzip, replace text runs in `word/document.xml`, rezip with forward-slash entry names
  (scripts in `.claude/notes/lab4/2026-11-16_lab4_hw/`), then open in Word via COM to verify.

## Evidence and handoff
Everything for one lab goes in `.claude/notes/lab<N>/<date>_<what>/`; a session that covers several
labs goes in `.claude/notes/cross-lab/<date>_<what>/`. You add
`HANDOFF-NOTES.md` (what was run, what passed, every error verbatim, every code change with
file, line and why, the Lab 5 numbers, Lab 6 instructions tried and what the model returned,
open questions) and `lab5_values.txt`. Changed `.m` files stay in place in their lab folders.
At the end of a session: commit and `git push origin main` from the clone, then remind Ryan
to pull on his Mac and rsync the working tree into Box. Never commit the ignored material
listed under "What this is".
