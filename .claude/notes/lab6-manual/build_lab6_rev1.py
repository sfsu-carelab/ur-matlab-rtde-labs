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
for e in inline('  `lab6_settings.m` (the only file you edit), `UR_RunPolicy.m`, `UR_TeleopDemos.m`, `UR_RecordDemos.m`, `UR_FineTune.m`, `UR_Where.m`, `lab6_view.m`, `test_lab6_offline.m`, `lab6_setup_python.m`, and the helper files `Lab6Rig.m`, `lab6_teacher.m`, `lab6_goals.m`, `lab6_execute.m`, `lab6_box.m`, `lab6_check_settings.m`, `lab6_load_policy.m`, `lab6_python.m`. Also in the folder: the Python files `lab6_policy.py`, `lab6_finetune.py` and `lab6_sim.py`, which MATLAB runs for you, and ' + SERVER + ' (runs on the robot).'):
    p.append(e)
add(p)

# ===================================================================================== OVERVIEW
add(H1('Overview'))
add(P('In the Vision-Guided Pick and Place lab (Lab 5) you told the robot how to find a block: you chose color thresholds, built a calibration, and taught a pick pose. In this lab nobody writes those rules. A neural network looks at the camera picture, reads a sentence such as "pick up the red block and put it in the square", and answers directly with the next small motions of the gripper. Such a network is called a vision-language-action (VLA) model.'))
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
add(P('**The policy.** Octo is a neural network with two parts (Figure 1). The first part, the transformer, has about 93 million weights. It receives the camera picture, reduced to 256 by 256 pixels, and the sentence that describes the task, and it condenses both into a list of 768 numbers called the readout. The second part, the action head, has about 1.8 million weights. It turns the readout into the next four steps of the gripper. Each step is a small change in position, $dX$, $dY$ and $dZ$ in meters in the robot base frame, and one gripper command, open or close. The four steps together are called an action chunk. The orientation of the gripper is not changed in this lab: the tool points straight down, as at a Ready position.'))
add(figure('fig1_loop.png', 'The closed loop of this lab. The camera picture and the sentence go to the Octo policy, which consists of a transformer and an action head and returns the next four steps. MATLAB checks the steps, the robot carries out the first two, and a new picture is taken.', 5.6))
add(caption('Figure 1', 'The closed loop of this lab. MATLAB takes the picture, calls the policy, checks the steps that come back, and moves the robot.'))
add(P('**Closed loop.** The policy never sees the whole task at once. `UR_RunPolicy` takes a picture, asks the policy for the next four steps, lets the robot carry out the first two, and then takes a new picture and asks again. Because every answer is based on a fresh picture, the policy can correct a motion that went slightly wrong. This is called closed-loop control, as opposed to open-loop control, in which a complete motion is planned once and carried out without looking again. The policy also does not know where the robot is. It receives no joint angles and no coordinates, only pictures, so the gripper must be visible in every picture (Figure 2).'))
add(figure('fig2_view.png', 'Left, the camera picture of 1280 by 720 pixels with the square crop drawn in yellow. Right, the crop reduced to 256 by 256 pixels, which is what the policy receives. The gripper, a red block and the table are visible.', 5.6))
add(caption('Figure 2', 'What the policy sees. (a) The camera picture with the square crop `s.crop`. (b) The crop, reduced to 256 by 256 pixels. The gripper, the block and the place where the block goes must all be inside the crop.'))
add(P('**Why a pretrained model.** Octo was pretrained: its weights were found by training on a large collection of recordings from other robots before you received it. From that data the transformer has learned to recognize grippers, objects and table tops in pictures, and to connect them with the words of a sentence. What it has not learned is your situation. Your camera looks from a different place, your robot looks different, and one step of your robot is not the same length as one step of the robots in its training data. In Part 2 you run the pretrained policy as it is and record what it does.'))
add(P('**Learning from demonstrations.** Training a policy from recordings of the task being done is called imitation learning: the policy learns to give, for every picture, the same steps that the demonstrator gave. In this lab you are the demonstrator. With `UR_TeleopDemos` you drive the gripper from the keyboard, which is called teleoperation: every key press is one step of 2 cm in X, Y or Z, or one gripper command. You put the block somewhere in a marked pick area, drive the gripper to it, pick it up and put it in a square that is drawn on the table (Figure 3). While you drive, the script saves a picture before every second step, together with the four steps that you made next. One such recording, from the start pose to the block in the square, is called an episode. You can see where the block is. The policy will have to find it in the picture, and it will copy what you did, including your habits.'))
add(figure('fig3_demo.png', 'Side view of one demonstration. The gripper moves from the start to a point above the block, down to the grasp height, closes, moves up, moves above the square, moves down, opens and moves up. Dots mark the steps and squares mark the points at which a picture is saved.', 5.6))
add(caption('Figure 3', 'One demonstration, seen from the side. Every dot is one step of 2 cm, made with one key press. A picture is saved every second step, together with the four steps that follow it.'))
add(P('The policy can only be as good as your demonstrations. Take the same kind of route in every episode: above the block, down, close, up, above the square, down, open, up. Avoid steps that cancel each other, such as one step forward and one step back. A small error that you correct, for example stopping beside the block and moving over it before you descend, does no harm: it shows the policy how to return from an error. A policy that has only seen perfect motions has no example to follow once it is slightly off the path, and its errors then grow from picture to picture.'))
add(P('**Fine-tuning the action head.** In this lab only the action head is trained (Figure 4a). The transformer is left as it was pretrained, which is called freezing it. This has a practical advantage. Every recorded picture has to pass through the large transformer only once, and the readout is stored. The small action head is then trained on the stored readouts, which takes a few minutes on a laboratory PC without a graphics card.'))
add(P('Training proceeds in steps. In each training step the action head is shown a group of recorded pictures, its answers are compared with the steps of the demonstration, and its weights are changed a little so that the difference becomes smaller. The size of that difference is a number called the loss. To find out whether the action head has learned the task, and not only memorized the recorded pictures, one episode in six is kept aside. These validation episodes are never used for training, and the loss on them is called the validation loss. When the training loss keeps falling while the validation loss stops falling or rises again (Figure 4b), the action head has begun to memorize the training pictures, which is called overfitting. `UR_FineTune` also reports the position error, the average distance in millimeters between a step that the action head predicts for a validation picture and the step that you made (Figure 4c).'))
add(figure('fig4_finetune.png', 'Left, a diagram: the transformer with 93 million weights is not changed, the action head with 1.8 million weights is trained on the demonstrations. Middle, training loss and validation loss against the training step. Right, the position error on the validation pictures against the training step.', 5.6))
add(caption('Figure 4', 'Fine-tuning. (a) Only the action head is trained. (b) Training loss and validation loss of one fine-tuning run. (c) The position error on the validation pictures of the same run.'))
add(P('**Safety limits.** The steps come from a neural network, and nothing guarantees that they are sensible. Before the robot carries out a step, the function `lab6_execute` checks it against an allowed box (Figure 5), and `UR_RunPolicy` shortens every step that is longer than `s.max_step`. The flange cannot go below the grasp height, so the fingers cannot be driven into the table, and a run ends as soon as a step would leave the box sideways. The same function carries out your key presses during recording, so the robot moves in exactly the same way when it is recorded and when the policy controls it.'))
add(figure('fig5_box.png', 'The allowed box. Seen from above it is the smallest rectangle around the pick area, the square and the start position, enlarged by a margin. Seen from the side it reaches from the grasp height, the height of the flange when the fingers are around the block, up to s.z_travel above it. The flange must stay inside the box.', 5.4))
add(caption('Figure 5', 'The allowed box. (a) In X and Y it surrounds the pick area, the square and the start position, with the margin `s.box_margin`. (b) In Z it reaches from the grasp height `s.grasp_z`, which is the height of the flange when the fingers are around the block, up by `s.z_travel`.'))
add(P('Table 1 lists the files of this lab. The scripts call seven robot functions of the MathWorks support package for you. You know six of them from Lab 5: `urRTDEClient`, `readJointConfiguration`, `readCartesianPose`, `sendJointConfigurationAndWait`, `readMotionStatus` and `actuateGripper`. The seventh, `followJointWaypoints`, moves the robot through several joint positions as one smooth motion without stopping at each of them. You do not type any of these calls yourself.'))
add(tcap('Table 1', 'Files of this lab'))
add(table([3500, 5140], ['File and call', 'What it does'], [
    ['`lab6_settings.m`', 'The only file that you edit. It holds every value that you measure or choose in this lab. All the scripts below read their values from it.'],
    ['`UR_RunPolicy(\'pretrained\')`, `UR_RunPolicy(\'head_20\')`', 'Lets the policy control the robot in the closed loop of Figure 1, with the pretrained action head or with one that you fine-tuned. Saves the pictures and the steps of every run in the folder `runs`.'],
    ['`UR_TeleopDemos(10)`', 'Records the given number of demonstrations while you drive the gripper from the keyboard. Each episode becomes a folder `ep_001`, `ep_002`, ... inside the folder `demos`.'],
    ['`UR_RecordDemos(10)`', 'The alternative to `UR_TeleopDemos`: the robot records by itself, with a scripted motion. Use it only as described at the end of Task 4.'],
    ['`UR_FineTune(\'head_20\')`', 'Fine-tunes the action head on the recorded episodes and stores it under the name that you give. `UR_FineTune(\'head_5\', 5)` uses only the first 5 episodes.'],
    ['`UR_Where`', 'Prints the joint angles and the flange position of the robot in the form that `lab6_settings.m` needs. Nothing moves.'],
    ['`lab6_view`', 'Shows the camera picture and the part of it that the policy sees. Nothing moves.'],
    ['`test_lab6_offline`', 'A self-test of the software that needs no camera and no robot.'],
    ['`lab6_setup_python`', 'Installs the Python that the policy needs, once per PC and user (about 15 minutes, 3 GB).'],
    ['`[D, G, goals] = lab6_teacher(p, g, goals, n, step)`', 'The scripted motion of `UR_RecordDemos`: returns the next `n` steps of the pick and place from the flange position `p`. `lab6_goals` writes its list of goals.'],
    ['`[nDone, leftBox] = lab6_execute(rig, box, D, G)`', 'Checks the steps `D` and the gripper commands `G` against the allowed box from `lab6_box` and carries out those that pass.'],
    ['`Lab6Rig.m`, `lab6_check_settings.m`, `lab6_load_policy.m`, `lab6_python.m`', 'Helper files: the connection to the robot and the camera, a check of your settings, and the link from MATLAB to Python.'],
    ['`lab6_policy.py`, `lab6_finetune.py`, `lab6_sim.py`', 'The Python side: the policy, the training program, and the simulated station of Appendix A. MATLAB runs them for you.'],
]))
add(P(''))

# ===================================================================================== BEFORE YOU START
add(H1('Before You Start'))
add(P('Check each point, and ask your instructor if one is not met:'))
add(bullet('You have completed the Vision-Guided Pick and Place lab (Lab 5): MATLAB connects to the robot, and the server program with the gripper script plays on the Teach Pendant.'))
add(bullet('The Script Code node of your server program holds the script ' + SERVER + ' from the Lab 6 folder. It is the script of Lab 5 with one added line, which lets the program be started again after a run was interrupted in the middle of a motion. Replace the content of the node if it still holds the Lab 5 version.'))
add(bullet('The camera is on its mount beside the robot base, at about the height of the robot\'s shoulder, and looks down across the table in front of the robot (Figure 2a). This is a different camera position from Lab 5. The mount is rigid, the camera cable runs where the arm cannot catch it, and the camera is plugged into a USB 3.0 port.'))
add(bullet('A white sheet of paper is taped flat on the table in front of the robot, and you have a marker, a ruler, and one colored block that fits between the open gripper fingers with at least 1 cm to spare on each side. The color of the block must differ clearly from the table and from everything else in the picture.'))
add(bullet('The Python of this lab is installed on your PC. If the first step of Task 1 reports that Python was not found, run `lab6_setup_python` once. It needs an internet connection and about 15 minutes.'))
add(bullet('All the files listed at the top of this manual are in one folder, the Lab 6 folder, and that folder is the Current Folder of MATLAB.'))
add(warn('In this lab the robot moves to positions that a neural network chooses, and during recording it moves at every key press. Keep everyone outside the reach of the arm while a script runs, keep one hand near the e-stop at all times, and keep the speed slider at 25%. Reach into the workspace only when a script asks you to move the block, and take your hand out before you press a key.'))
add(warn('Do not move the camera, its mount, the white sheet or the table once you have started Part 3. A policy that was fine-tuned on pictures from one camera position does not work from another.'))
add(P('**Freedrive and running.** As in Lab 5, the Teach Pendant moves the robot, in Freedrive or from the Move screen, only while no program is playing, and MATLAB can move the robot only while the server program is playing (its node is Green). Stop the server program before you move the robot by hand, and press Play again before a script moves it. Reading the robot from MATLAB, which is all that `UR_Where` does, works in both states.'))
add(P('**Working without the robot.** Every part of this lab can also be done on a simulated station, on a lab PC or on your own computer, with the same scripts. Appendix A explains how. Use it while you wait for your turn at the robot, or to finish a part that you could not complete in the lab.'))

# ===================================================================================== PART 1
add(H1('Part 1 - Software and Station Setup'))
add(P('Before the policy moves anything, confirm that the software works, that the camera sees the right part of the table, and tell the scripts where the table, the pick area and the square are.'))
add(H2('Task 1: Verify the Software and the Camera View'))
n = newlist()
add(step('In MATLAB, make the Lab 6 folder the Current Folder. Type `test_lab6_offline` in the Command Window and press Enter. It tests the helper functions, starts Python, runs a pick and place on the simulated station, and asks the pretrained policy for one answer. It takes one to two minutes and must end with the line ALL OFFLINE LAB 6 TESTS PASS. If it stops with an error that says Python or the pretrained model was not found, run `lab6_setup_python` and repeat the test.', n))
add(step('Open `lab6_settings.m`. Under CONNECTION, check that `s.robotIP` is the IP address of your robot. Save the file.', n))
add(step('Type `lab6_view`. Figure 2 of MATLAB shows the camera picture with a yellow square, and next to it the content of the square. The white sheet must fill most of the square. If an error says that no camera was found, check the cable and the USB 3.0 port, as in Lab 5.', n))
add(step('The yellow square is the crop `s.crop = [left top width height]` in pixels. Width and height are both 720, the full height of the picture, so the only value to choose is `left`, between 1 and 561. You will check the crop again at the end of Task 2, when the pick area and the square are marked on the sheet.', n))

add(H2('Task 2: Measure the Station Values'))
add(P('The scripts need four station values: the start pose, the grasp height, the pick area and the position of the square. You bring the robot to each place with the Teach Pendant and read it with `UR_Where`. Stop the server program first, set the speed slider to 25%, and record every value in Table 2.'))
n = newlist()
add(step('**Start pose.** Bring the robot to a pose with the tool pointing straight down: joint 5 = 90, and joints 2, 3 and 4 adding up to −270 degrees, as at a Ready position. Choose joints 1 to 3 so that the gripper is over the middle of the white sheet, with the fingertips about 10 cm above it. Choose joint 6 so that the camera sees both fingers side by side (Figure 2). Type `UR_Where`. It must report that the tool is less than 2 degrees away from pointing straight down. Copy the printed line that begins with `s.start_pose` into TASK 2 of `lab6_settings.m`, and record the angles in Table 2.', n))
add(step('**Grasp height.** Put the block on the sheet under the gripper, with two of its faces parallel to the fingers. Open the gripper if it is closed. On the Move screen, lower the gripper with the Z button, and correct with X and Y, until the open fingers are on both sides of the block and the fingertips are about 15 mm above the table. Do not use Freedrive here, because the tool must stay pointing straight down. Type `UR_Where` and enter the printed Z as `s.grasp_z`. This is the lowest height that any script will allow.', n))
add(step('**The square.** Raise the gripper by about 10 cm with the Z button and take the block away. With the X and Y buttons, move the gripper to the place where the block is to be put down: a spot on the sheet at one side of the picture, about 25 cm from the start position. Lower the gripper to about 3 cm above the sheet, put the block on the sheet centered under it, and draw a square of about 8 cm by 8 cm around the block with the marker, with its sides parallel to the faces of the block. Type `UR_Where` and enter X and Y as `s.target_xy`.', n))
add(step('**The pick area.** The pick area is a rectangle on the sheet in which the block may lie at the start of a run, about 14 cm by 12 cm. Its nearest edge must be at least 10 cm away from the center of the square. Move the gripper over one corner of the rectangle, mark the sheet below the center of the gripper with a small dot, and run `UR_Where`. Do the same at the diagonally opposite corner. From the two readings, enter the smaller and the larger X and the smaller and the larger Y as `s.pick_area = [Xmin Xmax Ymin Ymax]`. Draw the other two corners with the ruler. Use small dots only: a heavy outline would look like a second square to the policy.', n))
add(step('Save `lab6_settings.m`. Raise the gripper by 10 cm, bring the robot back to the start pose, and take the block away. Type `lab6_view` again. The gripper, the four dots of the pick area and the whole square must be inside the yellow square, with the gripper in the upper half. If something is cut off at the left or at the right, change `left` in `s.crop` and look again. If it cannot be made to fit, ask your instructor before you move the camera.', n))
add(tcap('Table 2', 'Station values (angles in degrees, positions in meters)'))
add(table([2600, 6040], ['Value', 'Your measurement'], [
    ['`s.start_pose` (J1 to J6)', ''], ['Flange X, Y, Z at the start pose', ''], ['`s.grasp_z`', ''],
    ['`s.target_xy` (X, Y)', ''], ['Pick area corner 1 (X, Y)', ''], ['Pick area corner 2 (X, Y)', ''],
    ['`s.pick_area` (Xmin Xmax Ymin Ymax)', ''], ['`s.crop`', '']]))
add(P(''))

# ===================================================================================== PART 2
add(H1('Part 2 - The Pretrained Policy'))
add(P('You now run Octo exactly as it was downloaded. The purpose is to see what a pretrained policy does on a robot that it was not trained on, and to have a baseline for Part 5.'))
add(H2('Task 3: Run the Pretrained Policy'))
n = newlist()
add(step('In `lab6_settings.m`, read the line `s.task` under THE TASK. If your block is not red, change the color word in the sentence. Save the file. Use this sentence, unchanged, for the rest of the lab.', n))
add(step('Press Play on the Teach Pendant so that the server program is playing (Green). Put the block in the pick area, with its faces parallel to the sides of the square.', n))
add(step('Type `UR_RunPolicy(\'pretrained\')`. The model is loaded, which takes about 40 seconds the first time in a MATLAB session. The script then prints a warning and waits. Check that everyone is out of reach of the arm, type `yes` and press Enter.', n))
add(step('The robot moves to the start pose and opens the gripper, and the loop of Figure 1 begins. Figure 1 of MATLAB shows each picture that the policy receives. For every picture the Command Window prints the two steps that the robot will carry out, in millimeters, and the gripper command. The first two pictures of a session take several seconds each; after that the policy answers in about one second. Watch the robot, with your hand near the e-stop.', n))
add(step('The run ends by itself when the policy has stopped moving, when a step would leave the allowed box, or after `s.max_pictures` pictures. To end it earlier, click Figure 1 and press q, or close Figure 1. The Command Window prints why the run ended, and the robot returns to the start pose. If the gripper is still closed at the end, the script asks you to press Enter before it opens it, and a block that it holds drops onto the sheet.', n))
add(step('Record the run in Table 3. Then put the block at a different spot of the pick area and run the script again, until you have three runs.', n))
add(tcap('Table 3', 'Runs of the pretrained policy'))
add(table([800, 1900, 1500, 1300, 3140], ['Run', 'Block at (near, middle, far; left, right)', 'Moved toward the block (Y/N)', 'Grasped (Y/N)', 'Why the run ended, and what you saw'],
          [[str(i), '', '', '', ''] for i in (1, 2, 3)]))
add(P(''))
add(P('The pretrained policy usually moves the gripper in the direction of the block, which shows that it finds the gripper and the block in the picture, but it does not complete the task. Keep your notes: Assessment Question 1 asks you to explain what you saw.'))

# ===================================================================================== PART 3
add(H1('Part 3 - Record Demonstrations'))
add(P(f'You now record {N_DEMOS} demonstrations with the keyboard. For every episode you put the block at a new spot in the pick area, the robot goes to a start position that is slightly different every time, and you drive the gripper to the block, pick it up and put it in the square while the pictures and your steps are saved (Figure 3). One person drives, and a second person keeps a hand near the e-stop.'))
add(H2('Task 4: Record with UR_TeleopDemos'))
n = newlist()
add(step('Check that the server program is playing and the speed slider is at 25%. Type `UR_TeleopDemos(10)`, check that everyone is out of reach of the arm, type `yes` and press Enter. The robot moves to the start pose and opens the gripper.', n))
add(step('Figure 1 of MATLAB shows the camera picture and asks for the block. Put the block at a spot in the pick area, with its faces parallel to the sides of the square, and take your hand out of the workspace. Click Figure 1 once, so that it receives the keys, and press Enter. The robot moves to its start position for this episode.', n))
add(step('You now drive the gripper. The up and down arrow keys make one step in +X and −X (away from and toward the robot base), the left and right arrow keys one step in +Y and −Y, and the keys w and s one step up and down. The space bar closes or opens the gripper. One step is 2 cm long; hold Shift for a short step of 5 mm. A key that you press while the robot is still moving is ignored.', n))
add(step('Record the episode. Move the gripper above the block, and use short steps until the block is centered between the fingers. Press s until the Command Window reports that the gripper is at the lowest allowed height, which is the grasp height. Press the space bar to close the gripper. Lift the block by three steps, move it above the center of the square, lower it to the lowest height, press the space bar to open the gripper, and move up by three steps.', n))
add(step('Press Enter to save the episode. If something went wrong, for example the block was pushed away or dropped, press Backspace instead: the episode is thrown away and you record it again. The robot returns to the start pose, and the script asks for the block at a new spot.', n))
add(step('Record the remaining episodes in the same way. Use a different spot every time and cover the whole pick area: the corners, the edges and the center. Keep hands, sleeves and shadows out of the camera picture while you drive: everything that the camera sees becomes part of the training data. To stop early, press q.', n))
add(step(f'When the script has finished, type `UR_TeleopDemos(10)` once more, so that the folder `demos` holds {N_DEMOS} episodes. New episodes are always added to the ones that are there.', n))
add(step('If you notice later that the block did not end in the square in an episode, delete the folder of that episode (for example `demos/ep_007`) in the Current Folder panel of MATLAB. A demonstration of a failed pick teaches the policy to fail.', n))
add(step('Look at one episode. Open the folder `demos/ep_001`. It holds the pictures `frame_01.png`, `frame_02.png`, ..., the sentence in `task.txt`, and the table `steps.csv`. Each row of the table belongs to one picture: the flange position and the gripper state when the picture was taken, and the four steps that you made next. Find the picture at which the gripper command changes from +1 (open) to −1 (close), and check in that picture that the fingers are around the block.', n))
add(P(f'**If you cannot record usable demonstrations.** If the keyboard recording does not work at your station, or the policy that you fine-tune in Part 4 fails in every trial although you recorded carefully, the robot can record by itself. In the Current Folder panel of MATLAB, rename the folder `demos` to `demos_keyboard`, so that the two kinds of demonstrations are not mixed. Put the block in the center of the square, with its faces parallel to the sides of the square, and type `UR_RecordDemos(10)`. After a typed `yes`, the robot carries the block to a random spot in the pick area, picks it up with a scripted motion and puts it back in the square, once per episode. It moves on its own for the whole time: keep everyone out of reach of the arm and do not touch the block. Watch the first episode closely. If the gripper misses the block or pushes it, click Figure 1, press q so that the script stops after this episode, and correct `s.grasp_z` or `s.target_xy`. Run the script twice for {N_DEMOS} episodes and continue with Part 4. State in your report which demonstrations you used.'))

# ===================================================================================== PART 4
add(H1('Part 4 - Fine-Tune the Policy'))
add(P('The demonstrations now become training data for the action head. The robot is not used in this part.'))
add(H2('Task 5: Fine-Tune with UR_FineTune'))
n = newlist()
add(step(f'Type `UR_FineTune(\'head_{N_DEMOS}\')`. The messages in the Command Window come from the Python training program. In its first part every picture passes through the transformer, about half a second per picture, and it prints one line per episode. In its second part the action head is trained for 3000 training steps, and about every 100 steps it prints the training loss, the validation loss, the position error and the percentage of gripper commands that agree with your demonstrations. The whole run takes about ten minutes.', n))
add(step('When the training has finished, Figure 3 of MATLAB shows the loss curves and the position error, as in Figure 4b and 4c. Save the figure for your report, and record the final values, which are also printed, in the first row of Table 4.', n))
add(step('Now fine-tune a second action head on fewer demonstrations: type `UR_FineTune(\'head_5\', 5)`. It uses only the first five episodes, and it is faster, because the readouts of those episodes are already stored. Record its final values in the second row of Table 4, and compare the two pairs of loss curves.', n))
add(tcap('Table 4', 'Fine-tuning results (final values)'))
add(table([1700, 1300, 1500, 1500, 1700, 1440], ['Action head', 'Episodes', 'Training loss', 'Validation loss', 'Position error (mm)', 'Gripper correct (%)'],
          [[f'`head_{N_DEMOS}`', '', '', '', '', ''], ['`head_5`', '', '', '', '', '']]))
add(P(''))
add(P('A position error of a few millimeters per step on the validation pictures means that the action head reproduces your steps on pictures that it was not trained on. It does not yet mean that the robot completes the task: on the robot every small error changes the next picture. Only trials on the robot can show that.'))

# ===================================================================================== PART 5
add(H1('Part 5 - Evaluate the Fine-Tuned Policy'))
add(P('A policy is judged by trials, not by its loss. You run the fine-tuned policy ten times, from ten different positions of the block, and count how often it completes the task. A trial counts as a success when the block rests on the table with its center inside the square at the end of the run.'))
add(H2('Task 6: Ten Trials'))
n = newlist()
add(step('Check that the server program is playing. Put the block in the pick area, with its faces parallel to the sides of the square, as in your demonstrations.', n))
add(step(f'Type `UR_RunPolicy(\'head_{N_DEMOS}\')`, check that everyone is out of reach, and type `yes`. Watch the run with your hand near the e-stop. The policy should move above the block, descend, close the gripper, lift the block, carry it over the square, lower it and open the gripper.', n))
add(step('Record the trial in Table 5. Then move the block to a new spot and repeat, until you have ten trials. Spread the ten spots over the whole pick area: the four corners, the middles of the four edges, and two spots near the center. Do not repeat a trial because it failed. A failed trial is a result.', n))
add(step('Compute the success rate: the number of trials in which the block ended in the square, divided by ten.', n))
add(tcap('Table 5', f'Ten trials of the fine-tuned policy `head_{N_DEMOS}`'))
add(table([800, 2200, 1300, 1500, 1100, 1740], ['Trial', 'Block at (spot in the pick area)', 'Grasped (Y/N)', 'In the square (Y/N)', 'Pictures', 'Note'],
          [[str(i), '', '', '', '', ''] for i in range(1, 11)] + [['Success rate', '', '', '', '', '']]))
add(P(''))
add(H2('Task 7: Fewer Demonstrations'))
n = newlist()
add(step('Choose five of the ten spots of Table 5: two corners, two edge middles and one spot near the center. Run `UR_RunPolicy(\'head_5\')` once from each of them and record the trials in Table 6.', n))
add(step(f'Copy the results of `head_{N_DEMOS}` at the same five spots from Table 5 into the last column of Table 6, and compute both success rates.', n))
add(tcap('Table 6', 'The same five spots with five demonstrations and with all demonstrations'))
add(table([800, 2700, 1700, 1700, 1740], ['Trial', 'Block at (spot in the pick area)', '`head_5`: grasped (Y/N)', '`head_5`: in the square (Y/N)', f'`head_{N_DEMOS}`: in the square (Y/N)'],
          [[str(i), '', '', '', ''] for i in range(1, 6)] + [['Success rate', '', '', '', '']]))
add(P(''))
add(P('If a run does not go as planned, find the cause before you change anything:'))
add(bullet('The gripper descends next to the block and closes beside it, at most spots: the demonstrations do not cover the pick area well, or there are too few of them. Record ten more with `UR_TeleopDemos(10)`, at the spots where the policy fails, and fine-tune again under a new name.'))
add(bullet('The policy wanders, or closes the gripper too early, at most spots: your demonstrations differ too much from each other. Record them again with the same route in every episode, or use the alternative at the end of Task 4.'))
add(bullet('The fine-tuned policy fails everywhere, although the position error in Table 4 is small: something in the picture has changed since the recording. Check with `lab6_view` that the camera and the sheet have not moved, that the room light is the same, and that the block lies in the orientation of the demonstrations.'))
add(bullet('The policy moves in short steps back and forth above the block and never descends: let the run continue for a few pictures. If it does not descend, treat the trial as failed and note it.'))
add(bullet('"Run ended ...: a step would have left the allowed box": the policy asked for a motion away from the working area. This is the safety limit doing its work. Note it as a failed trial.'))
add(bullet('"No joint solution near the current pose": the start pose is so close to the limit of the robot\'s reach that a step cannot be reached. Choose a start pose with the gripper nearer to the middle of the sheet and record the demonstrations again.'))
add(bullet('"Joint move ... did not complete" or "Move to ... did not complete": the server program is not playing, the robot is in a protective stop, or the speed slider is far below 25%. Clear the stop on the Teach Pendant, press Play and run the script again.'))
add(bullet('"\'urRTDEClient\' object is not able to connect with server": another MATLAB window or session still holds the connection to the robot. Close it, or type `clear all` in it, and run the script again.'))
add(bullet('Before you run a script again after a stop with an error: every script opens the gripper when it starts, at the start pose, so a block that the gripper still holds drops onto the sheet from there. Put it back where the next run needs it.'))
add(P('When you finish, power down the robot: stop the program, tap the Robot State icon at the left of the footer and Power Off the robot arm, then press the physical power button on the Teach Pendant.'))

# ===================================================================================== GOING FURTHER
add(H1('Part 6 - Going Further (Optional)'))
add(P('Three experiments that need no new files. First, the length of the open-loop stretch: set `s.exec_steps` to 4 in `lab6_settings.m`, so that the robot carries out all four predicted steps before the next picture is taken, and repeat five trials. The runs are faster, and the policy looks half as often. Second, the averaging: the action head draws its answer at random from the motions that it considers likely, and `s.n_samples = 4` averages four such answers. Set it to 1 and compare the printed steps from picture to picture. Third, a change that the demonstrations did not contain: use a block of another color without changing the sentence, or put a second object on the sheet, and see whether the policy still completes the task. Set every value back when you have finished.'))

# ===================================================================================== ASSESSMENT
add(H1('Assessment Questions'))
add(P('**Q1.**  Describe what the pretrained policy did in Task 3. Octo was trained on about 800,000 recordings, yet it did not complete a simple task on your robot. Name three differences between your station and the data it was trained on that can explain this, and explain why a few demonstrations from your own station were enough to change the result.'))
add(P('**Q2.**  Compare the curves of `head_5` and of the action head that was trained on all demonstrations (Table 4 and your saved figures). How do the training loss and the validation loss differ between the two, and what does the difference tell you? Which of the numbers in Table 4 predicted the success rates of Tables 5 and 6 best?'))
add(P('**Q3.**  In some of your demonstrations you made a small error and corrected it. Explain what a policy that was trained only on perfect demonstrations would do after its first small error, and why this problem exists in closed-loop imitation but not when a classifier labels separate pictures. Name one habit of your own driving that you saw again in the fine-tuned policy.'))
add(P('**Q4.**  The steps of the policy pass through two limits before the robot moves: the step length `s.max_step` and the allowed box. Name one failure that these limits prevent and one failure from your trials that they cannot prevent. What additional check could MATLAB make before the gripper closes?'))
add(P('**Q5.**  Compare this lab with Lab 5, where the block was found by color thresholds and a calibration. For each of the two methods, state what has to be redone when (a) the camera is moved, (b) the block has another color, and (c) the task changes to stacking two blocks. Which method placed the gripper more accurately, and which would you choose for a production line that picks one known part? Explain.'))
add(P('**Deliverable:** Completed Tables 2 through 6, the two training figures of Task 5, and a run of your fine-tuned policy demonstrated live to your instructor. A group that worked through Appendix A instead hands in the same tables and figures, marked as simulated.'))

# ===================================================================================== APPENDIX A
add(H1('Appendix A - Working Offline: the Simulated Station'))
add(P('This appendix lets you do the whole lab without the robot cell. The file `lab6_sim.py` contains a simulated station: a UR3e with a two-finger gripper, a table with a white sheet, a 4 cm block, a square, and a camera at the shoulder of the robot (Figure A1). The simulated robot has the dimensions of the real one, so `UR_Where` reports the same flange positions for the same joint angles. One switch in `lab6_settings.m` connects every script of this lab to the simulated station in place of the robot and the camera. The policy, the recording, the fine-tuning and the evaluation are the same programs in both cases.'))
add(figure('figA1_sim.png', 'The simulated station. Top left, the simulated camera picture with the crop. Top right, the crop that the policy sees, with the gripper, a red block and the square. Bottom, five pictures of one run of a fine-tuned policy, from the start to the block in the square.', 5.6))
add(caption('Figure A1', 'The simulated station. (a) The simulated camera picture with the crop. (b) What the policy sees. (c) Five pictures of one run of a fine-tuned policy.'))
n = newlist()
add(step('**Software.** On a lab PC the Python of this lab is already installed. On your own computer (Windows, Linux or Mac, with MATLAB R2024b or newer; no toolboxes are needed), copy the Lab 6 folder, make it the Current Folder, and run `lab6_setup_python` once. It downloads about 3 GB and takes about 15 minutes. The robot support packages are not needed for the simulated station.', n))
add(step('**Settings.** Open `lab6_settings.m`, set `s.useSim = true`, and save the file. Every script now prints SIMULATED STATION when it starts. Remember to set the switch back to `false` before you work at the robot.', n))
add(step('**Task 1.** Run `test_lab6_offline` and `lab6_view`. The picture is that of Figure A1.', n))
add(step('**Task 2.** The simulated station has fixed station values, which the settings file fills in by itself when `s.useSim` is `true`. Run `UR_Where` and enter into Table 2 the start pose that it prints, together with the simulated values: `s.grasp_z = 0.100`, `s.pick_area = [0.30 0.44 -0.14 -0.02]`, `s.target_xy = [0.40 -0.24]` and `s.crop = [101 1 720 720]`.', n))
add(step('**Task 3.** Run `UR_RunPolicy(\'pretrained\')`. The script does not ask for `yes`. It asks where the block is: type X and Y in meters, separated by a space, or press Enter for a random spot in the pick area. Use three of the spots of Table A1. At the end the script prints whether the simulated block is in the square.', n))
add(step('**Task 4.** Run `UR_TeleopDemos(10)` twice. The script puts the simulated block at a new spot for every episode, and it does not ask for `yes` or for the block. Click Figure 1 of MATLAB once and drive the gripper with the keys of Task 4 while you watch the picture in Figure 1, which is the view of the simulated camera. After you press Enter, the script prints whether the block ended in the square. The alternative, `UR_RecordDemos(10)`, works on the simulated station as well.', n))
add(step('**Task 5.** As in the main text. The training program is the same, and so are its times.', n))
add(step('**Tasks 6 and 7.** For each trial, type the X and Y of one row of Table A1 when the script asks where the block is. Use all ten rows for Task 6, and rows 1, 3, 5, 7 and 9 for Task 7. Take the result of each trial from the line that the script prints at the end, and from the last picture in Figure 1 of MATLAB.', n))
add(tcap('Table A1', 'Block positions for the simulated trials (flange coordinates in meters)'))
spots = [(0.31, -0.13), (0.37, -0.13), (0.43, -0.13), (0.31, -0.08), (0.37, -0.09), (0.43, -0.08), (0.31, -0.03), (0.37, -0.03), (0.43, -0.03), (0.37, -0.06)]
add(table([1200, 1800, 1800, 1200, 1800, 840], ['Trial', 'X (m)', 'Y (m)', 'Trial', 'X (m)', 'Y (m)'],
          [[str(i + 1), f'{spots[i][0]:.2f}', f'{spots[i][1]:.2f}'.replace('-', '−'), str(i + 6), f'{spots[i + 5][0]:.2f}', f'{spots[i + 5][1]:.2f}'.replace('-', '−')] for i in range(5)]))
add(P(''))
add(P('What to expect on the simulated station: the pretrained policy moves but does not pick the block up. An action head that was fine-tuned on 20 careful keyboard demonstrations puts the block in the square in about seven to nine trials of ten, and one that was fine-tuned on five of them in one or two trials of five. With the scripted demonstrations of `UR_RecordDemos` it is about eight of ten. Your numbers depend on how consistent your demonstrations are: a single careless episode among the 20 can halve the success rate.'))
add(P('What the simulated station cannot show: changing room light, shadows, a camera that was bumped, a block that is pushed aside or tilts in the fingers, and the time that a real robot needs. In the simulator the block counts as grasped when the fingers close with the block between them, within about 2 cm of the center of the gripper and deep enough between the fingers. A real block that is caught at its edge may turn or slip.'))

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
