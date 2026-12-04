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

The labs build on each other in order. Status: Labs 1 to 5 have been run on a UR3e. Lab 6 is
new (December 2026): its code runs end to end on the simulated station that ships with it, and
its hardware validation is in progress.

The code is written so that an unfilled template fails safely: Lab 3's self-tests check
every joint of the student's derivation, and the motion scripts refuse to move the robot
until all waypoints or station values are entered.

## Repository layout

```
labs/
  lab1-teach-pendant-and-safety/
  lab2-matlab-rtde-setup/
  lab3-forward-kinematics/
  lab4-pick-and-place/
  lab5-vision-guided-pick/
  lab6-vla-fine-tuning/
feedback-forms/
  paper-forms/        printable per-lab feedback questionnaires + end-of-series survey
  qualtrics/          the same instruments as Qualtrics import files (Advanced Format .txt);
                      the accessible/ variants use no matrix questions (WCAG friendly);
                      Lab 6 has no accessible variant yet
.claude/              development notes for the lab in progress, not needed to teach the labs
```

Every lab folder is self-contained: the student manual (`Lab N - <title>.docx`) and every
file a student needs to run the lab. Labs 3 and 4 also have an `instructor/` folder with the
script that rebuilds their `.p` file.

Two lab folders hold more:

- `labs/lab5-vision-guided-pick/camera-setup/`: the RealSense + MATLAB setup guide and
  printable camera mount CAD (mount parts only; robot and gripper models come from UR and
  Robotiq). `offline_pictures/` lets students do the vision part without a camera.
- `labs/lab6-vla-fine-tuning/`: besides the MATLAB files, three Python files that MATLAB runs
  (the policy, the training program and a simulated station).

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
  written for Windows, Linux and macOS, and has been run on macOS so far.

## For instructors

- Answer keys, solution documents and the sources of the `.p` files are deliberately not
  included in this public repository; contact the author for them.
- The feedback forms were designed for course-improvement data collection. If you collect
  data for research, obtain your institution's IRB approval first.
- Lab 5 reads the RealSense color sensor as an ordinary USB camera (MATLAB Support Package
  for USB Webcams); the Intel RealSense SDK is not needed. Run `capture_realsense` once on
  your lab PC with the camera attached before class.
- Lab 6 uses a different camera position from Lab 5 (beside the robot base, looking across
  the table). The manual's "Before You Start" section describes it.

## License

Code (MATLAB and Python files) is released under the MIT License (see `LICENSE`). Lab manuals,
questionnaires, and other course materials are released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse and adapt freely with
attribution.

## Acknowledgments

Developed by Ryan Cullen (SFSU) as part of an M.S. thesis on robot hardware education.
Thanks to the MathWorks and Universal Robots communities for the toolboxes and
documentation this curriculum builds on. Lab 6 uses the Octo policy
([octo-models.github.io](https://octo-models.github.io)) and the installation steps of the
MathWorks example "Vision-Language-Action (VLA) Models in Simulink".
