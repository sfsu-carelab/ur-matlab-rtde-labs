# UR e-series MATLAB + RTDE teaching labs - project handoff

You are picking up work that earlier Claude Code sessions did with Ryan, on his Mac and on
lab PC COSE-SEC414-17 (PC 17, the one plugged into the robot). Read this file fully, then
`.claude/notes/lab6-handoff-notes.md` and `.claude/notes/lab6-hardware-checklist.md`, before
touching anything.

## Where things are
- On PC 17 the working folder is the git clone
  `C:\Users\924414657\2026 Thesis\ur-matlab-rtde-labs` (origin = the GitHub mirror below,
  branch main). It is the only copy on the lab PC.
- Sync flow: push from the lab PC to GitHub; Ryan pulls on his Mac; the Mac copies the working
  tree (minus `.git`) into Box. GitHub, the clones and Box share one folder layout.
- Git on PC 17: portable MinGit at `C:\Users\924414657\AppData\Local\Programs\MinGit\cmd` and
  gh at `C:\Users\924414657\AppData\Local\Programs\gh\bin`, both on the user PATH. gh is
  logged in as ryantcullen over HTTPS and is git's credential helper, so `git push` just works.
- Public mirror: https://github.com/sfsu-carelab/ur-matlab-rtde-labs

## What this is
Six teaching labs for a UR e-series cobot (UR3e in the lab) driven from MATLAB over RTDE,
for Ryan's SFSU MSME thesis and an ASEE 2026 paper. Students run the `.m` scripts from the
MATLAB desktop; the manuals are the `.docx` files in each lab folder.

The repository holds only three things (reorganised 2026-12-04, Ryan's decision):
- `labs/lab1-teach-pendant-and-safety/` ... `labs/lab6-vla-fine-tuning/`: each lab is
  self-contained: the manual, the student files, and whatever accompanies them (Lab 5:
  `camera-setup/`, `offline_pictures/`). Labs 3 and 4 have an `instructor/` folder on our
  machines and in Box only (`build_pfile.m`, the p-file sources, answer key, solutions): all
  of it is gitignored, so the public repository has no instructor folders (Ryan, 2026-12-04).
- `feedback-forms/`: `paper-forms/` and `qualtrics/` (per-lab questionnaires and the
  end-of-series survey).
- `.claude/`: this file, `settings.json`, and `.claude/notes/`, which holds ONLY what is needed
  to continue development. Today that is Lab 6. No smoke tests, build scripts of finished
  labs, logs or other development tooling belong in the repository; when a lab is finished,
  its notes are deleted (git history keeps them).

Some material lives in the working tree on the lab PC and in Box but is gitignored, so it
never reaches the public mirror: every `archive/` folder, `*_Rev<n>.docx` and `.pdf` manual
revisions, the Lab 3 answer key `UR_FK_Lab_KEY.m`, `test_all_models.m`, `run_self_tests.m`,
the Lab 4 `check_waypoints.m` and its test, both `build_pfile.m`, the instructor solutions docx, any `QArm*/`
folder, `gemini_api_key.txt` and `calibration_results.txt`. Ignored files do not travel
through git. Never force-add them.

Manual naming: the clone tracks the unsuffixed `Lab N - <title>.docx`; Box carries only the
`_RevN` copy (ignored in git). After Dr. Quintero edits a manual on Box, HIS file is the
current revision: build any later revision on it.

| Lab | Folder | Student code | Status |
|---|---|---|---|
| 1 Teach pendant and safety | `labs/lab1-teach-pendant-and-safety` | none | done |
| 2 MATLAB + RTDE setup | `labs/lab2-matlab-rtde-setup` | snippet in the manual, server script | done, verified on hardware |
| 3 Forward kinematics (PoE) | `labs/lab3-forward-kinematics` | `UR_FK_Lab.m` + helpers, `run_self_tests.p` | done, verified on hardware |
| 4 Pick and place | `labs/lab4-pick-and-place` | `UR_PickPlace_Lab.m`, `check_waypoints.p` | done, MATLAB half verified on hardware |
| 5 Vision-guided pick | `labs/lab5-vision-guided-pick` | `lab5_settings.m` (the only student-edited file), `UR_VisionPick_Lab.m`, `UR_CalibrateCamera.m`, `UR_GoTo.m`, `measure_color.m` + helpers | done, verified on hardware (manual Rev5) |
| 6 Fine-tuning a VLA policy | `labs/lab6-vla-fine-tuning` | `lab6_settings.m` (the only student-edited file), `UR_GoToStart.m`, `UR_MeasureStation.m`, `UR_RunPolicy.m`, `UR_TeleopLive.m`, `UR_TeleopDemos.m`, `UR_RecordDemos.m`, `UR_FineTune.m`, `UR_Where.m`, `lab6_view.m` (+ `lab6_octo_view.png`, the ghost), `lab6_station_turn.m`, `test_lab6_offline.m`, `lab6_setup_python.m` + helpers, and `lab6_policy.py`, `lab6_finetune.py`, `lab6_sim.py` | IN PROGRESS, see below |

Labs 1 to 5 are finished. Do not change them unless Ryan asks.

## Current state: Lab 6
Students run the pretrained Octo policy, record demonstrations THEMSELVES by keyboard
teleoperation (`UR_TeleopDemos`, on hardware and in simulation; the scripted `UR_RecordDemos`
runs on the SIMULATED station only, Ryan's decision 2026-12-04: it refuses with
`s.useSim = false`, and the manual sends students without usable keyboard demonstrations to Appendix A),
fine-tune ONLY the action head on cached transformer readouts, and measure the success rate.
Appendix A is a simulated station behind `s.useSim = true`. Manual Rev1 is written for this.

VERIFIED ON HARDWARE, 2026-12-07 (PC 17, Windows): offline test, pretrained runs, key-press
demos, fine-tuning on Windows, and the fine-tuned policy picking and placing. Ryan's verdict:
the lab works. Best result: 20 demos recorded with the NEW continuous recorder
`UR_TeleopLive` (hold a key to move, record only while moving) gave 5 of 6 successful runs.

Decisions (Ryan, 12-07): continuous recording (`UR_TeleopLive`) becomes the main route; the
key-press `UR_TeleopDemos` stays in the folder as the fallback. Students load the Lab 6 server
script (it now holds joint speeds for `UR_TeleopLive`, see the notes) into a Script node on the
pendant before the lab. Defaults: `s.crop = [1 1 720 720]`, `s.box_margin = 0.03`.

Manual Rev3 (2026-12-09, after the first student session: looser camera line-up against the
Octo reference image, crop moved with arrow keys in `lab6_view`) follows Rev2. Manual Rev2 was written on the Mac on 2026-12-07 (after Dr. Quintero's Rev1 comments), with
three script changes that have NOT run on the robot yet: `UR_GoToStart`, `UR_MeasureStation`
(it also records the start pose, which each station measures itself) and the live `lab6_view`
with the ghost. Next step: the hardware checks listed in
`lab6-handoff-notes.md`, section "Manual Rev2 (2026-12-07, Mac)".

Notes that stay with Lab 6 (all in `.claude/notes/`):
- `lab6-handoff-notes.md`: design, simulation results, every unverified claim in the manual.
- `lab6-hardware-checklist.md`: the hardware session, block by block.
- `lab6-octo-on-hardware-2026-11-19.md`: the earlier PC 17 session with zero-shot Octo (camera
  pose, measured box, server-script restart trap; section 23 is its summary).
- `lab6-camera-view-reference.png`: what the camera must see.
- `lab6-manual/`: `build_lab6_rev2.py` + `dx.py` build the manual from the Lab 5 Rev5 docx as
  style donor (command at the end of `lab6-handoff-notes.md`); `make_lab6_figures.py` and
  `figures/` are its figures.

The Lab 6 feedback form exists in all three versions (paper, Qualtrics, accessible Qualtrics);
its four "I can" items match the four objectives of the manual.

## PC checklist, before a hardware session
- Static IP on the robot NIC (robot 192.168.1.10, PC 17 192.168.1.20). Check `ping` and TCP 30004.
- UR support package installed (Add-Ons, no admin). CobotName must be `universalUR3e`.
- "MATLAB Support Package for USB Webcams" installed BY THE ACCOUNT THAT OWNS
  `C:\ProgramData\MATLAB\SupportPackages\R2024b\appdata\*.json` (on PC 17 the account that
  installed the UR package). From any other account the package stays invisible to MATLAB.
  Session-only workaround: `addpath(<...>\toolbox\matlab\webcam\supportpackages)`.
- Camera on a USB 3 cable and port: `webcamlist` shows "...435i RGB", `snapshot` returns a
  frame. On a USB 2 cable the camera enumerates and never delivers a frame.
- Pendant: the lab's `URServerScript_Robotiq2F_PolyScopeX.script` loaded as a Script Code
  node and playing (Green). Lab 6 has its own copy with one added line.

## Hard rules
1. **You move the robot from a batch command only when Ryan has said so in the current
   session** (he is at the e-stop, the slider is at 25 percent, the safety planes are set).
   Announce what the next batch script will move before you run it, one motion script at a
   time, and never from a background command. Without that go-ahead, scripts that move the
   robot (`UR_PickPlace_Lab`, `UR_VisionPick_Lab`, `UR_GoTo`, `UR_CalibrateCamera`, and in
   Lab 6 `UR_RunPolicy`, `UR_TeleopDemos`, `UR_RecordDemos`) are run by Ryan from the MATLAB
   desktop with the e-stop in hand. Lint (`checkcode`), the offline tests
   (`test_vision_offline`, `test_lab6_offline`), camera captures and robot reads are always
   fine in batch. `input()` does not work in batch mode. A batch MATLAB that opens the camera
   while the desktop MATLAB holds it will hang: only one process can own the camera.
2. **Do not remove the safety scaffolding** in the student scripts: NaN placeholders that
   stop a script until filled, the typed "yes" confirmation, EndTime-parameterized moves, the
   allowed box and Z floor in Lab 6. If a check gets in the way, ask Ryan.
3. **Keep the MathWorks API as the labs use it**: `urRTDEClient(ip, 'CobotName', 'universalUR3e')`,
   `readJointConfiguration`, `readCartesianPose` (1x6 `[thetaz thetay thetax x y z]`, ZYX
   Euler radians and metres, computed from the MODEL at the live joint angles, not the
   pendant TCP), `sendJointConfigurationAndWait(ur, q_rad, EndTime=t)`,
   `sendCartesianPoseAndWait(ur, pose, EndTime=t)`, `followJointWaypoints`,
   `actuateGripper(ur, 'grip'|'release')`. Do not introduce ROS, Python-RTDE, or URScript
   sockets; `executeURScriptCommand` halts the URServerScript and breaks RTDE motion.
   MATLAB stays in the control loop; Python is only for the policy, training and the simulator.
4. **Edit student-facing code conservatively and only after asking.** Fixes found on hardware
   go in as the smallest change that works, with a one-line comment saying what was observed,
   and the same note in the handoff file. No silent fallbacks in student code.
5. **Make it work, then write about it.** No manual edits before the code runs. Do one step
   at a time and report; do not fan out into other labs or documents without asking first.
6. **Student documents contain only what students need**: no history, no "tested" or
   "verified", no equipment they do not use. 3 to 5 learning objectives that match the
   survey's "I can" items, terms defined inline, no glossary, no em dashes. Moving the arm by
   hand is "Freedrive", never "jog".
7. **The Gemini API key** (from the retired Lab 6 prototype) may exist only in a gitignored
   `gemini_api_key.txt`. Never copy it anywhere else and never upload it.
8. Git: never add a Co-Authored-By line. Commit as ryantcullen (already in `.git/config`).

## Facts you need
- Robot: UR3e, PolyScope X, RTDE enabled. The server script must be PLAYING (Green) before
  MATLAB can command it, and the Teach Pendant can move the robot only while it is stopped.
  The stock MathWorks script's gripper functions are stubs; the labs ship the working one.
- The speed slider stretches a move but not the wait inside a send command, so arrival is
  confirmed by reading the robot. Students keep the slider at 25 percent in Lab 5 and for the
  autonomous policy runs of Lab 6; recording demonstrations in Lab 6 is at 100 percent (Ryan,
  2026-12-07).
- The camera stays on the Lab 6 mount: Lab 5 is over (Ryan, 2026-12-07).
- Lab 3 conventions: the PoE screw axes point the way the robot itself counts positive
  (joints 1 and 5 about +z, joints 2, 3, 4, 6 about -y), so `theta_hw = theta_screw + theta_home`
  with `theta_home = [0 -90 0 -90 0 0]` and no sign flip. Link lengths are `L1`..`L6`. Students
  get `run_self_tests.p`; edit `instructor/run_self_tests.m` and rebuild with `build_pfile.m`.
- Lab 5: bird's-eye camera, affine pixel-to-base calibration from four touched points (RMS
  under 3 mm excellent, over 5 mm redo), HSV detection, pick via a taught reference pose with
  only X and Y replaced. The camera is read as a USB webcam, pinned to 1280x720.
- Lab 6 camera: a DIFFERENT mount from Lab 5: at the robot's right shoulder, 16 cm to -Y of
  the base, 34 cm above the table, pitched 42 degrees down, aimed 34 cm in front of the base.
  On 12-07 Ryan matched it to the SimplerEnv Bridge frames
  (`vla-octo\repo\data\bridge\bridge_real_eval_*.png`) with a live ghost overlay; the black
  bench plays Bridge's wall. `lab6-camera-view-reference.png` is that view.
  The policy only works from the camera position its demonstrations were recorded from.
- Lab 6 Python on PC 17: `C:\Users\924414657\vla-octo\win64\python\python.exe`, a standalone
  CPython 3.10.4 with TF 2.15, JAX 0.4.23 (CPU), flax, Octo and the `octo-base` weights in
  `vla-octo\vlapy`. It still lacks `mujoco` and `pillow` (checklist block 1).
  `lab6_setup_python` builds the same thing from scratch (2.9 GB, not in git, not in Box).
  From MATLAB it is started with `pyenv(Version=..., ExecutionMode="OutOfProcess")`. An
  OutOfProcess Python keeps the modules it first imported until `terminate(pyenv)`.
- Lab 6 server script: after a program was stopped in the middle of a blended move, the next
  waypoint command failed with "'wayPointTimes' is not initialized". The Lab 6 copy of the
  script adds `resetTrajectoryParameters()` for this (restart test passed on 12-07).
  Since 12-07 it also runs speedJ in 10 ms slices in the main loop with a 0.25 s hold, for
  `UR_TeleopLive`; the MathWorks client pulses the command register for only ~0.1 s per send.
- Lab 6 camera mount and station values used on 12-07 (Bridge-matched view): start pose
  `[-4.83 -108.19 -103.29 -59.07 89.64 175.13]`, grasp_z 0.100, pick area
  `[0.26 0.42 -0.25 -0.04]`, square `[0.34 0.06]`. Keep X >= 0.26 on the -Y side: a move to
  (0.20, -0.30) headed for the base mount (e-stop).
- MATLAB on PC 17: R2024b Update 5 at `C:\Program Files\MATLAB\R2024b\bin`. Batch:
  `matlab -batch "cd('<folder>'); test_lab6_offline"`. Every batch log starts with a harmless
  Quanser QUARC `startup.m` error block. The `python` on PATH is the Microsoft Store stub;
  Anaconda 3 (Python 3.12.7, with lxml) is at `C:\ProgramData\anaconda3\python.exe`.
- MATLAB on the Mac: R2026b, base MATLAB only. A background batch run must use `-nodisplay`
  and `< /dev/null`, or it opens figure windows on Ryan's screen and can hang.

## Evidence and handoff
Keep notes only for the lab that is in progress, in `.claude/notes/`, with the lab number in
the file name. Append to `lab6-handoff-notes.md`: what was run, what passed, every error
verbatim, every code change with file, line and why, and open questions. Changed `.m` files
stay in place in their lab folders. At the end of a session: commit and `git push origin main`
from the clone, then remind Ryan to pull on his Mac and sync Box. Never commit the ignored
material listed under "What this is".
