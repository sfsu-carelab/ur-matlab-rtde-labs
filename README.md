# UR MATLAB RTDE Labs

A six-lab, hands-on laboratory curriculum for teaching industrial robot operation, safety,
kinematics, vision-guided automation and learned robot policies to undergraduate engineering
students, using Universal Robots e-Series cobots controlled from MATLAB over RTDE.

Developed at San Francisco State University (School of Engineering). The materials work
with **any UR e-Series arm** (UR3e, UR5e, UR7e, UR10e, UR12e, UR16e, and the UR20/UR30
share the same kinematic structure); the worked examples show UR3e numbers.

## The labs

| Lab | Folder | Students learn to |
|-----|--------|-------------------|
| 1 Teach Pendant and Safety | `labs/lab1-teach-pendant-and-safety` | Identify the hardware, power the arm on and off, configure payload/TCP, safety planes and limits, use Freedrive, recover from an e-stop and a protective stop |
| 2 MATLAB + RTDE Setup | `labs/lab2-matlab-rtde-setup` | Network a PC to the robot, install the URCap and server script, connect from MATLAB with `urRTDEClient`, command a first motion |
| 3 Forward Kinematics | `labs/lab3-forward-kinematics` | Derive screw axes and the home pose from the robot's geometry (Product of Exponentials), verify against built-in self-tests and the physical robot |
| 4 Pick and Place | `labs/lab4-pick-and-place` | Record waypoints, program the task on the Teach Pendant and again from MATLAB, compare the two workflows |
| 5 Vision-Guided Pick and Place | `labs/lab5-vision-guided-pick` | Bring up an Intel RealSense camera in MATLAB, detect colored blocks by HSV, calibrate a pixel-to-robot mapping, and pick objects wherever they lie |
| 6 Fine-Tuning a Vision-Language-Action Policy | `labs/lab6-vla-fine-tuning` | Run a pretrained VLA policy (Octo) in closed loop from MATLAB, record demonstrations by keyboard teleoperation, fine-tune the policy on them, and measure its success rate |

The labs build on each other in order. All six have been run on a UR3e with a Robotiq 2F-85
gripper.

The code is written so that an unfilled template fails safely: Lab 3's self-tests check
every joint of the student's derivation, and the motion scripts refuse to move the robot
until all waypoints or station values are entered.

## Repository map

Every lab folder is self-contained: the student manual (`Lab N - <title>.docx`) and every
file a student needs to run the lab (Labs 3 and 4 also hold an `instructor/` folder, see the notes). Files marked *edit* are the ones students fill in.

```
labs/
  lab1-teach-pendant-and-safety/
    Lab 1 - Teach Pendant Intro and Safety.docx     manual (no code in this lab)

  lab2-matlab-rtde-setup/
    Lab 2 - MATLAB and RTDE Installation Setup.docx manual
    URServerScript_Robotiq2F_PolyScopeX.script      server script for the pendant (PolyScope X,
                                                    working Robotiq 2F open and close)

  lab3-forward-kinematics/
    Lab 3 - Forward Kinematics.docx                 manual
    UR_FK_Lab.m                                     edit: screw axes and home matrix M
    fk_space.m                                      space-frame Product of Exponentials FK
    ur_link_lengths.m                               link lengths L1 to L6 per UR model
    hw2screw.m, screw2hw.m                          pendant angles <-> screw-model angles
    run_self_tests.p                                checks the student's derivation joint by joint
    instructor/                                     answer key, solutions, self-test source (not for students)

  lab4-pick-and-place/
    Lab 4 - Pick and Place.docx                     manual
    UR_PickPlace_Lab.m                              edit: robot IP, model and six waypoints
    check_waypoints.p                               pre-motion check of the entered waypoints
    instructor/                                     waypoint-check source and its test (not for students)
    URServerScript_Robotiq2F_PolyScopeX.script      server script (same as Lab 2)

  lab5-vision-guided-pick/
    Lab 5 - Vision-Guided Pick and Place.docx       manual
    lab5_settings.m                                 edit: the only file students change
    measure_color.m                                 click the block and table to read HSV colors
    UR_CalibrateCamera.m                            guided pixel-to-base calibration
    UR_GoTo.m                                       move to a stored pose
    UR_VisionPick_Lab.m                             the vision-guided pick and place
    capture_realsense.m, lab5_picture.m             one picture from the camera or from a file
    detect_block.m                                  HSV block detection
    fit_pixel_to_base.m, pixel_to_base.m            affine pixel-to-robot map: fit and apply
    move_to_joints.m                                joint move confirmed by reading the robot
    test_vision_offline.m                           self-test, no robot or camera needed
    offline_pictures/                               saved pictures for working without a camera
    URServerScript_Robotiq2F_PolyScopeX.script      server script (same as Lab 2)
    URServerScript_URSim_NoGripper.script           server script for the URSim simulator
    camera-setup/
      RealSense Set Up With MATLAB.docx             camera setup guide
      mount-cad/                                    printable camera mount parts (STEP)

  lab6-vla-fine-tuning/
    Lab 6 - Fine-Tuning a VLA Policy.docx           manual
    lab6_settings.m                                 edit: the only file students change
    lab6_setup_python.m                             one-time Python install (run once per PC and user)
    test_lab6_offline.m                             self-test, no robot or camera needed
    lab6_view.m, lab6_octo_view.png                 live camera view against the Octo reference image
    UR_GoToStart.m, UR_Where.m, UR_MeasureStation.m move to the start pose; read and record station values
    UR_RunPolicy.m                                  run the policy in closed loop on the robot
    UR_TeleopLive.m                                 record demonstrations, continuous keyboard driving
    UR_TeleopDemos.m                                record demonstrations, one key press per step
    UR_RecordDemos.m                                scripted demonstrations (simulated station only)
    UR_FineTune.m                                   fine-tune the action head on the demonstrations
    Lab6Rig.m                                       robot and camera (real or simulated) behind one interface
    lab6_*.m (other)                                helpers: allowed box, step execution, settings check,
                                                    task sentence, policy and Python loading, scripted teacher
    lab6_policy.py, lab6_finetune.py, lab6_sim.py   Python run by MATLAB: the policy, the training
                                                    program and the simulated station
    URServerScript_Robotiq2F_PolyScopeX.script      Lab 6 server script (adds a trajectory reset and
                                                    joint-speed commands for UR_TeleopLive)
```

Notes:

- The Lab 6 server script differs from the one in Labs 2, 4 and 5. Load the copy from the
  Lab 6 folder before Lab 6.
- Labs 3 and 4 each have an `instructor/` folder that is not for students. Lab 3: the answer
  key `UR_FK_Lab_KEY.m`, the worked solutions (`Lab 3 - Instructor Solutions.docx`), the
  self-test source `run_self_tests.m` and `test_all_models.m`, which cross-checks the solution
  against UR's own DH model for every arm. Lab 4: the waypoint-check source
  `check_waypoints.m`, its offline test, and `make_lab4_figure1.m`, which draws Figure 1 of
  the manual.
- Students get `run_self_tests.p` and `check_waypoints.p` as MATLAB P-code because the sources
  contain the solutions. After changing a source, run the `build_pfile.m` in the same
  `instructor/` folder to rebuild the P-file. When handing a lab folder to students, leave
  the `instructor/` folder out.
- The camera mount CAD covers the mount parts only; robot and gripper models come from UR
  and Robotiq.
- Lab 6 creates `demos*/`, `heads/` and `runs/` folders in its lab folder while students work
  (recorded demonstrations, fine-tuned heads, run logs). They are ignored by git.

## Requirements

- Universal Robots e-Series arm running PolyScope X, with Teach Pendant
- Windows 10/11 PC with MATLAB (R2024b or newer recommended)
- [Robotics System Toolbox](https://www.mathworks.com/products/robotics.html) and the
  [Robotics System Toolbox Support Package for Universal Robots UR Series Manipulators](https://www.mathworks.com/hardware-support/universal-robots.html)
- Ethernet cable (direct connection, static IPs; Lab 2 walks through it)
- Robotiq 2F-85 gripper (Labs 1, 4, 5, 6; other grippers work with minor changes, see the code comments)
- Labs 5 and 6: Intel RealSense D435i on a USB 3 port and the MATLAB Support Package for USB
  Webcams; Lab 5 also needs the Image Processing Toolbox and a few colored blocks
- Lab 6: about 3 GB of disk space and an internet connection for the one-time Python install
  (`lab6_setup_python`, no administrator rights, no graphics card needed)

## Getting started

1. Clone or download this repository.
2. Print or distribute the Lab 1 manual and start there.
3. Lab 2 connects the PC to the robot; every later lab assumes that setup.
4. Lab 5: install the MATLAB Support Package for USB Webcams (Part 1 of the manual shows how),
   and run `test_vision_offline` in MATLAB (no robot or camera needed) to confirm the vision
   toolchain before class.
5. Lab 6: run `lab6_setup_python` once per PC and user, then `test_lab6_offline` (no robot or
   camera needed). It must end with `ALL OFFLINE LAB 6 TESTS PASS`.

## Working without a robot

- **Lab 5:** Appendix A of the manual uses the pictures in `offline_pictures/` and, optionally,
  the URSim simulator.
- **Lab 6:** Appendix A of the manual runs the whole lab on a simulated station. Set
  `s.useSim = true` in `lab6_settings.m`; every script then uses a simulated UR3e, gripper,
  table and camera. This needs MATLAB and the Python install only, no toolboxes. It is
  written for Windows, Linux and macOS; the full walk-through has been run on macOS.

## License

Copyright (c) 2026 Ryan Cullen.

Everything in this repository (code, lab manuals and other course materials) is released
under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/)
(CC BY 4.0, full text in `LICENSE`): reuse and adapt freely with attribution.

## Acknowledgments

Developed by Ryan Cullen (SFSU) as part of an M.S. thesis on robot hardware education.
Thanks to the MathWorks and Universal Robots communities for the toolboxes and
documentation this curriculum builds on. Lab 6 uses the Octo policy
([octo-models.github.io](https://octo-models.github.io)) and the installation steps of the
MathWorks example "Vision-Language-Action (VLA) Models in Simulink".
