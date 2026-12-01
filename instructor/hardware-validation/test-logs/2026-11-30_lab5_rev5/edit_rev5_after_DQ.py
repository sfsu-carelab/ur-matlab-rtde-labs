"""Lab 5 Rev5, 2026-12-01: edits made directly in Dr. Quintero's edited Rev5 (his Box file of
2026-11-30 22:58, copy here as Lab5_Rev5_as_edited_by_DQ.docx, gitignored).
usage: edit_rev5_after_DQ.py <Lab5_Rev5_as_edited_by_DQ.docx> <figures dir> <out docx>   (needs dx.py)"""
import sys, zipfile, hashlib
from lxml import etree
from dx import *

SRC, FIGS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
zin = zipfile.ZipFile(SRC)
doc = etree.fromstring(zin.read('word/document.xml'))
body = doc.find('w:body', ns)
P = [p for p in doc.iter(w('p'))]

def find(start):
    hits = [p for p in P if text_of(p).startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    return hits[0]
def swap(p, old, new, unique=True):
    """Replace old by new once in paragraph p, also when Word split old over several runs."""
    ts = [x for x in p.iter(w('t'))]
    full = ''.join(x.text or '' for x in ts)
    assert full.count(old) == 1 or (not unique and old in full), (old, full.count(old), full[:60])
    i0 = full.index(old); i1 = i0 + len(old); pos = 0; first = True
    for x in ts:
        s = x.text or ''; a, b = pos, pos + len(s); pos = b
        if b <= i0 or a >= i1: continue
        keep_l = s[:max(0, i0 - a)]; keep_r = s[max(0, i1 - a):]
        x.text = keep_l + (new if first else '') + keep_r; first = False
        x.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')

# 1. the two wording spots
swap(find('The camera (e.g., an Intel RealSense'), 'Potential alternatives:', 'Two notes on the connection:')
setpar(find('A USB 2.0 port or cable'), 'On a USB 2.0 port or cable the camera is listed but never delivers a picture.')
swap(find('Image Pose:'), 'Image Pose:', 'Imaging Pose:')

setpar(find('A USB 3.0 cable with a USB-A plug'), 'A USB 3.0 cable with a USB-A plug in a USB 3.0 port (blue plastic tongue, or marked SS) can be used instead.')
swap(find('Type MATLAB function webcamlist'), ' If more than two RealSense names are listed, a second camera is plugged in: unplug it, because the scripts open the first RGB camera in the list.', '')

# 2. UR_GoTo with conventional function syntax (Dr. Quintero, 2026-11-30)
n = 0
for p_ in P:
    for name in ('ready', 'imaging', 'place'):
        while 'UR_GoTo ' + name in text_of(p_):
            swap(p_, 'UR_GoTo ' + name, "UR_GoTo('%s')" % name, unique=False); n += 1
print('UR_GoTo calls rewritten:', n)
swap(find('Test the two moves once'), 'The command prints', 'This calls the function UR_GoTo with the name of the pose as its input. It prints')

# 3. why five spots
anchor = find('You now collect the five pairs')
why = para('**Why five spots, and not two?** The map has six unknown constants, and every spot supplies two equations, one for $X$ and one for $Y$. Two spots give only four equations, which cannot fix six constants. Two spots would be enough only if the picture had exactly the same scale in both directions and no skew, and a camera that does not look perfectly straight down has neither: its scale along $u$ typically differs from its scale along $v$ by a few percent. Three spots that do not lie on one line are the minimum. They give six equations for six constants, so the map passes exactly through all three spots, every residual is zero, and an error in one touch goes straight into the map with no sign that anything is wrong. Every spot beyond the third adds two equations more than are needed. The least-squares fit then averages out the small errors of the individual touches, and the residuals are no longer zero, so they show how well the spots agree with each other. Five is therefore a practical choice and not a special number: the four corners and the center surround the area in which you pick, they leave four spare equations as a check, and they take only a few minutes to collect. More spots would improve the map a little further.')
anchor.addnext(why)

# 4. Figure 3: the block now lies inside the drawn pick area
swap(find('Figure 3:'), 'A pick area with its five marks is drawn in as an example.', 'A pick area with its five marks is drawn in as an example, with the block lying inside it.')

# 5. Part 6: the method outside this lab
depth = find('The D435i or D435if also measures depth')
depth.addnext(para('**Using this in your own project.** Nothing in the method of this lab is tied to this robot or to this camera. Any camera that MATLAB can read, including an inexpensive USB webcam, can be calibrated in the same way against any machine that reports where its tool is: a robot arm, a 3D printer, a pen plotter or a CNC table. Two conditions must hold, the ones of Q1: the camera does not move, and the objects lie on one flat surface. The steps are the ones you have just done. Find the object by a color threshold, put it at a few known spots that surround the work area, fit the map with `fit_pixel_to_base`, and convert every later pixel position with `pixel_to_base`. The functions `detect_block`, `fit_pixel_to_base` and `pixel_to_base` do not use the robot or the RealSense camera, so you can copy them into your own project unchanged.'))

txt = ' '.join(text_of(p) for p in doc.iter(w('p')))
for bad in ('jog', 'Jog', 'tape mark', '—', 'UR_GoTo ready', 'UR_GoTo imaging', 'UR_GoTo place', 'Image Pose', 'Potential alternatives', 'tested', 'test setup', 'second camera is plugged'):
    assert bad not in txt, bad

new_fig = open(f'{FIGS}/fig_camera_view.png', 'rb').read()
zout = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED); swapped = 0
for info in zin.infolist():
    data = zin.read(info.filename)
    if info.filename == 'word/document.xml':
        data = b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + etree.tostring(doc, encoding='UTF-8')
    if info.filename == 'word/media/image3.png':
        assert hashlib.md5(data).hexdigest() == '4f096d5af71c41bac89f822c18569709'      # the Rev5 camera-view figure
        data = new_fig; swapped += 1
    zout.writestr(info, data)
zout.close(); assert swapped == 1; print('wrote', OUT)
