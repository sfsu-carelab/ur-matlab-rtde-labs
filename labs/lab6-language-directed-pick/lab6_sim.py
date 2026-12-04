"""
lab6_sim.py - a small simulated UR3e station for Lab 6 (Appendix A).

It stands in for the two pieces of hardware the lab needs, the robot and the camera, so
that every MATLAB script of the lab can run on a PC with no robot attached:

    sim = Lab6Sim()
    img = sim.snapshot()            # 720 x 1280 x 3 uint8, like the RealSense RGB stream
    pose = sim.read_pose()          # [thetaz thetay thetax x y z], like readCartesianPose
    sim.move_through(P)             # N x 3 flange positions (m), tool orientation kept
    sim.grip("grip")                # or "release"

The arm is kinematic: a move puts the arm at the solved joint angles, there are no dynamics
and no collisions. A closing gripper picks the cube up when the cube is between the
fingers, and an opening gripper drops it on the table. That is enough to record
demonstrations, fine-tune the policy and watch it run closed loop.

The scene is drawn with MuJoCo (pip install mujoco) from simple shapes; the base frame, the
link lengths, the table height and the camera pose are those of the lab station.
"""
import math

import mujoco
import numpy as np

# ---- station geometry (base frame, metres) -------------------------------------------
Z_TABLE = -0.0651          # open fingertips touch the table at flange Z = 0.0849
TIP_OPEN = 0.150           # flange to fingertip, gripper open
TIP_CLOSED = 0.1613        # the 2F-85 fingertips reach 11 mm lower when closed
HALF_OPEN = 0.0425         # half of the 85 mm stroke
CUBE = 0.040               # cube edge
CAM_POS = (0.00, -0.32, Z_TABLE + 0.36)     # at the robot's right shoulder, 36 cm above the table
CAM_AIM = (0.39, -0.20, Z_TABLE)           # the point on the table the camera looks at
CAM_FOVY = 42.0            # D435i RGB, 1280 x 720
COLORS = {
    "red": (0.85, 0.10, 0.08), "green": (0.10, 0.60, 0.20), "blue": (0.10, 0.25, 0.80),
    "yellow": (0.95, 0.80, 0.10), "orange": (0.95, 0.45, 0.05), "teal": (0.05, 0.60, 0.60),
}
START_JOINTS_DEG = (4.63, -109.08, -101.88, -59.64, 89.74, 184.59)


def _quat_rpy(roll, pitch, yaw):
    """URDF rpy (fixed axes x, y, z) as a MuJoCo quaternion (w x y z)."""
    cr, sr = math.cos(roll / 2), math.sin(roll / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    return (cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy,
            cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy)


def _q(roll, pitch, yaw):
    return "%.9f %.9f %.9f %.9f" % _quat_rpy(roll, pitch, yaw)


def _camera_xyaxes():
    f = np.array(CAM_AIM, float) - np.array(CAM_POS, float); f /= np.linalg.norm(f)
    right = np.cross(f, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, f)
    return "%.6f %.6f %.6f %.6f %.6f %.6f" % (*right, *up)


def _xml(cube_color, target_xy, distractor_color):
    grey, blue, black = "0.72 0.74 0.76 1", "0.45 0.72 0.90 1", "0.08 0.08 0.09 1"
    hp = math.pi / 2
    r, g, b = COLORS[cube_color]
    distractor = ""
    if distractor_color:
        dr, dg, db = COLORS[distractor_color]
        distractor = f"""
    <body name="cube2" mocap="true" pos="0.45 0.05 {Z_TABLE + CUBE / 2}">
      <geom type="box" size="{CUBE / 2} {CUBE / 2} {CUBE / 2}" rgba="{dr} {dg} {db} 1"/>
    </body>"""
    tx, ty = target_xy
    return f"""
<mujoco model="lab6_ur3e_station">
  <compiler angle="radian"/>
  <visual>
    <global offwidth="1280" offheight="720"/>
    <headlight ambient="0.45 0.45 0.45" diffuse="0.55 0.55 0.55" specular="0.1 0.1 0.1"/>
    <quality shadowsize="8192"/>
  </visual>
  <default>
    <geom contype="0" conaffinity="0"/>
    <joint limited="false"/>
  </default>
  <worldbody>
    <light pos="0.3 -0.1 1.2" dir="0 0 -1" diffuse="0.5 0.5 0.5" castshadow="false"/>
    <geom name="bench" type="box" pos="0.3 0 {Z_TABLE - 0.011}" size="1.2 1.2 0.01" rgba="0.06 0.06 0.07 1"/>
    <geom name="sheet" type="box" pos="0.42 -0.16 {Z_TABLE - 0.0005}" size="0.34 0.42 0.0005" rgba="0.93 0.93 0.91 1"/>
    <geom name="target" type="box" pos="{tx} {ty} {Z_TABLE + 0.0003}" size="0.04 0.04 0.0003" rgba="0.15 0.15 0.15 1"/>
    <geom name="target_in" type="box" pos="{tx} {ty} {Z_TABLE + 0.0006}" size="0.034 0.034 0.0003" rgba="0.93 0.93 0.91 1"/>
    <geom name="plate" type="box" pos="0 0 {Z_TABLE / 2}" size="0.09 0.09 {-Z_TABLE / 2}" rgba="0.55 0.56 0.58 1"/>
    <camera name="shoulder" pos="{CAM_POS[0]} {CAM_POS[1]} {CAM_POS[2]}" xyaxes="{_camera_xyaxes()}" fovy="{CAM_FOVY}"/>
    <geom type="cylinder" fromto="0 0 0 0 0 0.085" size="0.045" rgba="{grey}"/>
    <body name="shoulder" pos="0 0 0.15185">
      <joint name="j1" axis="0 0 1"/>
      <geom type="cylinder" fromto="0 0 -0.07 0 0 0.045" size="0.045" rgba="{grey}"/>
      <geom type="cylinder" fromto="0 0 0.045 0 0 0.053" size="0.043" rgba="{blue}"/>
      <body name="upper_arm" quat="{_q(hp, 0, 0)}">
        <joint name="j2" axis="0 0 1"/>
        <geom type="cylinder" fromto="0 0 0.03 0 0 0.165" size="0.045" rgba="{grey}"/>
        <geom type="cylinder" fromto="0 0 0.165 0 0 0.173" size="0.043" rgba="{blue}"/>
        <geom type="cylinder" fromto="0 0 0.12 -0.24355 0 0.12" size="0.032" rgba="{grey}"/>
        <geom type="cylinder" fromto="-0.24355 0 0.075 -0.24355 0 0.165" size="0.04" rgba="{grey}"/>
        <geom type="cylinder" fromto="-0.24355 0 0.165 -0.24355 0 0.173" size="0.038" rgba="{blue}"/>
        <body name="forearm" pos="-0.24355 0 0">
          <joint name="j3" axis="0 0 1"/>
          <geom type="cylinder" fromto="0 0 -0.02 0 0 0.075" size="0.034" rgba="{grey}"/>
          <geom type="cylinder" fromto="0 0 -0.028 0 0 -0.02" size="0.032" rgba="{blue}"/>
          <geom type="cylinder" fromto="0 0 0.027 -0.2132 0 0.027" size="0.026" rgba="{grey}"/>
          <geom type="cylinder" fromto="-0.2132 0 -0.01 -0.2132 0 0.07" size="0.032" rgba="{grey}"/>
          <geom type="cylinder" fromto="-0.2132 0 -0.018 -0.2132 0 -0.01" size="0.030" rgba="{blue}"/>
          <body name="wrist_1" pos="-0.2132 0 0.13105">
            <joint name="j4" axis="0 0 1"/>
            <geom type="cylinder" fromto="0 0 -0.065 0 0 0.04" size="0.032" rgba="{grey}"/>
            <geom type="cylinder" fromto="0 0 0.04 0 0 0.047" size="0.030" rgba="{blue}"/>
            <body name="wrist_2" pos="0 -0.08535 0" quat="{_q(hp, 0, 0)}">
              <joint name="j5" axis="0 0 1"/>
              <geom type="cylinder" fromto="0 0 -0.045 0 0 0.04" size="0.032" rgba="{grey}"/>
              <geom type="cylinder" fromto="0 0 0.04 0 0 0.047" size="0.030" rgba="{blue}"/>
              <body name="wrist_3" pos="0 0.0921 0" quat="{_q(hp, math.pi, math.pi)}">
                <joint name="j6" axis="0 0 1"/>
                <site name="flange" pos="0 0 0" size="0.004"/>
                <geom type="cylinder" fromto="0 0 -0.045 0 0 0" size="0.032" rgba="{grey}"/>
                <geom type="cylinder" fromto="0 0 0 0 0 0.014" size="0.0375" rgba="{black}"/>
                <geom type="cylinder" fromto="0 0 0.014 0 0 0.060" size="0.036" rgba="{black}"/>
                <geom type="box" pos="0 0 0.078" size="0.045 0.020 0.018" rgba="{black}"/>
                <body name="finger_l" pos="0 0 0">
                  <joint name="f1" type="slide" axis="1 0 0"/>
                  <joint name="f1z" type="slide" axis="0 0 1"/>
                  <geom type="box" pos="{HALF_OPEN + 0.007} 0 0.121" size="0.007 0.011 0.029" rgba="{black}"/>
                </body>
                <body name="finger_r" pos="0 0 0">
                  <joint name="f2" type="slide" axis="1 0 0"/>
                  <joint name="f2z" type="slide" axis="0 0 1"/>
                  <geom type="box" pos="{-HALF_OPEN - 0.007} 0 0.121" size="0.007 0.011 0.029" rgba="{black}"/>
                </body>
              </body>
            </body>
          </body>
        </body>
      </body>
    </body>
    <body name="cube" mocap="true" pos="0.40 -0.10 {Z_TABLE + CUBE / 2}">
      <geom type="box" size="{CUBE / 2} {CUBE / 2} {CUBE / 2}" rgba="{r} {g} {b} 1"/>
    </body>{distractor}
  </worldbody>
</mujoco>
"""


def _rotm_to_eul_zyx(R):
    """Same convention as MATLAB rotm2eul(R, 'ZYX'): returns [thetaz thetay thetax]."""
    sy = math.hypot(R[0, 0], R[1, 0])
    if sy > 1e-9:
        return np.array([math.atan2(R[1, 0], R[0, 0]), math.atan2(-R[2, 0], sy), math.atan2(R[2, 1], R[2, 2])])
    return np.array([0.0, math.atan2(-R[2, 0], sy), math.atan2(-R[1, 2], R[1, 1])])


class Lab6Sim:
    def __init__(self, cube_color="red", target_xy=(0.40, -0.24), distractor_color="", seed=0):
        if cube_color not in COLORS:
            raise ValueError("cube_color must be one of: " + ", ".join(COLORS))
        self.cube_color = cube_color
        self.target_xy = np.array(target_xy, float)
        self.model = mujoco.MjModel.from_xml_string(_xml(cube_color, target_xy, distractor_color))
        self.data = mujoco.MjData(self.model)
        self.renderer = None
        self.site = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SITE, "flange")
        self.cube_mocap = self.model.body_mocapid[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "cube")]
        self.rng = np.random.default_rng(seed)
        self.closed = False
        self.holding = False
        self.hold_offset = np.zeros(3)      # cube centre in the flange frame while held
        self.n_moves = 0
        self.set_joints(START_JOINTS_DEG)
        self._set_fingers()

    # ---- robot ------------------------------------------------------------------------
    def read_joints(self):
        """Six joint angles in radians, like readJointConfiguration."""
        return self.data.qpos[:6].copy()

    def set_joints(self, q_deg):
        """Joint move: q_deg holds six angles in degrees."""
        self.data.qpos[:6] = np.deg2rad(np.asarray(q_deg, float).ravel())
        self._forward()

    def read_pose(self):
        """[thetaz thetay thetax x y z] of the tool flange, like readCartesianPose."""
        R = self.data.site_xmat[self.site].reshape(3, 3)
        return np.concatenate([_rotm_to_eul_zyx(R), self.data.site_xpos[self.site]])

    def move_through(self, P):
        """Move the flange through the rows of P (N x 3 metres, or x y z x y z ... in one row),
        tool orientation kept.
        Raises ValueError when a point cannot be reached."""
        P = np.asarray(P, float).reshape(-1, 3)
        R_keep = self.data.site_xmat[self.site].reshape(3, 3).copy()
        for p in P:
            if p[2] - (TIP_CLOSED if self.closed else TIP_OPEN) < Z_TABLE - 1e-4:
                raise ValueError("fingertips would go into the table at flange Z %.3f m" % p[2])
            self._ik(p, R_keep)
            self.n_moves += 1
        return self.read_pose()

    def grip(self, action):
        """'grip' closes the gripper, 'release' opens it (same words as actuateGripper)."""
        action = str(action)
        if action == "grip" and not self.closed:
            self.closed = True
            p = self._cube_in_flange()
            tip_z = self.data.site_xpos[self.site][2] - TIP_OPEN
            cube_top = self.data.mocap_pos[self.cube_mocap][2] + CUBE / 2
            between = abs(p[0]) < HALF_OPEN - CUBE / 2 + 0.012 and abs(p[1]) < 0.022
            deep_enough = tip_z < cube_top - 0.012
            if between and deep_enough and self._tool_is_down():
                self.holding = True
                self.hold_offset = np.array([0.0, p[1], p[2]])   # closing centres the cube
        elif action == "release" and self.closed:
            self.closed = False
            if self.holding:
                self.holding = False
                c = self.data.mocap_pos[self.cube_mocap]
                c[2] = Z_TABLE + CUBE / 2                         # the cube drops onto the table
        elif action not in ("grip", "release"):
            raise ValueError("action must be 'grip' or 'release'")
        self._set_fingers()
        self._forward()

    # ---- camera -----------------------------------------------------------------------
    def snapshot(self):
        """One 720 x 1280 x 3 uint8 RGB frame from the shoulder camera."""
        if self.renderer is None:
            self.renderer = mujoco.Renderer(self.model, height=720, width=1280)
        self.renderer.update_scene(self.data, camera="shoulder")
        return self.renderer.render().copy()

    # ---- the cube ---------------------------------------------------------------------
    def place_cube(self, x, y, yaw_deg=0.0):
        """Put the cube on the table at base X, Y (metres)."""
        self.holding = False
        self.data.mocap_pos[self.cube_mocap] = [float(x), float(y), Z_TABLE + CUBE / 2]
        h = math.radians(float(yaw_deg)) / 2
        self.data.mocap_quat[self.cube_mocap] = [math.cos(h), 0, 0, math.sin(h)]
        self._forward()

    def place_cube_random(self, area):
        """Put the cube at a random spot of area = [xmin xmax ymin ymax]; returns [x y]."""
        a = np.asarray(area, float).ravel()
        xy = [self.rng.uniform(a[0], a[1]), self.rng.uniform(a[2], a[3])]
        self.place_cube(xy[0], xy[1])
        return np.array(xy)

    def cube_xy(self):
        return self.data.mocap_pos[self.cube_mocap][:2].copy()

    def cube_on_target(self, tol=0.03):
        """True when the cube rests on the table within tol metres of the target centre."""
        c = self.data.mocap_pos[self.cube_mocap]
        on_table = (not self.holding) and abs(c[2] - (Z_TABLE + CUBE / 2)) < 1e-3
        return bool(on_table and np.linalg.norm(c[:2] - self.target_xy) < tol)

    def cube_is_held(self):
        return bool(self.holding)

    # ---- internals --------------------------------------------------------------------
    def _tool_is_down(self):
        return self.data.site_xmat[self.site].reshape(3, 3)[2, 2] < -0.98

    def _cube_in_flange(self):
        R = self.data.site_xmat[self.site].reshape(3, 3)
        return R.T @ (self.data.mocap_pos[self.cube_mocap] - self.data.site_xpos[self.site])

    def _set_fingers(self):
        if not self.closed:
            travel, drop = 0.0, 0.0
        elif self.holding:
            travel = HALF_OPEN - CUBE / 2
            drop = (TIP_CLOSED - TIP_OPEN) * travel / HALF_OPEN
        else:
            travel, drop = HALF_OPEN - 0.001, TIP_CLOSED - TIP_OPEN
        self.data.qpos[6:10] = [-travel, drop, travel, drop]

    def _forward(self):
        mujoco.mj_kinematics(self.model, self.data)
        if self.holding:
            R = self.data.site_xmat[self.site].reshape(3, 3)
            self.data.mocap_pos[self.cube_mocap] = self.data.site_xpos[self.site] + R @ self.hold_offset
            q = np.zeros(4)
            mujoco.mju_mat2Quat(q, self.data.site_xmat[self.site])
            self.data.mocap_quat[self.cube_mocap] = q
        mujoco.mj_forward(self.model, self.data)

    def _ik(self, p, R_target, tol=2e-4, max_iter=200):
        """Damped least squares from the current joints, so the arm keeps its configuration."""
        q0 = self.data.qpos[:6].copy()
        jacp = np.zeros((3, self.model.nv)); jacr = np.zeros((3, self.model.nv))
        for _ in range(max_iter):
            mujoco.mj_kinematics(self.model, self.data)
            mujoco.mj_comPos(self.model, self.data)
            R = self.data.site_xmat[self.site].reshape(3, 3)
            e_p = p - self.data.site_xpos[self.site]
            Re = R_target @ R.T
            e_r = 0.5 * np.array([Re[2, 1] - Re[1, 2], Re[0, 2] - Re[2, 0], Re[1, 0] - Re[0, 1]])
            if np.linalg.norm(e_p) < tol and np.linalg.norm(e_r) < 1e-3:
                self._forward()
                return
            mujoco.mj_jacSite(self.model, self.data, jacp, jacr, self.site)
            J = np.vstack([jacp[:, :6], jacr[:, :6]])
            e = np.concatenate([e_p, e_r])
            dq = J.T @ np.linalg.solve(J @ J.T + 1e-6 * np.eye(6), e)
            self.data.qpos[:6] += np.clip(dq, -0.2, 0.2)
        self.data.qpos[:6] = q0
        self._forward()
        raise ValueError("no joint solution for flange position (%.3f, %.3f, %.3f) m" % tuple(p))


if __name__ == "__main__":
    from PIL import Image
    s = Lab6Sim()
    print("start pose [thetaz thetay thetax x y z]:", np.round(s.read_pose(), 4))
    Image.fromarray(s.snapshot()).save("lab6_sim_view.png")
    print("wrote lab6_sim_view.png")
