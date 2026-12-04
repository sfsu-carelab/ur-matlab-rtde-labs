"""Python mirror of the Lab 6 MATLAB scripts, for testing the whole lab in simulation:
record scripted demonstrations, then run a policy closed loop. Not student code."""
import os, sys, time, argparse
import numpy as np
from PIL import Image
import lab6_sim as L

S = dict(
    start_joints=L.START_JOINTS_DEG, pick_area=[0.30, 0.44, -0.14, -0.02], target=[0.40, -0.24],
    z_grasp=0.100, z_hover=0.160, z_carry=0.170, z_place=0.103, step=0.02, exec_steps=2,
    crop=[101, 1, 720, 720], xy_min=[0.22, -0.36], xy_max=[0.52, 0.06], z_min=0.100, z_max=0.30,
    task="pick up the red block and put it in the square", noise=0.012, start_jitter=0.03,
)
H = 4

def crop(img, c): return img[c[1]-1:c[1]-1+c[3], c[0]-1:c[0]-1+c[2]]

def goals_for(cube_xy, s):
    cx, cy = cube_xy; tx, ty = s["target"]
    return [("move", np.array([cx, cy, s["z_hover"]])), ("move", np.array([cx, cy, s["z_grasp"]])), ("grip", -1),
            ("move", np.array([cx, cy, s["z_carry"]])), ("move", np.array([tx, ty, s["z_carry"]])),
            ("move", np.array([tx, ty, s["z_place"]])), ("grip", +1), ("move", np.array([tx, ty, s["z_carry"]]))]

def teacher(p, g, goals, n, step):
    """Next n steps from position p, gripper g, through the goal list. Returns (D n x 3, G n, goals left)."""
    goals = list(goals); p = p.copy(); D = np.zeros((n, 3)); G = np.zeros(n)
    for j in range(n):
        if goals and goals[0][0] == "grip":
            g = goals.pop(0)[1]
        elif goals:
            d = goals[0][1] - p; dist = np.linalg.norm(d)
            if dist <= step: D[j] = d; goals.pop(0)
            else: D[j] = step * d / dist
            p = p + D[j]
        G[j] = g
    return D, G, goals

def execute(sim, D, G, gstate, s):
    """Run the steps as the MATLAB loop does: cumulative targets, Z clamp, split at gripper changes."""
    cur = sim.read_pose()[3:6]; T = cur + np.cumsum(D, axis=0)
    for j in range(len(T)):
        zc = min(max(T[j, 2], s["z_min"]), s["z_max"])
        if zc != T[j, 2]: T[j:, 2] += zc - T[j, 2]
    inbox = np.all((T[:, :2] >= s["xy_min"]) & (T[:, :2] <= s["xy_max"]), axis=1)
    nok = len(T) if inbox.all() else int(np.argmin(inbox))
    for j in range(nok):
        if np.linalg.norm(T[j] - sim.read_pose()[3:6]) > 1e-4: sim.move_through(T[j:j+1])
        if G[j] != gstate:
            sim.grip("grip" if G[j] < 0 else "release"); gstate = G[j]
    return gstate, nok < len(T)

def record(demo_dir, n_episodes, seed=0, s=S, first=1):
    rng = np.random.default_rng(seed); sim = L.Lab6Sim(seed=seed, target_xy=s["target"])
    cells = []
    for e in range(first, first + n_episodes):
        folder = os.path.join(demo_dir, "ep_%03d" % e); os.makedirs(folder, exist_ok=True)
        sim.grip("release"); sim.set_joints(s["start_joints"])
        p0 = sim.read_pose()[3:6] + rng.uniform(-1, 1, 3) * [s["start_jitter"], s["start_jitter"], 0.02]
        sim.move_through(p0[None])
        if not cells: cells = list(rng.permutation(9) + 1)
        c = cells.pop(0); cx = (c - 1) % 3; cy = (c - 1) // 3; a = s["pick_area"]
        cube = np.array([a[0] + (cx + rng.random()) * (a[1] - a[0]) / 3, a[2] + (cy + rng.random()) * (a[3] - a[2]) / 3])
        sim.place_cube(*cube)
        goals = goals_for(cube, s); g = 1.0; rows = []; k = 0
        while goals and k < 60:
            k += 1
            img = crop(sim.snapshot(), s["crop"])
            Image.fromarray(img).save(os.path.join(folder, "frame_%02d.png" % k))
            p = sim.read_pose()[3:6]
            D, G, _ = teacher(p, g, goals, H, s["step"])
            rows.append([k, *p, g, *np.concatenate([np.r_[D[j], G[j]] for j in range(H)])])
            n = s["exec_steps"]
            De, Ge, goals_after = teacher(p, g, goals, n, s["step"])
            # noise: with probability one half, end the chunk up to s["noise"] off the teacher's
            # line in X and Y while the gripper is at travel height, so the demonstrations also
            # show how to come back (the teacher re-plans from where the arm really is)
            p_end = p + De.sum(axis=0)
            if s["noise"] > 0 and np.all(Ge == g) and p_end[2] >= s["z_hover"] - 1e-3 and rng.random() < 0.5:
                De[-1, :2] += rng.uniform(-1, 1, 2) * s["noise"]
            g, _ = execute(sim, De, Ge, g, s)
            goals = goals_after
        np.savetxt(os.path.join(folder, "steps.csv"), np.array(rows), delimiter=",", fmt="%.6f",
                   header="picture,x,y,z,gripper," + ",".join("dx%d,dy%d,dz%d,g%d" % (j, j, j, j) for j in range(1, H + 1)), comments="")
        open(os.path.join(folder, "task.txt"), "w").write(s["task"] + "\n")
        print("ep %3d  cube (%.3f, %.3f)  %2d pictures  on target: %s" % (e, cube[0], cube[1], k, sim.cube_on_target()), flush=True)

def run(policy, n_trials, seed=100, s=S, max_pictures=40, n_samples=1, save_dir="", verbose=False):
    rng = np.random.default_rng(seed); sim = L.Lab6Sim(seed=seed, target_xy=s["target"]); wins = 0; picked = 0
    for t in range(n_trials):
        sim.grip("release"); sim.set_joints(s["start_joints"]); cube = sim.place_cube_random(s["pick_area"])
        policy.reset(); g = 1.0; was_held = False
        for k in range(1, max_pictures + 1):
            img = crop(sim.snapshot(), s["crop"])
            if save_dir:
                os.makedirs(save_dir, exist_ok=True); Image.fromarray(policy.resize(img)).save(os.path.join(save_dir, "t%02d_p%02d.png" % (t, k)))
            out = policy.step_chunk(img, s["task"], n_samples=n_samples)
            D = out["world_vector"][:s["exec_steps"]].copy(); G = out["gripper"][:s["exec_steps"]]
            for j in range(len(D)):
                nrm = np.linalg.norm(D[j])
                if nrm > 0.03: D[j] *= 0.03 / nrm
            if verbose: print("   p%02d pos %s d %s g %s" % (k, np.round(sim.read_pose()[3:6], 3), np.round(1000 * D.sum(0)), G))
            try:
                g, out_of_box = execute(sim, D, G, g, s)
            except ValueError as err:
                print("   stop:", err); break
            was_held = was_held or sim.cube_is_held()
            if out_of_box: print("   left the box"); break
            if sim.cube_on_target() and g > 0 and was_held: break
        ok = sim.cube_on_target(); wins += ok; picked += was_held
        print("trial %2d  cube (%.3f, %.3f)  picked %s  on target %s  pictures %d  final cube %s" % (t, cube[0], cube[1], was_held, ok, k, np.round(sim.cube_xy(), 3)), flush=True)
    print("SUCCESS %d of %d   picked up %d of %d" % (wins, n_trials, picked, n_trials), flush=True)
    return wins

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["record", "run"])
    ap.add_argument("--demos", default="demos_sim"); ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--first", type=int, default=1); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--octo", default="../vlapy/octo-base"); ap.add_argument("--head", default="")
    ap.add_argument("--samples", type=int, default=1); ap.add_argument("--save", default=""); ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    if a.cmd == "record": record(a.demos, a.n, seed=a.seed, first=a.first)
    else:
        import lab6_policy as lp
        run(lp.Lab6Policy(a.octo, a.head), a.n, seed=a.seed, n_samples=a.samples, save_dir=a.save, verbose=a.v)
