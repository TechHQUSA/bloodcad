"""The faults of the program: one entry for each row of the table in docs/click-through.md, worst first.
mkfaults.py makes tools/check/pass/faults.txt from it and mkdoc.py makes the document: change a fault here, not there.
The number of a fault is its place in this list. A fault that is fixed keeps its entry until all of them are fixed."""
import re

# What a finding of a normal run can be, when it is no fault: kind, commands, reason, part (see the head of pass.py).
RIGHT = [
    "AGAIN | 20,21 | a second press of Extrude or Revolve keeps the tool |",
    r"SAME PLACE | 115 | the copy starts on the body and Move is open | (?:/ by name: after key:enter|: after (?:do:|press:)?115|: after key:d:c): Box (\d+) and Copy \1 are",
    "SAME PLACE | 166 | Align puts two equal boxes in one place | / another tool:",
    "OFF SCREEN | 42 | a bolt of 1 m does not fit the view | 1 m long",
    r"CUT | 100,101,102,103,105,187 | the long file name of the test | '1\d\d_",
    "SILENT | 1 | Select is on already in a new document, and the hint says where to start | / empty: nothing changes and nothing is said",
    "SILENT | 113 | Enter has nothing to keep: a second Enter after a step must not bring a message, and no OK button shows | / empty: nothing changes and nothing is said",
    "SILENT | 114 | Esc has nothing to close: a person presses it more than once to be sure | / empty: nothing changes and nothing is said",
    "SILENT | 120 | a new document shows the whole bed already, as Fit does | / empty: nothing changes and nothing is said",
    "SILENT | 127 | a new document is in the Iso view already, and its button is lit | / empty: nothing changes and nothing is said",
    "SILENT | 183 | only the box of a slow model has the button, so a person cannot press it here | / empty: nothing changes and nothing is said",
    "SILENT | 193 | only a row of the recent projects starts it, so a person cannot press it here | / empty: nothing changes and nothing is said",
    "SILENT | 194 | only the question about unsaved work has the button, so a person cannot press it here | / empty: nothing changes and nothing is said",
    "SILENT | 195 | only the question about unsaved work has the button, so a person cannot press it here | / empty: nothing changes and nothing is said",
    "WANT | 46 | a question for the owner: must the selected face go to the bed? | with a face",
]

SK = "2,at:-:-45:-45:0"
R20 = "60,pull:-:-10:-10:0:10:10:0"
BOX = "10,113"
FACE = BOX + ",at:-:0:0:20"
TWO = "10,113,10,at:-:60:0:0,113,114"
TILT = "10,113,31,set:Move Z:5,set:Turn X:20,113,10,at:-:60:0:0,113,31,set:Move Z:5,set:Turn X:20,113,114,twice:0:0:25,twice:60:0:25:s"
LINES = SK + ",200,at:-:-30:-20:0,at:-:10:-14:0,113,at:-:-30:10:0,at:-:4:24:0,113"
PICK1 = "66,at:-:-10:-17:0"
BOSS = "10,113,at:-:0:0:20,11,set:Diameter:16,set:Height:10,way:Result:Add,113,114"

F = []


def f(key, weight, where, steps, happens, should, cause, fix, cmds, check, fixed, src="trace", more=(), explains=(), shot=None, misses=""):
    """One fault. `cmds`: the commands that have it as a fault of their own. `check` is true while the program has the
    fault, `fixed` is true when it does what `should` says, or `? QUESTION` (both for the script `steps`).
    `fixed` must also need an action: a tool that is open, a body that is there. The runner refuses the others.
    `more`: (part, steps, check) or (part, steps, check, fixed). `explains`: KIND | COMMANDS | PART.
    `src`: where it was seen. `shot`: (name, steps) of a picture. {in} and {out} are the folders of the runner.
    `misses`: the actions of the scripts that a right fix can make impossible."""
    F.append(dict(key=key, weight=weight, where=where, steps=steps, happens=happens, should=should, cause=cause, fix=fix, cmds=list(cmds), check=check, fixed=fixed, src=src, more=list(more), explains=list(explains), shot=shot, misses=misses))


f("sketch-cancel", "Blocker", "Sketch: Esc or Cancel with shapes drawn",
  SK + "," + R20 + ",key:esc,look,110",
  "One Esc drops every drawn shape and closes the sketch. No question, no message. Undo then says \"Nothing to undo\". The changes to an old sketch are lost in the same way.",
  "The program asks before it drops drawn shapes, or Undo brings them back.",
  "`src/app/ses_sketch.blood:462-486` (`ses_sketch_cancel`): with nothing half drawn it leaves the sketch at once, and the undo list of the sketch goes with it",
  "Ask \"Drop the sketch?\" when it has changes, or make the dropped sketch an undo point",
  [2, 68, 114], "shapes(L[4]) == 1 and shapes(L[5]) < 0 and said(5) == '' and L[5].dialog == '' and L[7].toast == 'Nothing to undo' and shapes(L[7]) < 0",
  "L[5].dialog + said(5) != '' and shapes(L[5]) == 1 or shapes(L[5]) < 0 and (shapes(L[7]) == 1 or len(L[7].doc.steps) == 1)",
  more=[("Cancel", SK + "," + R20 + ",114,look,110", "shapes(L[5]) < 0 and said(5) == '' and L[5].dialog == '' and L[7].toast == 'Nothing to undo'"),
        ("an old sketch", SK + "," + R20 + ",67,113,114,e:0,68,66,at:-:0:0:0,set:Width:30,114,114,look,110,look",
         "L[12].sketch.undo == 1 and shapes(L[14]) < 0 and said(13, 16) == '' and L[14].dialog == '' and shapes(L[16]) < 0 and near(L[6].doc.bodies[0].hi.x, 10)",
         "L[14].dialog + said(14) != '' and shapes(L[14]) == 1 or shapes(L[16]) == 1 and L[16].sketch.data == L[12].sketch.data or any(near(b.hi.x, 15) for b in L[16].doc.bodies)")])

f("loft-hole", "Blocker", "Loft: a hole or a second shape in a section",
  "150,60,pull:-:-20:-20:0:20:20:0,pull:-:-10:-10:0:10:10:0,67,60,pull:-:-15:-15:20:15:15:20,pull:-:-7:-7:20:7:7:20,67,113",
  "The body is solid: 24667 mm3, the same as without the holes. No message. The hint said \"Draw more shapes (a shape inside another makes a hole)\".",
  "The program says that a section takes one closed shape (the design has one loop for each section) and its hint offers no hole, or the loft has the hole (18827 mm3). Extrude, Revolve and Sweep keep holes.",
  "`src/doc/docops_shape.blood:35-39` (`dsh_section`) takes `profs[0].loops[0]` and says nothing about the rest; the hint is in `src/app/ses_sketch.blood:872` (`ses_sketch_hint`)",
  "Stop at Finish with \"A loft section takes one closed shape\", and leave that hint out in Loft",
  [150], "near(L[-1].doc.bodies[0].volume, 24666.7, 1) and L[-1].toast == '' and 'makes a hole' in L[4].hint",
  "'one closed shape' in said(4, 5) and 'makes a hole' not in L[4].hint or any(near(b.volume, 18827, 5) for b in L[-1].doc.bodies)",
  explains=["WANT | 150 | a hole in each section"])

f("revolve-side", "Blocker", "Revolve: less than 360 deg, shape on the left of the axis",
  "2,at:-:-60:-60:0,60,pull:-:-20:10:0:-10:20:0,67,21,set:Angle:90,113",
  "The turn starts on the other side of the axis: the body stands at x 0..20, the shape is at x -20..-10.",
  "The body starts at the drawn shape.",
  "`src/doc/doc.blood:1022-1037` (`doc_revolve`): `flip` mirrors the profile to the near side, but the start of the turn stays where it was",
  "Turn the frame of the revolve by 180 deg about its axis when `flip` is true",
  [21], "L[-1].doc.bodies[0].lo.x > -0.01 and near(L[-1].doc.bodies[0].hi.x, 20, 0.1)",
  "near(L[-1].doc.bodies[0].lo.x, -20, 0.1) and L[-1].doc.bodies[0].hi.x < 0.1 and near(L[-1].doc.bodies[0].volume, 2356, 15)",
  explains=["WANT | 21 | left of the axis"])

f("con-collapse", "Blocker", "Sketch: Horizontal and Vertical on one side",
  SK + ",65,at:-:-10:-10:0,at:-:20:-6:0,at:-:15:20:0,at:-:-12:18:0,113,66,at:-:5:-8:0,222,223,look,67,113",
  "The side gets the length 0 and the part another form: 3680 mm3 in place of 7730 mm3. No message, and the sketch shows no conflict.",
  "The second constraint does not agree with the first, and the program says so, as for other conflicts.",
  "`src/doc/sk_solve.blood:225` (`sks_errors`) and `:613` (`sks_solve`) accept a side of length 0; `src/app/ses_con.blood:423-449` (`ses_con_add`) does not look at it",
  "Treat a side that shrinks to less than 0.01 mm as a conflict and take the constraint back",
  [222, 223], "near(L[-1].doc.bodies[0].volume, 3680, 5) and L[-3].sketch.conflicts == 0 and all(l.toast == '' for l in L[9:])",
  "(L[12].sketch.conflicts > 0 or said(12) != '' and L[12].sketch.constraints == 1) and all(b.volume > 7000 for b in L[-1].doc.bodies)",
  more=[])

f("save-name", "Major", "Save, Save as, then Export",
  "10,113,do:102",
  "The panel gets the name `part.bloodcad` and the ending `bloodcad`, and macOS adds the ending again: `part.bloodcad.bloodcad` on the disk and in the title. Export then offers `part.bloodcad.stl`. BREP is asked for in the same way (not tried live).",
  "The file is `part.bloodcad`. Export offers `part.stl`.",
  "`src/app/shell.blood:2323-2329` (`shell_default_name`) and `:2348-2357` (`shell_ask_save`). The `ui` package makes a file type from each ending (`pkg/ui/desktop/mac/desktop_mac.m:100, 721`), and macOS does not know these three",
  "Give the panel the name without its ending for `bloodcad`, `bwproj` and `brep`",
  [102, 103, 105, 189], "L[-1].files[0].name == 'part.bloodcad' and L[-1].files[0].endings == ['bloodcad']",
  "(L[-1].files[0].name, L[-1].files[0].endings) in (('part', ['bloodcad']), ('part.bloodcad', []))",
  src="live, trace",
  more=[("Save as", "10,113,do:103", "L[-1].files[0].name == 'part.bloodcad' and L[-1].files[0].endings == ['bloodcad']"),
        ("BREP", "10,113,do:189", "L[-1].files[0].name == 'part.brep' and L[-1].files[0].endings == ['brep']", "(L[-1].files[0].name, L[-1].files[0].endings) in (('part', ['brep']), ('part.brep', []))")],
  explains=["WANT | 102,103 | the name that is offered"])

f("first-press", "Major", "New, Open, Example with changes that are not saved",
  "10,113,press:100,seen,look",
  "The first press shows nothing. \"Save changes?\" shows only with the next event. A move of the pointer is enough; a hand that rests sees nothing and presses again. Cmd+N, Cmd+O and the command list do the same. A selected body does not matter.",
  "The question shows at the first press.",
  "`src/app/shell.blood:3014-3022` (`shell_live`): the frame is drawn, then `shell_take_request` (`:515-529`) sets the question, and nothing asks for a new frame",
  "In `shell_live` set `changed` when `s.confirm` changed. Do the same in `sht_turn_one` (`src/app/shell_trace.blood`): the trace has its own copy of this loop",
  [100, 101, 109], "L[3].dialog != '' and words(L[4], 'Save changes') == [] and words(L[5], 'Save changes') != []",
  "L[3].dialog != '' and words(L[4], 'Save changes') != []",
  src="live, trace",
  more=[(n, f"{b},look,{a},seen,wait:100,seen", "L[-3].dialog != '' and words(L[-3], 'Save changes') == [] and words(L[-1], 'Save changes') != []", "L[-3].dialog != '' and words(L[-3], 'Save changes') != []")
        for n, b, a in (("Open", BOX, "press:101"), ("Cmd+N", BOX, "key:n:c"), ("Cmd+O", BOX + ",114", "key:o:c"), ("a whole body selected", BOX + ",twice:0:0:20", "press:100"), ("Example in the list", BOX + ",key:k:c,type:example", "key:enter"))],
  explains=["WANT | 100,101 | the first press"])

f("origin", "Major", "Box, Cylinder, Sphere, Cone, Ring: a second shape",
  "10,113,10,113",
  "The new shape stands at the origin, inside the last body. Two boxes show as one.",
  "It stands beside what is there, as the Maker parts do.",
  "`src/app/ses_live.blood:309-310` (`ses_start_shape`): `ses_place_right` runs only when the shape is not a primitive",
  "Call `ses_place_right` for a primitive too when no flat face is selected",
  [10, 11, 12, 13, 14], "L[-1].doc.bodies[0].lo.x == L[-1].doc.bodies[1].lo.x and L[-1].doc.bodies[0].hi.z == L[-1].doc.bodies[1].hi.z",
  "len(L[-1].doc.bodies) == 2 and L[-1].doc.bodies[1].lo.x > L[-1].doc.bodies[0].hi.x - 0.01",
  src="live, trace",
  more=[(n, f"10,113,{c},113", "near(L[-1].doc.bodies[1].lo.x + L[-1].doc.bodies[1].hi.x, 0, 0.1) and len(L[-1].doc.bodies) == 2") for n, c in (("Cylinder", 11), ("Sphere", 12), ("Cone", 13), ("Ring", 14))],
  explains=["SAME PLACE | 10,101,116,141,168,177 |", "WANT | 10 | a second box", "WANT | 11 | a second one"])

f("cut-primitive", "Major", "Box, Cylinder, Sphere, Cone, Ring on a face: Result = Cut",
  FACE + ",10,set:Width:10,set:Depth:10,set:Height:5,way:Result:Cut,113",
  "Nothing is cut: 24000 mm3. The step stays in the list and nothing is said.",
  "A pocket of 10 x 10 x 5 mm (23500 mm3 are left), as Extrude does with Cut.",
  "`src/app/ses_live.blood:270-274` (`ses_place_on`): the shape stands outside of the face. Extrude turns for Cut (`src/app/ses_grab.blood:340-341`), a primitive does not",
  "Turn the shape into the body for Cut and Keep overlap",
  [10, 11, 12, 13, 14], "near(L[-1].doc.bodies[0].volume, 24000, 0.1) and len(L[-1].doc.bodies) == 1",
  "len(L[-1].doc.bodies) == 1 and near(L[-1].doc.bodies[0].volume, 23500, 1)",
  more=[(n, f"{FACE},{c},way:Result:Cut,113", "len(L[-1].doc.bodies) == 1 and near(L[-1].doc.bodies[0].volume, 24000, 0.1)", "len(L[-1].doc.bodies) == 1 and 1000 < L[-1].doc.bodies[0].volume < 23900")
        for n, c in (("Cylinder", 11), ("Sphere", 12), ("Cone", 13), ("Ring", 14))],
  explains=["WANT | 10,11,12 | / cut"])

# The program says that the tool takes one body, in a message or in the hint. {n} is the line of the command.
_one = " or 'one body' in said({n}, -1) + L[{n}].hint"
_mute = " and 'one body' not in said({n}, -1) + L[{n}].hint"

f("several", "Major", "15 tools with several bodies selected",
  "10,113,10,at:-:60:0:0,113,114,twice:0:0:20,twice:60:0:20:s,25,113",
  "The tool changes the first body only. Both stay highlighted and nothing is said. It is so in Shell, Grow/Shrink, Mirror, Row pattern, Circle pattern, Split, Drop to bed, Lay flat, Duplicate, Taper, Separate, Patch, Place and Bake. Combine takes two of three.",
  "The tool changes every selected body, or it says that it takes one. Move, Turn, Scale, Hide, Group, Reference, Undo placement and Delete take all.",
  "These tools ask `ses_target` (`src/app/ses_live.blood:564`), which gives one body. Combine: `src/app/ses_live.blood:755-760` takes the first two",
  "Say \"This tool takes one body: Box 1\" when more are selected, or make one step for each body",
  [25, 27, 34, 35, 36, 37, 45, 46, 115, 151, 162, 164, 175, 179, 30], "len(L[8].sel) == 2 and L[-1].doc.bodies[0].volume < 23000 and near(L[-1].doc.bodies[1].volume, 24000)" + _mute.format(n=9),
  "len(L[8].sel) == 2 and (all(b.volume < 23000 for b in L[-1].doc.bodies) or 'one body' in said(9, 10) + L[9].hint)",
  more=[(str(c), f"{TILT},{c},look,113,look", "len(L[-5].sel) == 2 and same(L[-5].doc.bodies[1], L[-1]) and not same(L[-5].doc.bodies[0], L[-1])" + _mute.format(n=-4),
         "len(L[-5].sel) == 2 and (not any(same(b, L[-1]) for b in L[-5].doc.bodies)" + _one.format(n=-4) + ")") for c in (25, 27, 34, 35, 36, 37, 45, 46, 151)]
  + [("115", TILT + ",115,113,look", "len(L[-1].doc.bodies) == 3" + _mute.format(n=-3), "len(L[-1].doc.bodies) == 4" + _one.format(n=-3)),
     ("162", "i:{in}/two.stl,i:{in}/two.stl,114,twice:-15:0:10,twice:35:0:10:s,162,look,113,look", "len(L[-5].sel) == 2 and len(L[-1].doc.bodies) == 3" + _mute.format(n=-4), "len(L[-1].doc.bodies) == 4" + _one.format(n=-4)),
     ("164", "i:{in}/open.stl,i:{in}/open.stl,114,tap:open:0,tap:open:1:s,look,164,look,113,look", "len(L[-5].sel) == 2 and sum(not b.reference for b in L[-1].doc.bodies) == 1" + _mute.format(n=-4), "sum(not b.reference for b in L[-1].doc.bodies) == 2" + _one.format(n=-4)),
     ("175", TILT + ",175,set:Move Y:30,113,look", "len(L[-5].sel) == 2 and [b.placed for b in L[-1].doc.bodies] == [True, False]" + _mute.format(n=-4), "len(L[-5].sel) == 2 and (all(b.placed for b in L[-1].doc.bodies)" + _one.format(n=-4) + ")"),
     ("179", TILT + ",179,look", "len(L[-3].doc.steps) == 4 and len(L[-1].doc.steps) == 3" + _mute.format(n=-2), "len(L[-1].doc.steps) == 2" + _one.format(n=-2)),
     ("30 with three", "10,113,10,at:-:60:0:0,113,10,at:-:-60:0:0,113,114,twice:0:0:20,twice:60:0:20:s,twice:-60:0:20:s,30,look,113,look", "len(L[-5].sel) == 3 and len(L[-1].doc.bodies) == 2 and 'two bodies' not in said(-4, -1) + L[-4].hint",
      "len(L[-1].doc.bodies) == 1 or 'two bodies' in said(-4, -1) + L[-4].hint")],
  explains=["WANT | 115 | two bodies"])

_again = {10: "", 11: "", 12: "", 13: "", 14: "", 40: "", 41: "", 42: "", 43: "", 152: "", 167: "", 168: "", 169: "", 170: "", 171: "", 182: FACE,
          23: "10,113,114,at:-:0:-15:20", 24: "10,113,114,at:-:0:-15:20", 25: FACE, 26: FACE, 27: BOX, 34: BOX, 35: BOX, 36: BOX, 37: BOX, 44: FACE, 115: BOX, 151: BOX, 153: FACE, 154: FACE, 155: FACE,
          156: FACE, 157: BOSS + ",at:-:-4.52:-6.6:25", 158: FACE, 162: BOX, 164: "i:{in}/open.stl", 166: TWO + ",at:-:0:0:20,at:s:60:0:20"}

f("again", "Major", "A second press on the button of the open tool",
  FACE + ",25,25,look",
  "The step is kept and the tool starts again on its result: a second Box, a second Mirror, the copies of a pattern again. Round edge, Chamfer, Shell, Separate and Magnet pocket end with an error. 37 tools do it.",
  "The tool stays open as it is. Extrude, Revolve, Move, Turn, Scale and Place do so, and the app spec says that another tool accepts the open one.",
  "`src/app/ses_live.blood:669-681` (`ses_start_tool`) calls `ses_accept` and does not test for the tool that is open",
  "Return at the top of `ses_start_tool` when a step is live and `s.tool == cmd`. Three starts are in other places: Duplicate (`ses_duplicate`, it opens Move), Plane and Axis (`ses_start_frame`), and the Top, Front and Side plane, which open the tool Plane",
  list(_again), "len(L[4].doc.steps) == 2 and len(L[5].doc.steps) == 3 and L[5].doc.steps[2].state == 'error'",
  "L[-3].live > 0 and L[-1].doc.data == L[-3].doc.data and L[-1].tool == L[-3].tool and L[-1].live == L[-3].live and 'not kept' not in said(-2)",
  more=[(str(c), ",".join(x for x in (b, str(c), str(c), "look") if x), "len(L[-1].doc.steps) > len(L[-3].doc.steps) or L[-2].toast.startswith('Separate 1 was not kept')") for c, b in _again.items()],
  explains=["OFF SCREEN | 35 | / again", "SAME PLACE | 154,164 | / again"])

f("no-turn", "Major", "Sketch: the view",
  SK + ",look,114,look",
  "The view stays as it is, so a new sketch on the bed is drawn in Iso, at an angle.",
  "The view turns to look straight at the plane and comes back after Finish or Cancel.",
  "`src/app/ses_sketch.blood:112-119` (`ses_sketch_enter`) does not touch `s.cam`",
  "Turn the camera in `ses_sketch_enter`, keep the old one and give it back when the sketch closes. Fix {arrow} first: Extrude starts in this view",
  [2, 68], "shapes(L[3]) == 0 and not straight(L[3])",
  "straight(L[3]) and same_view(L[5], L[1])",
  src="live, trace",
  more=[("Finish", SK + "," + R20 + ",look,67,look", "shapes(L[5]) == 1 and not straight(L[5])", "straight(L[5]) and same_view(L[7], L[1])"),
        ("on a side", "10,113,114,2,at:-:-20:0:10,look,114,look", "shapes(L[6]) == 0 and not straight(L[6])", "straight(L[6]) and same_view(L[8], L[4])"),
        ("Edit sketch", SK + "," + R20 + ",67,113,114,e:0,68,look,114,look", "shapes(L[10]) == 1 and not straight(L[10])", "straight(L[10]) and same_view(L[12], L[8])")])

_top = "10,113,125,at:-:0:0:20"
_flat = "said(-2, -1) == '' and L[-1].doc.data == L[-3].doc.data and L[-2].miss == ''"
_pull = "'Turn the view' in said(-2, -1) or num(L[-1], 0) > num(L[-3], 0)"

f("arrow", "Major", "Extrude, Push/Pull, Move, Move face, the plane tools: a movement in line with the eye",
  _top + ",22,arrow:10,look",
  "The arrow is there, but a drag on it changes nothing and nothing is said. It is so in Top, Front and Right on the face that looks at you. Move with the axis locked that points at you does nothing too (Z in Top, Y in Front).",
  "A drag up pulls and a drag down pushes, or a message says \"Turn the view to drag the arrow\".",
  "`src/app/ses_grab.blood:211-218` (`ses_along_axis`): an axis that is shorter than 1 pt on the screen gives 0. The arrows and Move with a locked axis use it",
  "Use the movement up and down on the screen, in the scale of the view, when the axis points at the eye",
  [20, 22, 31, 155, 167, 169, 170, 171], _flat,
  _pull,
  more=[("Move face", _top + ",155,arrow:10,look", _flat), ("Plane", _top + ",167,arrow:10,look", _flat), ("Extrude", "125,2,at:-:0:0:0," + R20 + ",67,arrow:10,look", _flat),
        ("Top plane in Top", "125,169,arrow:10,look", _flat), ("Front plane in Front", "121,170,arrow:10,look", _flat), ("Side plane in Right", "124,171,arrow:10,look", _flat),
        ("Front", "10,113,121,at:-:0:-15:10,22,arrow:10,look", _flat), ("Right", "10,113,124,at:-:20:0:10,22,arrow:10,look", _flat), ("Top, flat view", "10,113,125,128,at:-:0:0:20,22,arrow:10,look", _flat),
        ("Move, Z locked, in Top", "10,113,125,31,over:0:0:20,72,over:0:20:20,look", "said(6, -1) == '' and num(L[-1], 2) == 0 and L[-1].doc.data == L[5].doc.data", "'Turn the view' in said(6, -1) or abs(num(L[-1], 2)) > 1"),
        ("Move, Y locked, in Front", "10,113,121,31,over:0:-15:10,71,over:0:-15:30,look", "said(6, -1) == '' and num(L[-1], 1) == 0 and L[-1].doc.data == L[5].doc.data", "'Turn the view' in said(6, -1) or abs(num(L[-1], 1)) > 1")],
  explains=["NO EFFECT | 20,22,155,167,169,170,171 | arrow:", "WANT | 20,22,155 | / (front|right|top)", "WANT | 22 | in line with the eye"])

f("far-away", "Major", "Front and Right: a click beside the model with Box or a Maker part",
  "10,113,114,121,10,at:-:45:0:10",
  "The shape goes 470 mm away, to the place of the eye, and is off the screen. In the flat projection nothing happens. Nothing is said in both.",
  "The shape stays, with a message as in 3D curve: \"The work plane is not under the pointer. Turn the view, or select a plane first\".",
  "`src/app/ses_live.blood:333-341` (`ses_click_place`): `rs_ray_plane` accepts a bed that is seen from its edge",
  "Refuse the click with that message when the ray meets the bed at less than 2 deg",
  [10, 11, 12, 13, 14, 40, 41, 42, 43, 152], "L[-1].doc.bodies[1].lo.y < -400 and L[-1].toast == ''",
  "said(-1) != '' and L[-1].doc.data == L[-2].doc.data",
  more=[(str(c), f"10,113,114,121,{c},at:-:45:0:10", "L[-1].doc.bodies[1].hi.y < -300 and L[-1].toast == ''") for c in (11, 12, 13, 14, 40, 41, 42, 43, 152)]
  + [("Right", "10,113,114,124,10,at:-:0:45:10", "L[-1].doc.bodies[1].lo.x > 300 and L[-1].toast == ''"), ("flat", "10,113,114,121,128,10,at:-:45:0:10", "L[-1].doc.data == L[-2].doc.data and L[-1].toast == ''")],
  explains=["OFF SCREEN | 10,40 |", "WANT | 40 | front, a click on the bed"])

# The second drag is for a view that has turned to the plane.
_edge = ",pull:-:-10:-10:0:10:10:0,look"
_seen = "straight(L[-1]) and shapes(L[-1]) >= 1 or 'view' in said(3, -1)"

f("loft-front", "Major", "Sketch, Loft, Sweep, Loft guide: the plane is seen from its edge",
  "121,128,150,60,pull:-:-10:0:5:10:0:15,look" + _edge,
  "In Front and Right, Loft and Sweep open their sketch on the bed at once, and Sketch does it after a click beside the model. In Top, the path of a Sweep and the guide of a Loft stand upright. A drag or a click draws nothing then, and nothing is said. In perspective the shape gets its first corner and never its second, and three clicks for a path in Top make a sweep 470 mm high.",
  "The view turns to the plane, or the program says that this view cannot draw on it.",
  "`src/app/ses_make.blood:663` (`ses_loft_start`), `src/app/ses_sweep.blood:62` (`ses_sweep_start`) and `src/app/ses_sketch.blood:177-196` (`ses_sketch_pick_plane`) do not look at the view; `src/app/ses_sweep.blood:33-36` (`ses_best_side`) takes the better one of two upright planes, and in Top both are seen from the edge",
  "Turn the view to the plane ({no-turn}); then this is gone too",
  [2, 150, 173, 181], "shapes(L[-1]) == 0 and said(3, -1) == ''",
  _seen,
  more=[("Sweep", "121,128,173,60,pull:-:-10:0:5:10:0:15,look" + _edge, "shapes(L[-1]) == 0 and said(3, -1) == ''"),
        ("Sketch, flat", "121,128,2,at:-:45:0:10,60,pull:-:-10:0:5:10:0:15,look" + _edge, "L[4].sketch is None and L[4].tool == 2 and said(3, 4) == ''"),
        ("Sketch, perspective", "121,2,at:-:45:0:10,60,pull:-:-10:0:5:10:0:15,look" + _edge, "shapes(L[6]) == 0 and L[6].sketch.clicked == 1 and not straight(L[6]) and said(3, 6) == ''"),
        ("Loft, Right", "124,128,150,60,pull:-:0:-10:5:0:10:15,look" + _edge, "shapes(L[-1]) == 0 and said(3, -1) == ''"),
        ("Sweep path, Top flat", "125,128,173,61,pull:-:0:0:0:5:0:0,67,at:-:0:0:0,at:-:30:0:0,at:-:30:20:0", "all(l.sketch.clicked == 1 and l.toast == '' for l in L[7:])", "straight(L[6]) or 'view' in said(6, -1)"),
        ("Sweep path, Top", "125,173,61,pull:-:0:0:0:5:0:0,67,at:-:0:0:0,at:-:30:0:0,at:-:30:20:0,113", "L[-1].doc.bodies[0].hi.z > 400 and L[-1].toast == ''", "straight(L[5]) or 'view' in said(5, -1)"),
        ("Loft guide, Top", "150," + R20 + ",67,60,pull:-:-5:-5:20:5:5:20,67,125,181,at:-:10:0:0,at:-:20:0:10,at:-:5:0:20", "all(l.sketch.clicked == 1 and l.toast == '' for l in L[9:])", "straight(L[9]) or 'view' in said(9, -1)")],
  explains=["NO EFFECT | 150 | pull:", "NOT KEPT | 150,173 |", "WANT | 173,181 | / top", "WANT | 150 | / (front|right)"])

f("caret", "Major", "A click in a number field of the panel",
  "10,field:Width,type:55,key:enter",
  "The click puts the caret behind the old number. The typed digits join it: 4055 mm.",
  "The click selects the whole number, so that the typed one replaces it. Tab does so today.",
  "`src/app/shell.blood:1642-1657` (`shell_draw_field`) has no action for the focus; only `FieldTab` (`:658-663`) calls `select_all`",
  "Select the whole text when a number field gets the focus",
  [], "L[-1].panel.fields[0].value.startswith('4055') and near(L[-1].doc.bodies[0].hi.x, 2027.5)",
  "L[-1].panel.fields[0].value == '55' and near(L[-1].doc.bodies[0].hi.x, 27.5)")

f("duplicate-esc", "Major", "Duplicate, then Esc",
  "10,113,115,key:esc,look",
  "The copy stays exactly on the original. The window shows one body, the list has two.",
  "Esc takes the copy back (the app spec: Cancel undoes the tool), or the copy starts beside the original.",
  "`src/app/ses_live.blood:883-899` (`ses_duplicate`): the copy has its own undo point, and Cancel takes back only the Move that starts after it",
  "Let Cancel of this Move undo the copy too",
  [115], "len(L[-1].doc.bodies) == 2 and L[-1].doc.bodies[0].lo.x == L[-1].doc.bodies[1].lo.x and L[-1].undo == 2 and L[-1].tool == 1",
  "len(L[-1].doc.bodies) == 1 and L[-1].undo == L[2].undo or len(L[-1].doc.bodies) == 2 and L[-1].doc.bodies[1].lo.x > L[-1].doc.bodies[0].hi.x - 0.01",
  explains=["CANCEL | 115 |"])

f("fill", "Major", "Fill space: a body without a closed space",
  "10,113,114,165,at:-:0:0:20,113",
  "Fill makes a full copy of the body in the same place: 2 bodies, 48000 mm3 in all. An export has both.",
  "The message that is there for it: \"There is no closed space behind this point\".",
  "`src/app/ses_make.blood:130-166` (`ses_fill_point`) takes the inside of one body as its last choice. That is right for bodies that meet, and gives a copy for a body alone",
  "Refuse the point when the result is the whole body",
  [165], "len(L[-1].doc.bodies) == 2 and near(sum(b.volume for b in L[-1].doc.bodies), 48000) and L[-1].toast == ''",
  "'no closed space' in said(5, 6) and len(L[-1].doc.bodies) == 1 and near(L[-1].doc.bodies[0].volume, 24000)",
  explains=["SAME PLACE | 165 | no closed space"])

f("cross", "Major", "Sketch: Line path with lines that cross",
  SK + ",65,at:-:-10:-10:0,at:-:10:10:0,at:-:10:-10:0,at:-:-10:10:0,113,look",
  "Enter drops all the points. Nothing is drawn and nothing is said.",
  "The points stay, with a message: \"The lines cross. Move a point first\".",
  "`src/app/ses_sketch.blood:488-496` (`ses_add_shape`) clears the points before `sk_valid` refuses the shape",
  "Call `sk_valid` first; when it fails keep the points and say why",
  [65], "L[8].sketch.shapes == 0 and L[8].sketch.clicked == 0 and L[7].sketch.clicked == 4 and L[8].toast == ''",
  "'cross' in said(7, 8) and (shapes(L[8]) == 1 or L[8].sketch.clicked >= 3)")

f("one-way", "Major", "Revolve: the direction of a part of a turn",
  "2,at:-:-60:-60:0,60,pull:-:10:10:0:20:20:0,67,21,set:Angle:90,113",
  "The turn always goes down: the body stands under the bed (z -20..0), and on a face it goes into the body. There is no Flip direction, and Angle refuses a number below 1.",
  "On the bed the turn goes up. A Flip direction or a negative angle turns the other way.",
  "`src/doc/doc.blood:222` (`feat_slots`: Angle from 1 to 360); Revolve has no flag for it",
  "Accept -360 to 360, and start up from the bed and out of a face",
  [21], "near(L[-1].doc.bodies[0].lo.z, -20, 0.1) and near(L[-1].doc.bodies[0].hi.z, 0, 0.01)",
  "near(L[-1].doc.bodies[0].lo.z, 0, 0.1) and near(L[-1].doc.bodies[0].hi.z, 20, 0.1)",
  more=[("a negative angle", "2,at:-:-60:-60:0,60,pull:-:10:10:0:20:20:0,67,21,set:Angle:-90,look", "L[-1].panel.fields[0].error != '' and not any('lip' in f.label for f in L[-1].panel.flags)",
         "any('lip' in f.label for f in L[-1].panel.flags) or L[-1].panel.fields[0].error == '' and near(L[-1].doc.bodies[0].lo.z, -20, 0.1)")],
  explains=["WANT | 21 | a part of a turn on"])

# One axis grows from 40, 30 or 20 mm to `size`. Or the buttons are gone and the key of the lock says so.
_along = "near(L[-1].doc.bodies[0].volume, 48000, 1) and near(L[-1].doc.bodies[0].hi.{k} - L[-1].doc.bodies[0].lo.{k}, {size}) or said(4) != '' and not any(b.cmd in (70, 71, 72) for b in L[3].panel.buttons)"

f("scale-lock", "Major", "Scale: Lock X, Lock Y, Lock Z",
  "10,113,33,70,key:2,key:enter",
  "The lock does nothing: with X the body still grows on all three axes (192000 mm3). The panel shows the three buttons.",
  "Scale along one axis, or no lock buttons in Scale.",
  "`src/app/ses_grab.blood:304-324` (`ses_lock_axis`) keeps the axis, but a Move step has one number for the scale",
  "Leave the three buttons out of Scale and say \"Scale works on all axes\"",
  [33, 70, 71, 72], "near(L[-1].doc.bodies[0].volume, 192000, 1) and said(4) == ''",
  _along.format(k="x", size=80),
  more=[(n, f"10,113,33,{c},key:2,key:enter", "near(L[-1].doc.bodies[0].volume, 192000, 1) and said(4) == ''", _along.format(k=k, size=size)) for n, c, k, size in (("Lock Y", 71, "y", 60), ("Lock Z", 72, "z", 40))])

f("sew-files", "Major", "Sew surfaces: two open surfaces of two files",
  "i:{in}/left.stl,i:{in}/right.stl,175,set:Move X:-10,113,114,163,look",
  "Open surfaces come in as reference bodies. Move refuses them. When Place has moved one, Sew does not start: \"Placement of right: This is a reference body. A step cannot change it.\" Two halves in one file sew correctly.",
  "Sew takes the two surfaces where they stand.",
  "`src/app/ses_place.blood:104-120` (`ses_settle_for`) writes a Move step for a placed body, and `src/doc/doc.blood:1873-1877` refuses a step on a reference body",
  "Let Sew read the place of a reference body and make no Move step",
  [163], "all(b.reference for b in L[2].doc.bodies) and L[7].toast == 'Placement of right: This is a reference body. A step cannot change it.' and L[-1].tool == 1",
  "any(not b.reference and near(b.volume, 24000, 5) for b in L[-1].doc.bodies)",
  explains=["WANT | 163 | two files"])

f("photo-finder", "Major", "Save photo: project without a file, program started from the Finder",
  "10,113,141,wait:3000,do:142,look",
  "The photo goes to the working folder without a question: \"Saved photo: bloodcad-photo-1.png\". For a program from the Finder this folder is `/`: \"Could not save the photo: bloodcad-photo-1.png cannot be written\" (tested in the trace with this folder, not in a live window).",
  "The photo goes to a folder that a person knows, or the program asks where.",
  "`src/app/shell.blood:2550-2570` (`shell_photo_save`) writes to the working folder (`:2979`, `PWD`), which is `/` for a program from the Finder",
  "Open the Save panel when the project has no file",
  [142], "'Saved photo: bloodcad-photo' in said(5) and '/' not in said(5) and L[5].files == []",
  "any(f.kind == 'save' for f in L[5].files) or '/' in said(5)")

f("axpress", "Major", "Every button, for assistive tools (AXPress)",
  "10,113,voice:125,look",
  "The live pass: AXPress on Front, Commands and Print check does nothing. The same event works in the trace.",
  "The press runs the button. VoiceOver needs it.",
  "Not found. The way is `pkg/ui/mac/a11y_mac.m:269`, `pkg/ui/mac/shell_mac.m:980`, `pkg/ui/window/core.blood:510`, `pkg/ui/step.blood:4226`. The numbers agree and the last part works, so the event is lost before the event list",
  "Log the event in a live window at `shell_mac.m:980` to see where it stops",
  [], "",
  "? Only a live window shows it: does an assistive press (AXPress) on Front turn the view?",
  src="live")

f("fit", "Minor", "Fit, and the view after Open and Recover",
  "10,113,120,look",
  "A box of 40 x 30 x 20 mm fills the view (distance 134 mm; a new window has 470 mm). The bed is mostly off the screen.",
  "Some of the bed stays in sight, as in a new document.",
  "`src/app/ses_cmds.blood:250-261` (`ses_fit`) frames the bodies only; it takes the bed only when there is no body",
  "Frame the bodies with about 100 mm of bed around them",
  [120, 101, 194], "near(L[3].view.dist, 134.3, 0.5) and near(L[0].view.dist, 470, 1)",
  "near(L[-1].view.target.z, 10, 1) and 200 <= L[-1].view.dist <= 700",
  src="live, trace",
  more=[("after Open", "10,113,reply:save:{out}/fit.bloodcad,do:102,reply:open:{out}/fit.bloodcad,do:101,look", "near(L[-1].view.dist, 134.3, 0.5)")],
  explains=[r"WANT | 101,120,194 | view\.dist"])

f("thin-face", "Minor", "Select and Tilt face: a click on a narrow face",
  "10,set:Height:5,113,114,at:-:0:-15:2.5,look",
  "A click in the middle of the side of a 5 mm plate takes an edge, never the face, and Push/Pull then asks for a face again. In a new window it is so for each face of less than about 8 mm (11 mm in the smallest window). Tilt does nothing. It works after a zoom, or when Push/Pull, Hole or Sketch starts first.",
  "The click takes the face that is under the pointer. The app spec (line 101) gives an edge 6 px.",
  "`src/app/ses_core.blood:201` (`ses_pick_any`): an edge within 9 pt wins, so a face under 18 pt on the screen has no free point. Tilt: `src/app/ses_make.blood:394-395`",
  "Limit the distance to a quarter of the width that the face has on the screen",
  [1, 158], "len(L[-1].sel) == 1 and L[-1].sel[0].kind == 'edge'",
  "len(L[-1].sel) == 1 and L[-1].sel[0].kind == 'face' and near(L[-1].sel[0].normal.y, -1)",
  more=[("then Push/Pull", "10,set:Height:5,113,114,at:-:0:-15:2.5,22,look", "L[-1].tool == 22 and L[-1].live == 0 and L[-1].toast == ''", "L[-1].tool == 22 and L[-1].live != 0"),
        ("Tilt face", "10,set:Height:5,113,114,158,at:-:0:-15:2.5,look", "L[-1].tool == 158 and L[-1].live == 0 and L[-1].toast == ''", "L[-1].tool == 158 and L[-1].live != 0"),
        ("8 mm", "10,set:Height:8,113,114,at:-:0:-15:4,look", "L[-1].sel[0].kind == 'edge'", "L[-1].sel[0].kind == 'face' and near(L[-1].sel[0].normal.y, -1)")],
  explains=["WANT | 1 | thin plate"])

f("tips", "Minor", "Top bar in the macOS window: no tips",
  "10,113,hover:100,look",
  "No button of the top bar shows a tip. New, Open, Save, Import, Undo, Redo, Fit and the two zoom buttons are symbols only, so nothing names them. In the plain layout the tips show.",
  "\"New (Cmd+N)\" shows under the button.",
  "`src/app/shell.blood:918` (`shell_top_id`) names `root/top/b`, but on macOS the row is in `topc` (`:1124-1142`), so `shell_hover_tip` (`:2241-2281`) finds no button",
  "Use the id with `topc` when `s.chrome_left > 0`",
  [100, 101, 102, 104, 110, 111, 120, 129, 130], "L[3].miss == '' and L[4].seen.tip == ''",
  "L[4].seen.tip.startswith('New')",
  more=[(str(c), f"10,113,hover:{c},look", "L[3].miss == '' and L[4].seen.tip == ''", f"L[4].seen.tip.startswith('{name}')")
        for c, name in ((101, "Open"), (102, "Save"), (104, "Import"), (110, "Undo"), (111, "Redo"), (120, "Fit"), (129, "Zoom in"), (130, "Zoom out"), (131, "Print check"), (141, "Photo mode"))],
  explains=["WANT | * | the tip names it"])

f("hint-long", "Minor", "The hint in the view is cut",
  FACE + ",182,look",
  "At 1280 wide 85 characters fit. Six hints are longer: Unfold (128), Open line and Spline (123), Loft guide (104), a selected edge (92), Photo mode (88). At 1000 wide 38 fit, so most hints are cut. The status line there cuts the long hints too, and the end of the size of a body with a long name.",
  "Each hint is whole, on two lines when it must be.",
  "`src/app/ses_scene.blood:500-509` (`ses_hud`) cuts the hint to one line (`ses_cut`); the status line: `src/app/shell.blood:1862, 1873` (`shell_draw_status`)",
  "Break the hint into two lines and keep each hint under 76 characters: two lines of 38 in the smallest window. `sht_hint_room` (`src/app/shell_trace.blood`) has the same sum for the trace: change it too",
  [], "L[-1].hint_len > L[-1].hint_room[0] if L[-1].hint_room else shows(L[-1], L[-1].hint) == 0",
  # The view (at three widths) and the status line, which is below the view. In Quiet the hint is window
  # text and `hint_room` is empty: the bottom line then shows it whole or not at all.
  "L[-1].hint_len <= min(L[-1].hint_room) if L[-1].hint_room else shows(L[-1], L[-1].hint) >= 1",
  more=[(n, s + ",look", "L[-1].hint_len > L[-1].hint_room[0] if L[-1].hint_room else shows(L[-1], L[-1].hint) == 0") for n, s in (("Open line", SK + ",200"), ("Spline", SK + ",201"),
        ("Loft guide", "150," + R20 + ",67,60,pull:-:-5:-5:20:5:5:20,67,181"), ("an edge", "10,113,114,at:-:0:-15:20"), ("Photo mode", "10,113,141"))],
  explains=[r"CUT | * |  at \d+ 62[01], "])

f("no-steps", "Minor", "\"Unsaved work found\" for an empty document",
  "131,tap:PLA,tap:ABS,look",
  "Another printer or material in Print check marks an empty document as changed. A copy is written, and the next start asks about it.",
  "No question when the document has no step, no named value and no file, and Undo and Redo bring none back. (Steps that were deleted or undone are work: the question comes, and the copy holds them.)",
  "`src/app/shell_files.blood:125-139` (`shell_journal_due`) asks only for `doc.dirty`, and so does the end of the loop (`src/app/shell.blood:3080`); `src/app/shell_old.blood:75-83` (`shell_offer_left`) offers every copy",
  "Write no copy, and offer none, for a document without a step and without a file",
  [194], "L[-1].copy and len(L[-1].doc.steps) == 0",
  "L[-1].dirty and not L[-1].copy",
  src="live, trace",
  more=[("another printer", "131,tap:Generic 220,tap:Creality K1,look", "L[-1].copy and len(L[-1].doc.steps) == 0")])

f("plane-near-edge", "Minor", "Sketch on a plane: a click near an edge of a body",
  FACE + ",167,113,114,2,at:-:0:0:30,look",
  "The sketch opens on the bed, not on the plane at z 30. Nothing is said.",
  "It opens on the plane that is under the pointer.",
  "`src/app/ses_planes.blood:110-118` (`ses_pick_shown`): an edge within 9 pt comes first, and `src/app/ses_sketch.blood:177-196` (`ses_sketch_pick_plane`) then finds no plane",
  "Leave edges out when Sketch asks for a plane",
  [2], "shapes(L[8]) == 0 and near(L[8].sketch.o.z, 0) and near(L[-1].doc.bodies[0].hi.z, 20)",
  "shapes(L[8]) == 0 and near(L[8].sketch.o.z, 30)")

f("edge-behind", "Minor", "Sketch: a click exactly on an outer edge",
  "10,113,114,2,at:-:0:15:20,look",
  "The sketch opens on the hidden back face.",
  "It opens on a face that is in sight.",
  "`src/app/ses_core.blood:116-135` (`ses_pick_face`) takes the first triangle that the ray meets, also one that looks away",
  "Leave out faces that look away from the eye",
  [2], "shapes(L[5]) == 0 and L[5].sketch.normal.z < 0.5 and L[5].sketch.normal.y > 0.5",
  "shapes(L[5]) == 0 and L[5].sketch.normal.z > 0.5")

f("palette-order", "Minor", "The command list (Cmd+K): an exact name",
  "10,113,key:k:c,type:Magnet,key:enter",
  "Another command runs: \"Magnet\" starts Magnet pocket, \"Undo\" starts Undo placement, \"Circle\" starts Circle pattern.",
  "The command with exactly that name comes first.",
  "`src/app/shell.blood:893-900` (`shell_matches`) keeps the order of the command table",
  "Put an exact title first, then the titles that start with the text",
  [110, 61, 154], "L[-1].tool == 153",
  "L[-1].tool == 154",
  more=[("Undo", "10,113,key:k:c,type:Undo,key:enter", "len(L[-1].doc.steps) == 1 and L[-1].dialog == '' and L[-1].undo == L[2].undo", "len(L[-1].doc.steps) == 0 and L[-1].redo == 1"),
        ("Circle", "10,113,key:k:c,type:Circle,key:enter", "L[-1].tool == 36", "L[-1].tool in (2, 61)")],
  explains=["WAY | 61,110,154 | by name"])

f("bad-field", "Minor", "OK while a field shows an error",
  "10,set:Width:1e9,look,113",
  "The field says \"Too large\". OK closes the panel and keeps the last good size (40 mm). Nothing is said.",
  "OK leaves the panel open and points at the field.",
  "`src/app/ses_accept.blood:86-102` (`ses_ok`) does not look at the text errors in `s.live.errs` (`src/app/ses_panel.blood:369-401`, `ses_set_slot`)",
  "Refuse OK while a field has an error",
  [], "L[2].panel.fields[0].error != '' and near(L[-1].doc.bodies[0].hi.x, 20) and L[-1].panel.title == '' and L[-1].toast == ''",
  "L[-1].tool == 10 and L[-1].panel.fields[0].error != ''")

f("letters", "Minor", "Text in a sketch: letters outside of ASCII",
  SK + ",202,at:-:0:0:0,set:Text:été,look",
  "A letter that the font does not have becomes a \"?\" in the part. Nothing is said.",
  "A message under the field: \"The font has no é\".",
  "`src/doc/sk_text.blood:303-307` (`skt_code`) gives the code of \"?\" for every other letter",
  "Say in the panel which letters are missing",
  [202], "said(-2, -1) == '' and 'é' not in L[-1].panel.hint",
  "'é' in said(-2, -1) + L[-1].panel.hint",
  explains=["WANT | 202 | a letter"])

f("no-change", "Minor", "OK for a step that changes nothing",
  FACE + ",160,look,113",
  "The step is kept without a message: Remove feature on a plain face, Split outside of the body, Mirror of a body in the middle, a counterbore smaller than its hole, Row pattern with Count 1. Lay flat says \"Turned for printing\" for a body that lies flat already, and for a reference body, where its step has an error. Ungroup without a group makes an undo point. Merge faces with one face closes.",
  "A message says that nothing changed.",
  "`src/app/ses_accept.blood:86-102` (`ses_ok`) does not compare the bodies before and after",
  "At OK compare the bodies with those before the step and say \"This step changes nothing\"",
  [37, 34, 26, 160, 35, 46, 178, 159], "len(L[-1].doc.steps) == 2 and near(L[-1].doc.bodies[0].volume, 24000) and said(4, -1) == ''",
  "said(4, -1) != ''",
  more=[("Split", "10,113,37,set:Offset:100,113", "len(L[-1].doc.steps) == 2 and near(L[-1].doc.bodies[0].volume, 24000) and said(3, -1) == ''", "said(3, -1) != ''"),
        ("Mirror", "10,113,34,113", "len(L[-1].doc.steps) == 2 and near(L[-1].doc.bodies[0].volume, 24000) and len(L[-1].doc.bodies) == 1 and said(3, -1) == ''", "said(3, -1) != ''"),
        ("Hole", FACE + ",26,set:Diameter:8,look,set:Counterbore width:5,set:Counterbore depth:4,look,113", "near(L[-1].doc.bodies[0].volume, L[6].doc.bodies[0].volume, 0.001) and said(7, -1) == ''", "said(7, -1) != ''"),
        ("Row pattern", "10,113,35,set:Count:1,113", "len(L[-1].doc.steps) == 2 and near(L[-1].doc.bodies[0].volume, 24000) and said(3, -1) == ''", "said(3, -1) != ''"),
        ("Lay flat", "10,113,46", "L[-1].toast == 'Turned for printing' and len(L[-1].doc.steps) == 2 and L[-1].doc.bodies[0].lo.x == L[-2].doc.bodies[0].lo.x and L[-1].doc.bodies[0].hi.z == L[-2].doc.bodies[0].hi.z", "said(-1) not in ('', 'Turned for printing')"),
        ("Lay flat, a reference body", "10,113,180,46", "said(-1) == 'Turned for printing' and L[-1].doc.steps[-1].error != ''", "said(-1) not in ('', 'Turned for printing')"),
        ("Ungroup", "10,113,178", "L[-1].toast == '' and L[-1].undo == L[-2].undo + 1", "said(-1) != '' and L[-1].undo == L[-2].undo"),
        ("Merge faces", FACE + ",159,113", "len(L[-1].doc.steps) == 1 and said(4, -1) == '' and L[-1].panel.title == ''")])

_whole = "any(x.label == '{k}' and (x.value in ('2', '3') or x.error != '') for x in L[-1].panel.fields)"

f("half-count", "Minor", "Fields for a whole number: Count, Cells",
  "10,113,35,set:Count:2.5,look",
  "The field keeps 2.5 and the program uses 3.",
  "The field shows the number that is used, or refuses 2.5.",
  "`src/app/ses_panel.blood:390` (`ses_set_slot`) rounds only for its range test and keeps the typed text",
  "Write the rounded number back into the field",
  [35, 36, 40, 41], "L[-1].panel.fields[0].value == '2.5' and L[-1].panel.fields[0].error == ''",
  _whole.format(k="Count"),
  more=[(n, f"{b}{c},set:{k}:2.5,look", f"any(x.label == '{k}' and x.value == '2.5' and x.error == '' for x in L[-1].panel.fields)", _whole.format(k=k)) for n, b, c, k in (("Circle pattern", "10,113,", 36, "Count"), ("Bin", "", 40, "Cells X"), ("Baseplate", "", 41, "Cells X"))])

f("save-drops", "Minor", "Save while the open step has an error",
  "10,113,114,at:-:0:-15:20,23,set:Radius:50,reply:save:{out}/err.bloodcad,do:102,look",
  "The step with the error is dropped. The only message is \"Saved err.bloodcad\".",
  "The message also names the step that was dropped.",
  "`src/app/ses_cmds.blood:285-289` (`ses_ask`) closes the step, and the message of Save covers its message",
  "Join both messages",
  [102], "len(L[6].doc.steps) == 2 and len(L[8].doc.steps) == 1 and said(8).startswith('Saved') and 'Round edge' not in said(8)",
  "'Saved' in said(8) and 'Round edge' in said(8)")

f("undo-open", "Minor", "Undo and Redo with a tool open",
  "10,113,110,11,111,look",
  "Redo says \"Nothing to redo\", but it closes Cylinder and keeps its step. Undo in a tool that waits for a click also takes back the last finished step.",
  "Redo leaves the tool as it is. Undo first closes the tool that waits.",
  "`src/app/ses_cmds.blood:263-276` (`ses_undo_redo`) closes the tool before it looks for something to do",
  "Look first; when there is nothing to redo leave the tool open",
  [110, 111], "L[5].toast == 'Nothing to redo' and L[5].tool == 1 and len(L[5].doc.steps) == 1",
  "L[5].tool == 11 and L[5].live == L[4].live and L[5].doc.data == L[4].doc.data",
  more=[("Undo", "10,113,114,22,110", "len(L[4].doc.steps) == 1 and len(L[5].doc.steps) == 0 and L[5].tool == 1", "len(L[5].doc.steps) == 1 and L[5].tool == 1")])

_miss = {22: "Push/Pull", 23: "Round edge", 24: "Chamfer", 26: "Hole", 44: "Threaded hole", 153: "Magnet pocket", 154: "Magnet", 155: "Move face", 156: "Scale face", 157: "Resize cylinder", 158: "Tilt face", 159: "Merge faces", 160: "Remove feature", 161: "Move hole", 163: "Sew", 166: "Align", 182: "Unfold"}

f("miss-click", "Minor", "A tool that waits for a face or an edge: a click beside it",
  "10,113,114,26,at:-:-60:-60:0,look",
  "Nothing happens and nothing is said. It is so in 17 tools, from Push/Pull, Hole and Round edge to Unfold. Fill space gives a message.",
  "\"Click a flat face\" or \"Click an edge\", as the hint has it.",
  "`src/app/ses_make.blood:401` (`ses_make_click`) returns without a word, and the other tools do the same",
  "Say the hint as a message when the click hits nothing",
  list(_miss), "L[5].toast == '' and L[5].tool == 26",
  "said(5) != '' and L[5].tool == 26",
  more=[(n, f"10,113,114,{c},at:-:-60:-60:0,look", f"L[5].toast == '' and L[5].tool == {c} and L[5].doc.data == L[4].doc.data", f"said(5) != '' and L[5].tool == {c}") for c, n in _miss.items()])

f("silent", "Minor", "Commands that do nothing and say nothing",
  "117,look",
  "Show all with nothing hidden, Show edges, Lock X/Y/Z without a tool, Delete a constraint with none selected, Round corner with nothing drawn, Enter after one point of an Open line.",
  "A short message, as Hide and Undo give.",
  "`src/app/ses_cmds.blood:309-312` (`ses_show_all`), `src/app/ses_grab.blood:304-305` (`ses_lock_axis`), `src/app/ses_con.blood:452` (`ses_con_remove`): each returns without a word",
  "Add a message at each of these returns",
  [117, 132, 70, 71, 72, 209, 212, 200], "L[1].toast == ''",
  "said(1, -1) != ''",
  more=[(n, s, "L[-1].toast == ''", "said(-1) != ''") for n, s in (("Show edges", "10,113,132"), ("Lock X", "10,113,70"), ("Lock Y", "10,113,71"), ("Lock Z", "10,113,72"), ("Delete a constraint", LINES + ",209"), ("Round corner", SK + ",212"), ("Lock X, a step from the list", "10,113,31,set:Move X:5,113,114,e:1,70"), ("Lock X, Move waits for a body", TWO + ",31,70"))]
  + [("Open line", SK + ",200,at:-:-10:-10:0,113", "L[-1].toast == '' and L[-2].sketch.clicked == 1 and L[-1].sketch.clicked == 1 and L[-1].sketch.shapes == 0", "said(-1) != ''")])

f("move-first", "Minor", "Move, Turn, Scale, Place with nothing selected and two bodies",
  TWO + ",31,at:-:0:0:20,look",
  "\"Click a body first\". But no tool is open: the click then only selects a face.",
  "The click takes the body and the tool goes on.",
  "`src/app/ses_grab.blood:130-136` (`ses_start_grab`) and `src/app/ses_place.blood:188` say the text and end the tool",
  "Keep the tool open and wait for the click, as Hole does",
  [31, 32, 33, 175], "'first' in L[7].toast and L[8].tool == 1",
  "L[8].tool == 31 and L[8].live != 0 and len(L[8].sel) == 1",
  more=[(n, f"{TWO},{c},at:-:0:0:20,look", "L[7].toast.startswith('Click a body') and L[8].tool == 1", f"L[8].tool == {c} and {good} and len(L[8].sel) == 1") for n, c, good in (("Turn", 32, "L[8].live != 0"), ("Scale", 33, "L[8].live != 0"), ("Place", 175, "L[8].panel.title == 'Place'"))])

f("texts", "Minor", "Messages that do not say what to do",
  "10,113,180,27,look",
  "\"This is a reference body. A step cannot change it.\", \"Needs a step that was deleted\", \"This tool cannot use what was selected.\", \"That size does not work\", \"The size is too large for this edge\", \"Could not open: Could not read ...\". An import error has the whole path (up to 154 characters) and does not say \"Use Open\" for a project. Export says \"there is no visible body\" while a reference body shows, and \"the outline of all bodies, from above has no lines\" for an empty bed. Bake of one step says \"1 steps became one\".",
  "Each message names the next action, for example \"Press Cancel, double-click it and press Reference\". An import error has the file name once.",
  "`src/doc/doc.blood:1875, 2051`, `src/app/ses_steps.blood:128`, `src/app/ses_make.blood:371`, `src/app/ses_sketch.blood:969`, `src/app/shell.blood:2457`, `src/app/ses_export.blood:77, 86`, `src/app/ses_place.blood:353`",
  "Write these texts again with the next action",
  [31, 32, 33, 101, 102, 103, 104, 23, 112, 157, 202, 179, 105, 106, 107, 187, 188, 189, 190, 191, 192], "'reference body' in L[4].doc.steps[1].error and not tells(said(4))",
  "'double-click' in said(4) and 'press Reference' in said(4)",
  more=[("deleted step", FACE + ",26,113,e:0,112", "any('Needs a step that was deleted' in s.error and not tells(s.error) for s in L[-1].doc.steps)", "any(tells(s.error) for s in L[-1].doc.steps)"),
        ("not for this tool", "10,113,114,at:-:0:-15:20,155", "'cannot use what was selected' in said(-1) and not tells(said(-1))", "tells(said(-1))"),
        ("size", SK + ",202,at:-:0:0:0,set:Height:0", "'size does not work' in said(-1) and not tells(said(-1))", "tells(said(-1))"),
        ("edge", "10,113,at:-:0:-15:20,23,set:Radius:50", "'too large for this edge' in L[-1].doc.steps[-1].error and not tells(said(-1))", "tells(said(-1))"),
        ("open", "reply:open:{in}/nothing.bloodcad,do:101", "L[-1].toast.startswith('Could not open: Could not read')", "tells(said(-1)) and said(-1).count('Could not') < 2"),
        ("save", "10,113,reply:save:{out}/no/such/folder/a.bloodcad,do:102", "L[-1].toast.startswith('Could not save: Could not write')", "tells(said(-1)) and said(-1).count('Could not') < 2"),
        ("import of a project", "reply:open:{in}/part.bloodcad,do:104", "'is not a .stl' in L[-1].toast and 'Open' not in L[-1].toast", "'Open' in said(-1) and said(-1).count('part.bloodcad') == 1 and '/' not in said(-1)"),
        ("import of a text file", "reply:open:{in}/notes.txt,do:104", "'/' in said(-1)", "tells(said(-1)) and '/' not in said(-1)"),
        ("export of a hidden body", "10,113,116,do:105", "'there is no visible body' in said(-1)", "tells(said(-1))"),
        ("export of a reference", "10,113,180,do:105", "L[-1].doc.bodies[0].shown and 'there is no visible body' in L[-1].toast and not tells(said(-1))", "tells(said(-1))"),
        ("flat export of an empty bed", "do:191", "'has no lines' in L[-1].toast and not tells(said(-1))", "tells(said(-1))"),
        ("bake of one step", "10,113,179", "'1 steps became one' in L[-1].toast", "said(-1) != '' and '1 steps' not in said(-1)")],
  explains=["CUT | 104 | Could not import"])

# The words that name what each constraint takes (`ses_con_pairs` in src/app/ses_con.blood).
_need = {221: ("Coincident", "point"), 222: ("Horizontal", "line"), 223: ("Vertical", "line"), 224: ("Parallel", "two lines"), 225: ("Perpendicular", "two lines"), 226: ("Equal", "two"), 227: ("Distance", "line", "points"),
         228: ("Angle", "two lines"), 229: ("Radius", "circle"), 230: ("Fix", "point"), 231: ("Tangent", "circle"), 232: ("Midpoint", "point", "line"), 233: ("Concentric", "two circles")}


def _takes(*parts):
    return "'does not fit what is selected' not in said(-1) and all(w in said(-1) for w in ({}))".format(", ".join(f"'{p}'" for p in parts))

f("con-text", "Minor", "Constraints: the message for a wrong selection",
  LINES + "," + PICK1 + ",224",
  "\"Parallel does not fit what is selected. Pick points, lines or circles first (Shift+click adds)\". It does not say that Parallel takes two lines. The same text shows when the constraint is there already.",
  "\"Parallel takes two lines\", and \"This line is horizontal already\".",
  "`src/app/ses_con.blood:426` (`ses_con_add`): one text for all kinds",
  "One text for each kind, and one for a constraint that is there",
  list(range(221, 234)), "'does not fit what is selected' in L[-1].toast",
  _takes("Parallel", "two lines"),
  more=[("there already", LINES + "," + PICK1 + ",222,222", "'does not fit what is selected' in L[-1].toast and L[-1].sketch.constraints == 1", "'already' in said(-1) and L[-1].sketch.constraints == 1")]
  + [(str(c), LINES + f",66,{c}", "'does not fit what is selected' in L[-1].toast", _takes(*w)) for c, w in _need.items()])

f("wrong-words", "Minor", "Hints and titles of another tool",
  FACE + ",153,look",
  "Magnet pocket and Threaded hole say \"Click to move the hole. Pick a screw size in the panel\". Mirror in a sketch says \"Set the sizes\" but has none. Turn and Scale open a panel with the title \"Move\" and make a step \"Move 1\".",
  "Each tool has its own words.",
  "`src/app/ses_panel.blood:342-343` (`ses_live_hint`) has one text for the three hole tools; `src/app/ses_sketch.blood:841`; Turn and Scale use the step of Move",
  "Give Magnet pocket, Threaded hole and Mirror their own hint, and name the step after the command",
  [153, 44, 203, 32, 33], "'screw size' in L[4].hint and 'agnet' in L[4].panel.title",
  "'agnet' in L[4].panel.title and L[4].hint != '' and 'screw' not in L[4].hint",
  more=[("Threaded hole", FACE + ",44,look", "'screw size' in L[4].hint", "'thread' in L[4].hint.lower() and 'screw size' not in L[4].hint"),
        ("Mirror", SK + ",60,pull:-:5:5:0:15:15:0,203,look", "'Set the sizes' in L[-1].hint and len(L[-1].panel.fields) == 0", "L[-1].panel.title == 'Mirror' and L[-1].hint != '' and 'Set the sizes' not in L[-1].hint"),
        ("Turn", "10,113,32,look", "L[-1].panel.title == 'Move' and L[-1].doc.steps[-1].title.startswith('Move')", "L[-1].panel.title == 'Turn' and L[-1].doc.steps[-1].title.startswith('Turn')"),
        ("Scale", "10,113,33,look", "L[-1].panel.title == 'Move'", "L[-1].panel.title == 'Scale' and L[-1].doc.steps[-1].title.startswith('Scale')")])

f("size-label", "Minor", "Sketch: the size labels in the view",
  SK + ",60,pull:-:-20:-15:0:20:15:0,61,pull:-:0:0:0:5:0:0,look",
  "The label hides a small shape while it is drawn. Labels of shapes with one centre lie on each other: a plate with a hole reads \"4⌀10 0\".",
  "The label stands beside the shape, and two labels do not touch.",
  "`src/app/ses_overlay.blood:389-402` (`ses_draw_sketch`): each label stands in the middle of its shape",
  "Put the label at the lower edge of the shape, and move it when it meets another one",
  [60, 61, 62, 63, 64], "len(L[-1].seen.labels) == 2 and not apart(L[-1])",
  "[x.text for x in L[-1].seen.labels] == ['40 x 30', '⌀10'] and apart(L[-1])",
  src="picture",
  more=[("a small shape", SK + ",60,pull:-:0:0:0:5:5:0,look", "len(L[-1].seen.labels) == 1 and not apart(L[-1])", "[x.text for x in L[-1].seen.labels] == ['5 x 5'] and apart(L[-1])"),
        ("while it is drawn", SK + ",60,down:-:20:20:0,to:-:5:5:0,look", "shapes(L[-1]) == 0 and len(L[-1].seen.labels) == 1 and not apart(L[-1])",
         "shapes(L[-1]) == 0 and [x.text for x in L[-1].seen.labels] == ['15 x 15'] and apart(L[-1])")],
  shot=("a plate with a hole", SK + ",60,pull:-:-20:-15:0:20:15:0,61,pull:-:0:0:0:5:0:0"))

f("quick-bar", "Minor", "The bar beside the selection (Move, Turn, Scale ...)",
  "10,113,125,look",
  "It covers a part of the body, or of the line that is selected.",
  "It stands beside the body.",
  "`src/app/shell.blood:2102-2107` (`shell_draw_quick`): a fixed distance of +18 and -52 pt from one point",
  "Put it above the box that the selection has on the screen",
  [], "covers(L[-1], L[-1].doc.bodies[0])",
  "not covers(L[-1], L[-1].doc.bodies[0])",
  src="picture, trace",
  more=[("Iso", "10,113,look", "covers(L[-1], L[-1].doc.bodies[0])"), ("an edge", "10,113,114,at:-:0:-15:20,look", "covers(L[-1], L[-1].doc.bodies[0])")])

f("step-error", "Minor", "The step list: the text of an error",
  "152,set:Pitch (0 = auto):20,look",
  "The text ends after about 260 pt: \"The pitch is too large for this diameter (at most …\". It is whole only in the panel, while the step is open.",
  "The text is whole, on two lines.",
  "`src/app/shell.blood:1552` (`shell_draw_steps`): one line of 260 pt",
  "Use `shell_wrapped` for the error",
  [], "any(t.cut == 'end' and t.text.startswith('The pitch is too large') for t in L[-1].seen.texts) and shows(L[-1], L[-1].doc.steps[0].error) == 1",
  # In Quiet the list of steps starts closed: the error stands in the panel only, so it is shown once.
  "L[-1].doc.steps[0].error != '' and shows(L[-1], L[-1].doc.steps[0].error) == (2 if L[-1].hint_room else 1)",
  explains=["CUT | 21,152,153,159,182 | end: .* at 1004 "])

f("list-seven", "Minor", "Lists in the panel: printer, screw size, thread size",
  "10,113,131,tap:Generic 220,look",
  "A list shows exactly 7 rows and no sign that there are more. The eighth printer (Voron 2.4 350) is found only by a scroll.",
  "A part of the next row shows, or a mark.",
  "`src/app/shell.blood:1585-1588` (`shell_draw_pick`): at most 7 whole rows",
  "Show 7.5 rows",
  [131, 26, 42, 43, 44], "words(L[-1], 'Creality K1') != [] and words(L[-1], 'Voron') == [] and words(L[-1], 'more') == []",
  "any(t.text == 'Voron 2.4 350' or 'more' in t.text for t in L[-1].seen.texts)")

_saved = "10,113,reply:save:{out}/f.bloodcad,do:102,"

f("save-folder", "Minor", "Save, Open, Import, Export: the folder of the panel",
  _saved + "do:103",
  "The panel starts in Documents, not in the folder of the project.",
  "It starts in the folder of the project, else in the last one that was used.",
  "`src/app/shell.blood:2335` (`shell_ask_open`) and `:2350` (`shell_ask_save`) do not set `directory` (`pkg/ui/desktop/desktop.blood:46, 65`)",
  "Set `directory` to the folder of `s.ses.path`",
  [], "L[4].path != '' and L[-1].files[0].folder == ''",
  "L[-1].files[0].folder != '' and L[4].path.startswith(L[-1].files[0].folder)",
  src="live, trace",
  more=[(n, _saved + s, "L[4].path != '' and L[-1].files[0].folder == ''") for n, s in (("Open", "do:101"), ("Import", "do:104"), ("Export", "do:105"), ("the last folder", "do:100,do:101"))])

f("ref-hint", "Minor", "A reference body is selected",
  "10,113,180,look",
  "The hint offers \"G moves, R turns, S scales\", but no step can change this body.",
  "The hint names Place and \"Use as: Solid\".",
  "`src/app/ses_core.blood:431` (`ses_hint`): one text for each body",
  "Ask `is_reference` in `ses_hint`",
  [180], "L[-1].hint.startswith('G moves') and 'Solid' not in L[-1].hint and L[-1].doc.bodies[0].reference",
  "'Place' in L[-1].hint and 'Solid' in L[-1].hint")

f("file-hint", "Minor", "Sketch: the hint after SVG/DXF or Airfoil file",
  SK + ",reply:open:{in}/plate.svg,do:208,look",
  "The status line keeps \"Click and drag to draw a shape\". The panel says that the shape can be moved.",
  "Both say the same.",
  "`src/app/ses_skedit.blood:638-676` (`import_outline`) and `src/app/ses_airfoil.blood:87-108` (`import_airfoil`) change the sketch without `ses_sync`",
  "Call `ses_sync` at the end of both",
  [208, 214], "L[-1].hint != L[-1].panel.hint and 'draw a shape' in L[-1].hint",
  "L[-1].hint == L[-1].panel.hint and 'draw a shape' not in L[-1].hint",
  more=[("Airfoil file", SK + ",reply:open:{in}/foil.dat,do:214,look", "L[-1].hint != L[-1].panel.hint and 'draw a shape' in L[-1].hint")],
  explains=["WANT | 208,214 | the hint after it"])

f("first-hint", "Minor", "The first hint",
  "look,10,114",
  "On the empty bed at the start: \"Click to select. Drag an edge in to round it, out to chamfer it\". The text for a start shows only after the first action.",
  "The text for the empty bed that names the first tools.",
  "`src/app/session.blood:291` (`Session.new`) starts with `ses_hint_idle()`",
  "Start with `ses_hint`",
  [], "L[1].hint.startswith('Click to select') and len(L[1].doc.bodies) == 0",
  "L[2].tool == 10 and L[1].hint == L[3].hint and 'Box' in L[1].hint")

f("fixed-drag", "Minor", "Sketch: a drag of a line that is fixed",
  LINES + "," + PICK1 + ",230,pull:-:-10:-17:0:0:0:0",
  "Nothing moves, but the undo list gets a step more.",
  "No undo step, and a message that the line is fixed.",
  "`src/app/ses_sketch.blood:723-735` (`ses_drag_mark`) writes the undo point before it is known that something moves",
  "Write the undo point at the first change",
  [230], "L[-1].sketch.undo == L[-2].sketch.undo + 1",
  "L[-1].sketch.undo == L[-2].sketch.undo and said(-1) != ''")

f("scoops", "Minor", "Gridfinity bin: Finger scoops",
  "40,look,flag:Finger scoops,look",
  "Without drawn pockets the switch changes nothing, and nothing says so.",
  "The switch shows only with pockets, or a note says that it needs them.",
  "`src/doc/doc.blood:317` (`feat_flags`) lists the switch for every bin",
  "Leave the switch out while the bin has no pockets",
  [40, 186], "near(L[2].doc.bodies[0].volume, L[4].doc.bodies[0].volume, 0.001) and 'pocket' not in said(3, 4) + L[4].panel.hint",
  "L[1].tool == 40 and (not any('scoops' in f.label for f in L[1].panel.flags) or 'pocket' in said(3, 4) + L[4].panel.hint)",
  misses="flag:Finger scoops")

f("photo-modes", "Minor", "Next photo studio, Next photo finish, Printed look without Photo mode",
  "10,113,143,look",
  "They only say the new name. Nothing in the view changes. Save photo says \"Open Photo mode first (Shift+P)\".",
  "They open Photo mode, or give the same message.",
  "`src/app/ses_cmds.blood:398-411` changes the setting without a look at `s.fx.photo`",
  "Give the message of Save photo",
  [143, 145, 144], "not L[-1].modes.photo and L[3].toast != '' and 'Photo mode' not in L[3].toast",
  "L[3].modes.photo or 'Photo mode' in said(3)",
  more=[("finish", "10,113,145,look", "not L[-1].modes.photo and L[3].toast != '' and 'Photo mode' not in L[3].toast"), ("quality", "10,113,146,look", "not L[-1].modes.photo and L[3].toast != '' and 'Photo mode' not in L[3].toast"), ("printed", "10,113,144,look", "not L[-1].modes.photo and L[3].toast != '' and 'Photo mode' not in L[3].toast")])

f("plus-key", "Minor", "The key + without Shift (number block, some keyboards)",
  "10,113,key:+",
  "It does nothing. `=`, `-` and Shift with `+` work.",
  "It zooms in.",
  "`src/app/shell.blood:2181-2184` (`shell_keys`) binds `+` with Shift only",
  "Bind `+` without Shift too",
  [129], "L[-1].view.dist == L[-2].view.dist",
  "L[-1].view.dist < L[-2].view.dist",
  more=[],
  explains=["WANT | 129 | plus key"])

f("ask-enter", "Minor", "\"Save changes?\": Enter",
  "10,113,do:100,key:enter,look",
  "Enter does nothing, although Save is drawn as the main button.",
  "Enter presses Save.",
  "`src/app/shell.blood:2056-2067` (`shell_draw_confirm`): the dialog binds only Escape",
  "Bind Enter to the main button",
  [100, 101], "'Save changes' in L[4].dialog",
  "any(f.kind == 'save' for f in L[4].files)")

f("three-dist", "Minor", "The distance of the view: start, New, Fit in a sketch",
  "look,notch:-:300:300:5,do:100,look,notch:-:300:300:5,120,look",
  "The program starts at 470 mm. New, and Fit on the empty bed, give 776 mm. Fit in a sketch shows the bed, not the shapes.",
  "One distance for an empty bed. Fit in a sketch frames the shapes.",
  "`src/app/ses_cmds.blood:250-261` (`ses_fit`) and the start value in `src/render/camera.blood:19` (`Camera.default`)",
  "Use one distance for both, and add the box of the sketch in `ses_fit`",
  [100, 120], "near(L[1].view.dist, 470, 1) and L[4].view.dist > 700",
  "all(not near(L[n].view.dist, L[1].view.dist, 20) for n in (2, 5)) and all(near(L[n].view.dist, L[1].view.dist, 1) for n in (4, 7))",
  more=[("Fit in a sketch", SK + ",60,pull:-:50:50:0:70:70:0,120,look", "L[-1].view.dist > 700", "near(L[-1].view.target.x, 60, 5) and near(L[-1].view.target.y, 60, 5) and L[-1].view.dist < 700")],
  explains=["WANT | 100 | the view of the new document"])

f("zoom-moves", "Minor", "Top bar: the zoom buttons",
  "look,128,look",
  "They move 11 pt to the left when the label changes from Persp to Flat.",
  "They stay where they are.",
  "`src/app/shell.blood:1175` and `:1084` (`shell_top_button`): the button is as wide as its label",
  "Give the button a fixed width",
  [128], "10 < abs([b.x for b in L[1].seen.buttons if b.cmd == 129][0] - [b.x for b in L[3].seen.buttons if b.cmd == 129][0]) < 13",
  "all(near(*[b.x for l in (L[1], L[3]) for b in l.seen.buttons if b.cmd == c], 0.5) for c in (129, 130))",
  src="live, trace")

f("palette-row", "Minor", "The command list: its last row",
  "key:k:c,look",
  "The last row in sight is cut to 6 pt.",
  "The list ends with a whole or a half row.",
  "`src/app/shell.blood:1976` (`shell_draw_palette`): a height of 336 pt for rows of 28 + 2 pt",
  "Use 328 or 343 pt",
  [], "any(t.cut == 'all' and t.text == 'Chamfer' for t in L[-1].seen.texts)",
  "len(L[-1].seen.texts) > 20 and not any(t.cut == 'all' for t in L[-1].seen.texts)",
  src="live, trace",
  explains=["CUT | 1 | command list: all"])

f("loft-label", "Minor", "Loft: the field for the next section",
  "150,60,pull:-:-10:-10:0:10:10:0,67,look",
  "The label is cut: \"Above the last se…\".",
  "The label is whole.",
  "`src/app/ses_sketch.blood:878` (`ses_sketch_fields`): the text is wider than the 112 pt for a label (`src/app/shell.blood:1645`)",
  "Name it \"Height above\"",
  [150], "any(t.cut == 'end' and t.text.startswith('Above the last') for t in L[-1].seen.texts)",
  "shows(L[-1], L[-1].panel.fields[0].label) > 0",
  explains=["CUT | 150 | Above the last"])

f("text-size", "Minor", "Text in a sketch: its size label",
  SK + ",202,at:-:0:0:0,look,67",
  "The label shows the box of the font (32.67 x 17.25), not of the letters (31.65 x 11.4).",
  "The size of the letters.",
  "`src/app/ses_overlay.blood:241-246` (`ses_shape_size`) uses the box of `sk_text_box` (`src/doc/sketch.blood:425`)",
  "Show the Height of the text",
  [202], "[x.text for x in L[-2].seen.labels] == ['32.67 x 17.25']",
  "[x.text for x in L[-2].seen.labels] == ['31.67 x 11.41'] and abs(L[-1].doc.bodies[0].hi.x - L[-1].doc.bodies[0].lo.x - 31.67) < 0.03 and abs(L[-1].doc.bodies[0].hi.y - L[-1].doc.bodies[0].lo.y - 11.41) < 0.03",
  src="picture",
  shot=("a text", SK + ",202,at:-:0:0:0"))

f("looks", "Minor", "Small faults of the picture",
  "10,113,do:172,look",
  "The last text of the Export menu stands 8 pt left of its rows. The title line has the name two times (\"BLOODCAD BloodCAD - not saved\"). After Undo back to the saved state the title keeps its star. The button Lock X does not show that it is on. After Fit the green axis crosses the scale bar (only a picture shows that).",
  "One left edge, one name, no star, a lit button, a free scale bar.",
  "`src/app/shell.blood:2039` (menu text) and `:1132-1138` (title); `Doc.undo` sets `dirty` (`src/doc/doc.blood:606`); `src/app/ses_scene.blood:485-497` (scale bar)",
  "One small change for each. Draw a lock that is on with `thm_lit`, as the top bar draws its button: the trace asks for that colour",
  [], "[t.x for t in L[-1].seen.texts if t.text == 'STL'][0] - [t.x for t in L[-1].seen.texts if t.text.startswith('A flat drawing')][0] > 7",
  "near(*[t.x for t in L[-1].seen.texts if t.text == 'STL' or t.text.startswith('A flat drawing')], 1)",
  more=[("star", "10,113,reply:save:{out}/star.bloodcad,do:102,11,113,110", "not L[4].dirty and L[-1].dirty and L[-1].doc.data == L[4].doc.data", "L[6].dirty and not L[-1].dirty and L[-1].doc.data == L[4].doc.data"),
        ("name", "10,113,look", "words(L[-1], 'BLOODCAD') != [] and words(L[-1], 'BloodCAD -') != []", "sum('bloodcad' in t.text.lower() for t in L[-1].seen.texts) == 1"),
        ("lock", "10,113,31,70,look", "not any(b.cmd == 70 and b.lit for b in L[-1].seen.buttons) and any(b.cmd == 70 for b in L[-1].seen.buttons)", "any(b.cmd == 70 and b.lit for b in L[-1].seen.buttons)")],
  src="trace, picture", shot=("the scale bar after Fit", "10,113,120"))

# Found after the numbers were in use, so it is not in its place by weight.
f("ref-steps", "Major", "Reference on a body that a step changed",
  "10,113,31,set:Move X:30,113,180,look",
  "The body goes back to what its first step made: the box jumps back 30 mm, a hole is gone. These steps get the error \"This is a reference body. A step cannot change it.\" The message says only \"Reference body: shown, but not printed, checked or exported\". The same command again brings the steps back.",
  "The body stays as it is, or the program refuses and says why.",
  "`src/doc/doc.blood:1873-1877, 2051`: the replay refuses every step on a reference body, also one that is older than the choice",
  "Refuse only new steps, where a tool starts, and let the replay make the old ones",
  [180], "near(L[-1].doc.bodies[0].lo.x, -20) and L[-1].doc.bodies[0].reference and L[-1].doc.steps[1].error != ''",
  "near(L[-1].doc.bodies[0].lo.x, 10) and L[-1].doc.steps[1].error == '' and said(6) != ''",
  more=[("Hole", FACE + ",26,113,180,look", "near(L[-1].doc.bodies[0].volume, 24000) and L[-1].doc.bodies[0].reference and L[-1].doc.steps[1].error != ''",
         "near(L[-1].doc.bodies[0].volume, L[5].doc.bodies[0].volume, 0.001) and L[-1].doc.steps[1].error == '' and said(6) != ''")])


NUM = {x["key"]: i + 1 for i, x in enumerate(F)}
assert len(NUM) == len(F)

WEIGHTS = ("Blocker", "Major", "Minor")


def open_faults(totals, count=len(F)):
    """The numbers of the faults that are open, from the totals.json of a run. A fault is fixed only when each of its
    scripts showed that in this run. All others are open: still there, not clear, or without a script."""
    ran = totals.get("faults", {})
    assert len(ran) == count, "this run did not look at every fault: run.sh --strict --shots --expect-gone LIST"
    return {int(n) for n, fixed in ran.items() if not fixed}


def unexplained(findings, still):
    """The findings of a run (the text of findings.txt) that neither an open fault nor a line `right` explains."""
    said = re.findall(r"^(\S.*)\n.*\n +<- (.+)$", findings, re.M)
    return [what for what, why in said if not why.startswith("right: ") and ", right: " not in why and not {int(n) for n in re.findall(r"\bF(\d+) ", why)} & still]


def command_state(ours, still):
    """The state of a command in the document, and the numbers of its faults for the note. `ours`: its faults as
    (weight, number), the worst first. `still`: the open faults."""
    bad = [f"{w} " + " ".join(f"F{n}" for v, n in ours if v == w and n in still) for w in WEIGHTS if any(v == w and n in still for v, n in ours)]
    good = [f"F{n}" for _, n in ours if n not in still]
    return "FAULT" if bad else "fixed" if good else "pass", "; ".join(bad + (["fixed " + " ".join(good)] if good else []))


STATES = ("CANCEL", "UNDO", "REDO", "NOT THE SAME")


def other_state(findings, kinds, num=NUM):
    """The faults of this list that explain why Cancel, Undo or Redo gave another state in a run. `findings` is the text
    of findings.txt and `kinds` the counts of the same run. It stops when no fault explains one of them, or only a fault
    that the scripts of that run did not find any more."""
    there = {int(n) for n in re.findall(r"^FAULT +faults (\d+) ", findings, re.M)}
    found = re.findall(rf"^({'|'.join(STATES)}) +(.+)\n.*\n(?: +<- (.+)\n)?", findings, re.M)
    assert len(found) == sum(kinds.get(k, 0) for k in STATES), "findings.txt and totals.json are not from the same run"
    out = set()
    for kind, what, why in found:
        ours = {n for key, n in num.items() if f"F{n} {key}" in why.split(", ") and (not there or n in there)}
        assert ours or why.startswith("right: "), f"{kind} {what}\nCancel, Undo or Redo gave another state, and no open fault of the list explains it"
        out |= ours
    return sorted(out)


# {key} in a text is the number of that fault.
for x in F:
    for k in ("happens", "should", "cause", "fix"):
        for key, n in NUM.items():
            x[k] = x[k].replace("{" + key + "}", f"F{n}")
        assert "{" not in x[k], (x["key"], x[k])
