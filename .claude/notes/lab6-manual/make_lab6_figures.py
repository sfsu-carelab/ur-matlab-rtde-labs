"""Figures of the Lab 6 manual (Rev1). usage: make_lab6_figures.py <out dir> <work dir with sim results>
Needs matplotlib, numpy, pillow, and lab6_sim.py on the path for Figure A1 (run from the Mac work folder)."""
import sys, os, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Polygon
from PIL import Image

OUT, WORK = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, GREEN, GREY, RED = "#2F5496", "#C55A11", "#548235", "#595959", "#C00000"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

def box(ax, x, y, w, h, text, fc="#E8EEF7", ec=BLUE, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal")

def arrow(ax, p, q, text="", color=GREY, dy=0.12, rad=0.0, fs=8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, lw=1.4, color=color, connectionstyle=f"arc3,rad={rad}"))
    if text: ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy, text, ha="center", va="bottom", fontsize=fs, color=color)

# ------------------------------------------------------------------ Figure 1: the closed loop
fig, ax = plt.subplots(figsize=(7.4, 3.9)); ax.set_xlim(-0.55, 10); ax.set_ylim(0, 5.3); ax.axis("off")
box(ax, 0.1, 3.6, 1.9, 1.2, "Camera\npicture\n(cropped square)")
box(ax, 0.1, 2.0, 1.9, 1.0, 'Sentence\n"pick up the red block\nand put it in the square"', fs=7)
ax.add_patch(FancyBboxPatch((2.75, 1.75), 4.1, 3.3, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#F7F7F7", ec=GREY, lw=1.2, ls="--"))
ax.text(4.8, 4.82, "Octo policy (Python)", ha="center", fontsize=9, fontweight="bold", color=GREY)
box(ax, 2.95, 2.2, 1.75, 2.2, "Transformer\n\nreads the\npicture and\nthe sentence", fc="#DDE7F5", fs=8.5)
box(ax, 5.25, 2.2, 1.4, 2.2, "Action\nhead", fc="#FBE5D6", ec=ORANGE, bold=True)
arrow(ax, (2.0, 4.2), (2.95, 3.7)); arrow(ax, (2.0, 2.5), (2.95, 2.9))
arrow(ax, (4.7, 3.3), (5.25, 3.3)); ax.text(4.97, 1.93, "readout", ha="center", fontsize=7, color=GREY); ax.plot([4.97, 4.97], [2.1, 3.25], ":", color=GREY, lw=0.8)
box(ax, 7.5, 3.6, 2.35, 1.2, "Next 4 steps\n[dX dY dZ gripper]", fc="#FFF2CC", ec="#BF9000")
arrow(ax, (6.65, 3.3), (7.5, 4.0))
box(ax, 7.5, 2.0, 2.35, 1.0, "Checks in MATLAB\nstep length, allowed box", fc="#E2F0D9", ec=GREEN)
arrow(ax, (8.67, 3.6), (8.67, 3.0))
box(ax, 7.5, 0.35, 2.35, 1.05, "Robot carries out\nthe first 2 steps", fc="#E2F0D9", ec=GREEN)
arrow(ax, (8.67, 2.0), (8.67, 1.4))
ax.plot([7.5, -0.3, -0.3], [0.85, 0.85, 4.2], color=BLUE, lw=1.4)
ax.add_patch(FancyArrowPatch((-0.3, 4.2), (0.1, 4.2), arrowstyle="-|>", mutation_scale=12, lw=1.4, color=BLUE))
ax.text(3.6, 0.98, "then a new picture: the loop repeats every few seconds", ha="center", fontsize=8, color=BLUE)
ax.text(-0.3, 0.3, "MATLAB owns the camera, the robot and the loop.", fontsize=8, color=GREY, style="italic")
fig.savefig(f"{OUT}/fig1_loop.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 2: what the policy sees
real = np.asarray(Image.open(f"{HERE}/../lab6-camera-view-reference.png").convert("RGB"))
c = [101, 1, 720, 720]
fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw={"width_ratios": [1280 / 720, 1]})
axs[0].imshow(real); axs[0].add_patch(Rectangle((c[0], c[1]), c[2] - 1, c[3] - 2, fill=False, ec="yellow", lw=2))
axs[0].set_title("(a) camera picture, 1280 x 720, with the crop", fontsize=9); axs[0].axis("off")
crop = real[c[1] - 1:c[1] - 1 + c[3], c[0] - 1:c[0] - 1 + c[2]]
axs[1].imshow(np.asarray(Image.fromarray(crop).resize((256, 256), Image.LANCZOS)), interpolation="nearest")
axs[1].set_title("(b) what the policy sees, 256 x 256", fontsize=9); axs[1].axis("off")
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_view.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 3: one demonstration
fig, ax = plt.subplots(figsize=(7.4, 3.0)); ax.set_xlim(-0.03, 0.64); ax.set_ylim(-0.035, 0.20); ax.set_aspect("equal"); ax.axis("off")
ax.plot([-0.02, 0.60], [0, 0], color="k", lw=2); ax.text(0.585, -0.022, "table", fontsize=8, ha="right")
zg, zh, zc = 0.035, 0.095, 0.135
start, cube, tgt = np.array([0.03, 0.135]), 0.25, 0.50
ax.add_patch(Rectangle((cube - 0.02, 0), 0.04, 0.04, fc="#D9342B", ec="k")); ax.text(cube, -0.022, "block", ha="center", fontsize=8)
ax.add_patch(Rectangle((tgt - 0.04, -0.004), 0.08, 0.004, fc="k")); ax.text(tgt, -0.022, "square", ha="center", fontsize=8)
way = [start, [cube, start[1]], [cube, zg], [cube, zc], [tgt, zc], [tgt, zg], [tgt, zc]]
pts = [np.array(start)]
for a, b in zip(way[:-1], way[1:]):
    a, b = np.array(a, float), np.array(b, float); n = int(np.ceil(np.linalg.norm(b - a) / 0.02))
    for i in range(1, n + 1): pts.append(a + (b - a) * min(1.0, i * 0.02 / np.linalg.norm(b - a)))
pts = np.array(pts)
ax.plot(pts[:, 0], pts[:, 1], "-", color=GREY, lw=1)
ax.plot(pts[:, 0], pts[:, 1], "o", color=GREY, ms=3)
ax.plot(pts[::2, 0], pts[::2, 1], "s", mfc="none", mec=BLUE, ms=8, mew=1.3)
for name, x, y, ha in [("start", start[0], start[1] + 0.014, "left"), ("1 above the block", cube - 0.012, start[1] + 0.014, "right"),
                       ("2 down\n3 close", cube + 0.03, zg + 0.012, "left"), ("4 up", cube - 0.012, 0.08, "right"),
                       ("5 above the square", tgt, zc + 0.013, "center"), ("6 down\n7 open\n8 up", tgt + 0.02, zg + 0.02, "left")]:
    ax.text(x, y, name, fontsize=8, color="k", ha=ha, va="bottom" if "\n" not in name else "center")
ax.plot([0.03], [0.185], "o", color=GREY, ms=3); ax.text(0.04, 0.185, "one step (one key press), 2 cm", va="center", fontsize=8)
ax.plot([0.33], [0.185], "s", mfc="none", mec=BLUE, ms=8, mew=1.3); ax.text(0.34, 0.185, "a picture is saved here, with the next 4 steps", va="center", fontsize=8)
ax.annotate("", xy=(0.215, zg), xytext=(0.215, 0), arrowprops=dict(arrowstyle="<->", color=RED)); ax.text(0.208, zg / 2, "grasp height\n(lowest allowed)", ha="right", va="center", fontsize=7, color=RED)
ax.plot([0.215, cube], [zg, zg], ":", color=RED, lw=0.8)
fig.savefig(f"{OUT}/fig3_demo.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 4: fine-tuning
logs = sorted(glob.glob(f"{WORK}/head_final_20_log.csv")) or sorted(glob.glob(f"{WORK}/head_sim2_40_log.csv"))
L = np.loadtxt(logs[0], delimiter=",", skiprows=1)
fig = plt.figure(figsize=(7.4, 3.0))
ax = fig.add_axes([0.0, 0.05, 0.40, 0.9]); ax.set_xlim(0, 4.4); ax.set_ylim(0, 4.2); ax.axis("off")
box(ax, 0.2, 2.5, 4.0, 1.3, "Transformer\n93 million weights\nNOT changed (frozen)", fc="#DDE7F5")
box(ax, 0.2, 0.5, 4.0, 1.3, "Action head\n1.8 million weights\nTRAINED on your demonstrations", fc="#FBE5D6", ec=ORANGE, bold=True)
arrow(ax, (2.2, 2.5), (2.2, 1.8), "readout (768 numbers per picture)", dy=-0.02, fs=7)
ax.text(2.2, 4.0, "(a) what fine-tuning changes", ha="center", fontsize=9)
ax1 = fig.add_axes([0.50, 0.17, 0.2, 0.68]); ax1.semilogy(L[:, 0], L[:, 1], "-o", ms=2.5, color=BLUE, label="training"); ax1.semilogy(L[:, 0], L[:, 2], "-s", ms=2.5, color=ORANGE, label="validation")
ax1.set_xlabel("training step"); ax1.set_ylabel("loss"); ax1.legend(fontsize=7); ax1.grid(alpha=0.3); ax1.set_title("(b) loss", fontsize=9)
ax2 = fig.add_axes([0.79, 0.17, 0.2, 0.68]); ax2.plot(L[:, 0], L[:, 3], "-s", ms=2.5, color=ORANGE)
ax2.set_xlabel("training step"); ax2.set_ylabel("mm per step"); ax2.grid(alpha=0.3); ax2.set_ylim(0, None); ax2.set_title("(c) position error,\nvalidation pictures", fontsize=9)
fig.savefig(f"{OUT}/fig4_finetune.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 5: the allowed box
fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9))
ax = axs[0]; a = [0.30, 0.44, -0.14, -0.02]; t = [0.40, -0.24]; s0 = [0.356, -0.103]; m = 0.06
xs = [a[0], a[1], t[0], s0[0]]; ys = [a[2], a[3], t[1], s0[1]]
ax.add_patch(Rectangle((min(ys) - m, min(xs) - m), max(ys) - min(ys) + 2 * m, max(xs) - min(xs) + 2 * m, fill=False, ec=RED, lw=1.8, ls="--"))
ax.add_patch(Rectangle((a[2], a[0]), a[3] - a[2], a[1] - a[0], fc="#E2F0D9", ec=GREEN, lw=1.3)); ax.text((a[2] + a[3]) / 2, a[0] + 0.012, "pick area", ha="center", fontsize=8, color=GREEN)
ax.add_patch(Rectangle((t[1] - 0.04, t[0] - 0.04), 0.08, 0.08, fill=False, ec="k", lw=1.5)); ax.text(t[1], t[0], "square", ha="center", va="center", fontsize=8)
ax.plot(s0[1], s0[0], "x", color=BLUE, ms=8, mew=2); ax.text(s0[1], s0[0] + 0.02, "start", fontsize=8, color=BLUE, ha="center")
ax.text((min(ys) + max(ys)) / 2, max(xs) + m + 0.012, "allowed box", fontsize=8, color=RED, ha="center")
ax.annotate("", xy=(a[3] + m, a[1] - 0.03), xytext=(a[3], a[1] - 0.03), arrowprops=dict(arrowstyle="<->", color=RED)); ax.text(a[3] + m + 0.01, a[1] - 0.03, "margin", ha="right", va="center", fontsize=7, color=RED)
ax.plot(0, 0, "o", color=GREY, ms=14); ax.text(0.0, 0.035, "robot base", ha="center", fontsize=8, color=GREY)
ax.set_xlim(0.20, -0.42); ax.set_ylim(-0.05, 0.56); ax.set_aspect("equal"); ax.set_xlabel("Y (m)"); ax.set_ylabel("X (m)"); ax.set_title("(a) from above", fontsize=9); ax.grid(alpha=0.2)
gx0 = 0.70
ax = axs[1]; ax.plot([0, 1], [0, 0], "k", lw=2); ax.text(0.98, -0.012, "table", ha="right", va="top", fontsize=8)
gx, tip = 0.70, 0.015                      # fingertips 15 mm above the table, around the block
zg = tip + 0.085 + 0.05                    # height of the flange in that position = s.grasp_z
ax.add_patch(Rectangle((gx0 - 0.02, 0), 0.04, 0.04, fc="#D9342B", ec="k"))
ax.add_patch(Rectangle((gx - 0.06, zg - 0.05), 0.12, 0.05, fc="#333333")); ax.add_patch(Rectangle((gx - 0.04, tip), 0.014, 0.085, fc="#333333")); ax.add_patch(Rectangle((gx + 0.026, tip), 0.014, 0.085, fc="#333333"))
ax.add_patch(Rectangle((0.08, zg), 0.84, 0.20, fill=False, ec=RED, lw=1.8, ls="--"))
ax.plot(gx, zg, "o", color=BLUE, ms=6, zorder=5); ax.text(gx, zg + 0.012, "flange: the point that\nmust stay in the box", fontsize=7.5, color=BLUE, ha="center")
ax.text(0.5, zg + 0.21, "s.grasp_z + s.z_travel: highest allowed", ha="center", fontsize=7.5, color=RED)
ax.text(0.10, zg - 0.006, "lowest allowed", ha="left", va="top", fontsize=7.5, color=RED)
ax.annotate("", xy=(0.47, zg), xytext=(0.47, 0), arrowprops=dict(arrowstyle="<->", color=RED))
ax.text(0.46, zg / 2, "s.grasp_z: height of the flange\nwhen the fingers are\naround the block", ha="right", va="center", fontsize=7.5, color=RED)
ax.set_xlim(0, 1); ax.set_ylim(-0.03, zg + 0.24); ax.set_aspect(1.6); ax.axis("off"); ax.set_title("(b) from the side (heights of the flange)", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/fig5_box.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure A1: the simulated station
sys.path.insert(0, WORK)
import lab6_sim as L6
sim = L6.Lab6Sim(); sim.place_cube(0.36, -0.08)
full = sim.snapshot()
frames = sorted(glob.glob(f"{WORK}/run_frames/t05_p*.png"))
pick = [frames[i] for i in np.linspace(0, len(frames) - 1, 5).round().astype(int)]
fig = plt.figure(figsize=(7.4, 3.5))
ax = fig.add_axes([0.0, 0.42, 0.52, 0.55]); ax.imshow(full); ax.add_patch(Rectangle((101, 1), 719, 718, fill=False, ec="yellow", lw=2)); ax.axis("off"); ax.set_title("(a) simulated camera picture with the crop", fontsize=9)
ax = fig.add_axes([0.56, 0.42, 0.31, 0.55]); ax.imshow(full[0:720, 100:820]); ax.axis("off"); ax.set_title("(b) what the policy sees", fontsize=9)
for i, f in enumerate(pick):
    ax = fig.add_axes([0.0 + i * 0.2, 0.0, 0.19, 0.36]); ax.imshow(Image.open(f)); ax.axis("off")
fig.text(0.5, 0.375, "(c) five pictures of one run of a fine-tuned policy", ha="center", fontsize=9)
fig.savefig(f"{OUT}/figA1_sim.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figures written to", OUT)
