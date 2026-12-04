"""Build the Lab 6 manual Rev1. The Lab 5 Rev5 manual is used only as the donor of styles,
numbering, header and footer; the whole body is written here.
usage: build_lab6_rev1.py <Lab 5 ..._Rev5.docx> <figures dir> <out docx>   (needs dx.py and lxml)"""
import copy, struct, sys, zipfile
from lxml import etree
from dx import *

SRC, FIGS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
zin = zipfile.ZipFile(SRC)
doc = etree.fromstring(zin.read('word/document.xml'))
numx = etree.fromstring(zin.read('word/numbering.xml'))
rels = etree.fromstring(zin.read('word/_rels/document.xml.rels'))
body = doc.find('w:body', ns)
B = list(body)
RNS = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
ex_tbl = next(e for e in B if e.tag == w('tbl'))
ex_pic = next(e for e in B if e.tag == w('p') and e.find('.//' + w('drawing')) is not None)
sect = B[-1]; assert sect.tag == w('sectPr')
subtitle_rpr = copy.deepcopy(B[1].find(w('r')).find(w('rPr')))
files_rpr = copy.deepcopy(B[2].find(w('r')).find(w('rPr')))
for e in B[:-1]: body.remove(e)
for r in list(rels):
    if r.get('Type').endswith('/image'): rels.remove(r)

# ----------------------------------------------------------------- numbers measured in simulation (see ../lab6-handoff-notes.md)
N_DEMOS = 20                 # demonstrations the manual asks for

A = []                       # the new body
def add(*els):
    A.extend(els)
def P(markup, kind=''): return para(markup, kind=kind)
def H1(t): return para(t, style='Heading1')
def H2(t): return para(t, style='Heading2')
def bullet(markup): return para(markup, style='ListBullet')
def code(text, indent=720):
    p = codeline(text); pr = etree.Element(w('pPr')); p.insert(0, pr)
    sp = etree.SubElement(pr, w('spacing')); sp.set(w('after'), '0')
    x = etree.SubElement(pr, w('ind')); x.set(w('left'), str(indent)); return p
def step(markup, nid): return para(markup, style='ListNumber', numid=nid)
def newlist():
    nid = max(int(n.get(w('numId'))) for n in numx.findall('w:num', ns)) + 1
    n = etree.SubElement(numx, w('num')); n.set(w('numId'), str(nid))
    a = etree.SubElement(n, w('abstractNumId')); a.set(w('val'), '7')
    o = etree.SubElement(n, w('lvlOverride')); o.set(w('ilvl'), '0')
    s = etree.SubElement(o, w('startOverride')); s.set(w('val'), '1')
    return nid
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
def tcap(label, text): return para(f'**{label}:** {text}', kind='ic')
media = {}
_k = [0]
def figure(fname, descr, width_in):
    _k[0] += 1; k = _k[0]
    data = open(f'{FIGS}/{fname}', 'rb').read()
    wpx, hpx = struct.unpack('>II', data[16:24])
    cx = int(width_in * 914400); cy = int(cx * hpx / wpx)
    rid = f'rId{200 + k}'; name = f'lab6_{fname}'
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
def warn(markup): return P('⚠️ ' + markup)
SERVER = '`URServerScript_Robotiq2F_PolyScopeX.script`'

# ===================================================================================== TITLE BLOCK
add(para('Lab 6', style='Title'))
p = etree.Element(w('p')); r = etree.SubElement(p, w('r')); r.append(subtitle_rpr)
t = etree.SubElement(r, w('t')); t.text = 'Fine-Tuning a Vision-Language-Action Policy for Pick and Place'; add(p)
p = etree.Element(w('p')); r = etree.SubElement(p, w('r')); r.append(files_rpr)
t = etree.SubElement(r, w('t')); t.text = 'Accompanying MATLAB file(s):'
for e in inline('  `lab6_settings.m` (the only file you edit), `UR_RunPolicy.m`, `UR_TeleopDemos.m`, `UR_RecordDemos.m`, `UR_FineTune.m`, `UR_Where.m`, `lab6_view.m`, `test_lab6_offline.m`, `lab6_setup_python.m`, and the helper files `Lab6Rig.m`, `lab6_teacher.m`, `lab6_goals.m`, `lab6_execute.m`, `lab6_box.m`, `lab6_check_settings.m`, `lab6_load_policy.m`, `lab6_python.m`, `lab6_ask_task.m`. Also in the folder: the Python files `lab6_policy.py`, `lab6_finetune.py` and `lab6_sim.py`, which MATLAB runs for you, and ' + SERVER + ' (runs on the robot).'):
    p.append(e)
add(p)

# ===================================================================================== OVERVIEW
add(H1('Overview'))
add(P('A robot is usually told exactly how to do a task: a programmer writes rules for finding the object in a camera picture and teaches the poses for picking it up. In this lab nobody writes those rules. A neural network looks at the camera picture, reads a sentence such as "pick up the red block and put it in the square", and answers directly with the next small motions of the gripper. Such a network is called a vision-language-action (VLA) model.'))
add(P('You are handed a VLA model called Octo that has already been trained on about 800,000 recorded robot motions from many laboratories. It has never seen your robot, your camera or your table, and you will see that it does not complete the task. You then record a small number of demonstrations of the task yourself, by driving your own robot from the keyboard, use them to fine-tune the model, and measure how much better the fine-tuned model performs. MATLAB runs the camera, the robot and the control loop throughout; the model itself runs in Python, and MATLAB calls it.'))

# ===================================================================================== OBJECTIVES
add(H1('Learning Objectives'))
add(P('After completing this lab, you will be able to:'))
add(bullet('Run a vision-language-action policy in closed loop from MATLAB, and explain how a camera picture and a sentence become robot motion. A **policy** is a function that receives what the robot observes and returns what the robot should do next.'))
add(bullet('Record demonstrations of a pick-and-place task as pairs of pictures and motions. A **demonstration** is one recording of the task being done correctly, from the start pose to the finished task.'))
add(bullet('Fine-tune a pretrained policy on your demonstrations, and read its training and validation curves. **Fine-tuning** means continuing the training of a model that has already been trained on other data, using a small amount of your own data.'))
add(bullet('Evaluate a policy by its success rate over repeated trials, and compare the pretrained policy with fine-tuned ones. The **success rate** is the number of trials in which the task was completed divided by the number of trials.'))

# ===================================================================================== BACKGROUND
add(H1('Background: From Pictures to Motion'))
add(P('**The policy.** Octo is a neural network with two parts (Figure 1). The first part, the transformer, receives the camera picture and the sentence that describes the task, and condenses both into a list of numbers called the readout. The second part, the action head, turns the readout into the next four steps of the gripper. Each step is a small change in position, $dX$, $dY$ and $dZ$ in meters in the robot base frame, and one gripper command, open or close. The orientation of the gripper is not changed in this lab: the tool always points straight down.'))
add(figure('fig1_loop.png', 'The closed loop of this lab. The camera picture and the sentence go to the Octo policy, which consists of a transformer that is not changed in this lab and an action head that is trained in Task 5, and returns the next four steps. MATLAB checks the steps, the robot carries out the first two, and a new picture is taken.', 5.6))
add(caption('Figure 1', 'The closed loop of this lab. MATLAB takes the picture, calls the policy, checks the steps that come back, and moves the robot.'))
add(P('**Closed loop.** The policy never sees the whole task at once. `UR_RunPolicy` takes a picture, asks the policy for the next four steps, lets the robot carry out the first two, and then takes a new picture and asks again. Because every answer is based on a fresh picture, the policy can correct a motion that went slightly wrong. This is called closed-loop control, as opposed to open-loop control, in which a complete motion is planned once and carried out without looking again. The policy also does not know where the robot is. It receives no joint angles and no coordinates, only pictures, so the gripper must be visible in every picture (Figure 2).'))
add(figure('fig2_view.png', 'Left, the camera picture of 1280 by 720 pixels with the square crop drawn in yellow. Right, the crop reduced to 256 by 256 pixels, which is what the policy receives. The gripper, a red block and the table are visible.', 5.6))
add(caption('Figure 2', 'What the policy sees. (a) The camera picture with the square crop `s.crop`. (b) The crop, reduced to 256 by 256 pixels. The gripper, the block and the place where the block goes must all be inside the crop.'))
add(P('**Why a pretrained model.** Octo was pretrained: its weights, the numbers inside the network, were found by training on a large collection of recordings from other robots before you received it. From that data the transformer has learned to recognize grippers, objects and table tops in pictures, and to connect them with the words of a sentence. What it has not learned is your situation. Your camera looks from a different place, your robot looks different, and one step of your robot is not the same length as one step of the robots in its training data.'))
add(P('**Learning from your demonstrations.** Training a policy on recordings of a task being done is called imitation learning. The policy learns to give, for every picture, the same steps that you gave. It copies what you did, including your habits.'))
add(P('**Fine-tuning.** In Part 4 only the action head is trained on your demonstrations. The transformer stays as it was pretrained. It already recognizes the gripper and the block in a picture, so the small action head only has to learn the steps of your robot. This is why 20 demonstrations and a few minutes on a laboratory PC are enough.'))
add(P('**Safety limits.** The steps come from a neural network, and nothing guarantees that they are sensible. Before the robot carries out a step, MATLAB checks it against an allowed box (Figure 3), and `UR_RunPolicy` shortens every step that is longer than `s.max_step`. The flange cannot go below the grasp height, so the fingers cannot be driven into the table. A run ends as soon as a step would leave the box sideways. The same check applies to your key presses during recording.'))
add(figure('fig5_box.png', 'The allowed box. Seen from above it is the smallest rectangle around the pick area, the square and the start position, enlarged by a margin. Seen from the side it reaches from the grasp height, the height of the flange when the fingers are around the block, up to s.z_travel above it. The flange must stay inside the box.', 5.4))
add(caption('Figure 3', 'The station and the allowed box. (a) From above: the pick area, the square and the start position, surrounded by the allowed box. (b) From the side: the box reaches from the grasp height `s.grasp_z`, which is the height of the flange when the fingers are around the block, to 20 cm above it.'))

# ===================================================================================== BEFORE YOU START
add(H1('Before You Start'))
add(P('Check each point, and ask your instructor if one is not met:'))
add(bullet('MATLAB connects to the robot, and the server program plays on the Teach Pendant. Its Script Code node holds the server script from the Lab 6 folder, ' + SERVER + '.'))
add(bullet('The camera is on its mount beside the robot base, at about the height of the robot\'s shoulder, and looks down across the table in front of the robot (Figure 2a). It does not look straight down from above. The mount is rigid, the camera cable runs where the arm cannot catch it, the camera is plugged into a USB 3.0 port, and the MATLAB Support Package for USB Webcams is installed.'))
add(bullet('A white sheet of paper is taped flat on the table in front of the robot, and you have a marker, a ruler, and one colored block that fits between the open gripper fingers with at least 1 cm to spare on each side. The color of the block must differ clearly from the table and from everything else in the picture.'))
add(warn('In this lab the robot moves to positions that a neural network chooses, and during recording it moves at every key press. Keep everyone outside the reach of the arm while a script runs, keep one hand near the e-stop at all times, and keep the speed slider at 25%. Reach into the workspace only when a script asks you to move the block, and take your hand out before you press a key.'))
add(warn('Do not move the camera, its mount, the white sheet or the table after Task 2. A policy that was fine-tuned on pictures from one camera position does not work from another.'))
add(P('**Who moves the robot.** The Teach Pendant can move the robot only while no program is playing. MATLAB can move it only while the server program is playing (its node is Green). `UR_Where` only reads the robot and works in both states.'))
add(P('**Working without the robot.** Every part of this lab can also be done on a simulated station, on a lab PC or on your own computer, with the same scripts. Appendix A explains how. Use it while you wait for your turn at the robot, or to finish a part that you could not complete in the lab.'))
add(P('**If a script stops with an error** at any point, look the message up in the section If Something Goes Wrong, after Part 5.'))

# ===================================================================================== PART 1
add(H1('Part 1 - Software and Station Setup'))
add(H2('Task 1: Verify the Software and the Camera View'))
n = newlist()
add(step('In MATLAB, make the Lab 6 folder, which holds all the files listed at the top of this manual, the Current Folder. Type `test_lab6_offline` in the Command Window and press Enter. It takes one to two minutes and must end with the line ALL OFFLINE LAB 6 TESTS PASS. If it stops with an error that says Python or the pretrained model was not found, run `lab6_setup_python` once (it needs an internet connection and about 15 minutes) and repeat the test.', n))
add(step('Open `lab6_settings.m`. Under CONNECTION, check that `s.robotIP` is the IP address of your robot. Save the file.', n))
add(step('Type `lab6_view`. A MATLAB figure window shows the camera picture with a yellow square, and next to it the content of the square, which is what the policy will see. The white sheet must fill most of the square. If it does not, or if an error says that no camera was found, ask your instructor.', n))

add(H2('Task 2: Measure the Station Values'))
add(P('The scripts need four station values: the start pose, the grasp height, the position of the square and the pick area. Figure 3a shows how they lie on the table. You move the robot to each place on the Move screen of the Teach Pendant, with Relative To set to base, and read it with `UR_Where`. Record every value in Table 1.'))
n = newlist()
add(step('Stop the server program on the Teach Pendant, and set the speed slider to 25%.', n))
add(step('**Start pose.** On the Joints tab of the Move screen, bring the robot to a pose with the tool pointing straight down: joint 5 = 90, and joints 2, 3 and 4 adding up to −270 degrees. Choose joints 1 to 3 so that the gripper is over the middle of the white sheet, with the fingertips about 10 cm above it. Turn joint 6 until `lab6_view` shows both fingers next to each other, as in Figure 2. Run `lab6_view` again after each change.', n))
add(step('Type `UR_Where`. It must report that the tool is less than 2 degrees away from pointing straight down. Copy the printed line that begins with `s.start_pose` into TASK 2 of `lab6_settings.m`, and record the angles in Table 1.', n))
add(step('**Grasp height.** Put the block on the sheet under the gripper, with two of its faces parallel to the fingers. If the gripper is closed, open it from the Robotiq screen of the Teach Pendant (tap Application in the left sidebar, scroll down to URCaps and tap Robotiq).', n))
add(step('Lower the gripper with the Z button, and correct with X and Y, until the open fingers are on both sides of the block and the fingertips are about 15 mm above the table (Figure 3b). Do not use Freedrive here, because the tool must stay pointing straight down. Type `UR_Where` and enter the printed Z as `s.grasp_z`. This is the lowest height that any script will allow.', n))
add(step('**The square.** Raise the gripper by about 10 cm with the Z button and take the block away. With the X and Y buttons, move the gripper about 15 cm to the left or to the right, to the place where the block is to be put down. Lower the gripper until the fingertips are about 3 cm above the sheet, and put the block on the sheet centered under it. Run `lab6_view` and check that the block is inside the yellow square and not at its edge.', n))
add(step('Draw a square of about 8 cm by 8 cm around the block with the marker, with its sides parallel to the faces of the block. Type `UR_Where` and enter X and Y as `s.target_xy`. Then raise the gripper by about 10 cm and take the block away.', n))
add(step('**The pick area.** The pick area is a rectangle on the sheet in which the block may lie at the start of a run. It is about 14 cm long in X (away from the robot base) and 12 cm wide in Y, and the start position lies above it. Its edge nearest to the square must be at least 10 cm away from the center of the square. Move the gripper over one corner of the rectangle, mark the sheet below the center of the gripper with a small dot, and run `UR_Where`. Do the same at the diagonally opposite corner.', n))
add(step('Use small dots only: a heavy outline would look like a second square to the policy. Draw the other two corners with the ruler. From the two readings, enter the smaller and the larger X and the smaller and the larger Y as `s.pick_area = [Xmin Xmax Ymin Ymax]`. Save `lab6_settings.m`.', n))
add(step('**The crop.** Bring the robot back to the start pose by typing the joint angles of Table 1 on the Joints tab of the Move screen.', n))
add(step('Type `lab6_view` again. The gripper, the four dots of the pick area and the whole square must be inside the yellow square, with the gripper in the upper half. The yellow square is the crop `s.crop = [left top width height]` in pixels, under TASK 1 of `lab6_settings.m`. Width and height are both 720, the full height of the picture, so the only value to change is `left`, between 1 and 561. If something is cut off at the left or at the right, change `left`, save the file and look again. If it cannot be made to fit, ask your instructor before you move the camera.', n))
add(tcap('Table 1', 'Station values (angles in degrees, positions in meters)'))
add(table([2600, 6040], ['Value', 'Your measurement'], [
    ['`s.start_pose` (J1 to J6)', ''], ['`s.grasp_z`', ''],
    ['`s.target_xy` (X, Y)', ''], ['Pick area corner 1 (X, Y)', ''], ['Pick area corner 2 (X, Y)', ''],
    ['`s.pick_area` (Xmin Xmax Ymin Ymax)', ''], ['`s.crop`', '']]))
add(P(''))

# ===================================================================================== PART 2
add(H1('Part 2 - The Pretrained Policy'))
add(P('You now run Octo exactly as it was downloaded. The purpose is to see what a pretrained policy does on a robot that it was not trained on, and to have a baseline for Part 5.'))
add(H2('Task 3: Run the Pretrained Policy'))
n = newlist()
add(step('Press Play on the Teach Pendant so that the server program is playing (Green). Put the block in the pick area, with its faces parallel to the sides of the square.', n))
add(step('Type `UR_RunPolicy(\'pretrained\')`. The model is loaded, which can take up to 40 seconds.', n))
add(step('The script asks for the task sentence. This sentence is what tells the policy what to do. Type the following in the Command Window, with the color of your block, and press Enter:', n))
add(code('pick up the red block and put it in the square'))
add(step('The script shows what you typed. Check the spelling and the color word, then type `y` to keep the sentence, or `n` to type it again. You type the sentence only this once: the scripts store it and use it for the rest of the lab.', n))
add(step('The script then prints a warning and waits. Check that everyone is out of reach of the arm, type `yes` and press Enter.', n))
add(step('The robot moves to the start pose and opens the gripper, and the closed loop begins. A MATLAB figure window shows each picture that the policy receives. For every picture the Command Window prints the two steps that the robot will carry out, in millimeters, and the gripper command. The first two pictures of a session take several seconds each; after that the policy answers in about one second. Watch the robot, with your hand near the e-stop.', n))
add(step('The run ends by itself when the policy has stopped moving, when a step would leave the allowed box, or after 40 pictures. To end it earlier, click the figure window and press q, or close the figure window. The run then stops after the picture that is in progress, so for anything urgent use the e-stop. ', n))
add(step('The Command Window prints why the run ended and after how many pictures, and the robot returns to the start pose. If the gripper is still closed at the end, the script asks you to press Enter before it opens it, and a block that it holds drops onto the sheet.', n))
add(step('Record the run in Table 2. Then put the block at a different spot of the pick area and run the script again, until you have three runs.', n))
add(tcap('Table 2', 'Runs of the pretrained policy'))
add(table([800, 1900, 1500, 1300, 3140], ['Run', 'Block at (near, middle, far; left, right)', 'Moved toward the block (Y/N)', 'Grasped (Y/N)', 'Why the run ended, and what you saw'],
          [[str(i), '', '', '', ''] for i in (1, 2, 3)]))
add(P(''))
add(P('The pretrained policy usually moves the gripper in the direction of the block, which shows that it finds the gripper and the block in the picture, but it does not complete the task. Keep your notes: Assessment Question 1 asks you to explain what you saw.'))

# ===================================================================================== PART 3
add(H1('Part 3 - Record Demonstrations'))
add(P(f'You now record {N_DEMOS} demonstrations with the keyboard, in two runs of ten. The scripts call each demonstration an episode. Every key press is one step. The script saves a picture before every second step, together with the four steps that you made next (Figure 4). One person drives, and a second person keeps a hand near the e-stop.'))
add(figure('fig3_demo.png', 'Side view of one demonstration. The gripper moves from the start to a point above the block, down to the grasp height, closes, moves up, moves above the square, moves down, opens and moves up. Dots mark the steps and squares mark the points at which a picture is saved.', 5.6))
add(caption('Figure 4', 'One demonstration, seen from the side. The numbers give the order of the motions. Every dot is one step of 2 cm, made with one key press.'))
add(P('The policy can only be as good as your demonstrations. Follow these rules in every episode:'))
add(bullet('Take a similar route every time: move above the block, down, close, up, move above the square, down, open, up, end.'))
add(bullet('Avoid steps that cancel each other, such as one step forward and one step back.'))
add(bullet('A small error that you correct is welcome. If you stop beside the block and move over it before you descend, keep the episode: it shows the policy how to return from an error. A policy that has only seen perfect motions has no example to follow once it is slightly off the path, and its errors then grow from picture to picture.'))
add(bullet('Keep hands, sleeves and shadows out of the camera picture while you drive. Everything that the camera sees becomes part of the training data.'))
add(H2('Task 4: Record with UR_TeleopDemos'))
n = newlist()
add(step('Check that the server program is playing and the speed slider is at 25%. Type `UR_TeleopDemos(10)`. The script prints your task sentence, which is stored with every demonstration. Check that everyone is out of reach of the arm, type `yes` and press Enter. The robot moves to the start pose and opens the gripper.', n))
add(step('A MATLAB figure window shows the camera picture and asks for the block. Put the block at a spot in the pick area, with its faces parallel to the sides of the square, and take your hand out of the workspace. Click the figure window once, so that it receives the keys, and press Enter. The robot moves to its start position for this episode, which is slightly different every time.', n))
add(step('You now drive the gripper with the keys of Table 3. Keep the figure window selected: if you click the Command Window, click the figure window again before the next key. A key that you press while the robot is still moving is ignored.', n))
add(tcap('Table 3', 'Keys of UR_TeleopDemos'))
add(table([2600, 6040], ['Key', 'What it does'], [
    ['Up arrow, down arrow', 'One step away from the robot base (+X), one step toward it (−X)'],
    ['Left arrow, right arrow', 'One step in +Y, one step in −Y'],
    ['w, s', 'One step up, one step down'],
    ['Space bar', 'Closes the gripper, or opens it if it is closed'],
    ['Shift with a step key', 'A short step of 5 mm in place of 2 cm'],
    ['Enter', 'The block is in the square: save the episode'],
    ['Backspace', 'Throw the episode away and record it again'],
    ['q', 'Stop the script. The episode in progress is not saved.'],
]))
add(P(''))
add(step('Move the gripper above the block. Use short steps until the block is centered between the fingers.', n))
add(step('Press s until the Command Window prints that the gripper is at the lowest allowed height. This is the grasp height. Press the space bar to close the gripper.', n))
add(step('Lift the block by four or five steps and move it above the center of the square. Lower it until the lowest height is reached again, press the space bar to open the gripper, and move up by four or five steps.', n))
add(step('Press Enter to save the episode. If the block was pushed away or dropped, press Backspace instead and record the episode again. The robot returns to the start pose, and the script asks for the block at a new spot.', n))
add(step('Record the remaining episodes in the same way. Use a different spot every time and cover the whole pick area: the corners, the edges and the center.', n))
add(step(f'When the script has finished, type `UR_TeleopDemos(10)` once more, so that the folder `demos` holds {N_DEMOS} episodes. New episodes are always added to the ones that are there.', n))
add(step('Look at one episode. Open the folder `demos/ep_001`. It holds the pictures `frame_01.png`, `frame_02.png`, ..., the sentence in `task.txt`, and the table `steps.csv`. Each row of the table belongs to one picture: the flange position and the gripper state when the picture was taken, and the four steps that you made next. Find the row in which the column `gripper` changes from 1 (open) to −1 (closed), and check in the picture of that row that the fingers are around the block.', n))
add(step(f'If the block did not end in the square in an episode, delete the folder of that episode (for example `demos/ep_007`) in the Current Folder panel of MATLAB, and record another one so that the folder holds {N_DEMOS} again. A demonstration of a failed pick teaches the policy to fail.', n))

# ===================================================================================== PART 4
add(H1('Part 4 - Fine-Tune the Policy'))
add(P('The demonstrations now become training data for the action head. The robot is not used in this part.'))
add(H2('Task 5: Fine-Tune with UR_FineTune'))
n = newlist()
add(step(f'Type `UR_FineTune(\'head_{N_DEMOS}\')`. The messages in the Command Window come from the Python training program. First every recorded picture passes through the transformer, and the program prints one line per episode. Then the action head is trained for 3000 training steps, and about every 100 steps the program prints four numbers. The whole run takes about ten minutes.', n))
add(step('While the training runs, read what the four numbers mean (Table 4).', n))
add(tcap('Table 4', 'The numbers that the training program prints'))
add(table([2100, 6540], ['Number', 'What it means'], [
    ['Training loss', 'In each training step the action head is shown a group of your recorded pictures. Its answers are compared with the steps that you made, and its weights are changed a little so that the difference becomes smaller. The loss is the size of that difference. The training loss should fall during the whole run.'],
    ['Validation loss', f'The same number for the validation episodes. One episode in six is kept aside and never used for training: 3 of {N_DEMOS}, and 1 of 5. This number shows whether the action head has learned the task or has only memorized the training pictures.'],
    ['Position error', 'The average distance in millimeters between a step that the action head predicts for a validation picture and the step that you made. Your steps are 20 mm long, so 2 to 3 mm is small.'],
    ['Gripper correct', 'The percentage of validation steps in which the predicted gripper command, open or close, is the one that you gave.'],
]))
add(P(''))
add(step('When the training has finished, a MATLAB figure window shows the two loss curves and the position error (Figure 5 shows an example). Find the training step at which the two loss curves separate. When the training loss keeps falling while the validation loss stays level or rises, the action head has begun to memorize the training pictures. This is called overfitting.', n))
add(step('Then look at the position error from that step on. If it stays low, as in Figure 5b, the overfitting has not made the predicted steps worse.', n))
add(figure('fig4_finetune.png', 'Example curves of one fine-tuning run with 20 demonstrations. Left, the training loss falls during the whole run, and the validation loss stops falling at about step 300 and then rises slowly. Right, the position error on the validation pictures falls to about 2.5 mm and stays there.', 5.4))
add(caption('Figure 5', 'Example of one fine-tuning run with 20 demonstrations. (a) The loss curves separate at about step 300, where a slight overfitting begins. (b) The position error stays low all the same.'))
add(step('Save the figure for your report with File > Save As in the figure window, because the next run overwrites it. Record the final values, which the Command Window also prints, in the first row of Table 5.', n))
add(step('Now fine-tune a second action head on fewer demonstrations: type `UR_FineTune(\'head_5\', 5)`. It uses only the first five episodes. Save its figure as well, record its final values in the second row of Table 5, and compare the two pairs of loss curves.', n))
add(tcap('Table 5', 'Fine-tuning results (final values)'))
add(table([1700, 1300, 1500, 1500, 1700, 1440], ['Action head', 'Episodes', 'Training loss', 'Validation loss', 'Position error (mm)', 'Gripper correct (%)'],
          [[f'`head_{N_DEMOS}`', f'{N_DEMOS}', '', '', '', ''], ['`head_5`', '5', '', '', '', '']]))
add(P(''))
add(P('A small position error means that the action head reproduces your steps on pictures that it was not trained on. It does not yet mean that the robot completes the task: on the robot every small error changes the next picture. Only trials on the robot can show that.'))

# ===================================================================================== PART 5
add(H1('Part 5 - Evaluate the Fine-Tuned Policy'))
add(P('The fine-tuned policy is now judged by trials. A trial counts as a success when the block rests on the table with its center inside the square at the end of the run.'))
add(H2('Task 6: Ten Trials'))
n = newlist()
add(step('Check that the server program is playing. Put the block in the pick area, with its faces parallel to the sides of the square, as in your demonstrations. Over the ten trials, spread the spots over the whole pick area: the four corners, the middles of the four edges, and two spots near the center.', n))
add(step(f'Type `UR_RunPolicy(\'head_{N_DEMOS}\')`, check that everyone is out of reach, and type `yes`. The fine-tuned policy runs with the sentence of its demonstrations. Watch the run with your hand near the e-stop. In the Note column of Table 6, write down any motion that you recognize from your own driving.', n))
add(step('Record the trial in Table 6. The number of pictures is in the printed line that begins with Run ended after. Then move the block to a new spot and repeat, until you have ten trials. Do not repeat a trial because it failed. A failed trial is a result, and so is a trial that you had to stop.', n))
add(step('Compute the success rate: the number of trials in which the block ended in the square, divided by ten.', n))
add(tcap('Table 6', f'Ten trials of the fine-tuned policy `head_{N_DEMOS}`'))
add(table([800, 2200, 1300, 1500, 1100, 1740], ['Trial', 'Block at (spot in the pick area)', 'Grasped (Y/N)', 'In the square (Y/N)', 'Pictures', 'Note'],
          [[str(i), '', '', '', '', ''] for i in range(1, 11)] + [['Success rate', '', '', '', '', '']]))
add(P(''))
add(H2('Task 7: Fewer Demonstrations'))
n = newlist()
add(step('Choose five of the ten spots of Table 6, spread over the pick area. Run `UR_RunPolicy(\'head_5\')` once from each of them and record the trials in Table 7.', n))
add(step(f'Copy the results of `head_{N_DEMOS}` at the same five spots from Table 6 into the last column of Table 7, and compute both success rates.', n))
add(tcap('Table 7', 'The same five spots with five demonstrations and with all demonstrations'))
add(table([800, 2700, 1700, 1700, 1740], ['Trial', 'Block at (spot in the pick area)', '`head_5`: grasped (Y/N)', '`head_5`: in the square (Y/N)', f'`head_{N_DEMOS}`: in the square (Y/N)'],
          [[str(i), '', '', '', ''] for i in range(1, 6)] + [['Success rate', '', '', '', '']]))
add(P(''))
add(P('Show one run of your fine-tuned policy to your instructor. When you have finished with the robot, power it down: stop the program, tap the Robot State icon at the left of the footer and Power Off the robot arm, then press the physical power button on the Teach Pendant.'))

# ===================================================================================== TROUBLESHOOTING
add(H1('If Something Goes Wrong'))
add(P('If a run does not go as planned, find the cause before you change anything:'))
add(bullet('The gripper descends next to the block and closes beside it, at most spots: the demonstrations do not cover the pick area well, or there are too few of them. Record ten more with `UR_TeleopDemos(10)`, at the spots where the policy fails, and fine-tune again under a new name. Use the new action head for Tables 6 and 7, and say so in your report.'))
add(bullet('The policy wanders, or closes the gripper too early, at most spots: your demonstrations differ too much from each other. Record them again with the same route in every episode.'))
add(bullet('The keyboard recording does not work at your station, or the fine-tuned policy fails in every trial although you recorded carefully: continue on the simulated station of Appendix A, and state in your report which station you used.'))
add(bullet('The fine-tuned policy fails everywhere, although the position error in Table 5 is small: something in the picture has changed since the recording. Check with `lab6_view` that the camera and the sheet have not moved, that the room light is the same, and that the block lies in the orientation of the demonstrations.'))
add(bullet('The policy moves in short steps back and forth above the block and never descends: let the run continue for a few pictures. If it does not descend, treat the trial as failed and note it.'))
add(bullet('"Run ended ...: a step would have left the allowed box": the policy asked for a motion away from the working area. This is the safety limit doing its work. Note it as a failed trial.'))
add(bullet('"No joint solution near the current pose": the start pose is so close to the limit of the robot\'s reach that a step cannot be reached. Choose a start pose with the gripper nearer to the middle of the sheet and record the demonstrations again.'))
add(bullet('"Joint move ... did not complete" or "Move to ... did not complete": the server program is not playing, the robot is in a protective stop, or the speed slider is far below 25%. Clear the stop on the Teach Pendant, press Play and run the script again.'))
add(bullet('"\'urRTDEClient\' object is not able to connect with server": another MATLAB window or session still holds the connection to the robot. Close it, or type `clear all` in it, and run the script again.'))
add(bullet('The task sentence that you typed in Task 3 has a mistake, and you have not recorded demonstrations yet: delete the file `task_sentence.txt` in the Lab 6 folder and run the script again. It asks for the sentence again. Once you have demonstrations, keep the sentence: they were recorded with it.'))
add(bullet('Before you run a script again after a stop with an error: every script opens the gripper when it starts, at the start pose, so a block that the gripper still holds drops onto the sheet from there. Put it back where the next run needs it.'))

# ===================================================================================== GOING FURTHER
add(H1('Part 6 - Going Further (Optional)'))
add(P('Three experiments that need no new files. Set every value back when you have finished.'))
add(bullet('**Looking less often.** Set `s.exec_steps` to 4 in `lab6_settings.m`, so that the robot carries out all four predicted steps before the next picture is taken, and repeat five trials. The runs are faster, and the policy looks half as often.'))
add(bullet('**No averaging.** The action head draws its answer at random from the motions that it considers likely, and `s.n_samples = 4` averages four such answers. Set it to 1 and compare the printed steps from picture to picture.'))
add(bullet('**Something new in the picture.** Use a block of another color, or put a second object on the sheet, and see whether the policy still completes the task. To give the policy another sentence for one run, add it as a second input, for example `UR_RunPolicy(\'head_20\', \'pick up the blue block and put it in the square\')`.'))

# ===================================================================================== ASSESSMENT
add(H1('Assessment Questions'))
add(P('**Q1.**  (a) Describe, in the order in which it happens, how one camera picture and the sentence become a motion of the robot (Figure 1). (b) Describe what the pretrained policy did in Task 3, and name three differences between your station and the data that Octo was trained on that can explain it. (c) Explain why a few demonstrations from your own station were enough to change the result.'))
add(P(f'**Q2.**  Compare the curves of `head_5` and `head_{N_DEMOS}` (Table 5 and your two saved figures). (a) How do the training loss and the validation loss differ between the two, and what does the difference tell you? (b) Which of the numbers in Table 5 agreed best with the success rates of Tables 6 and 7?'))
add(P('**Q3.**  In some of your demonstrations you made a small error and corrected it. (a) Explain what a policy that was trained only on perfect demonstrations would do after its first small error, and why the error grows in a closed loop. (b) Name one habit of your own driving that you saw again in the fine-tuned policy.'))
add(P('**Q4.**  The steps of the policy pass through two limits before the robot moves: the step length `s.max_step` and the allowed box. (a) Name one failure that these limits prevent. (b) Name one failure from your trials that they cannot prevent. (c) What additional check could MATLAB make before the gripper closes?'))
add(P('**Q5.**  Compare the method of this lab with a programmed vision system, in which a programmer chooses color thresholds to find the block in the picture and calibrates the camera to the robot. (a) For each of the two methods, state what you expect would have to be redone, and why, when the camera is moved, when the block has another color, and when the task changes to stacking two blocks. (b) Which method would you choose for a production line that picks one known part? Explain.'))
add(P('**Deliverable:** Completed Tables 1, 2, 5, 6 and 7, the two training figures of Task 5, and the run that you showed to your instructor. A group that worked through Appendix A instead hands in the same tables and figures, marked as simulated.'))

# ===================================================================================== APPENDIX A
add(H1('Appendix A - Working Offline: the Simulated Station'))
add(P('This appendix lets you do the whole lab without the robot cell. The file `lab6_sim.py` contains a simulated station: a UR3e with a two-finger gripper, a table with a white sheet, a 4 cm block, a square, and a camera at the shoulder of the robot (Figure A1). One switch in `lab6_settings.m` connects every script of this lab to the simulated station in place of the robot and the camera. The policy, the recording, the fine-tuning and the evaluation are the same programs in both cases.'))
add(figure('figA1_sim.png', 'The simulated station. Top left, the simulated camera picture with the crop. Top right, the crop that the policy sees, with the gripper, a red block and the square. Bottom, five pictures of one run of a fine-tuned policy, from the start to the block in the square.', 5.6))
add(caption('Figure A1', 'The simulated station. (a) The simulated camera picture with the crop. (b) What the policy sees. (c) Five pictures of one run of a fine-tuned policy.'))
n = newlist()
add(step('**Software.** On a lab PC the Python of this lab is already installed. On your own computer (Windows, Linux or Mac, with MATLAB R2024b or newer; no toolboxes are needed), copy the Lab 6 folder, make it the Current Folder, and run `lab6_setup_python` once. It downloads about 3 GB and takes about 15 minutes. The robot support packages are not needed for the simulated station.', n))
add(step('**Settings.** Open `lab6_settings.m`, set `s.useSim = true`, and save the file. The scripts that use the robot now print SIMULATED STATION when they start. Remember to set the switch back to `false` before you work at the robot.', n))
add(step('**Task 1.** Run `test_lab6_offline` and `lab6_view`. The picture is that of Figure A1.', n))
add(step('**Task 2.** The simulated station has fixed station values, which the settings file fills in by itself when `s.useSim` is `true`. Run `UR_Where` and enter into Table 1 the start pose that it prints, together with the simulated values: `s.grasp_z = 0.100`, `s.pick_area = [0.30 0.44 -0.14 -0.02]`, `s.target_xy = [0.40 -0.24]` and `s.crop = [101 1 720 720]`.', n))
add(step('**Task 3.** Run `UR_RunPolicy(\'pretrained\')`. The first time, the script asks for the task sentence, as in the main text. It does not ask for `yes`. It puts the simulated block at a random spot in the pick area and prints the position. Do three runs. At the end of each run the script prints whether the simulated block is in the square.', n))
add(step('**Task 4.** Run `UR_TeleopDemos(10)` twice. The script puts the simulated block at a new spot for every episode, and it does not ask for `yes` or for the block. Click the figure window once and drive the gripper with the keys of Table 3 while you watch the picture in that window, which is the view of the simulated camera. After you press Enter, the script prints whether the block ended in the square.', n))
add(step('**Task 5.** No change.', n))
add(step('**Tasks 6 and 7.** The script chooses a new random spot for every run, so you cannot choose the spots yourself. In the tables, write down the position that the script prints. For Task 7, do five runs with `head_5`, and copy the first five trials of `head_20` into the last column. Take the result of each trial from the line that the script prints at the end. It counts the block as in the square when its center is within 3 cm of the center of the square.', n))
add(P('What to expect on the simulated station: the pretrained policy moves but does not pick the block up. An action head that was fine-tuned on 20 careful keyboard demonstrations puts the block in the square in about seven to nine trials of ten, and one that was fine-tuned on five of them in one or two trials of five. Your numbers depend on how consistent your demonstrations are: a single careless episode among the 20 can halve the success rate.'))
add(P('In the simulator the block counts as grasped when the fingers close with the block between them, within about 2 cm of the center of the gripper and deep enough between the fingers. A real block that is caught at its edge may turn or slip.'))
add(P('**If your own demonstrations still do not give a working policy.** Use this only after you have recorded 20 keyboard demonstrations yourself, fine-tuned on them and run the ten trials. The simulated robot can then record the demonstrations by itself. In the Current Folder panel of MATLAB, rename the folder `demos` to `demos_keyboard`, so that the two kinds of demonstrations are not mixed, and run `UR_RecordDemos(10)` twice. For every episode the simulated robot picks the block up with a scripted motion and puts it in the square. Then repeat Tasks 5 to 7 with new names, for example `head_20s` and `head_5s`. An action head that was fine-tuned on these demonstrations puts the block in the square in about eight trials of ten. This script runs on the simulated station only. Hand in the tables of both attempts, and state in your report which demonstrations each one used.'))

# ===================================================================================== ASSEMBLE AND CHECK
for e in A: sect.addprevious(e)
txt = ' '.join(text_of(p) for p in doc.iter(w('p')))
for bad in ('jog', 'Jog', '—', 'SIM_EXPECT_UNSET'): assert bad not in txt, bad

hdr = b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
core = zin.read('docProps/core.xml').decode()
import re
core = re.sub(r'<cp:lastModifiedBy>.*?</cp:lastModifiedBy>', '<cp:lastModifiedBy></cp:lastModifiedBy>', core)
new = {'word/document.xml': doc, 'word/numbering.xml': numx, 'word/_rels/document.xml.rels': rels}
zout = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
for info in zin.infolist():
    if info.filename.startswith('word/media/'): continue
    data = zin.read(info.filename)
    if info.filename in new: data = hdr + etree.tostring(new[info.filename], encoding='UTF-8')
    if info.filename == 'docProps/core.xml': data = core.encode()
    zout.writestr(info, data)
for name, data in media.items(): zout.writestr(name, data)
zout.close(); print('wrote', OUT, 'with', len(media), 'figures,', len(txt.split()), 'words')
