"""Build labs/lab5-vision-guided-pick/offline_pictures (Lab 5 Rev4, 2026-11-30).

Ten 1280x720 pictures for the no-camera option: the real 2026-11-04 frame exp_probe_30.png
with its red block cut out and pasted at ten known spots. Ground truth: the affine map fitted
to the five 2026-11-04 hardware calibration pairs (lab5_values.txt), plus a small radial term
(8 px at 300 px from the picture centre) so that the students' fit has realistic residuals.
usage: make_offline_pictures.py <repo root> [contact sheet path]
"""
import sys, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

ROOT = sys.argv[1]
SRC = ROOT + '/instructor/hardware-validation/test-logs/2026-11-04_PC17_session/exp_probe_30.png'
OUT = ROOT + '/labs/lab5-vision-guided-pick/offline_pictures'
SHEET = sys.argv[2] if len(sys.argv) > 2 else None

UV = np.array([[615.5,360.8],[489.2,270.6],[467.4,444.3],[662.6,382.7],[396.8,318.3]])
XY = np.array([[0.4421,0.0167],[0.3779,-0.1335],[0.5493,-0.1112],[0.4573,0.0655],[0.4288,-0.2102]])
A_TRUE = np.linalg.lstsq(np.c_[UV, np.ones(5)], XY, rcond=None)[0].T
K_RAD = 8.0 / 300.0**3
def base_to_pixel(xy):
    p = np.linalg.solve(A_TRUE[:, :2], np.asarray(xy, float) - A_TRUE[:, 2])
    d = p - [640, 360]
    return p + K_RAD * d * (d @ d)

X0, X1, Y0, Y1 = 0.35, 0.46, -0.17, 0.02            # pick area, base frame, meters
SPOTS = {'mark1': (X0, Y0), 'mark2': (X1, Y0), 'mark3': (X1, Y1), 'mark4': (X0, Y1),
         'mark5': ((X0+X1)/2, (Y0+Y1)/2),
         'pick_A': (0.38, -0.14), 'pick_B': (0.43, -0.10), 'pick_C': (0.40, -0.03),
         'pick_D': (0.43, -0.01), 'pick_E': (0.385, -0.085)}

def rgb2hsv(img):
    a = img.astype(float) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); d = mx - mn
    h = np.zeros_like(mx); m = d > 0
    i = m & (mx == r); h[i] = ((g - b)[i] / d[i]) % 6
    i = m & (mx == g) & (mx != r); h[i] = (b - r)[i] / d[i] + 2
    i = m & (mx == b) & (mx != r) & (mx != g); h[i] = (r - g)[i] / d[i] + 4
    return h / 6, np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0), mx
def detect_block(img, lo, hi, min_area=200):
    """Port of detect_block.m. Returns centroid (1-based, as MATLAB), number of blobs, area."""
    h, s, v = rgb2hsv(img)
    hm = (h >= lo[0]) & (h <= hi[0]) if lo[0] <= hi[0] else (h >= lo[0]) | (h <= hi[0])
    mask = hm & (s >= lo[1]) & (s <= hi[1]) & (v >= lo[2]) & (v <= hi[2])
    lab, n = ndi.label(mask, structure=np.ones((3, 3)))
    if n == 0: return None, 0, 0
    area = ndi.sum(mask, lab, range(1, n + 1)); keep = np.flatnonzero(area >= min_area) + 1
    if len(keep) == 0: return None, 0, 0
    k = keep[np.argmax(area[keep - 1])]
    cy, cx = ndi.center_of_mass(lab == k)
    return np.array([cx + 1, cy + 1]), len(keep), int(area[k - 1])
def measure(img, u, v):
    """As measure_color.m: 5 x 5 patch averaged in RGB, then converted."""
    c, r = int(round(u)) - 1, int(round(v)) - 1
    rgb = img[r-2:r+3, c-2:c+3].reshape(-1, 3).mean(0) / 255
    return colorsys.rgb_to_hsv(*rgb)

src = np.asarray(Image.open(SRC).convert('RGB')).astype(float)
LO, HI = [0.95, 0.50, 0.30], [0.05, 1.00, 1.00]
c0, _, _ = detect_block(src.astype(np.uint8), LO, HI)
cu, cv = int(round(c0[0])) - 1, int(round(c0[1])) - 1
HW = 62                                                   # half window around the block
win = src[cv-HW:cv+HW, cu-HW:cu+HW]
# alpha: everything in the window that is not table (the block, its dark sides, its soft shadow)
h, s, v = rgb2hsv(win.astype(np.uint8))
core = (((h > 0.9) | (h < 0.1)) & (s > 0.35) & (v > 0.18))
core = ndi.binary_fill_holes(ndi.binary_closing(core, iterations=3))
lab, n = ndi.label(core); core = lab == (np.argmax(ndi.sum(core, lab, range(1, n + 1))) + 1)
alpha = ndi.gaussian_filter(ndi.binary_dilation(core, iterations=3).astype(float), 1.5)
alpha[[0, -1], :] = 0; alpha[:, [0, -1]] = 0
# backdrop: original block replaced by table texture taken from just right of it
back = src.copy()
donor = src[cv-HW:cv+HW, cu+2*HW-10:cu+4*HW-10]
era = ndi.gaussian_filter(ndi.binary_dilation(core, iterations=17).astype(float), 4)[..., None]
back[cv-HW:cv+HW, cu-HW:cu+HW] = era * donor + (1 - era) * win
# small pieces of pale masking tape at the five marks (covered by the block when it is there)
bk = Image.fromarray(back.astype(np.uint8)); dr = ImageDraw.Draw(bk)
for k in range(1, 6):
    u, w_ = base_to_pixel(SPOTS['mark%d' % k]); dr.rectangle([u-7, w_-7, u+7, w_+7], fill=(196, 190, 150))
back = np.asarray(bk.filter(ImageFilter.GaussianBlur(0.8))).astype(float)

off = c0 - 1 - [cu, cv]                                   # sub-pixel centroid inside the window
rng = np.random.default_rng(5)
rows = []
import os; os.makedirs(OUT, exist_ok=True)
for name, xy in SPOTS.items():
    tu, tv = base_to_pixel(xy) - 1 - off                  # where the window centre goes (0-based)
    iu, iv = int(round(tu)), int(round(tv))
    img = back.copy()
    reg = img[iv-HW:iv+HW, iu-HW:iu+HW]
    # brightness of the pasted block follows the local table brightness a little
    img[iv-HW:iv+HW, iu-HW:iu+HW] = alpha[..., None] * win + (1 - alpha[..., None]) * reg
    img = np.clip(img + rng.normal(0, 1.2, img.shape), 0, 255).astype(np.uint8)
    Image.fromarray(img, 'RGB').save(f'{OUT}/{name}.png', optimize=True)
    uv, n, area = detect_block(img, LO, HI)
    rows.append((name, xy, uv, n, area, img))

print('A_true =', np.array2string(A_TRUE, precision=6))
print('pick area corners (base, m):', (X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))
print('%-7s %8s %8s %8s %8s %5s %6s' % ('name', 'X', 'Y', 'u', 'v', 'blobs', 'area'))
for name, xy, uv, n, area, _ in rows:
    print('%-7s %8.4f %8.4f %8.1f %8.1f %5d %6d' % (name, xy[0], xy[1], uv[0], uv[1], n, area))
cal = rows[:5]
UVc = np.array([r[2] for r in cal]); XYc = np.array([r[1] for r in cal])
M = np.c_[UVc, np.ones(5)]; A = np.linalg.lstsq(M, XYc, rcond=None)[0].T
res = np.linalg.norm(XYc - M @ A.T, axis=1) * 1000
print('fit residuals (mm):', np.round(res, 2), ' RMS %.2f mm' % np.sqrt(np.mean(res**2)))
for name, xy, uv, *_ in rows[5:]:
    p = A @ [uv[0], uv[1], 1]
    print('%s predicted X %.4f Y %.4f  error %.2f mm' % (name, p[0], p[1], np.linalg.norm(p - xy) * 1000))
img5 = rows[4][5]; uv5 = rows[4][2]
hb = measure(img5, *uv5); ht = measure(img5, uv5[0] + 70, uv5[1])
print('block h s v: %.2f %.2f %.2f   table h s v: %.2f %.2f %.2f' % (*hb, *ht))
h0 = round(hb[0], 2); s0 = round(hb[1], 2); v0 = round(hb[2], 2)
lo = [(h0 - 0.05) % 1, max(s0 - 0.3, 0.1), max(v0 - 0.3, 0.1)]; hi = [(h0 + 0.05) % 1, 1, 1]
print('rule thresholds', np.round(lo, 2), np.round(hi, 2), 'blobs per picture:',
      [detect_block(r[5], lo, hi)[1] for r in rows],
      'centroid shift px:', np.round(max(np.linalg.norm(detect_block(r[5], lo, hi)[0] - r[2]) for r in rows), 2))
if SHEET:
    sh = Image.new('RGB', (5 * 640, 2 * 360))
    for i, r in enumerate(rows):
        t = Image.fromarray(r[5]).resize((640, 360)); ImageDraw.Draw(t).text((8, 6), r[0], fill=(255, 255, 0))
        sh.paste(t, ((i % 5) * 640, (i // 5) * 360))
    sh.save(SHEET)
