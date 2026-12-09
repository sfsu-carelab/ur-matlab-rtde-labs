"""Figures of the Lab 6 manual (Rev2). usage: make_lab6_figures.py <out dir> <work dir with sim results>
Needs matplotlib, numpy, pillow, and lab6_sim.py on the path for Figure A1 (run from the Mac work folder,
with the Python of ~/vla-octo-mac/venv)."""
import sys, os, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Polygon, Circle, Wedge
from PIL import Image

OUT, WORK = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, GREEN, GREY, RED = "#2F5496", "#C55A11", "#548235", "#595959", "#C00000"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

# The recommended station layout (the values of the hardware session of 2026-12-07), meters
PICK = [0.26, 0.42, -0.25, -0.04]          # Xmin Xmax Ymin Ymax
TGT = [0.34, 0.06]
START = [0.330, -0.160]
MARGIN = 0.03
CAM = [0.0, -0.16, 0.34]                   # camera position, base frame (table = 0)
SPOT_X = [0.395, 0.34, 0.285]              # far, middle, near
SPOT_Y = [-0.065, -0.145, -0.225]          # left, middle, right as the camera sees them

def box(ax, x, y, w, h, title, text="", fc="#E8EEF7", ec=BLUE, fs=8, tfs=9):
    """A rounded block with a bold title and normal text under it."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    if text:
        n = text.count("\n") + 1
        ax.text(x + w / 2, y + h - 0.13, title, ha="center", va="top", fontsize=tfs, fontweight="bold")
        ax.text(x + w / 2, y + (h - 0.42) / 2 + 0.02, text, ha="center", va="center", fontsize=fs, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=tfs, fontweight="bold")

def arrow(ax, p, q, text="", color=GREY, dy=0.12, rad=0.0, fs=8, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, lw=1.4, color=color, connectionstyle=f"arc3,rad={rad}"))
    if text: ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy, text, ha="center", va="bottom", fontsize=fs, color=color, **kw)

# ------------------------------------------------------------------ Figure 1: the closed loop
fig, ax = plt.subplots(figsize=(7.6, 4.3)); ax.set_xlim(-0.6, 10.4); ax.set_ylim(-0.25, 5.6); ax.axis("off")
box(ax, 0.0, 3.75, 2.1, 1.3, "Camera Picture", "the cropped square,\n256 x 256 pixels")
box(ax, 0.0, 1.95, 2.1, 1.3, "Sentence", '"pick up the red block\nand put it in\nthe square"', fs=7)
ax.add_patch(FancyBboxPatch((2.55, 1.7), 4.65, 3.65, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#F7F7F7", ec=GREY, lw=1.2, ls="--"))
ax.text(4.87, 5.08, "Octo policy (runs in Python)", ha="center", fontsize=9, fontweight="bold", color=GREY)
box(ax, 2.7, 2.1, 1.8, 2.6, "Transformer", "reads the\npicture and\nthe sentence\n\n(not changed\nin this lab)", fc="#DDE7F5")
box(ax, 5.85, 2.1, 1.2, 2.6, "Action\nHead", "", fc="#FBE5D6", ec=ORANGE)
ax.text(6.45, 2.75, "(trained\nin Task 5)", ha="center", va="center", fontsize=8)
arrow(ax, (2.1, 4.3), (2.7, 3.8)); arrow(ax, (2.1, 2.6), (2.7, 3.0))
arrow(ax, (4.5, 3.4), (5.85, 3.4))
ax.text(5.17, 3.52, "Readout", ha="center", va="bottom", fontsize=10, fontweight="bold", color="k")
box(ax, 7.6, 3.75, 2.7, 1.3, "Next Four Steps", "each step:", fc="#FFF2CC", ec="#BF9000")
ax.text(8.95, 4.0, "dX, dY, dZ, gripper", ha="center", va="center", fontsize=8.5, style="italic")
arrow(ax, (7.05, 3.4), (7.6, 4.1))
box(ax, 7.6, 1.95, 2.7, 1.3, "Checks in MATLAB", "step length,\nallowed box", fc="#E2F0D9", ec=GREEN)
arrow(ax, (8.95, 3.75), (8.95, 3.25))
box(ax, 7.6, 0.15, 2.7, 1.3, "Robot", "carries out the\nfirst two steps", fc="#E2F0D9", ec=GREEN)
arrow(ax, (8.95, 1.95), (8.95, 1.45))
ax.plot([7.6, -0.4, -0.4], [0.8, 0.8, 4.4], color=BLUE, lw=1.4)
ax.add_patch(FancyArrowPatch((-0.4, 4.4), (0.0, 4.4), arrowstyle="-|>", mutation_scale=12, lw=1.4, color=BLUE))
ax.text(3.6, 0.92, "feedback: the scene has changed, the camera takes a new picture", ha="center", fontsize=8, color=BLUE)
ax.text(-0.4, 0.2, "MATLAB runs the camera, the checks, the robot and the loop.", fontsize=8, color=GREY, style="italic")
fig.savefig(f"{OUT}/fig1_loop.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 2: where the camera is
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw={"width_ratios": [1, 1.05]})
ax = axs[0]                                                    # (a) from above: X up, +Y to the left
ax.add_patch(Rectangle((-0.33, 0.17), 0.48, 0.33, fc="white", ec="#999999", lw=1)); ax.text(0.14, 0.475, "white sheet", fontsize=7.5, color=GREY, ha="left")
yaw = np.deg2rad(27)
ax.add_patch(FancyArrowPatch((CAM[1], CAM[0]), (CAM[1] + 0.30 * np.sin(yaw), CAM[0] + 0.30 * np.cos(yaw)), arrowstyle="-|>", mutation_scale=12, color=ORANGE, lw=1.3, ls="--"))
ax.text(CAM[1] + 0.31 * np.sin(yaw) + 0.01, CAM[0] + 0.31 * np.cos(yaw), "looks forward\nover the sheet", fontsize=7.5, color=ORANGE, ha="right", va="bottom")
ax.add_patch(Circle((0, 0), 0.064, fc="#BBBBBB", ec=GREY)); ax.text(0.0, 0.0, "robot\nbase", ha="center", va="center", fontsize=7)
ax.add_patch(Rectangle((CAM[1] - 0.045, CAM[0] - 0.0125), 0.09, 0.025, fc=ORANGE, ec="k", angle=-27, rotation_point="center")); ax.text(CAM[1] - 0.06, CAM[0] - 0.005, "camera", fontsize=8, color=ORANGE, ha="left", va="center", fontweight="bold")
ax.annotate("", xy=(CAM[1], -0.06), xytext=(0, -0.06), arrowprops=dict(arrowstyle="<->", color="k")); ax.text(CAM[1] / 2, -0.075, "about 16 cm", ha="center", va="top", fontsize=8)
ax.plot([0, 0], [-0.07, 0], ":", color="k", lw=0.6); ax.plot([CAM[1], CAM[1]], [-0.07, 0], ":", color="k", lw=0.6)
ax.add_patch(FancyArrowPatch((0, 0.08), (0, 0.2), arrowstyle="-|>", mutation_scale=10, color=BLUE, lw=1.5)); ax.text(0.012, 0.2, "forward", color=BLUE, fontsize=8, ha="right", fontweight="bold")
ax.add_patch(FancyArrowPatch((0.075, 0), (0.19, 0), arrowstyle="-|>", mutation_scale=10, color=BLUE, lw=1.5)); ax.text(0.19, 0.012, "left", color=BLUE, fontsize=8, ha="left", fontweight="bold")
ax.set_xlim(0.26, -0.42); ax.set_ylim(-0.13, 0.56); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("(a) from above", fontsize=9)
ax = axs[1]                                                    # (b) from the side: X to the right, Z up
ax.plot([-0.15, 0.62], [0, 0], "k", lw=2); ax.text(0.61, -0.012, "table", ha="right", va="top", fontsize=8)
ax.add_patch(Rectangle((-0.064, 0), 0.128, 0.15, fc="#BBBBBB", ec=GREY)); ax.text(0, 0.075, "robot\nbase", ha="center", va="center", fontsize=7)
ax.add_patch(Rectangle((-0.0125, CAM[2] - 0.02), 0.07, 0.035, fc=ORANGE, ec="k", angle=-42, rotation_point=(0.0, CAM[2]))); ax.text(-0.03, CAM[2] + 0.03, "camera", fontsize=8, color=ORANGE, ha="center", fontweight="bold")
ax.plot([0.0, 0.34 / np.cos(yaw) * 1.0], [CAM[2], 0], color=ORANGE, lw=1.2, ls="--")
ax.plot([0.0, 0.14], [CAM[2], CAM[2]], ":", color=GREY, lw=0.8)
ax.add_patch(Wedge((0, CAM[2]), 0.11, -42, 0, fill=False, ec=ORANGE, lw=1)); ax.text(0.125, CAM[2] - 0.05, "about 45°", color=ORANGE, fontsize=8)
ax.annotate("", xy=(-0.1, CAM[2]), xytext=(-0.1, 0), arrowprops=dict(arrowstyle="<->", color="k")); ax.text(-0.11, CAM[2] / 2, "about 34 cm", ha="right", va="center", fontsize=8, rotation=90)
ax.plot([-0.11, 0], [CAM[2], CAM[2]], ":", color="k", lw=0.6)
ax.add_patch(Rectangle((0.17, 0), 0.33, 0.004, fc="white", ec="#999999")); ax.text(0.335, -0.012, "white sheet", ha="center", va="top", fontsize=7.5, color=GREY)
ax.set_xlim(-0.17, 0.64); ax.set_ylim(-0.06, 0.46); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("(b) from the side", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_camera.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 3: the reference view and what the policy sees
real = np.asarray(Image.open(f"{HERE}/../lab6-camera-view-reference.png").convert("RGB"))
c = [1, 1, 720, 720]
fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw={"width_ratios": [1280 / 720, 1]})
axs[0].imshow(real); axs[0].add_patch(Rectangle((c[0], c[1]), c[2] - 1, c[3] - 2, fill=False, ec="yellow", lw=2))
def note(ax, text, xy, xytext, ha="left"):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=7.5, color="k", ha=ha, va="center",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85), arrowprops=dict(arrowstyle="->", color="yellow", lw=1.3))
note(axs[0], "gripper at the start pose", (470, 330), (760, 250))
note(axs[0], "block", (225, 262), (40, 110))
note(axs[0], "white sheet", (800, 520), (980, 640))
note(axs[0], "the crop s.crop", (719, 120), (800, 60))
axs[0].set_title("(a) camera picture, 1280 x 720 pixels, with the crop", fontsize=9); axs[0].axis("off")
crop = real[c[1] - 1:c[1] - 1 + c[3], c[0] - 1:c[0] - 1 + c[2]]
axs[1].imshow(np.asarray(Image.fromarray(crop).resize((256, 256), Image.LANCZOS)), interpolation="nearest")
axs[1].set_title("(b) what the policy sees, 256 x 256 pixels", fontsize=9); axs[1].axis("off")
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_view.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 3, second row: the Octo reference image and the lined-up ghost
octo = np.asarray(Image.open(f"{HERE}/../../../labs/lab6-vla-fine-tuning/lab6_octo_view.png").convert("RGB"))
mix = (0.5 * crop.astype(float) + 0.5 * octo.astype(float)).astype(np.uint8)
fig, axs = plt.subplots(1, 2, figsize=(6.2, 3.2))
axs[0].imshow(octo); axs[0].set_title("(c) the Octo reference image", fontsize=9); axs[0].axis("off")
axs[1].imshow(mix); axs[1].set_title("(d) lined up: the ghost over your picture", fontsize=9); axs[1].axis("off")
note(axs[1], "white sheet on\nthe ghost table", (420, 470), (500, 640))
note(axs[1], "gripper above\nthe table", (330, 300), (560, 150))
fig.tight_layout(); fig.savefig(f"{OUT}/fig3b_ghost.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 4: the station layout and the allowed box
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.9), gridspec_kw={"width_ratios": [1.45, 1]})
ax = axs[0]; a, t, s0, m = PICK, TGT, START, MARGIN
ax.add_patch(Rectangle((-0.33, 0.17), 0.48, 0.33, fc="white", ec="#999999", lw=1)); ax.text(-0.325, 0.495, "white sheet", fontsize=7, color=GREY, ha="right", va="top")
xs = [a[0], a[1], t[0], s0[0]]; ys = [a[2], a[3], t[1], s0[1]]
ax.add_patch(Rectangle((min(ys) - m, min(xs) - m), max(ys) - min(ys) + 2 * m, max(xs) - min(xs) + 2 * m, fill=False, ec=RED, lw=1.8, ls="--"))
ax.text(min(ys) - m, min(xs) - m - 0.008, "allowed box", fontsize=8, color=RED, ha="right", va="top")
ax.add_patch(Rectangle((a[2], a[0]), a[3] - a[2], a[1] - a[0], fc="#E2F0D9", ec=GREEN, lw=1.3)); ax.text((SPOT_Y[0] + SPOT_Y[1]) / 2, (SPOT_X[0] + SPOT_X[1]) / 2, "pick area", ha="center", va="center", fontsize=7, color=GREEN)
for (yy, xx) in [(a[2], a[0]), (a[2], a[1]), (a[3], a[0]), (a[3], a[1])]: ax.plot(yy, xx, "o", color="k", ms=3.5)
ax.text(a[2] - 0.008, a[0] - 0.006, "A", fontsize=9, fontweight="bold", ha="left", va="top"); ax.text(a[3] + 0.006, a[1] + 0.004, "B", fontsize=9, fontweight="bold", ha="right", va="bottom")
k = 0
for xx in SPOT_X:
    for yy in SPOT_Y:
        k += 1; ax.add_patch(Circle((yy, xx), 0.014, fc="white", ec=GREEN, lw=0.9)); ax.text(yy, xx, str(k), ha="center", va="center", fontsize=7, color=GREEN)
ax.add_patch(Rectangle((t[1] - 0.04, t[0] - 0.04), 0.08, 0.08, fill=False, ec="k", lw=1.8)); ax.text(t[1], t[0], "square", ha="center", va="center", fontsize=6.5)
ax.plot(s0[1], s0[0], "x", color=BLUE, ms=7, mew=2); ax.annotate("start", xy=(s0[1] - 0.006, s0[0]), xytext=(a[2] - 0.085, s0[0] - 0.035), fontsize=7.5, color=BLUE, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6))
ax.annotate("", xy=(a[3] - 0.02, a[0] - m), xytext=(a[3] - 0.02, a[0]), arrowprops=dict(arrowstyle="<->", color=RED, lw=0.9, shrinkA=0, shrinkB=0))
ax.annotate("margin 3 cm", xy=(a[3] - 0.02, a[0] - m / 2), xytext=(0.13, 0.20), fontsize=7, color=RED, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=RED, lw=0.6))
ax.text(a[3] + 0.006, a[0] - 0.004, "C", fontsize=8, ha="right", va="top"); ax.text(a[2] - 0.008, a[1] + 0.004, "D", fontsize=8, ha="left", va="bottom")
ax.annotate("", xy=(a[2], a[1] + 0.065), xytext=(a[3], a[1] + 0.065), arrowprops=dict(arrowstyle="<->", color="k", lw=0.9)); ax.text((a[2] + a[3]) / 2, a[1] + 0.069, "21 cm", ha="center", va="bottom", fontsize=7.5)
ax.annotate("", xy=(a[2] - 0.05, a[0]), xytext=(a[2] - 0.05, a[1]), arrowprops=dict(arrowstyle="<->", color="k", lw=0.9)); ax.text(a[2] - 0.056, (a[0] + a[1]) / 2, "16 cm", ha="left", va="center", fontsize=7.5, rotation=90)
ax.annotate("", xy=(a[3], a[1] + 0.065), xytext=(t[1], a[1] + 0.065), arrowprops=dict(arrowstyle="<->", color="k", lw=0.9)); ax.text((a[3] + t[1]) / 2, a[1] + 0.069, "10 cm", ha="center", va="bottom", fontsize=7.5)
ax.plot([t[1], t[1]], [t[0] + 0.04, a[1] + 0.07], ":", color="k", lw=0.6); ax.plot([a[3], a[3]], [a[1], a[1] + 0.07], ":", color="k", lw=0.6); ax.plot([a[2], a[2]], [a[1], a[1] + 0.07], ":", color="k", lw=0.6)
ax.annotate("", xy=(0.19, 0), xytext=(0.19, a[0]), arrowprops=dict(arrowstyle="<->", color="k", lw=0.9)); ax.text(0.196, a[0] / 2, "26 cm", ha="right", va="center", fontsize=7.5, rotation=90)
ax.plot([0.2, a[3]], [a[0], a[0]], ":", color="k", lw=0.6); ax.plot([0.2, 0.07], [0, 0], ":", color="k", lw=0.6)
ax.add_patch(Circle((0, 0), 0.064, fc="#BBBBBB", ec=GREY)); ax.text(0.0, 0.0, "robot\nbase", ha="center", va="center", fontsize=7)
ax.add_patch(Rectangle((CAM[1] - 0.045, CAM[0] - 0.0125), 0.09, 0.025, fc=ORANGE, ec="k", angle=-27, rotation_point="center")); ax.text(CAM[1] - 0.06, CAM[0], "camera", fontsize=7.5, color=ORANGE, ha="left", va="center")
ax.add_patch(FancyArrowPatch((0, 0.075), (0, 0.17), arrowstyle="-|>", mutation_scale=10, color=BLUE, lw=1.5)); ax.text(0.012, 0.165, "forward", color=BLUE, fontsize=8, ha="right", fontweight="bold")
ax.add_patch(FancyArrowPatch((0.07, 0), (0.16, 0), arrowstyle="-|>", mutation_scale=10, color=BLUE, lw=1.5)); ax.text(0.16, 0.012, "left", color=BLUE, fontsize=8, ha="left", fontweight="bold")
ax.set_xlim(0.24, -0.43); ax.set_ylim(-0.08, 0.55); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("(a) from above (recommended layout)", fontsize=9)
ax = axs[1]; ax.plot([0, 1], [0, 0], "k", lw=2); ax.text(0.98, -0.012, "table", ha="right", va="top", fontsize=8)
gx, tip = 0.70, 0.015                      # fingertips 15 mm above the table, around the block
zg = tip + 0.085 + 0.05                    # height of the flange in that position = s.grasp_z
ax.add_patch(Rectangle((gx - 0.02 * 2.2, 0), 0.04 * 2.2, 0.04, fc="#D9342B", ec="k"))
ax.add_patch(Rectangle((gx - 0.13, zg - 0.05), 0.26, 0.05, fc="#333333")); ax.add_patch(Rectangle((gx - 0.10, tip), 0.03, 0.085, fc="#333333")); ax.add_patch(Rectangle((gx + 0.07, tip), 0.03, 0.085, fc="#333333"))
ax.add_patch(Rectangle((0.06, zg), 0.9, 0.20, fill=False, ec=RED, lw=1.8, ls="--"))
ax.plot(gx, zg, "o", color=BLUE, ms=6, zorder=5); ax.text(gx, zg + 0.012, "flange: the point that\nmust stay in the box", fontsize=7.5, color=BLUE, ha="center")
ax.text(0.5, zg + 0.207, "highest allowed: 20 cm above s.grasp_z", ha="center", fontsize=7.5, color=RED)
ax.text(0.08, zg + 0.006, "lowest allowed", ha="left", va="bottom", fontsize=7.5, color=RED)
ax.annotate("", xy=(0.36, zg), xytext=(0.36, 0), arrowprops=dict(arrowstyle="<->", color=RED)); ax.text(0.34, zg / 2 + 0.02, "s.grasp_z:\nheight of the\nflange above\nthe table", ha="right", va="center", fontsize=7.5, color=RED)
ax.annotate("", xy=(0.93, tip), xytext=(0.93, 0), arrowprops=dict(arrowstyle="<->", color="k", lw=0.8)); ax.text(0.92, 0.035, "15 mm", ha="center", va="bottom", fontsize=7); ax.plot([gx + 0.1, 0.95], [tip, tip], ":", color="k", lw=0.6)
ax.set_xlim(0, 1); ax.set_ylim(-0.03, zg + 0.24); ax.set_aspect(3.4); ax.axis("off"); ax.set_title("(b) from the side: the grasp height", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_layout.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 5: the keys
def key(ax, x, y, label, w=0.11, fs=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 0.05), w, 0.10, boxstyle="round,pad=0.005,rounding_size=0.02", fc="#F2F2F2", ec="k", lw=1)); ax.text(x, y, label, ha="center", va="center", fontsize=fs, fontweight="bold")
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.35, 1]})
ax = axs[0]; ax.set_xlim(-1.0, 1.0); ax.set_ylim(-0.92, 0.74); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("(a) from above: the arrow keys", fontsize=9)
ax.add_patch(Rectangle((-0.09, -0.05), 0.18, 0.10, fc="#333333")); ax.add_patch(Rectangle((-0.13, -0.07), 0.04, 0.14, fc="#333333")); ax.add_patch(Rectangle((0.09, -0.07), 0.04, 0.14, fc="#333333"))
for (dx, dy, lab, txt, ha, va) in [(0, 1, "↑", "forward: away from the robot base", "center", "bottom"), (0, -1, "↓", "back: toward the robot base", "center", "top"),
                                   (-1, 0, "←", "left", "right", "center"), (1, 0, "→", "right", "left", "center")]:
    ax.add_patch(FancyArrowPatch((0.18 * dx, 0.12 * dy), (0.42 * dx, 0.36 * dy), arrowstyle="-|>", mutation_scale=14, lw=2, color=BLUE))
    key(ax, 0.52 * dx, 0.46 * dy, lab, fs=11)
    ax.text(0.62 * dx if dx else 0, (0.56 * dy) if dy else 0, txt, ha=ha, va=va, fontsize=8, color=BLUE)
ax.add_patch(Circle((0, -0.84), 0.045, fc="#BBBBBB", ec=GREY)); ax.text(0.07, -0.84, "robot base", fontsize=7.5, color=GREY, va="center")
ax = axs[1]; ax.set_xlim(-0.6, 0.75); ax.set_ylim(-0.72, 0.74); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("(b) from the side: w and s", fontsize=9)
ax.plot([-0.5, 0.7], [-0.6, -0.6], "k", lw=2); ax.text(0.68, -0.63, "table", ha="right", va="top", fontsize=8)
ax.add_patch(Rectangle((-0.13, -0.02), 0.26, 0.10, fc="#333333")); ax.add_patch(Rectangle((-0.13, -0.2), 0.04, 0.18, fc="#333333")); ax.add_patch(Rectangle((0.09, -0.2), 0.04, 0.18, fc="#333333"))
ax.add_patch(FancyArrowPatch((0, 0.14), (0, 0.38), arrowstyle="-|>", mutation_scale=14, lw=2, color=BLUE)); key(ax, 0, 0.48, "w"); ax.text(0.09, 0.48, "+Z: up", fontsize=8, color=BLUE, va="center")
ax.add_patch(FancyArrowPatch((0.3, -0.1), (0.3, -0.34), arrowstyle="-|>", mutation_scale=14, lw=2, color=BLUE)); key(ax, 0.3, -0.44, "s"); ax.text(0.39, -0.44, "−Z: down", fontsize=8, color=BLUE, va="center")
fig.tight_layout(); fig.savefig(f"{OUT}/fig5_keys.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 6: one demonstration
fig, ax = plt.subplots(figsize=(7.4, 3.0)); ax.set_xlim(-0.03, 0.64); ax.set_ylim(-0.035, 0.20); ax.set_aspect("equal"); ax.axis("off")
ax.plot([-0.02, 0.60], [0, 0], color="k", lw=2); ax.text(-0.015, -0.022, "table", fontsize=8, ha="left")
zg, zc = 0.035, 0.135
start, cube, tgt = np.array([0.03, 0.135]), 0.25, 0.50
ax.add_patch(Rectangle((cube - 0.02, 0), 0.04, 0.04, fc="#D9342B", ec="k")); ax.text(cube, -0.022, "block at the start", ha="center", fontsize=8)
ax.add_patch(Rectangle((tgt - 0.02, 0), 0.04, 0.04, fc="#D9342B", ec=RED, alpha=0.3, ls="--")); ax.add_patch(Rectangle((tgt - 0.02, 0), 0.04, 0.04, fill=False, ec=RED, ls="--", lw=1))
ax.add_patch(Rectangle((tgt - 0.04, -0.004), 0.08, 0.004, fc="k")); ax.text(tgt, -0.022, "square, with the block at the end", ha="center", fontsize=8)
way = [start, [cube, start[1]], [cube, zg], [cube, zc], [tgt, zc], [tgt, zg], [tgt, zc]]
pts = [np.array(start)]
for p0, p1 in zip(way[:-1], way[1:]):
    p0, p1 = np.array(p0, float), np.array(p1, float); n = int(np.ceil(np.linalg.norm(p1 - p0) / 0.02))
    for i in range(1, n + 1): pts.append(p0 + (p1 - p0) * min(1.0, i * 0.02 / np.linalg.norm(p1 - p0)))
pts = np.array(pts)
ax.plot(pts[:, 0], pts[:, 1], "-", color=GREY, lw=1)
ax.plot(pts[:, 0], pts[:, 1], "o", color=GREY, ms=3)
ax.plot(pts[::2, 0], pts[::2, 1], "s", mfc="none", mec=BLUE, ms=8, mew=1.3)
def num(x, y, n):
    ax.add_patch(Circle((x, y), 0.0085, fc="white", ec="k", lw=0.9, zorder=6)); ax.text(x, y, str(n), ha="center", va="center", fontsize=7.5, fontweight="bold", zorder=7)
ax.text(start[0], start[1] + 0.012, "start", fontsize=8, ha="center", va="bottom")
num(0.14, start[1] + 0.018, 1); num(cube - 0.022, 0.095, 2); num(cube + 0.03, zg + 0.004, 3); num(cube + 0.022, 0.095, 4)
num((cube + tgt) / 2, zc + 0.018, 5); num(tgt - 0.022, 0.095, 6); num(tgt + 0.03, zg + 0.004, 7); num(tgt + 0.022, 0.095, 8)
ax.plot([0.03], [0.185], "o", color=GREY, ms=3); ax.text(0.04, 0.185, "one step: 2 cm of travel", va="center", fontsize=8)
ax.plot([0.25], [0.185], "s", mfc="none", mec=BLUE, ms=8, mew=1.3); ax.text(0.26, 0.185, "a picture is saved here, with the four steps that follow it", va="center", fontsize=8)
ax.annotate("", xy=(0.19, zg), xytext=(0.19, 0), arrowprops=dict(arrowstyle="<->", color=RED)); ax.text(0.183, zg / 2, "lowest\nallowed\nheight", ha="right", va="center", fontsize=7, color=RED)
ax.plot([0.19, cube], [zg, zg], ":", color=RED, lw=0.8)
fig.savefig(f"{OUT}/fig6_demo.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ Figure 7: fine-tuning
logs = sorted(glob.glob(f"{WORK}/head_final_20_log.csv")) or sorted(glob.glob(f"{WORK}/head_sim2_40_log.csv"))
L = np.loadtxt(logs[0], delimiter=",", skiprows=1)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 2.9))
ax1.semilogy(L[:, 0], L[:, 1], "-o", ms=2.5, color=BLUE, label="training loss"); ax1.semilogy(L[:, 0], L[:, 2], "-s", ms=2.5, color=ORANGE, label="validation loss")
ax1.set_xlabel("training iteration"); ax1.set_ylabel("loss (no unit)"); ax1.legend(fontsize=7.5, loc="lower left"); ax1.grid(alpha=0.3); ax1.set_title("(a) loss", fontsize=9)
ax1.annotate("the curves\nseparate here", xy=(L[3, 0], L[3, 2]), xytext=(1100, 1.3), fontsize=7.5, color=GREY, ha="center", arrowprops=dict(arrowstyle="->", color=GREY))
ax2.plot(L[:, 0], L[:, 3], "-s", ms=2.5, color=ORANGE)
ax2.set_xlabel("training iteration"); ax2.set_ylabel("position error (mm per step)"); ax2.grid(alpha=0.3); ax2.set_ylim(0, None); ax2.set_title("(b) position error on the validation pictures", fontsize=9)
fig.tight_layout()
fig.savefig(f"{OUT}/fig7_finetune.png", dpi=200, bbox_inches="tight"); plt.close(fig)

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
