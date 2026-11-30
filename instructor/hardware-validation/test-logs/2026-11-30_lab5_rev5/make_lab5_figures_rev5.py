"""Draw the figures of the Lab 5 manual Rev5 (Rev4 script; only panel (a) of fig_camera_view changed:
it now shows the 2026-11-30 picture, base at the top left, white sheet).
usage: make_lab5_figures_rev5.py <exp_probe_30.png> <out dir> <s1_imaging_pose_view.png>
  fig_camera_view.png  what a good camera picture looks like (Part 1)
  fig_hsv.png          HSV as a cylinder: hue wheel in degrees and on MATLAB's 0 to 1 scale, plus the three bars
  fig_detection.png    picture, mask with its blobs, result (real frame exp_probe_30.png, 2026-11-04)
The other figures are unchanged from Rev3 (../2026-11-25_lab5_rev3/make_lab5_figures.py)."""
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Wedge, Polygon
from matplotlib.colors import hsv_to_rgb, rgb_to_hsv
from PIL import Image
from scipy import ndimage

FRAME, OUT, FRAME5 = sys.argv[1], sys.argv[2], sys.argv[3]
BLUE, ORANGE, GRAY, DARK = (0.25, 0.45, 0.75), (0.85, 0.33, 0.10), (0.35, 0.35, 0.35), (0.1, 0.2, 0.45)
YEL, GREEN, RED = (1.0, 0.85, 0.3), (0.0, 0.45, 0.15), (0.75, 0.1, 0.1)
TABLE = (0.16, 0.18, 0.19)
plt.rcParams.update({'font.family': 'Helvetica', 'font.size': 13})

def save(fig, name):
    fig.savefig(f'{OUT}/{name}', dpi=200, bbox_inches='tight', pad_inches=0.08, facecolor='w')
    plt.close(fig)

def note(ax, text, xy, xytext, color='w', **k):
    ax.annotate(text, xy=xy, xytext=xytext, color=color, fontsize=12,
                arrowprops=dict(arrowstyle='-|>', color=color, lw=1.8), **k)

# ------------------------------------------------------------------ camera view (Part 1)
PICK = (480, 215, 200, 150)            # u0, v0, width, height in pixels (about 20 cm x 15 cm at 1 mm per pixel)

PICK5 = (375, 201, 162, 203)           # Rev5 panel (a): corners at the 2026-11-30 calibration spots

def pick_area(ax, u0, v0, w, h, fs=11, r=13, ec=YEL):
    ax.add_patch(Rectangle((u0, v0), w, h, fc='none', ec=ec, lw=2.2, ls='--', zorder=5))
    marks = [(u0, v0), (u0 + w, v0), (u0 + w, v0 + h), (u0, v0 + h), (u0 + w / 2, v0 + h / 2)]
    for k, (x, y) in enumerate(marks):
        ax.add_patch(Circle((x, y), r, fc=YEL, ec='k', lw=1, zorder=6))
        ax.text(x, y, str(k + 1), color='k', fontsize=fs, fontweight='bold', ha='center', va='center', zorder=7)
    return marks

def fig_camera_view():
    img = np.array(Image.open(FRAME5).convert('RGB'))
    fig = plt.figure(figsize=(10.5, 4.6))
    x0, x1, y0, y1 = 0, 1010, 0, 720
    a = fig.add_axes([0.0, 0.0, 0.56, 0.92])
    a.imshow(img[y0:y1, x0:x1], extent=[x0, x1, y1, y0]); a.set_xticks([]); a.set_yticks([])
    a.set_title('(a) A real camera picture', fontsize=13, pad=5)
    K = (0.1, 0.1, 0.1)
    pick_area(a, *PICK5, ec=ORANGE)                # the area calibrated on 2026-11-30 (spots at these pixels)
    a.text(PICK5[0] + PICK5[2] / 2, PICK5[1] + PICK5[3] + 20, 'pick area with marks 1 to 5\n(drawn in for this example)',
           color=ORANGE, fontsize=11.5, ha='center', va='top', fontweight='bold')
    note(a, 'robot base', (95, 150), (430, 60), color=K, ha='center', va='center')
    note(a, 'block', (575, 372), (700, 420), color=K, ha='left', va='center')
    a.text(650, 80, 'white sheet taped\nto the table', color=K, fontsize=12, ha='left', va='center')
    a.text(150, 650, 'table', color='w', fontsize=12, ha='center')
    # schematics: the whole picture, seen as the camera sees it
    def scene(pos, title, ok, pts, caption):
        ax = fig.add_axes(pos); ax.set_aspect('equal'); ax.axis('off')
        ax.add_patch(Rectangle((0, 0), 1280, 720, fc=TABLE, ec='k', lw=2))
        u0, v0, w, h = 430, 250, 420, 300
        pick_area(ax, u0, v0, w, h, fs=10, r=30)
        ax.add_patch(Wedge((640, 0), 95, 0, 180, fc=BLUE, ec=DARK, lw=2, zorder=8))      # base at the top edge
        p = np.array(pts)
        ax.plot(p[:, 0], p[:, 1], color=BLUE, lw=11, solid_capstyle='round', solid_joinstyle='round', zorder=9)
        ax.plot(p[1:-1, 0], p[1:-1, 1], 'o', ms=13, mfc='w', mec=DARK, mew=2, zorder=10)
        d = p[-1] - p[-2]; d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]])       # gripper at the last point
        g = p[-1]
        ax.add_patch(Polygon([g - n * 45, g + n * 45, g + n * 45 + d * 90, g - n * 45 + d * 90], fc=(0.25, 0.25, 0.25), ec='k', lw=1.5, zorder=10))
        col = GREEN if ok else RED
        ax.set_title(title, fontsize=13, pad=4, color=col, fontweight='bold')
        ax.text(1235, 665, '✓' if ok else '✗', color=(0.3, 0.9, 0.4) if ok else (1.0, 0.35, 0.3), fontsize=30,
                fontweight='bold', ha='right', va='bottom', fontfamily='DejaVu Sans', zorder=12)
        ax.text(640, 745, caption, fontsize=11.5, ha='center', va='top')
        ax.set_xlim(-10, 1290); ax.set_ylim(730, -10)
        return ax
    b = scene([0.60, 0.53, 0.40, 0.37], '(b) Acceptable', True, [(640, 20), (470, 60), (250, 120), (130, 300)],
              'arm visible at the edge, nothing over the pick area')
    b.text(215, 500, 'arm and\ngripper', color='w', fontsize=11, ha='center', va='center')
    b.text(770, 65, 'robot base', color='w', fontsize=11, ha='left', va='center')
    c = scene([0.60, 0.04, 0.40, 0.37], '(c) Not acceptable', False, [(640, 20), (780, 130), (690, 250), (640, 330)],
              'the gripper hides mark 5 and part of the pick area')
    save(fig, 'fig_camera_view.png')

# ------------------------------------------------------------------ HSV: wheel and bars
def fig_hsv():
    fig = plt.figure(figsize=(10.5, 4.7))
    # hue wheel: the HSV cylinder seen from above
    ax = fig.add_axes([0.0, 0.02, 0.40, 0.80]); ax.set_aspect('equal'); ax.axis('off')
    n = 600
    y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]
    r = np.hypot(x, y); hue = (np.arctan2(y, x) / (2 * np.pi)) % 1.0
    rgba = np.dstack([hsv_to_rgb(np.dstack([hue, np.clip(r, 0, 1), np.ones_like(r)])), (r <= 1.0).astype(float)])
    ax.imshow(rgba, extent=[-1, 1, -1, 1], interpolation='bilinear', zorder=1)
    ax.add_patch(Circle((0, 0), 1.0, fc='none', ec='k', lw=1.5, zorder=3))
    for deg, name in [(0, 'red'), (60, 'yellow'), (120, 'green'), (180, 'cyan'), (240, 'blue'), (300, 'magenta')]:
        t = np.deg2rad(deg); c, s = np.cos(t), np.sin(t)
        ax.plot([1.0 * c, 1.06 * c], [1.0 * s, 1.06 * s], color='k', lw=1.5, zorder=3)
        ha = 'left' if c > 0.3 else ('right' if c < -0.3 else 'center')
        va = 'bottom' if s > 0.3 else ('top' if s < -0.3 else 'center')
        ax.text(1.11 * c, 1.11 * s, '%s\n%d° = %.2f' % (name, deg, deg / 360), fontsize=11.5, ha=ha, va=va, linespacing=1.15)
    # red band 0.95 to 0.05 (342 to 18 degrees) crosses zero
    ax.add_patch(Wedge((0, 0), 1.0, -18, 18, width=1.0, fc='none', ec='k', lw=2.2, zorder=4))
    ax.text(0.50, -0.40, 'red band:\n0.95 to 0.05\n(342\u00b0 to 18\u00b0)', fontsize=10.5, ha='center', va='center', zorder=5)
    # saturation along the radius
    ax.annotate('', xy=(-0.64, 0.64), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color='k', lw=1.8), zorder=5)
    ax.text(-0.25, 0.39, 'saturation 0 to 1', fontsize=10.5, rotation=-45, ha='center', va='center', zorder=5)
    # direction of increasing hue
    th = np.deg2rad(np.linspace(196, 224, 30))
    ax.plot(1.38 * np.cos(th), 1.38 * np.sin(th), color='k', lw=1.5, clip_on=False)
    ax.annotate('', xy=(1.38 * np.cos(th[-1] + 0.05), 1.38 * np.sin(th[-1] + 0.05)), xytext=(1.38 * np.cos(th[-1]), 1.38 * np.sin(th[-1])),
                arrowprops=dict(arrowstyle='-|>', color='k', lw=1.5), annotation_clip=False)
    ax.text(-1.50, -0.62, 'hue', fontsize=11.5, ha='right', va='center', style='italic')
    ax.set_xlim(-1.62, 1.62); ax.set_ylim(-1.42, 1.42)
    fig.text(0.20, 0.955, '(a) The HSV cylinder seen from above', ha='center', va='center', fontsize=13)
    fig.text(0.20, 0.885, 'hue = angle, saturation = distance from the center,\nvalue = height in the cylinder (bright top shown)',
             ha='center', va='center', fontsize=10.5, style='italic')
    # bars
    L, Wd, n = 0.56, 0.42, 720
    fig.text(L + Wd / 2 - 0.05, 0.955, '(b) The three channels as MATLAB stores them, each from 0 to 1', ha='center', va='center', fontsize=13)
    hx = fig.add_axes([L, 0.60, Wd, 0.12])
    hue = np.linspace(0, 1, n)
    hx.imshow(hsv_to_rgb(np.dstack([hue[None, :].repeat(40, 0), np.ones((40, n)), np.ones((40, n))])), aspect='auto', extent=[0, 1, 0, 1])
    hx.set_yticks([]); hx.set_xticks(np.arange(0, 1.01, 0.1)); hx.tick_params(labelsize=10.5)
    hx.set_xticklabels(['0', '0.1', '0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8', '0.9', '1'])
    top = hx.twiny(); top.set_xlim(0, 1); top.set_xticks(np.arange(0, 361, 60) / 360)
    top.set_xticklabels(['%d°' % d for d in range(0, 361, 60)]); top.tick_params(labelsize=10.5, pad=1)
    top.xaxis.set_ticks_position('bottom'); top.spines['bottom'].set_position(('outward', 24)); top.spines['top'].set_visible(False)
    def band(lo, hi, label=None, at=None, ha='center'):
        y0 = 1.22
        hx.plot([lo, lo, hi, hi], [y0 - 0.14, y0, y0, y0 - 0.14], color='k', lw=2.2, clip_on=False)
        if label: hx.text((lo + hi) / 2 if at is None else at, y0 + 0.12, label, ha=ha, va='bottom', fontsize=10.5, clip_on=False)
    band(0.0, 0.05, 'red: 0 to 0.05 ...', at=-0.01, ha='left'); band(0.95, 1.0, '... and 0.95 to 1', at=1.01, ha='right')
    band(0.25, 0.45, 'green:\n0.25 to 0.45'); band(0.55, 0.70, 'blue:\n0.55 to 0.70')
    fig.text(L - 0.012, 0.66, 'Hue (h)', ha='right', va='center', fontsize=12.5, fontweight='bold')
    for k, (name, lab0, lab1) in enumerate([('Saturation (s)', 'gray, washed out', 'pure, vivid color'), ('Value (v)', 'dark', 'bright')]):
        bx = fig.add_axes([L, 0.29 - 0.20 * k, Wd, 0.10])
        xx = np.linspace(0, 1, n)[None, :].repeat(30, 0)
        hsv = np.dstack([np.full_like(xx, 0.03), xx, np.ones_like(xx)]) if k == 0 else np.dstack([np.full_like(xx, 0.03), np.ones_like(xx), xx])
        bx.imshow(hsv_to_rgb(hsv), aspect='auto', extent=[0, 1, 0, 1]); bx.set_yticks([]); bx.set_xticks([0, 0.25, 0.5, 0.75, 1]); bx.tick_params(labelsize=10.5)
        bx.set_xticklabels(['0', '0.25', '0.5', '0.75', '1'])
        fig.text(L - 0.012, 0.34 - 0.20 * k, name, ha='right', va='center', fontsize=12.5, fontweight='bold')
        bx.text(0.015, 0.5, lab0, ha='left', va='center', fontsize=10.5, color='k' if k == 0 else 'w')
        bx.text(0.985, 0.5, lab1, ha='right', va='center', fontsize=10.5, color='w' if k == 0 else 'k')
    save(fig, 'fig_hsv.png')

# ------------------------------------------------------------------ detection: picture, mask and blobs, result
def threshold(img, lo, hi):
    """The mask of detect_block.m before the size filter: HSV band, hue wraps when lo > hi."""
    hsv = rgb_to_hsv(img.astype(float) / 255.0); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    hm = (h >= lo[0]) & (h <= hi[0]) if lo[0] <= hi[0] else (h >= lo[0]) | (h <= hi[0])
    return hm & (s >= lo[1]) & (s <= hi[1]) & (v >= lo[2]) & (v <= hi[2])

def fig_detection():
    img = np.array(Image.open(FRAME).convert('RGB'))
    raw = threshold(img, (0.95, 0.50, 0.30), (0.05, 1.0, 1.0))
    lab, nb = ndimage.label(raw, structure=np.ones((3, 3)))                  # 8-connected, like bwareaopen / regionprops
    area = ndimage.sum(raw, lab, range(1, nb + 1)).astype(int)
    cen = [tuple(np.array(ndimage.center_of_mass(lab == k + 1))[::-1] + 1) for k in range(nb)]      # (u, v), 1-based like MATLAB
    big = int(np.argmax(area)); uv = cen[big]
    keep = np.isin(lab, 1 + np.flatnonzero(area >= 200))
    print('blobs before the size filter:', sorted(zip(area.tolist(), [(round(c[0], 1), round(c[1], 1)) for c in cen]), reverse=True))
    print('kept (>= 200 px): %d blob(s); centroid u=%.1f v=%.1f, area %d px' % (ndimage.label(keep)[1], uv[0], uv[1], area[big]))
    over = img.astype(float).copy(); over[keep] = 0.45 * over[keep] + 0.55 * np.array([0, 60, 255]); over = over.astype(np.uint8)
    x0, x1, y0, y1 = 150, 900, 60, 720
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 4.1), gridspec_kw={'wspace': 0.04})
    a, b, c = axs
    for ax, im, ttl in ((a, img, '(a) The camera picture'), (b, np.dstack([raw * 255] * 3).astype(np.uint8), '(b) The mask and its blobs'),
                        (c, over, '(c) The result (MATLAB Figure 2)')):
        ax.imshow(im[y0:y1, x0:x1], extent=[x0, x1, y1, y0], interpolation='nearest'); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(ttl, fontsize=13, pad=5)
    note(a, 'red block', (535, 600), (700, 500), ha='center')
    note(a, 'teal block', (283, 548), (283, 640), ha='center', va='center')
    note(a, 'red rings on two posts', (497, 183), (560, 300), ha='center', va='center')
    a.annotate('', xy=(836, 153), xytext=(640, 282), arrowprops=dict(arrowstyle='-|>', color='w', lw=1.8))
    # (b) outline every blob and give its area
    sl = ndimage.find_objects(lab)
    small = [k for k in range(nb) if k != big]
    s = sl[big]; pad = 14
    b.add_patch(Rectangle((s[1].start - pad, s[0].start - pad), s[1].stop - s[1].start + 2 * pad, s[0].stop - s[0].start + 2 * pad, fc='none', ec=YEL, lw=1.8))
    b.text(uv[0], sl[big][0].start - 30, 'largest blob: the block\n%d px' % area[big], color=YEL, fontsize=12, ha='center', va='bottom')
    for k in small:
        b.add_patch(Circle(cen[k], 22, fc='none', ec=(1.0, 0.45, 0.35), lw=1.8))
    # the two blobs on the left post sit 8 px apart: one label for the pair, one for the far blob
    left = sorted([k for k in small if cen[k][0] < 600], key=lambda k: -area[k]); right = [k for k in small if cen[k][0] >= 600]
    col = (1.0, 0.6, 0.5)
    if left:
        b.text(cen[left[0]][0] - 34, cen[left[0]][1], ' and '.join('%d px' % area[k] for k in left), color=col, fontsize=11.5, ha='right', va='center')
    for k in right:
        b.text(cen[k][0], cen[k][1] + 34, '%d px' % area[k], color=col, fontsize=11.5, ha='center', va='top')
    b.text(525, 300, 'small blobs (the red rings),\nunder minAreaPx = 200:\nignored', color=col, fontsize=12, ha='center', va='center')
    b.text(165, 705, 'white = pixels\nthat passed\nthe thresholds', color='w', fontsize=11, ha='left', va='bottom')
    # (c)
    c.plot(uv[0], uv[1], '+', color='r', ms=24, mew=3)
    note(c, 'red cross = centroid\nu = %.1f, v = %.1f' % uv, (uv[0] + 10, uv[1] - 16), (uv[0] - 40, uv[1] - 230), ha='center')
    note(c, 'tinted pixels =\nthe mask after\nthe size filter', (uv[0] - 34, uv[1] + 6), (190, 630), ha='left', va='center')
    save(fig, 'fig_detection.png')

for f in (fig_camera_view, fig_hsv, fig_detection): f()
for name in ('fig_camera_view.png', 'fig_hsv.png', 'fig_detection.png'):
    print(name, Image.open(f'{OUT}/{name}').size)
