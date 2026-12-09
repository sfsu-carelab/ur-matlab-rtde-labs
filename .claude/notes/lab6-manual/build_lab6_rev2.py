"""Build the Lab 6 manual Rev2 (Rev1 as edited by Dr. Quintero on Box, the hardware session of 2026-12-07 and his Rev1 comments). The Lab 5 Rev5 manual is used only as the donor of styles,
numbering, header and footer; the whole body is written here.
usage: build_lab6_rev2.py <Lab 5 ..._Rev5.docx> <figures dir> <out docx>   (needs dx.py and lxml)"""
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
for e in inline('  `lab6_settings.m` (the only file you edit), `UR_GoToStart.m`, `lab6_view.m`, `UR_MeasureStation.m`, `UR_RunPolicy.m`, `UR_TeleopLive.m`, `UR_FineTune.m`, `test_lab6_offline.m`, and the other files that Table 1 lists. Also in the folder: ' + SERVER + ' (runs on the robot).'):
    p.append(e)
add(p)

# ===================================================================================== OVERVIEW
add(H1('Overview'))
add(P('A robot is usually told exactly how to do a task: a programmer writes rules for finding the object in a camera picture and teaches the poses for picking it up. In this lab nobody writes those rules. A neural network looks at the camera picture, reads a sentence such as "pick up the red block and put it in the square", and answers directly with the next small motions of the gripper. Such a network is called a vision-language-action (VLA) model.'))
add(P('You are handed a VLA model called Octo that has already been trained on about 800,000 recorded robot motions from many laboratories. It has never seen your robot, your camera or your table, and you will see that it does not complete the task. You then record a small number of demonstrations of the task yourself, by driving your own robot from the keyboard, use them to fine-tune the model, and measure how much better the fine-tuned model performs. MATLAB runs the camera, the robot and the control loop throughout; the model itself runs in Python, and MATLAB calls it.'))

# ===================================================================================== OBJECTIVES
add(H1('Learning Objectives'))
add(P('After completing this lab, you will be able to:'))
add(bullet('Run a vision-language-action policy in closed-loop from MATLAB, and explain how a camera picture and a sentence become robot motion. A **policy** is a function that receives what the robot observes and returns what the robot should do next.'))
add(bullet('Record demonstrations of a pick-and-place task as pairs of pictures and motions. A **demonstration** is one recording of the task being done correctly, from the start pose to the finished task.'))
add(bullet('Fine-tune a pretrained policy on your demonstrations, and read its training and validation curves. **Fine-tuning** means continuing the training of a model that has already been trained on other data, using a small amount of your own data.'))
add(bullet('Evaluate a policy by its success rate over repeated trials, and compare the pretrained policy with fine-tuned ones. The **success rate** is the number of trials in which the task was completed divided by the number of trials.'))

# ===================================================================================== BACKGROUND
add(H1('Background: From Pictures to Motion'))
add(P('**Octo policy:** Octo is a neural network with two parts (Figure 1). The first part, the Transformer, receives the Camera Picture and the Sentence that describes the desired task, and condenses both into a list of 768 numbers called the Readout. The second part, the Action Head, turns the Readout into the Next Four Steps of the gripper.'))
add(P('**What a step is:** A step is one small motion command. It consists of a change of the position of the tool flange, $dX$, $dY$ and $dZ$ in meters along the axes of the robot base frame, and one gripper command {open or close}. The flange is the mounting face at the end of the arm, and the gripper moves with it. The length of a step is not fixed. The policy chooses it anew for every step: about 2 cm while the gripper travels, because the steps of your demonstrations are 2 cm long, and shorter when it is close to the block. MATLAB shortens any step that is longer than 3 cm. The orientation of the gripper is not changed in this lab: the tool always points straight down.'))
add(figure('fig1_loop.png', 'The closed loop of this lab. The Camera Picture and the Sentence go to the Octo policy, which consists of a Transformer that is not changed in this lab and an Action Head that is trained in Task 5. The Transformer passes the Readout to the Action Head, which returns the Next Four Steps, each one dX, dY, dZ and a gripper command. MATLAB checks the steps, the robot carries out the first two, and the camera takes a new picture.', 5.8))
add(caption('Figure 1', 'The closed-loop of this lab. MATLAB takes the picture, calls the policy, checks the steps that come back, and moves the robot.'))
add(P('**Closed-loop:** `UR_RunPolicy` repeats the following loop until the run ends:'))
n = newlist()
add(step('MATLAB takes a Camera Picture and cuts out the square part that the policy sees.', n))
add(step('MATLAB gives the picture and the Sentence to the policy, and the policy answers with the Next Four Steps.', n))
add(step('MATLAB checks the steps: it shortens a step that is too long, and it ends the run if a step would leave the allowed box (Safety limits, below).', n))
add(step('The robot carries out the first two steps. The other two are thrown away.', n))
add(step('The scene has changed. MATLAB takes a new picture, and the loop starts again at 1.', n))
add(P('The feedback signal of this loop is the picture. No distance between the gripper and the block is measured, and no position error is computed anywhere in MATLAB. The policy compares nothing with a setpoint: it has learned which motion usually follows a picture like the present one, and because every answer is based on a fresh picture, a motion that went slightly wrong is corrected in the next pass. This is called closed-loop control, as opposed to open-loop control, in which a complete motion is planned once and carried out without looking again. Inside this loop runs a second, much faster one: for every step, the controller of the robot regulates the joint angles until the flange has reached the commanded position. That inner loop is the position control that you know from the earlier labs; the policy only supplies its targets.'))
add(P('**What the policy does not know:** The picture shows the whole scene, the block and the square included, but the policy does not plan the whole task from it. Each call returns only the next four steps, about 8 cm of motion, and the policy keeps no memory of earlier calls: all it receives is the present picture, the one before it, and the Sentence. It also does not know where the robot is. It receives no joint angles and no coordinates, only pictures, so the gripper must be visible in every picture (Figure 3).'))
add(P('**Why a pretrained model:** Octo was pretrained: its weights, the numbers inside the network, were found by training on a large collection of recordings from other robots before you received it. From that data the Transformer has learned to recognize grippers, objects and table tops in pictures, and to connect them with the words of a sentence. What it has not learned is your situation. Your robot looks different, your camera sees it from a slightly different place, and one step of your robot is not the same length as one step of the robots in its training data.'))
add(P('**Fine-tuning:** In Part 4 only the Action Head is trained on your demonstrations. The Transformer stays as it was pretrained. It already recognizes the gripper and the block in a picture, so the small Action Head only has to learn the steps of your robot. This is why 20 demonstrations and a few minutes on a laboratory PC are enough.'))
add(P('**Safety limits:** The steps come from a neural network, and nothing guarantees that they are sensible. Before the robot carries out a step, MATLAB checks it against an allowed box (Figure 4), and `UR_RunPolicy` shortens every step that is longer than `s.max_step` (3 cm). The flange cannot go below the grasp height, so the fingers cannot be driven into the table. A run ends as soon as a step would leave the box sideways. The same box limits your own driving during recording.'))
add(P('Table 1 lists the files of this lab.'))
add(tcap('Table 1', 'MATLAB files of this lab'))
add(table([3000, 5640], ['File and call', 'What it does'], [
    ['`lab6_settings.m`', 'The only file that you edit. It holds every value that you measure or choose in this lab. All the scripts below read their values from it.'],
    ['`test_lab6_offline`', 'A self-test of the software that needs no robot and no camera (Task 1).'],
    ['`UR_GoToStart`', 'Moves the robot back to your start pose with one joint move, after you type `yes`.'],
    ['`lab6_view`', 'Shows the live camera picture and the square part of it that the policy sees, with the Octo reference image as a half-transparent overlay. The arrow keys slide the square (Tasks 1 and 2). The robot does not move.'],
    ['`UR_MeasureStation`', 'Guides you through the station values of Task 2 on a map of the table, and prints the lines for `lab6_settings.m`. It only reads the robot.'],
    ['`UR_Where`', 'Prints where the robot is now: the six joint angles, the position of the flange, and how far the tool is from pointing straight down. It only reads the robot. Use it whenever you want to check a position.'],
    ['`UR_RunPolicy(\'pretrained\')`, `UR_RunPolicy(\'head_20\')`', 'Runs the closed-loop of Figure 1 on the robot, with Octo as it was downloaded or with an Action Head that you fine-tuned (Tasks 3, 6 and 7).'],
    ['`UR_TeleopLive(10)`', 'Records demonstrations while you drive the robot from the keyboard. The gripper moves for as long as you hold a key (Task 4).'],
    ['`UR_FineTune(\'head_20\')`', 'Fine-tunes the Action Head on your demonstrations and plots the training curves (Task 5).'],
    ['`UR_TeleopDemos(10)`', 'Records demonstrations with one step per key press. It is used on the simulated station of Appendix A, and at the robot only if `UR_TeleopLive` does not work at your station.'],
    ['`UR_RecordDemos(10)`', 'Simulated station only: the simulated robot makes scripted recordings by itself (Appendix A).'],
    ['`lab6_setup_python`', 'Installs the Python that the policy needs. On the lab PCs this has been done (Appendix A).'],
    ['`Lab6Rig`, `lab6_execute`, `lab6_box`, `lab6_station_turn`, `lab6_check_settings`, `lab6_ask_task`, `lab6_load_policy`, `lab6_python`, `lab6_teacher`, `lab6_goals`', 'Helpers that the scripts call. You do not call them yourself.'],
    ['`lab6_policy.py`, `lab6_finetune.py`, `lab6_sim.py`', 'The Python programs for the policy, the fine-tuning and the simulated station. MATLAB runs them for you.'],
    ['`lab6_octo_view.png`', 'The Octo reference image that `lab6_view` lays over your picture.'],
]))
add(P(''))

# ===================================================================================== BEFORE YOU START
add(H1('Before You Start'))
add(P('The following setup must be in place before you start Task 1. Check each point, and ask your instructor if one is not met:'))
add(bullet('**Program Setup:**  The robot is powered on with its brakes released, and the PC is connected to the robot by Ethernet, as in the earlier labs. This lab needs the server script of the Lab 6 folder, ' + SERVER + ', and no other. Task 1 shows how to load it on the Teach Pendant.'))
add(bullet('**Camera Setup:**  The camera is on a mount at the right side of the robot base, as seen from behind the robot when you face the white sheet. It sits about 16 cm from the center of the base and about 34 cm above the table, and looks forward over the white sheet and about 45 degrees downward (Figure 2). Octo was trained on pictures that were taken like this, over the shoulder of a robot, from behind and above. It does not work from a camera on the opposite side of the table or straight above it. The position does not have to be exact: fine-tuning on your own demonstrations adapts the policy to your view. In Task 1 you check the view in about two minutes. The camera cable runs where the arm cannot catch it, and the camera is plugged into a USB 3.0 port.'))
add(figure('fig2_camera.png', 'Where the camera is. Seen from above, the camera sits about 16 cm to the right of the center of the robot base and looks forward over the white sheet. Seen from the side, it is about 34 cm above the table and tilted about 45 degrees downward.', 5.4))
add(caption('Figure 2', 'The camera position. (a) From above, as seen from behind the robot: the camera is about 16 cm to the right of the base and looks forward over the white sheet. (b) From the side: it is about 34 cm above the table and tilted about 45 degrees downward. All numbers are approximate.'))
add(figure('fig3_view.png', 'Left, the camera picture of 1280 by 720 pixels with the square crop drawn in yellow. The gripper at the start pose, a red block and the white sheet are labeled. Right, the crop reduced to 256 by 256 pixels, which is what the policy receives.', 5.8))
add(figure('fig3b_ghost.png', 'Left, the Octo reference image: an empty wooden table seen from behind and above. Right, the same image laid half transparent over the cropped camera picture of the lab: the white sheet lies on the wooden table, and the gripper hangs above it.', 4.6))
add(caption('Figure 3', 'The camera view. (a) The camera picture with the square crop `s.crop`. (b) The crop, reduced to 256 by 256 pixels, which is what the policy sees. The block in this picture is only an example. Your square and your pick area are not drawn yet: you mark them in Task 2. (c) The Octo reference image: a table seen from the kind of camera position that Octo was trained with (Bridge evaluation table, from SimplerEnv). (d) What `lab6_view` shows when the camera is placed well: the reference image lies over your picture as a ghost, and your white sheet lies roughly on its table.'))
add(bullet('**Workstation Area:**  A white sheet of paper of at least 50 cm by 35 cm (or several sheets taped together without gaps) lies flat on the table in front of the robot and covers the area of Figure 4a. You tape it down in Task 1. You have a marker, a ruler, and one colored block of about 4 cm that fits between the open gripper fingers with at least 1 cm to spare on each side. The color of the block must differ clearly from the table and from everything else in the picture.'))
add(warn('In this lab the robot moves to positions that a neural network chooses, and during recording it moves for as long as you hold a key. Keep everyone outside the reach of the arm while a script runs, and keep one hand near the e-stop at all times. Reach into the workspace only when this manual tells you to: to place the block when a script asks for it, and in Tasks 1 and 2, where no script moves the robot. Take your hand out before you press a key.'))
add(warn('The speed slider is at 25% whenever the policy moves the robot (Tasks 3, 6 and 7) and during the setup (Tasks 1 and 2). Only for recording in Task 4 is it set to 100%, because there you drive the robot yourself. Each task tells you when to change it.'))
add(warn('Do not move the camera, its mount, the white sheet or the table after Task 2. A policy that was fine-tuned on pictures from one camera position does not work from another.'))
add(P('**Who moves the robot:** The Teach Pendant can move the robot only while no program is playing. MATLAB can move it only while the server program is playing (its node is Green). Reading the robot from MATLAB works in both states. Each task tells you when to press Play and when to stop the program.'))
add(P('**Working without the robot:** Every part of this lab can also be done on a simulated station, on a lab PC or on your own computer, with the same scripts. Appendix A explains how. Use it while you wait for your turn at the robot, or to finish a part that you could not complete in the lab.'))
add(P('**If a script stops with an error** at any point, look the message up in the section If Something Goes Wrong, after Part 5.'))

# ===================================================================================== PART 1
add(H1('Part 1 - Software and Station Setup'))
add(H2('Task 1: Verify the Software, the Server Program and the Camera'))
n = newlist()
add(step('In MATLAB, make the Lab 6 folder, which holds all the files of Table 1, the Current Folder. Type `test_lab6_offline` in the Command Window and press Enter. It takes about one minute and must end with the line ALL OFFLINE LAB 6 TESTS PASS. If it stops with an error that says Python or the pretrained model was not found, see step 1 of Appendix A.', n))
add(step('Open `lab6_settings.m`. Under CONNECTION, check that `s.robotIP` is the IP address of your robot, the same address as in the earlier labs (192.168.1.10 unless your station has another). Save the file.', n))
add(step('On the Teach Pendant, tap the program name at the top of the screen. If a program with the name Lab6_Server exists, open it and go on to step 5.', n))
add(step('Otherwise make it. Copy ' + SERVER + ' from the Lab 6 folder to a USB drive, and plug the drive into the Teach Pendant. Create a new program with the name Lab6_Server. Tap +, add a Script Code node (the node with exactly this name, not the one called Script), tap Select File and choose the script on the USB drive. Save the program.', n))
add(step('Set the speed slider to 25% and press Play. The node must turn Green. The robot does not move when you press Play. If Play reports that the gripper was not found, go to Application, then Communication, then Tool I/O, pick Robotiq Gripper from the dropdown, and press Play again.', n))

add(step('Type `lab6_view`. A MATLAB figure window shows the live camera picture with a yellow square on the left. On the right it shows the content of the square, which is what the policy will see, with the Octo reference image of Figure 3c laid over it, half transparent. This overlay is called the ghost. The robot does not move.', n))
add(step('Line up your view with the ghost, roughly as in Figure 3d: turn or tilt the camera, or shift the white sheet, until the sheet lies about where the table of the ghost is. If the gripper is in the picture, it should hang somewhere above the table. The sheet and the table matter most. Press g in the figure window to switch the ghost off and on. This does not have to be exact, so do not spend more than a few minutes on it: fine-tuning adapts the policy to your view.', n))
add(step('Tighten the camera mount and tape the white sheet down.', n))
add(step('Press q in the figure window to stop `lab6_view`. While it runs, the Command Window accepts no other command.', n))

add(H2('Task 2: Measure the Station Values'))
add(P('The scripts need four station values (Figure 4), and you measure all four at your own station, because they depend on where your robot stands, on your gripper and on your sheet: the start pose `s.start_pose`, from which every run and every demonstration begins, the grasp height `s.grasp_z`, the position of the square `s.target_xy`, and the pick area `s.pick_area`, which is the rectangle on the sheet in which the block may lie at the start of a run. Figure 4a shows the recommended layout, with its dimensions. You do not measure these dimensions with the ruler: the script of this task shows you on the screen where each place is.'))
add(figure('fig4_layout.png', 'The station. Seen from above: the white sheet in front of the robot base, the pick area of 21 by 16 cm with corners A, B, C and D and nine numbered spots, the square 10 cm to the left of the pick area, the start position, and the allowed box drawn as a dashed line 3 cm outside them. The pick area begins 26 cm in front of the base. Seen from the side: the gripper with its open fingers around the block and its fingertips 15 mm above the table. The height of the flange in this position is the grasp height. The allowed box reaches from the grasp height to 20 cm above it.', 6.0))
add(caption('Figure 4', 'The station and the allowed box. (a) From above, as seen from behind the robot: the recommended layout, with the corners A, B, C and D of the pick area and the spots 1 to 9 on which you will put the block. The spots are not marked on the sheet. Spots 1, 3, 7 and 9 are just inside the corner dots, with the edge of the block about 1 cm from the edges of the pick area. Spot 5 is the middle of the pick area, and spots 2, 4, 6 and 8 are halfway between their neighbors. The allowed box (dashed) is the smallest rectangle around the pick area, the center of the square and the start position, enlarged on every side by a margin of 3 cm (`s.box_margin`). (b) From the side: the grasp height `s.grasp_z` is the height of the flange above the table when the open fingers are around the block. You measure it at your station, because it depends on the length of the fingers of your gripper. The flange must stay between this height and 20 cm above it.'))
add(P('**Directions:** The robots of the lab do not all stand in the same way, so this manual does not use the X and Y axes of the robot base for directions. Forward means from the robot base toward the white sheet, and left and right are as seen by a person who stands behind the robot and faces the sheet. Figure 4a is drawn in this way. The scripts find out from your start pose which base axis points forward at your station.'))
add(P('You move the gripper with the Move screen of the Teach Pendant, and the script `UR_MeasureStation` reads the robot. It shows a map of the table like Figure 4a, on which a blue dot follows the gripper. After the first measurement the map shows the recommended layout around your start pose as dashed lines, and an orange circle of 1 cm radius marks the recommended place of the next measurement. Keep to the circles if your station allows it. During the measurements you mark the sheet with small dots only. You draw the square at the end, when the script has accepted the layout.'))
n = newlist()
add(step('Stop the server program on the Teach Pendant, so that the pendant can move the robot. The robot now moves only when you press a button of the pendant, so you may work on the sheet with your hands. Keep the speed slider at 25%. If the gripper is closed, open it from the Robotiq screen of the Teach Pendant (tap Application in the left sidebar, scroll down to URCaps and tap Robotiq).', n))
add(step('Type `UR_MeasureStation`, and click the map once, so that it receives your keys.', n))
add(step('**Measurement 1, the start pose.** At the start pose the tool points straight down above the sheet, at the place of the cross in Figure 4a. On the Teach Pendant, open the Move screen. On its Joints tab, set joint 2 to −108, joint 3 to −103, joint 4 to −59, joint 5 to 90 and joint 6 to 175 degrees. The tool points straight down whenever joint 5 is 90 and joints 2, 3 and 4 add up to −270. Watch the arm while you hold the button, and let go if anything at your station is in its way. Then turn joint 1 until the gripper is above the place of the cross in Figure 4a: about 33 cm forward of the center of the robot base and about 16 cm to the right of it, which is straight in front of the camera.', n))
add(step('Set Relative To to base, and correct the position with the X, Y and Z buttons until the fingertips are about 9 cm above the sheet. Seen from the camera, the two fingers must be side by side, as in Figure 3a. If they are not, turn joint 6. Press Enter in the map. The Command Window prints the recorded position, and which way the buttons X+ and Y+ move the blue dot on the map at your station. If it prints that the measurement was not recorded, follow the printed lines.', n))
add(step('For the rest of the task, move the gripper only with the X, Y and Z buttons of the Move screen. Do not use Freedrive and do not use the joint buttons, because the tool must stay pointing straight down. If you press Enter at the wrong place in a measurement, press Backspace in the map and take that measurement again.', n))
add(step('**Measurement 2, the grasp height.** Put the block on the sheet under the gripper, with two of its faces parallel to the fingers. Lower the gripper with the Z button, and correct with X and Y, until the open fingers are on both sides of the block and the fingertips are 15 mm above the sheet (Figure 4b). Check the 15 mm with the ruler. Press Enter in the map. The Command Window prints the recorded position. Raise the gripper until the fingertips are about 3 cm above the sheet, and take the block away.', n))
add(step('**Measurement 3, the square.** Move the gripper with the X and Y buttons until the blue dot is inside the orange circle, which is in the middle of the dashed square on the map. With the marker, make a small dot on the sheet straight below the center of the gripper, between the two fingers. Press Enter in the map.', n))
add(step('**Measurement 4, corner A of the pick area.** Move the gripper until the blue dot is inside the orange circle at corner A, the near corner of the pick area on the right, which is the corner nearest to the camera. Make a small dot on the sheet below the center of the gripper, and press Enter in the map.', n))
add(step('**Measurement 5, corner B.** Move the gripper to the orange circle at corner B, the far corner on the left, diagonally opposite. Make a small dot below the center of the gripper, and press Enter in the map.', n))
add(step('The script checks the five measurements. If it prints a line that begins with CHECK, the line says which rule your layout breaks: type `UR_MeasureStation` again and repeat the five measurements. Dots that are already on the sheet do no harm, and you use an old dot again where it is still right.', n))
add(step('Otherwise the script prints four lines that begin with `s.start_pose`, `s.grasp_z`, `s.pick_area` and `s.target_xy`, and the map shows two more orange circles, at the corners C and D of the pick area. Move the gripper to each of them and make a small dot on the sheet below the center of the gripper. Then press Enter in the map. The script ends.', n))
add(step('Select the four printed lines in the Command Window, copy them, and paste them over the four lines with the same names under TASK 2 of `lab6_settings.m`. Save the file, and write the values into Table 2.', n))
add(step('Raise the gripper by about 10 cm with the Z button. Draw the square with the marker and the ruler: 8 cm by 8 cm, with the dot of measurement 3 in its middle, so that every side is 4 cm from the dot, and with its sides parallel to the edges of the pick area. Draw it as a clear black outline. Leave the four corners of the pick area as small dots: a second outline would look like a second square to the policy.', n))
add(step('Bring the robot back to the start pose: check that the arm has free space above the sheet and that everyone is out of reach of the arm, press Play on the Teach Pendant, and type `UR_GoToStart`. The script prints where the robot is and where it will go, and waits. With your hand near the e-stop, type `yes` and press Enter.', n))
add(step('**The crop.** The camera picture is wide, but the policy receives a square picture. The scripts therefore cut a square part out of every camera picture, the crop, and everything outside it is invisible to the policy. Type `lab6_view`. The yellow square in the left picture is the crop, and the right picture shows its content. Press g to switch the ghost off. The gripper, the four dots of the pick area and the whole square that you drew should be inside the yellow square.', n))
add(step('If something is outside the yellow square, slide it with the left and right arrow keys until everything is inside. Then press q. If you moved the yellow square, the Command Window prints a line that begins with `s.crop`: paste it over the line with the same name in `lab6_settings.m` and save the file. Write the value of `s.crop` into Table 2. The four numbers are the left edge, the top edge, the width and the height of the crop in pixels.', n))
add(tcap('Table 2', 'Station values'))
add(table([2500, 1100, 2600, 2440], ['Value', 'Unit', 'Example (a station with the sheet along base +X)', 'Your station'], [
    ['`s.start_pose` (joints 1 to 6)', 'degrees', '−5  −108  −103  −59  90  175', ''],
    ['`s.grasp_z`', 'meters', '0.100', ''],
    ['`s.pick_area` (Xmin Xmax Ymin Ymax)', 'meters', '0.26  0.42  −0.25  −0.04', ''],
    ['`s.target_xy` (X, Y)', 'meters', '0.34  0.06', ''],
    ['`s.crop` (left top width height)', 'pixels', '1  1  720  720', '']]))
add(P(''))

# ===================================================================================== PART 2
add(H1('Part 2 - The Pretrained Policy'))
add(P('You now run Octo exactly as it was downloaded. The purpose is to see what a pretrained policy does on a robot that it was not trained on, and to have a baseline for Part 5.'))
add(H2('Task 3: Run the Pretrained Policy'))
n = newlist()
add(step('Check that the server program is playing (Green) and that the speed slider is at 25%. Put the block on spot 5 of the pick area (Figure 4a), with its faces parallel to the sides of the square.', n))
add(step('Type `UR_RunPolicy(\'pretrained\')`. The model is loaded, which can take up to 40 seconds.', n))
add(step('The script asks for the task sentence. This sentence is what tells the policy what to do: it must name the object and the place where the object goes. Type the following in the Command Window, with the color of your block in place of [color], and press Enter:', n))
add(code('pick up the [color] block and put it in the square'))
add(step('The script shows what you typed. Check the spelling and the color word, then type `yes` to keep the sentence, or `no` to type it again. You type the sentence only this once: the scripts store it and use it for the rest of the lab.', n))
add(step('The script then prints a warning and waits. Check that everyone is out of reach of the arm, type `yes` and press Enter.', n))
add(step('The robot moves to the start pose and opens the gripper, and the closed-loop begins. A MATLAB figure window shows each picture that the policy receives. For every picture the Command Window prints the two steps that the robot will carry out, in millimeters, and the gripper command. The policy needs several seconds for the first pictures of a session and less than one second for each picture after that. Watch the robot, with your hand near the e-stop.', n))
add(step('The run ends by itself when the policy has stopped moving, when a step would leave the allowed box, or after 40 pictures. To end it earlier, click the figure window and press q for quit, or close the figure window. The run then stops after the picture that is in progress, so for anything urgent use the e-stop.', n))
add(step('The Command Window prints the line Run ended after, with the number of pictures and the reason, and the robot returns to the start pose. If the gripper is still closed at the end, the script asks you to press Enter before it opens it: click the Command Window first, then press Enter. A block that the gripper holds drops onto the sheet.', n))
add(step('Record the run in the first row of Table 3. Copy the reason from the printed line.', n))
add(step('Runs 2 and 3: put the block on spot 1, and repeat steps 2 to 9. Then do the same with the block on spot 9. The script does not ask for the sentence again, but it loads the model and waits for `yes` in every run.', n))
add(step('Runs 4 and 5 show how much the sentence matters. For both, put the block on spot 5 again, and give the policy a sentence of your own as a second input. A sentence that is given in this way is used for that one run only. For run 4, describe the same task in more detail, for example:', n))
add(code('UR_RunPolicy(\'pretrained\', \'pick up the small red block and put it in the black square outline on the left\')'))
add(step('For run 5, choose a sentence that asks for something else, for example `\'move the gripper to the right\'`. Write both sentences and what the robot did into Table 3.', n))
add(tcap('Table 3', 'Runs of the pretrained policy'))
add(table([650, 800, 2300, 1300, 1100, 2490], ['Run', 'Block on spot', 'Sentence', 'First motion was toward the block (yes/no)', 'Grasped (yes/no)', 'Why the run ended (printed), and what you saw'],
          [['1', '5', 'as typed in step 3', '', '', ''], ['2', '1', 'as typed in step 3', '', '', ''], ['3', '9', 'as typed in step 3', '', '', ''], ['4', '5', '', '', '', ''], ['5', '5', '', '', '', '']]))
add(P(''))
add(P('The pretrained policy moves the gripper with a purpose, for example toward the block or toward the square, which shows that it finds things in the picture. It does not complete the task. Keep your notes: Assessment Question 1 asks you to explain what you saw.'))

# ===================================================================================== PART 3
add(H1('Part 3 - Record Demonstrations'))
add(P('**What a demonstration is:** Training a policy on recordings of a task being done is called imitation learning. One such recording is a demonstration: you drive the gripper from the start position to the block, pick the block up and put it in the square, and the script records what the camera saw and what you did. In the research literature a demonstration is also called an episode, which is why the scripts store each one in a folder with the name `ep_001`, `ep_002` and so on.'))
add(P('**What is stored:** While you drive, the script cuts your motion into steps of 2 cm. Before every second step it saves a picture, together with the four steps that you made after that picture (Figure 6). Each such pair of one picture and four steps is one training example. Fine-tuning teaches the Action Head to answer every saved picture with the four steps that you made. The policy copies what you did, including your habits, so it can only be as good as your demonstrations. It also knows only the pictures that it was trained on. A picture that is unlike all of them, for example with the gripper far to one side of the block, gets an unreliable answer.'))
add(H2('Task 4: Record 20 Demonstrations with UR_TeleopLive'))
add(P('You record 20 demonstrations in two sets of ten. The same person drives all 20, because two drivers have two styles. The second person places the block and keeps a hand near the e-stop.'))
n = newlist()
add(step('Check that the server program Lab6_Server is playing (Green). Set the speed slider to 100%. At 100% the gripper travels at 4 cm per second while you hold a key, and the moves to the start pose are faster as well.', n))
add(step('Type `UR_TeleopLive(10)`. The number in the parentheses is the number of demonstrations that this call records. New demonstrations are always added to the ones that are already in the folder `demos`. The script prints your task sentence, which is stored with every demonstration. Check that everyone is out of reach of the arm, type `yes` and press Enter. The robot moves to the start pose and opens the gripper.', n))
add(step('A MATLAB figure window shows the camera picture. Its title gives the number of the demonstration and the spot for the block. Put the block near that spot of the pick area (Figure 4a), with its faces parallel to the sides of the square, and take your hand out of the workspace. Put it near the spot and not exactly on it, so that no two demonstrations begin with the block at exactly the same place. Click the figure window once, so that it receives your keys, and press Enter. The robot then moves to its start position for this demonstration. The script changes this position by up to 3 cm every time, so that the policy does not learn one fixed path.', n))
add(step('You now drive the gripper with the keys of Table 4 and Figure 5. Hold one motion key at a time. The gripper moves for as long as you hold the key and stops when you let go. Nothing is recorded while it stands still, so you can pause at any time to plan the next motion. Closing and opening the gripper are recorded as steps of their own. Watch the robot itself while you drive, not the screen. Keep the figure window selected: if you click the Command Window, click the figure window again before the next key.', n))
add(figure('fig5_keys.png', 'The keys. Seen from above, the up arrow moves the gripper forward, away from the robot base, the down arrow back, toward the base, and the left and right arrows to the left and to the right. Seen from the side, the key w moves the gripper up, in plus Z, and the key s moves it down, in minus Z.', 5.2))
add(caption('Figure 5', 'The motion keys. (a) From above, as seen from behind the robot. The camera looks from the same side, so the gripper moves in roughly the same directions in the camera picture. (b) From the side view. Shift and the space bar are in Table 4.'))
add(tcap('Table 4', 'Keyboard Keys of UR_TeleopLive'))
add(table([2600, 6040], ['Key', 'What it does'], [
    ['Up arrow, Down arrow (hold)', 'Moves the gripper forward, away from the robot base, or back, toward it'],
    ['Left arrow, Right arrow (hold)', 'Moves the gripper to the left or to the right, as seen from behind the robot'],
    ['w, s (hold)', 'Moves the gripper up or down'],
    ['Shift with a motion key', 'Slow motion, 1 cm per second in place of 4 cm per second'],
    ['Space bar', 'Closes the gripper, or opens it if it is closed'],
    ['Enter', 'The block is in the square: save the demonstration'],
    ['Backspace', 'Throw the demonstration away and record it again, with the block near the same spot'],
    ['q', 'Stop the script. The demonstration in progress is not saved.'],
]))
add(P(''))
add(step('Drive the route of Figure 6. The numbers in the figure are the eight motions of one demonstration:', n))
add(figure('fig6_demo.png', 'Side view of one demonstration. The fingertips move from the start to a point above the block (1), down to the lowest allowed height (2), the gripper closes (3), moves up (4), moves above the square (5), moves down (6), opens (7) and moves up (8). Dots mark the steps and squares mark the points at which a picture is saved. The block is drawn at its start and, faded, in the square at the end.', 5.8))
add(caption('Figure 6', 'One demonstration, seen from the side view. The line is the path of the fingertips. The numbers 1 to 8 give the order of the motions of step 5. Every dot is one step of 2 cm, and every square is a saved picture. At the lowest allowed height the flange is at the grasp height of Task 2. The faded block shows where the block is at the end.'))
add(bullet('**1** Move the gripper above the block with the arrow keys. Use Shift for the last centimeter, until the block is centered between the open fingers.'))
add(bullet('**2** Hold s until the gripper stops by itself. It cannot go lower than the grasp height. The fingers must now be around the block, as in measurement 2 of Task 2. If they are still above it, hold Shift and s until the gripper stops again.'))
add(bullet('**3** Press the space bar. The gripper closes on the block.'))
add(bullet('**4** Hold w for about two seconds, so that the block is about 8 cm above the sheet.'))
add(bullet('**5** Move the block above the center of the square with the arrow keys.'))
add(bullet('**6** Hold s until the gripper stops by itself.'))
add(bullet('**7** Press the space bar. The gripper opens and leaves the block in the square.'))
add(bullet('**8** Hold w for about two seconds.'))
add(step('The first demonstration is for practice. At its end press Backspace: the demonstration is thrown away, the robot returns to the start pose, and the script asks for the block near the same spot again. Take the block out of the square and put it back near the spot. Both partners may practice in this way.', n))
add(step('From now on, press Enter at the end of each demonstration to save it. If the block was pushed away, dropped or put down outside the square, press Backspace instead and record it again. After Enter the robot returns to the start pose, and the title of the figure names the next spot. Take the block out of the square and put it near that spot. The spots follow the order of Figure 4a, 1 to 9, and begin again at spot 1.', n))
add(step('Follow these four rules in every demonstration:', n))
add(bullet('Take the same route every time, the eight motions of Figure 6.'))
add(bullet('Avoid motions that cancel each other, such as forward and back again.'))
add(bullet('A small error that you correct is welcome. If you stop beside the block and move over it before you descend, keep the demonstration: it shows the policy how to return from an error.'))
add(bullet('Keep hands, sleeves and shadows out of the camera picture while you drive. Everything that the camera sees becomes part of the training data.'))
add(step(f'When the script has finished, it prints how many demonstrations the folder `demos` holds. Type `UR_TeleopLive(10)` once more, and record the second set, so that the folder holds {N_DEMOS}.', n))
add(step('Set the speed slider back to 25%. Every other task of this lab runs at 25%.', n))
add(step('Look at one demonstration. In the Current Folder panel of MATLAB, open the folder `demos` and in it `ep_001`. It holds the pictures `frame_01.png`, `frame_02.png` and so on, the sentence in `task.txt`, and the table `steps.csv`. Each row of the table belongs to one picture: the flange position `x`, `y`, `z` and the gripper state when the picture was taken, and the four steps that you made next (`dx1`, `dy1`, `dz1`, `g1` to `dx4`, `dy4`, `dz4`, `g4`). Find the first row in which the column `gripper` is −1 (closed), and check in the picture with the number of that row that the fingers hold the block.', n))

# ===================================================================================== PART 4
add(H1('Part 4 - Fine-Tune the Policy'))
add(P('The demonstrations now become training data for the Action Head. The robot is not used in this part.'))
add(H2('Task 5: Fine-Tune with UR_FineTune'))
n = newlist()
add(step(f'Type `UR_FineTune(\'head_{N_DEMOS}\')`. The text in the quotation marks is the name under which the new Action Head is saved. The messages in the Command Window come from the Python training program. In its first part every recorded picture passes through the Transformer, and the program prints one line per demonstration. In its second part the Action Head is trained for 3000 training iterations, and every 100 iterations the program prints one line with the iteration and the four numbers of Table 5: train loss, validation loss, position error and gripper. The training takes about six minutes in all.', n))
add(step('While the training runs, read what the four numbers mean (Table 5).', n))
add(tcap('Table 5', 'The four numbers that the training program prints every 100 iterations'))
add(table([1900, 6740], ['Number', 'What it means'], [
    ['Training loss (no unit)', 'In each training iteration the Action Head is shown a group of your saved pictures and has to reproduce the steps that you made after each of them. The loss is the mean squared difference between what the Action Head produces and what it should produce. Before the comparison, the steps are divided by their standard deviation in your demonstrations, so the loss is a pure number without a unit. After every iteration the weights of the Action Head are changed a little so that the loss becomes smaller. The training loss should fall during the whole training, from about 2 at the beginning to below 0.05 at the end.'],
    ['Validation loss (no unit)', f'The same number, computed on the validation demonstrations. One demonstration in six is kept aside and never used for training: 3 of {N_DEMOS}, and 1 of 5. This number shows whether the Action Head has learned the task or has only memorized the training pictures. It is larger than the training loss, typically between 0.1 and 2 at the end.'],
    ['Position error (mm)', 'How far the predicted steps are from your steps, on the validation pictures. For each of the four steps that follow a picture, the error is the straight-line distance between the predicted and the recorded change of position, $e = [(dX_{p} − dX_{r})^{2} + (dY_{p} − dY_{r})^{2} + (dZ_{p} − dZ_{r})^{2}]^{1/2}$, with the index p for predicted and r for recorded. The number printed is the mean of $e$ over all the steps of all the validation pictures. Your steps are 20 mm long. With keyboard demonstrations at the robot, a position error of 10 to 15 mm at the end of the training is typical.'],
    ['Gripper correct (%)', 'The percentage of the validation steps in which the predicted gripper command, open or close, is the one that you gave.'],
]))
add(P(''))
add(step('When the training has finished, a MATLAB figure window shows the two loss curves and the position error (Figure 7 shows an example). Find the training iteration at which the two loss curves separate. When the training loss keeps falling while the validation loss stays level or rises, the Action Head has begun to memorize the training pictures. This is called overfitting.', n))
add(step('Then look at the position error from that iteration on. If it stays level, as in Figure 7b, the overfitting has not made the predicted steps worse.', n))
add(figure('fig7_finetune.png', 'Example curves of one fine-tuning with 20 recordings. Left, the training loss falls during the whole training, and the validation loss stops falling at about iteration 300 and then rises slowly. Right, the position error on the validation pictures falls to about 2.5 mm and stays there.', 5.4))
add(caption('Figure 7', 'Example of one fine-tuning with 20 scripted recordings from the simulated station (Appendix A), evaluated at every 100 iterations. (a) The loss, which has no unit, on a logarithmic axis. The curves separate at about iteration 300, where a slight overfitting begins. (b) The position error stays low all the same. Scripted recordings are far more regular than keyboard demonstrations, so expect a larger position error with your own.'))
add(step('Save the figure for your report as a PNG file, with File > Save As in the figure window, because the next training draws over it. Record the final values, which the Command Window prints in the line that begins with Final values, in the first row of Table 6.', n))
add(step('Now fine-tune a second Action Head on fewer demonstrations: type `UR_FineTune(\'head_5\', 5)`. The second input is the number of demonstrations to use, so this Action Head is trained on the first five only, which you recorded at spots 1 to 5. The training takes about two minutes. Save its figure as well, record its final values in the second row of Table 6, and compare the two pairs of loss curves.', n))
add(tcap('Table 6', 'Fine-tuning results (final values)'))
add(table([1700, 1500, 1400, 1400, 1400, 1240], ['Action Head', 'Demonstrations', 'Training loss', 'Validation loss', 'Position error (mm)', 'Gripper correct (%)'],
          [[f'`head_{N_DEMOS}`', f'{N_DEMOS}', '', '', '', ''], ['`head_5`', '5', '', '', '', '']]))
add(P(''))
add(P('A small position error means that the Action Head reproduces your steps on pictures that it was not trained on. It does not yet mean that the robot completes the task: on the robot every small error changes the next picture. Only trials on the robot can show that, so go on to Part 5 whatever your values are.'))

# ===================================================================================== PART 5
add(H1('Part 5 - Evaluate the Fine-Tuned Policy'))
add(P('The fine-tuned policy is now judged by trials. A trial is one run of the policy with the block on a given spot. It counts as a success when the block rests on the table with its center inside the square at the end of the run.'))
add(H2('Task 6: Ten Trials'))
n = newlist()
add(step('Check that the server program is playing (Green) and that the speed slider is at 25%. Put the block on the spot that Table 7 names for the trial (Figure 4a), with its faces parallel to the sides of the square, as in your demonstrations.', n))
add(step(f'Type `UR_RunPolicy(\'head_{N_DEMOS}\')`. As in Task 3, the model is loaded first. Check that everyone is out of reach of the robot, and type `yes`. The fine-tuned policy runs with the sentence of its demonstrations. Watch the run with your hand near the e-stop. In the Notes column of Table 7, write down any motion that you recognize from your own driving.', n))
add(step('Record the trial in Table 7. The number of pictures is in the printed line that begins with Run ended after. Then take the block from where it ended, put it on the spot of the next trial and repeat, until you have ten trials. Do not repeat a trial because it failed. A failed trial is a result, and so is a trial that you had to stop.', n))
add(step('Compute the success rate and write it into the last row, in the column In the square. It is computed from that column only:', n))
add(P('success rate = (number of trials with yes in the column In the square) / 10', kind='i'))
add(tcap('Table 7', f'Ten trials of the fine-tuned policy `head_{N_DEMOS}`'))
add(table([1100, 1000, 1300, 1500, 1400, 2340], ['Trial', 'Block on spot', 'Grasped (yes/no)', 'In the square (yes/no)', 'Number of pictures', 'Notes'],
          [[str(i), str(i if i < 10 else 5), '', '', '', ''] for i in range(1, 11)] + [['Success rate', '', 'not computed', '', 'not computed', '']]))
add(P(''))
add(H2('Task 7: Fewer Demonstrations'))
n = newlist()
add(step('Run `UR_RunPolicy(\'head_5\')` once with the block on each of the spots 1, 3, 5, 7 and 9, and record the five trials in Table 8.', n))
add(step(f'Copy the results of `head_{N_DEMOS}` on the same five spots, which are trials 1, 3, 5, 7 and 9 of Table 7, into the last column of Table 8.', n))
add(step('Compute one success rate for each of the two Action Heads, both from five trials:', n))
add(P('success rate = (number of trials with yes in the column In the square) / 5', kind='i'))
add(tcap('Table 8', f'The same five spots with five demonstrations (`head_5`) and with {N_DEMOS} demonstrations (`head_{N_DEMOS}`)'))
add(table([1300, 1300, 1900, 2000, 2140], ['Trial', 'Block on spot', '`head_5`: grasped (yes/no)', '`head_5`: in the square (yes/no)', f'`head_{N_DEMOS}`: in the square (yes/no), from Table 7'],
          [[str(i), str(sp), '', '', ''] for i, sp in enumerate((1, 3, 5, 7, 9), 1)] + [['Success rate', '', 'not computed', '', '']]))
add(P(''))
add(P('If your instructor is present, show one run of your fine-tuned policy. When you have finished with the robot, power it down: stop the program, tap the Robot State icon at the left of the footer and Power Off the robot arm, then press the physical power button on the Teach Pendant.'))

# ===================================================================================== TROUBLESHOOTING
add(H1('If Something Goes Wrong'))
add(P('If a run does not go as planned, find the cause before you change anything:'))
add(bullet('In Task 4 the gripper does not move when you hold a key: click the figure window once, and check that you pressed Enter after you put the block down. A direction is also blocked when the gripper is at the edge of the allowed box in that direction.'))
add(bullet('In Task 4 the gripper moves in jerks, or moves a little and stops: the server program that is playing is the one of an earlier lab. Load the server script of the Lab 6 folder (Task 1, steps 3 and 4). If the motion is still not smooth, record with `UR_TeleopDemos(10)` in place of `UR_TeleopLive(10)`. It has the same keys, but every press of a motion key is one step of 2 cm (5 mm with Shift), and a key that you press while the robot is still moving is ignored.'))
add(bullet('The gripper descends next to the block and closes beside it, at most spots: the demonstrations do not cover the pick area well, or there are too few of them. Record ten more with `UR_TeleopLive(10)`, with the speed slider at 100% for the recording and back at 25% after it, and fine-tune again under a new name. Put the block near the spots where the policy fails, whatever spot the title names. Use the new Action Head for Tables 7 and 8, and say so in your report.'))
add(bullet('The policy wanders, or closes the gripper too early, at most spots: your demonstrations differ too much from each other. Record them again with the same route in every demonstration.'))
add(bullet('The fine-tuned policy fails everywhere, although the gripper commands in Table 6 are mostly correct: something in the picture has changed since the recording. Check with `lab6_view` that the camera and the sheet have not moved, that the room light is the same, and that the block lies in the orientation of the demonstrations.'))
add(bullet('The policy moves in short steps back and forth above the block and never descends: let the run continue for a few pictures. If it does not descend, treat the trial as failed and note it.'))
add(bullet('"Run ended ...: a step would have left the allowed box": the policy asked for a motion away from the working area. This is the safety limit doing its work. Note it as a failed trial.'))
add(bullet('"The station values are not complete": a value under TASK 2 of `lab6_settings.m` is still `nan`. Paste the four lines of `UR_MeasureStation` (Task 2, step 11) and save the file.'))
add(bullet('"No joint solution near the current pose": a corner of your layout is beyond the reach of the arm. Compare your `s.pick_area` and `s.target_xy` with the recommended layout of Table 2, and measure the station again.'))
add(bullet('"Joint move ... did not complete" or "Move to ... did not complete": the server program is not playing, or the robot is in a protective stop. Clear the stop on the Teach Pendant, press Play so that the node is Green, and run the script again.'))
add(bullet('"\'urRTDEClient\' object is not able to connect with server": another MATLAB window or session still holds the connection to the robot. Close it, or type `clear all` in it, and run the script again.'))
add(bullet('An error that says the camera was not found, or that it is in use: `lab6_view` is still running in another figure window (press q in it), or another MATLAB session holds the camera. If the camera is missing from the list in the message, check its cable and the USB 3.0 port.'))
add(bullet('The task sentence that you typed in Task 3 has a mistake, and you have not recorded demonstrations yet: delete the file `task_sentence.txt` in the Lab 6 folder and run the script again. It asks for the sentence again. Once you have demonstrations, keep the sentence: they were recorded with it.'))
add(bullet('Before you run a script again after a stop with an error: `UR_RunPolicy` and `UR_TeleopLive` open the gripper when they start, at the start pose, so a block that the gripper still holds drops onto the sheet from there. Put it back where the next run needs it.'))
add(bullet('In Task 4 you pressed Backspace or q while the gripper held the block: the gripper opens where it is, and the block drops. Put it back near the spot that the title names.'))
add(bullet('`UR_MeasureStation` stops with an error, or its map does not appear: measure by hand. Bring the gripper to each of the five places of Task 2 in turn, and type `UR_Where` at each one. It prints the joint angles and the flange position. Type the values into the four lines under TASK 2 of `lab6_settings.m`: the joint angles of the start pose, the Z of the grasp height, the X and Y of the square, and for the pick area the smaller and the larger X and the smaller and the larger Y of the corners A and B, as [Xmin Xmax Ymin Ymax]. Place the square and the corners by the dimensions of Figure 4a.'))
add(bullet('The keyboard recording does not work at your station at all, or the fine-tuned policy fails in every trial although you recorded carefully: continue on the simulated station of Appendix A, and state in your report which station you used.'))

# ===================================================================================== GOING FURTHER
add(H1('Part 6 - Going Further (Optional)'))
add(P('Three experiments that need no new files. Set every value back when you have finished.'))
add(bullet('**Looking less often.** Set `s.exec_steps` to 4 in `lab6_settings.m`, so that the robot carries out all four predicted steps before the next picture is taken, and repeat five trials. The runs are faster, and the policy looks half as often.'))
add(bullet('**No averaging.** The answer of the Action Head has a random part: asked twice with the same picture, it gives two slightly different answers. The value `s.n_samples = 4` in `lab6_settings.m` averages four such answers. Set it to 1 and compare the printed steps from picture to picture.'))
add(bullet('**Something new in the picture.** Use a block of another color, or put a second object on the sheet, and see whether the fine-tuned policy still completes the task. To give it another sentence for one run, add the sentence as a second input, for example `UR_RunPolicy(\'head_20\', \'pick up the blue block and put it in the square\')`.'))

# ===================================================================================== ASSESSMENT
add(H1('Assessment Questions'))
add(P('**Q1.**  (a) Describe, in the order in which it happens, how one camera picture and the sentence become a motion of the robot (Figure 1). (b) Describe what the pretrained policy did in runs 1 to 3 of Task 3, and name three differences between your station and the data that Octo was trained on that can explain it. (c) Compare runs 4 and 5 with run 1. Did the more detailed sentence improve the result, and did the policy follow the different sentence? What does this tell you about the part that the sentence plays? (d) Explain why a few demonstrations from your own station were enough to change the result.'))
add(P(f'**Q2.**  Compare the curves of `head_5` and `head_{N_DEMOS}` (Table 6 and your two saved figures). (a) How do the training loss and the validation loss differ between the two, and what does the difference tell you? (b) Did the Action Head with the better numbers in Table 6 also have the better success rate in Table 8? (c) The five demonstrations of `head_5` were recorded at spots 1 to 5 only. How does this limit what Table 8 tells you about the number of demonstrations?'))
add(P('**Q3.**  In some of your demonstrations you made a small error and corrected it. (a) A policy that was trained only on perfect demonstrations makes a small error and now sees a picture that is unlike all of its training pictures. Explain what happens next, and why the error can grow from picture to picture although the loop is closed. (b) Name one habit of your own driving that you saw again in the fine-tuned policy.'))
add(P('**Q4.**  The steps of the policy pass through two limits before the robot moves: the step length `s.max_step` and the allowed box. (a) Name one failure that these limits prevent. (b) Name one failure from your trials that they cannot prevent. (c) What additional check could MATLAB make before the gripper closes?'))
add(P('**Q5.**  Compare the method of this lab with a programmed vision system, in which a programmer chooses color thresholds to find the block in the picture and calibrates the camera to the robot. (a) For each of the two methods, state what you expect would have to be redone, and why, when the camera is moved, when the block has another color, and when the task changes to stacking two blocks. (b) Which method would you choose for a production line that picks one known part? Explain.'))
add(P('**Deliverable:** Completed Tables 2, 3, 6, 7 and 8, the two training figures of Task 5, and your answers to the Assessment Questions. A group that worked through Appendix A instead hands in the same tables and figures, marked as simulated.'))

# ===================================================================================== APPENDIX A
add(H1('Appendix A - Working Offline: the Simulated Station'))
add(P('This appendix lets you do the whole lab without the physical robot. The file `lab6_sim.py` contains a simulated station: a UR3e with a two-finger gripper, a table with a white sheet, a 4 cm block, a square outline, and a camera at the shoulder of the robot (Figure A1). One switch in `lab6_settings.m` connects every script of this lab to the simulated station in place of the robot and the camera. The policy, the fine-tuning and the evaluation are the same programs in both cases.'))
add(figure('figA1_sim.png', 'The simulated station. Top left, the simulated camera picture with the crop. Top right, the crop that the policy sees, with the gripper, a red block and the square. Bottom, five pictures of one run of a fine-tuned policy, from the start to the block in the square.', 5.6))
add(caption('Figure A1', 'The simulated station. (a) The simulated camera picture with the crop. (b) What the policy sees. (c) Five pictures of one run of a fine-tuned policy.'))
n = newlist()
add(step('**Software.** On a lab PC the Python of this lab is already installed. On your own computer (Windows, Linux or Mac, with MATLAB R2024b or newer; no toolboxes are needed), copy the whole Lab 6 folder from the course files, make it the Current Folder, and run `lab6_setup_python` once. It needs an internet connection and about 15 minutes, and it downloads about 3 GB into a new folder `vla-octo` in your user folder: Python 3.10 itself (30 MB), the Python packages that the policy and the simulated station need (TensorFlow, JAX, Octo and MuJoCo, about 2.3 GB), and the pretrained Octo model (550 MB). It needs no administrator rights, and it does not change any Python that is already on the computer. The robot support packages are not needed for the simulated station. On a Mac, the key that this manual calls Backspace is labeled delete.', n))
add(step('**Settings.** Open `lab6_settings.m`, set `s.useSim = true`, and save the file. The scripts that use the robot now print SIMULATED STATION when they start. Remember to set the switch back to `false` before you work at the robot.', n))
add(step('**For Task 1.** Do step 1 (`test_lab6_offline`) and step 6 (`lab6_view`) only. The figure shows one picture of the simulated camera, that of Figure A1, without a ghost, and the script ends by itself.', n))
add(step('**For Task 2.** There is nothing to measure: the simulated station has fixed station values, which the settings file fills in by itself when `s.useSim` is `true`. Enter them into Table 2: `s.start_pose = [4.63 -109.08 -101.88 -59.64 89.74 184.59]`, `s.grasp_z = 0.100`, `s.pick_area = [0.30 0.44 -0.14 -0.02]`, `s.target_xy = [0.40 -0.24]` and `s.crop = [101 1 720 720]`. In this layout the square is to the right of the pick area (Figure A1), not to the left as in Figure 4a. The simulated block is red.', n))
add(step('**For Task 3.** Run `UR_RunPolicy(\'pretrained\')`. The first time, the script asks for the task sentence and for `yes` to keep it, as in the main text. It does not print the warning, and it never asks for `yes` or Enter after that. You cannot choose the spot: the script puts the simulated block at a random spot in the pick area and prints its position. In Table 3, cross out the spot numbers and write down this position. Do the five runs. For run 4, write "on the right" in the example sentence. At the end of each run the script prints whether the simulated block is in the square, and the folder of the run, in which the pictures are saved as `frame_01.png` and so on. Open them if you could not see during the run whether the block was grasped. A run can also end with the reason that the simulated arm cannot reach the position that the policy asked for. Record it like any other reason.', n))
add(step('**For Task 4.** `UR_TeleopLive` drives the physical robot only. On the simulated station, record with `UR_TeleopDemos(10)`, twice. It has the keys of Table 4, with one difference: you press a motion key once for every step in place of holding it. Every press is one step of 2 cm, or of 5 mm with Shift. Where the main text says to hold w for two seconds, press w four times. The script puts the simulated block at a new spot for every demonstration, and it does not ask for `yes` or for the block. Click the figure window once and drive the route of Figure 6 while you watch the picture in that window, which is the view of the simulated camera. Press s until the Command Window prints that the gripper is at the lowest allowed height. After you press Enter, the demonstration is saved, and the script prints its number and whether the block ended in the square. If it prints NO, delete the folder of that demonstration in the folder `demos` (for example `ep_007`) and record one more with `UR_TeleopDemos(1)` at the end. A demonstration of more than 150 steps is thrown away.', n))
add(step('**For Task 5.** No change.', n))
add(step('**For Tasks 6 and 7.** The script chooses a new random spot for every run. In the tables, cross out the spot numbers and write down the position that the script prints. For Task 7, do five runs with `head_5`, and copy the first five trials of `head_20` into the last column. Take the result of each trial from the line that the script prints at the end. It counts the block as in the square when its center is within 3 cm of the center of the square.', n))
add(P('In If Something Goes Wrong and in Part 6, read `UR_TeleopDemos` for `UR_TeleopLive`. The entries about the camera, the server program and the sheet do not apply. To change the color of the simulated block for Part 6, change `s.simCubeColor` in `lab6_settings.m`. A second object cannot be added.'))
add(P('What to expect on the simulated station: the pretrained policy moves but does not pick the block up. An Action Head that was fine-tuned on 20 careful keyboard demonstrations puts the block in the square in about seven to nine trials of ten, and one that was fine-tuned on five of them in one or two trials of five. Your numbers depend on how consistent your demonstrations are: a single careless demonstration among the 20 can halve the success rate.'))
add(P('In the simulator the block counts as grasped when the fingers close with the block between them, within about 2 cm of the center of the gripper and deep enough between the fingers. A real block that is caught at its edge may turn or slip.'))
add(P('**Optional: If your own demonstrations still do not give a working policy.** Use this only after you have recorded 20 keyboard demonstrations yourself, fine-tuned on them and run the ten trials. The simulated robot can then make the recordings by itself. In the Current Folder panel of MATLAB, rename the folder `demos` to `demos_keyboard`, so that the two kinds of recordings are not mixed, and run `UR_RecordDemos(10)` twice. For every recording the simulated robot picks the block up with a scripted motion and puts it in the square. Then repeat Tasks 5 to 7 with new names, for example `head_20s` and `head_5s`. An Action Head that was fine-tuned on these recordings puts the block in the square in about eight trials of ten. This script runs on the simulated station only. Hand in the tables of both attempts, and state in your report which recordings each one used.'))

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
