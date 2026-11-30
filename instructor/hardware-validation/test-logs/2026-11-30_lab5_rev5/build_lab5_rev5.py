"""Build the Lab 5 manual Rev5 from Dr. Quintero's edited Rev3 (../2026-11-30_lab5_rev4/Lab5_Rev3_as_edited_by_DQ.docx).
Rev4 builder plus the changes of the 2026-11-30 hardware session (see HANDOFF-NOTES.md here).
usage: build_lab5_rev5.py <Lab5_Rev3_as_edited_by_DQ.docx> <figures dir> <out docx>   (needs dx.py)"""
import copy, struct, sys, zipfile
from lxml import etree
from dx import *

SRC, FIGS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
zin = zipfile.ZipFile(SRC)
doc = etree.fromstring(zin.read('word/document.xml'))
numx = etree.fromstring(zin.read('word/numbering.xml'))
rels = etree.fromstring(zin.read('word/_rels/document.xml.rels'))
body = doc.find('w:body', ns)
B = list(body)                         # original elements, addressed by their Rev3 index
RNS = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
SERVER = '`URServerScript_Robotiq2F_PolyScopeX.script`'

def expect(i, start):
    t = text_of(B[i])
    assert t.startswith(start), (i, t[:80])
def settext(i, start, markup, kind=''):
    expect(i, start); setpar(B[i], markup, kind)
def drop(i, start):
    expect(i, start); body.remove(B[i])
def fixrun(i, old, new):
    hits = [t for t in B[i].iter(w('t')) if old in (t.text or '')]
    assert len(hits) == 1, (i, old, len(hits))
    hits[0].text = hits[0].text.replace(old, new)
def P(markup, ind=None, kind=''):
    p = para(markup, kind=kind)
    if ind:
        pr = etree.Element(w('pPr')); p.insert(0, pr); x = etree.SubElement(pr, w('ind')); x.set(w('left'), str(ind))
    return p
def bullet(markup): return para(markup, style='ListBullet')
def code(text, indent=720):
    p = codeline(text); pr = etree.Element(w('pPr')); p.insert(0, pr)
    sp = etree.SubElement(pr, w('spacing')); sp.set(w('after'), '0')
    x = etree.SubElement(pr, w('ind')); x.set(w('left'), str(indent)); return p
def after(el, *new):
    for n in new: el.addnext(n); el = n
    return el
def numid_of(i): return int(B[i].find('w:pPr/w:numPr/w:numId', ns).get(w('val')))
def step(markup, nid): return para(markup, style='ListNumber', numid=nid)
def newlist():
    nid = max(int(n.get(w('numId'))) for n in numx.findall('w:num', ns)) + 1
    n = etree.SubElement(numx, w('num')); n.set(w('numId'), str(nid))
    a = etree.SubElement(n, w('abstractNumId')); a.set(w('val'), '7')
    o = etree.SubElement(n, w('lvlOverride')); o.set(w('ilvl'), '0')
    s = etree.SubElement(o, w('startOverride')); s.set(w('val'), '1')
    return nid

ex_tbl = B[88]
def table(widths, header, rows):
    t = etree.Element(w('tbl')); t.append(copy.deepcopy(ex_tbl.find(w('tblPr'))))
    g = etree.SubElement(t, w('tblGrid'))
    for x in widths: c = etree.SubElement(g, w('gridCol')); c.set(w('w'), str(x))
    for r, cells in enumerate([header] + rows):
        tr = etree.SubElement(t, w('tr'))
        if r == 0:
            trp = etree.SubElement(tr, w('trPr')); c = etree.SubElement(trp, w('cnfStyle')); c.set(w('val'), '100000000000')
        for k, (x, cell) in enumerate(zip(widths, cells)):
            tc = etree.SubElement(tr, w('tc')); tp = etree.SubElement(tc, w('tcPr'))
            if k == 0: c = etree.SubElement(tp, w('cnfStyle')); c.set(w('val'), '001000000000')
            cw = etree.SubElement(tp, w('tcW')); cw.set(w('w'), str(x)); cw.set(w('type'), 'dxa')
            tc.append(para(cell))
    return t

media = {}
ex_pic = B[17]
_k = [0]
def figure(fname, descr, width_in):
    _k[0] += 1; k = _k[0]
    data = open(f'{FIGS}/{fname}', 'rb').read()
    wpx, hpx = struct.unpack('>II', data[16:24])
    cx = int(width_in * 914400); cy = int(cx * hpx / wpx)
    rid = f'rId{200 + k}'; name = f'rev5_{fname}'
    media[f'word/media/{name}'] = data
    r = etree.SubElement(rels, '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship')
    r.set('Id', rid); r.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'); r.set('Target', f'media/{name}')
    p = copy.deepcopy(ex_pic)
    for br in p.iter(w('lastRenderedPageBreak')): br.getparent().remove(br)
    for el in p.iter():
        if el.tag.endswith('}extent') or el.tag.endswith('}ext'):
            if el.get('cx'): el.set('cx', str(cx)); el.set('cy', str(cy))
        if el.tag.endswith('}docPr'): el.set('id', str(900 + k)); el.set('name', f'Picture {900 + k}'); el.set('descr', descr[:250])
        if el.tag.endswith('}cNvPr'): el.set('name', name)
        if el.tag.endswith('}blip'): el.set(RNS + 'embed', rid)
        for a in list(el.attrib):
            if a.endswith('}anchorId') or a.endswith('}editId') or a.endswith('}paraId') or a.endswith('}textId'): del el.attrib[a]
    return p

# ===================================================================================== TITLE BLOCK
expect(2, 'Accompanying MATLAB file(s):')
for c in B[2].findall(w('r'))[1:]: B[2].remove(c)
for e in inline('  `lab5_settings.m` (the only file you edit), `UR_VisionPick_Lab.m`, `UR_CalibrateCamera.m`, `UR_GoTo.m`, `measure_color.m`, `test_vision_offline.m`, and the helper files `capture_realsense.m`, `lab5_picture.m`, `move_to_joints.m`, `detect_block.m`, `fit_pixel_to_base.m`, `pixel_to_base.m`. Also in the folder: ' + SERVER + ' (runs on the robot), and for Appendix A the folder `offline_pictures` and `URServerScript_URSim_NoGripper.script`.'):
    B[2].append(e)

settext(4, 'In Lab 4 the robot', 'In the Pick and Place lab (Lab 4) the robot picked up a cube from a position that you typed in by hand. In this lab a camera supplies that position. A camera fixed above the table takes a picture of the workspace, MATLAB finds a colored block in the picture, and a calibration that you build converts the position of the block in the picture into robot base coordinates. The robot then picks the block up wherever it lies inside the calibrated area.')

# ===================================================================================== OBJECTIVES (his HSV bullets, corrected to the scale MATLAB uses)
settext(8, 'Hue tracks', 'Hue is the color family. It is the angle around the cylinder, from 0 to 360 degrees (red at 0, green at 120, blue at 240). MATLAB divides the angle by 360, so in this lab hue runs from 0 to 1 (red 0, green 0.33, blue 0.67).')
settext(9, 'Saturation describes', 'Saturation is the purity of the color, from 0 to 1. Toward 0 the color turns gray, and at 1 it is a pure, vivid color.')
settext(10, 'Value describes', 'Value is the brightness, from 0 to 1 in MATLAB. At 0 the pixel is black, and at 1 the color is as bright as it can be.')

# ===================================================================================== BACKGROUND
fixrun(16, ', but is a preferred setup', ', although that is the preferred setup')
settext(26, 'The camera supplies only',
    'The camera supplies only $X$ and $Y$. The height of the pick and the orientation of the gripper are taught once: you record one reference pick pose with the gripper on a block, and for every pick the script keeps that pose and replaces only its $X$ and $Y$. Table 1 lists the files of this lab. The scripts also call six robot functions of the MathWorks support package for you: `urRTDEClient` opens the connection to the robot, `readJointConfiguration` returns the six joint angles, `readCartesianPose` returns the position and orientation of the tool flange, `sendJointConfigurationAndWait` makes one joint move in a set time, `readMotionStatus` tells whether a move is still being executed, and `actuateGripper` opens or closes the gripper. You do not type any of these calls yourself.')
settext(27, 'Table 1:', '**Table 1:** MATLAB files of this lab', kind='ic')
expect(28, 'File and call')
new_t1 = table([3900, 4740], ['File and call', 'What it does'], [
    ['`lab5_settings.m`', 'The only file that you edit. It holds every value that you measure or choose in this lab (poses, thresholds, calibration). All the scripts below read their values from it.'],
    ['`UR_VisionPick_Lab`', 'The main script. It runs in four stages and stops at the first stage whose values are still missing, so you run the same script again and again as the lab progresses.'],
    ['`UR_CalibrateCamera`', 'Guides you through the calibration of Part 4 in the Command Window. It reads the camera and the robot. It opens the gripper when it starts, and it moves the arm only when you type `go`.'],
    ['`UR_GoTo ready`, `UR_GoTo imaging`, `UR_GoTo place`', 'Sends the robot to one of your stored poses with one joint move, after you type `go`. It replaces typing six joint angles on the Teach Pendant.'],
    ['`measure_color`', 'Takes a picture and prints the HSV color of two spots that you click, the block and the table (Task 3).'],
    ['`test_vision_offline`', 'A self-test of the detection and calibration functions that needs no camera and no robot.'],
    ['`img = capture_realsense()`', 'Opens the camera, lets its brightness settle, and returns one color picture. The call takes about 3 seconds.'],
    ['`[uv, mask] = detect_block(img, hsvLow, hsvHigh, minAreaPx)`', 'Finds the block by its color. `uv` is the pixel position `[u v]` of the block, or `NaN` if nothing passed the thresholds. `mask` marks the pixels that passed.'],
    ['`[A, res_mm, rms_mm] = fit_pixel_to_base(UV, XY)`', 'Computes the calibration matrix `A` from the calibration points, and returns the fit error at each point and overall, in millimeters.'],
    ['`XY = pixel_to_base(A, uv)`', 'Applies `A` to one pixel position and returns `[X Y]` in meters.'],
    ['`lab5_picture`, `move_to_joints`', 'Helpers that the scripts call. You do not call them yourself.']])
body.replace(B[28], new_t1)

# ===================================================================================== BEFORE YOU START
settext(36, 'Through the Teach Pendant', 'Through the Teach Pendant, the robot is Powered On with the brakes released. On the Move screen, Active TCP is the TCP of your gripper, with the payload that was set up for it in Lab 1. The block is light, so the payload stays unchanged.')
settext(37, 'The PC is connected', 'The PC is connected to the robot by Ethernet (robot IP address 192.168.1.10), and a program that contains the Script Code node ' + SERVER + ' is saved on the robot (the server program made in Lab 2). If it is missing, Task 2 shows how to rebuild it from the copy of the script in the Lab 5 folder.')
settext(38, 'The camera (an Intel', 'The camera (an Intel RealSense D435i) is on its fixed mount above the table. Connect it to a USB-C port of the PC with the USB-C cable supplied with the camera. The camera needs a USB 3 connection: on a USB 2 port or cable it is listed but never delivers a picture. A USB 3 cable with a USB-A plug in a USB 3 port (blue plastic tongue, or marked SS) is a possible alternative that has not been tested in this lab. Task 1, step 3 is the test that the connection works.')
settext(39, 'You have a ruler', 'You have a ruler, a pen or marker, and one colored block that fits between the open gripper fingers with at least 1 cm to spare on each side. To mark the pick area you need one of two things: tape that you can write on (for example masking tape; it does not have to be colored), or a white sheet of paper that is taped flat to the table and on which you draw the marks with a marker. Neither the tape nor the marker may have the color of the block. The color of the block must differ clearly from the surface it lies on and from everything else the camera sees. Remove other objects of a similar color from the table and turn the room lights on.')
settext(40, 'You have your Ready', 'You know the rule for a Ready position, a pose in which the tool points straight down: joint 5 = 90, joint 6 = 0, and joints 2, 3 and 4 adding up to −270 degrees. If you recorded a Ready position in the Pick and Place lab, have it at hand. Task 2 shows how to choose one if you did not.')
settext(41, 'The eight MATLAB', 'All the files listed at the top of this manual are in one folder, the Lab 5 folder, and that folder is the Current Folder of MATLAB.')
fixrun(42, 'operaion', 'operation'); fixrun(42, 'make every first run at a speed slider of 25%', 'keep the speed slider at 25% for the whole lab')
settext(44, 'Jogging and running.', '**Freedrive and running.** You will switch many times between moving the robot by hand and letting MATLAB move it. To move it by hand, use Freedrive as in Lab 1: hold the Freedrive button and guide the arm. Where a step needs the gripper to stay pointing straight down, it tells you to use the +/- buttons of the Move screen instead. The Teach Pendant moves the robot, in Freedrive or from the Move screen, only while no program is playing, and MATLAB can move the robot only while the server program is playing (its node is Green). So stop the server program before you move the robot by hand, and press Play again before a script moves it; the robot does not move when you press Play. MATLAB moves the robot only while a script is running: place and move the block by hand between runs, and keep your hands out of reach of the arm while a script runs. Reading the robot from MATLAB works whether the server program is playing or stopped, which is why `UR_CalibrateCamera` can record a touch while the program is stopped. To save typing on the Teach Pendant, the command `UR_GoTo` sends the robot to your Ready position or to the imaging pose from MATLAB (Task 2, step 8); like every move from MATLAB it needs the server program playing.')
after(B[44], P('**Working without the robot.** Every part of this lab can also be done with saved camera pictures and URSim, or with saved pictures and no robot at all. Appendix A explains how. Use it while you wait for your turn at the robot, or to finish a part that you could not finish in the lab.'))

# ===================================================================================== PART 1
last = after(B[46],
    P('The setup of Figure 1 must be in place before you start Task 1. Check each point and ask your instructor if one is not met:'),
    bullet('The camera is on its mount above the table and looks down at the part of the table in front of the robot. The mount is rigid, and nobody will bump or move it during the lab.'),
    bullet('The robot base is fixed to the table, so that the robot cannot shift against the camera.'),
    bullet('The camera cable runs where the arm cannot catch it.'),
    bullet('The robot may be in the picture. The base and the links of the arm can be visible, as long as no part of the arm, the gripper or a cable is over the pick area when a picture is taken, and nothing in the picture has the color of your block (Figure 3). You choose the pick area in step 5 and the pose of the arm in Part 2.'),
    bullet('The room lights are on, and no lamp or window throws a bright reflection onto the table.'))
settext(48, 'In MATLAB, make the Lab 5', 'In MATLAB, make the Lab 5 folder the Current Folder. Type `test_vision_offline` in the Command Window and press Enter. It runs the detection and calibration functions on made-up images and must end with the line ALL OFFLINE VISION TESTS PASS. If it stops with an error that names `bwareaopen` or `regionprops`, the Image Processing Toolbox is missing on your PC: tell your instructor, or install it yourself from Add-Ons if your license includes it.')
settext(49, 'Type webcamlist', 'Type `webcamlist` and press Enter. MATLAB lists the cameras it can see. The lab camera appears under two names, one that ends in RGB and one that ends in Depth, for example Intel(R) RealSense(TM) Depth Camera 435i RGB. If more than two RealSense names are listed, a second camera is plugged in: unplug it, because the scripts open the first RGB camera in the list. If MATLAB does not recognize `webcamlist`, the MATLAB Support Package for USB Webcams is missing: on the Home tab click Add-Ons, then Get Hardware Support Packages, type MATLAB Support Package for USB Webcams into the search box, click Install, and restart MATLAB. If the camera is not in the list, unplug its cable at both ends, plug it into a USB-C port of the PC with the supplied cable and try again.')
settext(50, 'If the arm is parked', 'If the arm is parked over the table, stop any program that is playing and move the arm aside in Freedrive. Put your colored block on the table in front of the robot, where the camera can see it. Then take a picture and display it: type the two lines below in the Command Window, or copy and paste them, and press Enter after each line.')
settext(53, 'You should see the table', 'A figure window opens with the camera picture. It should show the table top as the camera sees it, looking down, with your block on it, similar to Figure 3a. Only one program can use the camera at a time, so if the call fails with a timeout, close any other program or MATLAB window that has the camera open. If it still times out, the connection is not USB 3: use the supplied cable in a USB-C port.')
cap3 = caption('Figure 3', 'The camera picture. (a) A real picture from the lab camera, taken with the robot at its imaging pose: the robot base and the legs of its stand are at the top left, and a white sheet is taped to the table. A pick area with its five marks is drawn in as an example. (b) Acceptable: links of the arm are in the picture, but nothing is over the pick area. (c) Not acceptable: the arm covers part of the pick area. In (b) and (c) the base is drawn at the top of the picture; where it appears in your picture depends on how the camera is mounted.')
after(B[53], figure('fig_camera_view.png', 'What the camera picture should look like, and where the arm may be', 6.3), cap3)
settext(55, 'Choose the pick area', 'Choose the pick area, the part of the table from which the robot will pick blocks (Figure 3a). It must be completely visible in the picture and within easy reach of the robot: for a UR3e, every part of it between about 25 and 45 cm from the center of the robot base, measured with the ruler. A rectangle of about 15 cm by 20 cm is enough. Mark its four corners and number them 1 to 4, going around the rectangle, and put a fifth mark, number 5, at the center. There are two ways to make the marks. Either stick a small piece of tape at each spot and write its number on it, or tape a white sheet of paper flat to the table and draw each mark on it as a small numbered cross with the marker. A sheet must lie flat, cover the whole pick area, and stay where it is for the rest of the lab. Take another picture to confirm that all five marks are visible. If the camera does not see such an area, ask your instructor to adjust the camera now; it must not be moved later.')
drop(56, 'It must be completely visible')

# ===================================================================================== PART 2
settext(58, 'The imaging pose is the waypoint', 'The imaging pose is the waypoint at which the robot waits while the camera takes the picture. It is stored as six joint angles. A good imaging pose has no part of the arm or the gripper over the pick area, because an arm in the way can hide the block or shift the position at which the block is found (Figure 1). The robot does not have to be out of the picture altogether: the base and any link may be visible (Figure 3b), as long as every tape mark, with a margin of one block width around it, is free of the arm, the gripper and the cables (Figure 3c shows a pose that is not acceptable).')
nid = numid_of(60)
for i, s in zip(range(60, 68), ['Set the speed slider', 'From the Ready position', 'Take a picture as in', 'Read the six joint', 'In MATLAB, open', 'On the Teach Pendant', 'Type UR_VisionPick_Lab', 'Test the move itself']):
    expect(i, s)
settext(60, 'Set the speed', 'Set the speed slider to 25%. If a program is playing on the Teach Pendant, stop it. Choose your Ready position: joint 5 = 90, joint 6 = 0, and joints 2, 3 and 4 adding up to −270 degrees (for example 0, −80, −80, −110, 90, 0), which makes the tool point straight down. Choose joint 1 and the split between joints 2, 3 and 4 so that the gripper is over the pick area, at least 15 cm above the table, and the arm is clear of the walls and of the camera mount. A Ready position from the Pick and Place lab can be used if it meets these points. On the Move screen, open the Joints tab; for each joint, tap its value field, type the target and tap Confirm. Then open the 3D tab in the left sidebar, tap Move Here and hold Move to Position until the robot stops. Record the six angles in the first row of Table 2.')
settext(63, 'Read the six', 'Read the six joint angles from the Move screen and record them in the second row of Table 2.')
settext(64, 'In MATLAB, open', 'In MATLAB, open `lab5_settings.m`. It is the only file that you edit in this lab; every script reads its values from it. In the section labeled CONNECTION, check that `robotIP` is the IP address of your robot (on a robot other than a UR3e, also change `cobotName`). In the section labeled TASK 2, replace the two `nan(1,6)` with the six angles of your Ready position and of your imaging pose, in degrees and in order from joint 1 to joint 6. For example: `s.imaging_pose = [0.95 -71.20 -33.84 -142.19 89.36 180.96];`. Save the file.')
settext(65, 'On the Teach Pendant', 'On the Teach Pendant, tap the program name at the top of the screen, tap a program that contains the Script Code node ' + SERVER + ' (the server program) and tap Open. Press Play. The node must turn Green. If the robot has no such program, create a new one, tap +, add a Script Code node (not a Script node), tap Select File and choose the script from a USB drive that holds the copy from the Lab 5 folder. If Play reports that the gripper was not found, go to Application, then Communication, then Tool I/O, pick Robotiq Gripper from the dropdown (or set the tool output voltage to 24V if it is not listed), and press Play again.')
settext(67, 'Test the move', 'Test the two moves once, with your hand near the e-stop and the server program playing. Type `UR_GoTo ready` in the Command Window and press Enter. The command prints where the robot is and where it will go, and waits; check the target angles against Table 2, then type `go` and press Enter. The robot must travel to your Ready position in one smooth move, which takes about 20 seconds at 25%. Then type `UR_GoTo imaging` and `go`: the robot returns to the imaging pose. From now on, use these two commands whenever a step sends the robot to the Ready position or to the imaging pose. Each one is a straight joint move from wherever the robot is, so if the gripper is near the table or a block, raise it first: stop the server program, lift the arm in Freedrive, and press Play again.')
# Table 2: add the Ready row above the imaging-pose row
expect(69, 'Waypoint')
rows = B[69].findall(w('tr'))
r1, r2 = rows[1], rows[2]                          # keep the banding: odd, even, odd
ready_row = copy.deepcopy(r1); setpar(ready_row.findall('.//' + w('p'))[0], 'Ready position')
r1.addprevious(ready_row)
setpar(r2.findall('.//' + w('p'))[0], 'Imaging pose'); setpar(r1.findall('.//' + w('p'))[0], 'Place (Task 5 below)')
r1.addprevious(r2)
settext(59, 'Task 2:', 'Task 2: Choose and Record the Ready Position and the Imaging Pose')
settext(61, 'From the Ready position', 'From the Ready position, move the arm clear of the pick area. Use Freedrive, or the Joints tab: either turn joint 1 until the arm points away from the pick area, or fold the arm up and back toward the base with the +/- buttons of joints 2 and 3, a few degrees at a time while you watch the arm. Stay clear of the walls and of the camera mount, and keep the gripper at least 20 cm above the table.')
fixrun(81, 'Figure 3', 'Figure 4')
fixrun(98, 'out of the picture', 'clear of the pick area')

# ===================================================================================== PART 3
settext(72, 'The camera stores every pixel', 'The camera stores every pixel as three numbers: red, green and blue (RGB). A change in the lighting changes all three at once, which makes it hard to pick out one color in RGB. `detect_block` therefore converts the picture to HSV, a second way of describing the same color with three numbers (Figure 4). Each of the three numbers is called a channel. Hue (h) is the color itself: its angle around the color wheel of Figure 4a, from 0 to 360 degrees. Saturation (s) is how pure the color is, from gray to vivid. Value (v) is how bright the pixel is; it is unrelated to the pixel coordinate $v$. The MATLAB function `rgb2hsv` scales all three channels to the range from 0 to 1, so a hue of 0.33 means 120 degrees, which is green. Every threshold in this lab is therefore a number between 0 and 1.')
B[73].addprevious(figure('fig_hsv.png', 'HSV: the hue wheel in degrees and on the 0 to 1 scale of MATLAB, and the three channels as bars', 6.3))
body.remove(B[73])
for r in list(rels):
    if r.get('Target') == 'media/image4.jpeg': rels.remove(r)
settext(74, 'Figure 3:', '**Figure 4:** The HSV color space. (a) The HSV cylinder seen from above: hue is the angle, labeled in degrees and on the 0 to 1 scale that MATLAB uses, and saturation is the distance from the center. Value is the height in the cylinder. (b) The three channels as MATLAB stores them, each from 0 to 1, with typical hue bands for three block colors. Red lies at both ends of the hue scale, because the angle wraps around from 360 back to 0. For a red block the lower hue limit is therefore larger than the upper one, and `detect_block` then accepts hues above the lower limit or below the upper limit.', kind='ic')
settext(75, 'A threshold is a pair', 'A threshold is a pair of limits on one channel. In `lab5_settings.m`, `hsvLow` holds the three lower limits and `hsvHigh` the three upper limits, each as `[h s v]`. A pixel passes if all three of its values lie between the limits. The pixels that pass form the mask, a black and white picture of the same size in which the passing pixels are white (Figure 5b). A connected group of white pixels is called a blob. A good mask has one large blob, the block, and often a few small ones where something else in the picture happens to have a similar color. `detect_block` ignores blobs smaller than `minAreaPx` pixels and returns the centroid of the largest blob, which is the average position of its pixels (Figure 5c). Good thresholds give one blob that covers the top of the block and nothing else of comparable size.')
B[76].addprevious(figure('fig_detection.png', 'Detection example: camera picture, mask with its blobs, and the result with the centroid', 6.3))
body.remove(B[76])
settext(77, 'Figure 4:', '**Figure 5:** A real example from the lab camera with a red block and the thresholds `hsvLow = [0.95 0.50 0.30]`, `hsvHigh = [0.05 1.00 1.00]`. (a) The camera picture, cropped. (b) The mask and its blobs: the block is one blob of 4410 pixels, and the red rings on two posts give three blobs of 22, 4 and 4 pixels, which are ignored because they are smaller than `minAreaPx` = 200. (c) The result as MATLAB Figure 2 shows it: the mask is tinted and the red cross marks the centroid. The teal block is ignored because its hue is outside the limits.', kind='ic')
settext(80, 'Measure the two colors', 'Measure the color of the block and the color of the table. Type `measure_color` in the Command Window and press Enter. It takes a picture and shows it in a figure window, and the mouse pointer turns into a crosshair over the picture. Click once on the top face of the block, at a spot that shows only the color of the block itself: no glare, no shadow, no edge, and no printed or raised letter. Then click once on the bare surface next to the block (the table top, or the paper sheet if the block lies on one). After each click the Command Window prints the h, s and v of that spot. Record them in the first two rows of Table 3.')
settext(82, 'Check that the bare table', 'Check that the bare table does not pass. Take the three numbers that you measured on the table (second row of Table 3): at least one of them must lie outside your limits by 0.05 or more. For example, a table measured at s = 0.30 fails a lower saturation limit of 0.51 by 0.21. If all three numbers lie inside your limits, compare the block and the table channel by channel (h with h, s with s, v with v), find the channel in which the two differ most, and move the limit of that channel to halfway between the two measured numbers.')
settext(83, 'Type your limits', 'Type your limits into TASK 3 of `lab5_settings.m`, save the file and run `UR_VisionPick_Lab` (click in the Command Window first, so that your typing goes there). MATLAB Figure 2 shows the result as in Figure 5c, and the Command Window prints the pixel position of the block. The script then stops because the calibration table is not complete.')
settext(86, 'Record your final limits', 'Record your final limits in Table 3. `UR_CalibrateCamera` reads the same limits from `lab5_settings.m`, so there is nothing to copy.')

# ===================================================================================== PART 4
settext(92, 'Two details decide', 'Two details decide how accurate the calibration is. First, `readCartesianPose` returns the position of the tool flange, the mounting face at the end of the arm to which the gripper is bolted, and the script uses the flange position for the calibration and for the pick alike. The flange is directly above the block only if the gripper points straight down (Figure 6c). A gripper that is tilted differently from one touch to the next puts about 3 mm of disagreement per degree into the calibration. For this reason every touch starts from your Ready position, in which the tool points straight down, and uses only the X, Y and Z buttons of the Move screen, which move the gripper without turning it. Freedrive is not used for the touch, because an arm that is guided by hand does not keep the tool pointing straight down. Second, the spots must cover the pick area: its four corners and its center (Figure 6a). The fitted map is accurate between the calibration spots and drifts outside them, so spots close together (Figure 6b) give a map that looks good at those spots and misses by 10 mm or more elsewhere.')
settext(94, 'Figure 5:', '**Figure 6:** Calibration. (a) Spots at the four corners and the center of the pick area give a map that is accurate over the whole area. (b) Spots close together do not. (c) The touch: the open gripper points straight down with the block centered between the fingers, so that the $X$ and $Y$ of the tool flange are the $X$ and $Y$ of the block. The drawing shows a Robotiq 2F-85; the method is the same for any two-finger gripper.', kind='ic')
after(B[94], P('**Which gripper, and which TCP?** Because the calibration and the pick both use the flange, the length of your gripper and the TCP that is set on the Teach Pendant never enter the calculation: the reference pick pose that you record with your own gripper already contains its length. The lab therefore works unchanged on a robot with a different two-finger gripper or a different TCP, under two conditions. The same gripper is used for the calibration and for the picks, and it points straight down at every touch. The Active TCP matters only for what the Move screen displays: with the tool pointing straight down, its X and Y are the X and Y that MATLAB reports, and its Z is lower than the flange Z by the length of the gripper. On a robot whose gripper is not a Robotiq 2F on PolyScope X, the arm moves as described but the gripper needs a server script written for that gripper; ask your instructor.'))
nid4 = numid_of(97)
for i, s in zip(range(97, 107), ['Stop the server', 'Put the block', 'Type UR_CalibrateCamera', 'Jog to your Ready', 'Without touching', 'Press Enter in MATLAB', 'Jog straight up', 'The script is still', 'After placement 5', 'Copy the results']):
    expect(i, s)
settext(97, 'Stop', 'Check that the speed slider is at 25% and that the server program is playing (its node is Green). You do not have to open the gripper yourself: `UR_CalibrateCamera` activates and opens it when it starts.')
settext(99, 'Type', 'Type `UR_CalibrateCamera` in the Command Window and press Enter. The script prints the current joint angles, opens the gripper and asks for placement 1. If the gripper stays closed, the server program is not playing: press Ctrl+C in the Command Window to end the script, press Play, and start the script again. The arm is already clear of the pick area, so just press Enter, and the script takes the picture. MATLAB Figure 1 shows the detection. Click in the Command Window. If the red cross is on your block, press Enter once to keep it; otherwise type `r` and press Enter to take the picture again. If no block was found, press Enter twice to retry. Record u and v in Table 4.')
settext(100, 'Jog to your Ready', 'The script now offers to send the robot to your Ready position, which points the tool straight down. With your hand near the e-stop, type `go` and press Enter. When the robot has stopped at Ready, stop the server program on the Teach Pendant, because the pendant moves the arm only while no program is playing. If the robot does not move, the server program was not playing; send the robot to Ready from the pendant instead, as in Task 2, step 1. The script now waits for the touch: do not press Enter again until step 6, because that Enter records wherever the robot is at that moment.')
settext(101, 'Without touching', 'From Ready until the touch is recorded in step 6, move the robot only with the +/- buttons of X, Y and Z on the Move screen, with Relative To set to base. Do not use Freedrive here: it would turn the gripper away from the straight-down direction that the Ready position gave it. Without touching the block, bring the open gripper over the block and then down, until the fingers are on either side of the block and their tips are about 5 mm above the table. Look from the front and from the side and correct with X and Y until the block is centered between the fingers. At placement 1 only, if the fingers are not square to the faces of the block, turn joint 6 on the Joints tab until they are. At placements 2 to 5 leave joint 6 alone: the fingers may then sit at an angle to the block, which does not matter, as long as the block is centered between them. Do not close the gripper: it would push the block away from the position that the camera recorded. Take particular care at placement 1, because its touch becomes the reference pick pose: every later pick uses its height and its gripper orientation.')
settext(103, 'Jog straight up', 'Raise the gripper with the Z button until the fingertips are at least 10 cm above the block. Move the block to the next mark by hand, in the same orientation. Then press Play on the server program. The script is still running and now asks for placement 2: type `go` and press Enter, and the robot moves to the imaging pose and the script takes the next picture. The script refuses this move while the gripper is still down at the block.')
settext(104, 'The script is still', 'Repeat steps 3 to 7, from "MATLAB Figure 1 shows the detection", for placements 2 to 5 at marks 2 to 5. Do not start the script again in between. If MATLAB Figure 1 shows the arm over the pick area, move the arm farther away and type `r` to retake the picture. After the touch of placement 5, raise the gripper as in step 7.')
settext(105, 'After placement 5', 'After placement 5 the script prints the five residuals and the RMS, followed by eleven lines to paste: three assignments that begin with `s.UV =`, `s.XY =` and `s.ref_pick_pose =`. Record the residuals and the RMS in Table 4. An RMS under 3 mm is excellent and 3 to 5 mm is acceptable; careful touches by hand typically give 2 to 4 mm. Above 5 mm, run `UR_CalibrateCamera` again and repeat all five placements. One bad touch raises several residuals at once, so the residuals show that something went wrong but rarely at which spot, and the RMS is somewhat smaller than the real scatter of your touches. The real test of the calibration is the pick in Task 6. The usual causes of a poor fit are a block that moved between the picture and the touch, a gripper that was tilted or off center, or an arm that was over the pick area.')
settext(106, 'Copy the results', 'Copy the results into `lab5_settings.m` in two parts. First select the ten printed lines of `s.UV = [ ... ];` and `s.XY = [ ... ];` in the Command Window, copy them, and paste them over the ten lines of the two placeholder matrices in TASK 4, from `s.UV = [ nan nan ;` to the last `nan nan ];`. Then copy the single printed line `s.ref_pick_pose = [ ... ];` and paste it over the line `s.ref_pick_pose = nan(1,6);` in TASK 5. Save the file. The script also saved a copy of the results as `calibration_results.txt` in the Lab 5 folder.')

# ===================================================================================== PART 5
settext(111, 'With the calibration entered', 'With the calibration entered, `UR_VisionPick_Lab` can run its last stage. It takes the reference pick pose `ref_pick_pose`, which is the pose of the flange at your placement 1 touch, and replaces its $X$ and $Y$ by the position computed from the picture. The orientation of the gripper and the height of the pick stay as you taught them. It then runs the seven steps of Figure 7. The approach point is 10 cm directly above the pick pose, so that the gripper comes straight down onto the block and does not push it sideways.')
settext(113, 'Figure 6:', '**Figure 7:** The seven steps of the vision-guided pick. Only the $X$ and $Y$ of the pick pose and of the approach point come from the camera. The imaging pose, the place waypoint, the pick height and the gripper orientation are taught.', kind='ic')
settext(114, 'The pick pose is a position', 'The pick pose is a position in space, while `sendJointConfigurationAndWait` needs joint angles. The script converts one into the other by inverse kinematics (IK), the reverse of the forward kinematics of the Forward Kinematics Lab: given a pose of the flange, find joint angles that produce it. It solves the problem numerically on the robot model of MATLAB (the function `poseToJoints` in the script) and sends every motion as one joint move.')
settext(116, 'With the server program stopped', 'Send the robot to your Ready position (press Play, type `UR_GoTo ready`, then `go`). Stop the server program, and from Ready move the gripper, with the X, Y and Z buttons of the Move screen or in Freedrive, to the place where blocks will be dropped off. Choose a spot outside the pick area but within easy reach, with the fingertips about 4 cm above the table. At that height the released block drops a short distance, and the gripper does not sweep along the table when it arrives or leaves.')
settext(117, 'Read the six joint angles', 'Read the six joint angles from the Move screen, record them in the third row of Table 2, and type them into `s.place_pos` in TASK 5 of `lab5_settings.m`. Note the units: `place_pos` is six joint angles in degrees, while `ref_pick_pose` above it is a flange pose in radians and meters that you do not edit. Save the file.')
fixrun(123, 'the seven moves of Figure 6', 'the seven moves of Figure 7')
expect(91, 'You now collect'); fixrun(91, 'jog the gripper', 'bring the gripper')
settext(118, 'Jog straight up', 'Raise the gripper until it is at least 15 cm above the table.')
expect(125, 'Take the block away'); settext(125, 'Take the block away', 'Take the block away from the drop-off spot. A block that is left there would be found and picked in the next run. Put it at another new spot, in the same orientation, and run the script again, until you have five trials at five different spots between the marks, including one about 3 cm inside a corner. Keep the speed slider at 25% for every trial.')
fixrun(123, 'At 25% every move takes about 20 seconds', 'At 25% every arm move takes about 20 seconds')
fixrun(134, 'or the speed slider is below 10%', 'or the speed slider is far below 25%')
fixrun(135, 'open it from the Robotiq screen', 'open it from the Robotiq screen (tap Application in the left sidebar, scroll down to URCaps and tap Robotiq)')
expect(135, 'Before you run the script again'); fixrun(135, 'jog straight up first', 'raise the gripper first (in Freedrive, or with the Z button of the Move screen)')
expect(134, '"Joint move'); after(B[134], bullet('"\'urRTDEClient\' object is not able to connect with server" at the first move or gripper command, although reading the robot works: another MATLAB window or session still holds the connection to the robot. Type `clear ur` in that session, or close it, and run the script again.'))
fixrun(134, 'Clear the stop on the Teach Pendant as in Lab 4', 'Clear the stop on the Teach Pendant (after an e-stop: release the button, then Power On and Unlock)')
settext(136, 'When you finish', 'When you finish, power down the robot: stop the program, send the robot to your Ready position, tap the Robot State icon at the left of the footer and Power Off the robot arm, then press the physical power button on the Teach Pendant.')
settext(144, 'Q5.', '**Q5.**  In this lab the camera replaced a pick position that would otherwise be typed in by hand. For each quantity that is still taught in this lab, name a sensor or a method that could supply it automatically. What would fail if the blocks arrived on a moving conveyor, and why?')
settext(145, 'Deliverable:', '**Deliverable:** Completed Tables 2 through 5, and a vision-guided pick demonstrated live to your instructor. A group that worked through Appendix A instead hands in the same tables, marked as offline, with Table A2 in place of the demonstration.')

# ===================================================================================== APPENDIX A
A = []
A.append(para('Appendix A - Working Offline: Saved Pictures and URSim', style='Heading1'))
A.append(P('This appendix lets you do the lab without the robot cell. The folder `offline_pictures` in the Lab 5 folder holds ten pictures that were taken with the lab camera and a red block: `mark1.png` to `mark5.png` show the block on the five marks of a pick area (corners 1 to 4 and center 5), and `pick_A.png` to `pick_E.png` show it at five other spots. Two switches in the OFFLINE OPTION section of `lab5_settings.m` choose how you work (Table A1). The Parts, Tasks and tables are the ones of the main text; only the differences are listed here.'))
A.append(caption('Table A1', 'The three ways to work, and their settings in `lab5_settings.m`'))
A.append(table([2500, 1250, 1250, 3640], ['Where you work', '`s.useCamera`', '`s.useRobot`', 'Robot side'], [
    ['At the robot (main text)', '`true`', '`true`', '`s.robotIP` is the robot. Server program with ' + SERVER + '.'],
    ['URSim and saved pictures', '`false`', '`true`', '`s.robotIP` is the IP address of your URSim (127.0.0.1 if URSim runs on the same computer as MATLAB). Server program with `URServerScript_URSim_NoGripper.script`, which leaves out the gripper commands that a simulator without the gripper plug-in cannot run.'],
    ['Saved pictures only', '`false`', '`false`', 'No robot and no URSim. Nothing connects and nothing moves. You do the vision and the calibration, up to the predicted pick position.']]))
A.append(P(''))
A.append(P('The saved pictures show a pick area of 11 cm by 19 cm, between 35 and 49 cm from the robot base. Table A2 gives the position of the block in every picture, in base coordinates. Offline, Table A2 is your robot: its numbers stand in for what you would otherwise find by touching the block with the gripper.'))
A.append(caption('Table A2', 'Position of the block in the saved pictures (base frame), and your offline pick results'))
T2 = [('mark1.png', 'mark 1 (corner)', '0.3500', '-0.1700'), ('mark2.png', 'mark 2 (corner)', '0.4600', '-0.1700'),
      ('mark3.png', 'mark 3 (corner)', '0.4600', '0.0200'), ('mark4.png', 'mark 4 (corner)', '0.3500', '0.0200'),
      ('mark5.png', 'mark 5 (center)', '0.4050', '-0.0750'), ('pick_A.png', 'trial 1', '0.3800', '-0.1400'),
      ('pick_B.png', 'trial 2', '0.4300', '-0.1000'), ('pick_C.png', 'trial 3', '0.4000', '-0.0300'),
      ('pick_D.png', 'trial 4', '0.4300', '-0.0100'), ('pick_E.png', 'trial 5', '0.3850', '-0.0850')]
A.append(table([1500, 1900, 1000, 1000, 1900, 1340], ['Picture', 'Block is at', 'True X (m)', 'True Y (m)', 'Predicted X, Y (m)', 'Error (mm)'],
               [['`%s`' % a, b, c, d, '' if a.startswith('pick') else 'not used', '' if a.startswith('pick') else 'not used'] for a, b, c, d in T2]))
A.append(P(''))
n = newlist()
A += [
    step('Settings. Open `lab5_settings.m`, set `s.useCamera = false`, set `s.useRobot` and `s.robotIP` for your case from Table A1, and save the file. Remember to set both switches back to `true` before you work at the robot.', n),
    step('URSim only: start URSim, power on and release the brakes of the simulated robot as in Lab 1, and build the server program as in Lab 2, with a Script Code node that holds `URServerScript_URSim_NoGripper.script`. Press Play; the node must turn Green. With this script the arm moves and the gripper steps of a pick simply wait one second.', n),
    step('Task 1. Run `test_vision_offline`. Skip `webcamlist`. To look at a saved picture, type `img = lab5_picture(lab5_settings(), \'mark5.png\'); figure; imshow(img)`. Find the five pale tape squares that mark the pick area and the red block; the teal block is a second object that your thresholds must not pick up.', n),
    step('Task 2. URSim: choose and record a Ready position and an imaging pose on the simulated robot exactly as in the main text, enter them in `lab5_settings.m`, and test `UR_GoTo ready` and `UR_GoTo imaging`. The saved pictures do not show the simulated arm, so any imaging pose that the robot reaches safely will do. Saved pictures only: skip this task. In both cases run `UR_VisionPick_Lab`: a window opens in which you choose the picture to use; choose `mark5.png`.', n),
    step('Task 3. `measure_color` uses `mark5.png`. Choose your limits by the same rule, enter them in TASK 3 of `lab5_settings.m`, and run `UR_VisionPick_Lab` once for each of `mark1.png` to `mark5.png`. The block must be found in all five, and the teal block must stay untinted.', n),
    step('Task 4. Run `UR_CalibrateCamera`. It loads `mark1.png` to `mark5.png` by itself, one per placement. URSim: at the prompt before each picture just press Enter, because the saved pictures do not show the arm. For the touch, let the script move the robot to Ready (`go`), stop the server program, and move the robot with the X and Y buttons of the Move screen until its X and Y show the position of that mark from Table A2 to within 1 mm (the Move screen shows millimeters, so 0.3500 m is 350.0 mm). At placement 1, also move down by about 10 cm with Z; there is no block to reach in the simulator, and this height becomes the pick height. Then press Enter. Record Table 4, and paste the printed lines into `lab5_settings.m` as in the main text. Saved pictures only: there is no touch. Press Enter to load each picture and Enter again to keep the detection. After the fifth picture the script prints five lines, the first of which begins with `s.UV = [`; paste them over the five lines of the `s.UV` placeholder in TASK 4 of `lab5_settings.m`. Then type the X and Y of marks 1 to 5 from Table A2 into the five rows of `s.XY` below it, in the same order, and save the file. The residuals and the RMS for Table 4 are printed when you run `UR_VisionPick_Lab` in step 8. One residual far above the others means that two rows do not belong to the same mark.', n),
    step('Task 5. URSim: teach the place waypoint on the simulated robot as in the main text. Saved pictures only: skip this task.', n),
    step('Task 6. Run `UR_VisionPick_Lab` five times and choose `pick_A.png` to `pick_E.png` in turn. Make the three checks of the main text each time. URSim: type `yes` and watch the simulated robot make the seven moves; the gripper lands at the predicted X and Y. Saved pictures only: the script stops after it has printed the predicted position.', n),
    step('Evaluate. A simulator cannot show whether the fingers close on the block, so offline the grasp offset is computed. For each trial, write the predicted X and Y that the script printed into Table A2 and compute the error, the distance between the predicted and the true position, in millimeters. Enter it in the Grasp offset column of Table 5, and write "offline" in the Picked column.', n)]
A.append(P('What the offline version cannot show: changing room light, the tilt of a real gripper at a touch, a block that is pushed aside, and a real grasp. Expect a calibration RMS of about 0.5 mm with saved pictures only, and below 2 mm with URSim. Both are smaller than at the robot, because the positions in Table A2 are exact: the only errors left are the detection and, in URSim, how closely you set X and Y.'))
sect = B[146]
for e in A: sect.addprevious(e)

for t_ in doc.iter(w('t')):
    if t_.text and 'tape mark' in t_.text: t_.text = t_.text.replace('tape marks', 'marks').replace('tape mark', 'mark')
txt = ' '.join(text_of(p) for p in doc.iter(w('p')))
for bad in ('jog', 'Jog', 'tape mark', '\u2014'): assert bad not in txt, (bad, txt[max(0, txt.index(bad) - 80):txt.index(bad) + 80])

# ===================================================================================== WRITE
hdr = b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
new = {'word/document.xml': doc, 'word/numbering.xml': numx, 'word/_rels/document.xml.rels': rels}
zout = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
used = etree.tostring(doc)
for info in zin.infolist():
    if info.filename == 'word/media/image4.jpeg': continue
    data = zin.read(info.filename)
    if info.filename in new: data = hdr + etree.tostring(new[info.filename], encoding='UTF-8')
    zout.writestr(info, data)
for name, data in media.items(): zout.writestr(name, data)
zout.close(); print('wrote', OUT, 'with', len(media), 'new figures')
